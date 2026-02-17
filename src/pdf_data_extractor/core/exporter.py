"""Production-ready data export module with multiple format support."""

import json
from pathlib import Path
from typing import List, Optional, Tuple

import pandas as pd

from pdf_data_extractor.utils.exceptions import ExportError
from pdf_data_extractor.utils.logger import get_logger

logger = get_logger(__name__)


class DataExporter:
    """Production-ready data exporter supporting Excel, CSV, and JSON formats."""

    @staticmethod
    def sanitize_sheet_name(name: str, max_length: int = 31) -> str:
        """
        Sanitize sheet name for Excel compatibility.

        Args:
            name: Original sheet name
            max_length: Maximum length for sheet name (Excel limit is 31)

        Returns:
            Sanitized sheet name
        """
        invalid_chars = ["\\", "/", "?", "*", "[", "]", ":"]
        sanitized = name
        for char in invalid_chars:
            sanitized = sanitized.replace(char, "_")

        if len(sanitized) > max_length:
            sanitized = sanitized[:max_length]

        return sanitized

    @staticmethod
    def merge_dataframes(
        tables: List[pd.DataFrame], add_source_column: bool = True
    ) -> pd.DataFrame:
        """
        Merge multiple DataFrames into a single DataFrame.

        Args:
            tables: List of DataFrames to merge
            add_source_column: Whether to add a source column

        Returns:
            Merged DataFrame
        """
        if not tables:
            return pd.DataFrame()

        merged_dfs = []
        for df in tables:
            df_copy = df.copy()
            if add_source_column:
                source = df.attrs.get("origin", "Unknown")
                df_copy.insert(0, "Source", source)
            merged_dfs.append(df_copy)

        return pd.concat(merged_dfs, ignore_index=True, sort=False)

    @staticmethod
    def auto_detect_merge_point(tables: List[pd.DataFrame]) -> Optional[int]:
        """
        Auto-detect merge point: first table that looks like a data table.

        Args:
            tables: List of DataFrames

        Returns:
            Index of merge point or None
        """
        if not tables:
            return None
        for idx, df in enumerate(tables):
            origin = df.attrs.get("origin", "")
            if "Page_15" in origin or "Page_14" in origin:
                return idx
        return None

    def _get_merge_start_idx(
        self,
        tables: List[pd.DataFrame],
        merge_from: Optional[str],
        no_merge: bool,
    ) -> Tuple[Optional[int], Optional[str]]:
        """Helper to compute merge start index and effective merge_from."""
        if no_merge:
            return None, None
        if merge_from:
            for idx, df in enumerate(tables):
                if df.attrs.get("origin", "") == merge_from:
                    return idx, merge_from
            return None, merge_from
        idx = self.auto_detect_merge_point(tables)
        if idx is not None:
            return idx, tables[idx].attrs.get("origin", "Unknown")
        return None, None

    def export_to_excel(
        self,
        tables: List[pd.DataFrame],
        output_path: Path,
        merge_from: Optional[str] = "Page_15_Table_1",
        no_merge: bool = False,
    ) -> None:
        """
        Export tables to Excel file.

        Args:
            tables: List of DataFrames to export
            output_path: Output file path
            merge_from: Origin to start merging from
            no_merge: Export all tables separately

        Raises:
            ExportError: If export fails
        """
        if not tables:
            logger.warning("No tables to export")
            return

        logger.info(f"Exporting {len(tables)} tables to Excel: {output_path}")

        merge_start_idx, eff_merge_from = self._get_merge_start_idx(tables, merge_from, no_merge)
        if merge_start_idx is not None and eff_merge_from:
            if merge_from != eff_merge_from:
                logger.info(f"Auto-detected merge point: {eff_merge_from}")
            merge_from = eff_merge_from

        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
                if merge_start_idx is not None and not no_merge:
                    logger.info(
                        f"Merging tables from index {merge_start_idx} onwards "
                        f"(starting from {merge_from})"
                    )

                    # Export tables before merge point
                    for idx in range(merge_start_idx):
                        df = tables[idx]
                        sheet_name = self.sanitize_sheet_name(
                            df.attrs.get("origin", f"Table_{idx + 1}")
                        )
                        base_name = sheet_name
                        counter = 1
                        while sheet_name in [s.title for s in writer.book.worksheets]:
                            sheet_name = self.sanitize_sheet_name(f"{base_name}_{counter}")
                            counter += 1
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                        logger.debug(f"Exported table {idx + 1} to sheet '{sheet_name}'")

                    # Merge tables from merge point onwards
                    tables_to_merge = tables[merge_start_idx:]
                    logger.info(f"Merging {len(tables_to_merge)} tables into single sheet...")

                    merged_df = self.merge_dataframes(tables_to_merge, add_source_column=True)

                    if not merged_df.empty:
                        merged_sheet_name = self.sanitize_sheet_name(f"Merged_from_{merge_from}")
                        merged_df.to_excel(writer, sheet_name=merged_sheet_name, index=False)
                        logger.info(
                            f"Merged {len(tables_to_merge)} tables into '{merged_sheet_name}' "
                            f"({len(merged_df)} total rows)"
                        )
                else:
                    if merge_from and not no_merge:
                        logger.warning(
                            f"Merge point '{merge_from}' not found. "
                            "Exporting all tables separately."
                        )
                    for idx, df in enumerate(tables):
                        sheet_name = self.sanitize_sheet_name(
                            df.attrs.get("origin", f"Table_{idx + 1}")
                        )
                        base_name = sheet_name
                        counter = 1
                        while sheet_name in [s.title for s in writer.book.worksheets]:
                            sheet_name = self.sanitize_sheet_name(f"{base_name}_{counter}")
                            counter += 1
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                        logger.debug(f"Exported table {idx + 1} to sheet '{sheet_name}'")

            logger.info(f"Successfully exported tables to '{output_path}'")

        except Exception as e:
            logger.error(f"Error exporting to Excel: {e}")
            raise ExportError(f"Failed to export to Excel: {e}") from e

    def export_to_csv(
        self,
        tables: List[pd.DataFrame],
        output_path: Path,
        merge_from: Optional[str] = "Page_15_Table_1",
        no_merge: bool = False,
    ) -> None:
        """
        Export tables to CSV file(s).

        Args:
            tables: List of DataFrames to export
            output_path: Output file path
            merge_from: Origin to start merging from
            no_merge: Export all tables separately

        Raises:
            ExportError: If export fails
        """
        if not tables:
            logger.warning("No tables to export")
            return

        merge_start_idx, _ = self._get_merge_start_idx(tables, merge_from, no_merge)

        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)

            if merge_start_idx is not None:
                merged = self.merge_dataframes(tables[merge_start_idx:], add_source_column=True)
                merged.to_csv(output_path, index=False, encoding="utf-8-sig")
                logger.info(f"Exported merged table ({len(merged)} rows) to '{output_path}'")
            else:
                base = output_path.stem
                parent = output_path.parent
                for idx, df in enumerate(tables):
                    name = df.attrs.get("origin", f"Table_{idx + 1}")
                    safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in name)
                    path = parent / f"{base}_{idx + 1}_{safe}.csv"
                    df.to_csv(path, index=False, encoding="utf-8-sig")
                    logger.info(f"Exported table {idx + 1} to '{path}'")

        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            raise ExportError(f"Failed to export to CSV: {e}") from e

    def export_to_json(
        self,
        tables: List[pd.DataFrame],
        output_path: Path,
        merge_from: Optional[str] = "Page_15_Table_1",
        no_merge: bool = False,
    ) -> None:
        """
        Export tables to JSON file.

        Args:
            tables: List of DataFrames to export
            output_path: Output file path
            merge_from: Origin to start merging from
            no_merge: Export all tables separately

        Raises:
            ExportError: If export fails
        """
        if not tables:
            logger.warning("No tables to export")
            return

        merge_start_idx, _ = self._get_merge_start_idx(tables, merge_from, no_merge)

        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)

            if merge_start_idx is not None:
                merged = self.merge_dataframes(tables[merge_start_idx:], add_source_column=True)
                data = {"merged": True, "tables": [merged.to_dict(orient="records")]}
            else:
                data = {
                    "merged": False,
                    "tables": [
                        {
                            "origin": df.attrs.get("origin", f"Table_{i + 1}"),
                            "data": df.to_dict(orient="records"),
                        }
                        for i, df in enumerate(tables)
                    ],
                }

            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            logger.info(f"Exported tables to JSON: '{output_path}'")

        except Exception as e:
            logger.error(f"Error exporting to JSON: {e}")
            raise ExportError(f"Failed to export to JSON: {e}") from e


def export_tables_to_excel(
    tables: List[pd.DataFrame],
    output_path: Path,
    merge_from: Optional[str] = "Page_15_Table_1",
    no_merge: bool = False,
) -> None:
    """Export tables to Excel."""
    exporter = DataExporter()
    exporter.export_to_excel(tables, output_path, merge_from, no_merge)


def export_tables_to_csv(
    tables: List[pd.DataFrame],
    output_path: Path,
    merge_from: Optional[str] = "Page_15_Table_1",
    no_merge: bool = False,
) -> None:
    """Export tables to CSV."""
    exporter = DataExporter()
    exporter.export_to_csv(tables, output_path, merge_from, no_merge)


def export_tables_to_json(
    tables: List[pd.DataFrame],
    output_path: Path,
    merge_from: Optional[str] = "Page_15_Table_1",
    no_merge: bool = False,
) -> None:
    """Export tables to JSON."""
    exporter = DataExporter()
    exporter.export_to_json(tables, output_path, merge_from, no_merge)
