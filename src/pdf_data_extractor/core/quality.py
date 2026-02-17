"""Production-ready data quality processing module."""

import logging
import unicodedata
from typing import List

import pandas as pd

from pdf_data_extractor.utils.logger import get_logger

logger = get_logger(__name__)


class DataQualityProcessor:
    """Production-ready data quality processor with multiple transformation options."""

    @staticmethod
    def normalize_unicode(df: pd.DataFrame) -> pd.DataFrame:
        """Normalize Unicode in string columns (NFC)."""
        result = df.copy()
        for col in result.select_dtypes(include=["object"]).columns:
            result[col] = result[col].apply(
                lambda x: (
                    unicodedata.normalize("NFC", str(x))
                    if pd.notna(x) and str(x).strip()
                    else x
                )
            )
        return result

    @staticmethod
    def infer_column_types(df: pd.DataFrame) -> pd.DataFrame:
        """Infer numeric and datetime columns where possible."""
        result = df.copy()
        for col in result.columns:
            if result[col].dtype == object:
                # Try numeric
                try:
                    numeric = pd.to_numeric(result[col], errors="coerce")
                    if numeric.notna().sum() >= len(result) * 0.5:
                        result[col] = numeric
                        logger.debug(f"Inferred numeric type for column: {col}")
                        continue
                except Exception:
                    pass
                # Try datetime
                try:
                    import warnings

                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", UserWarning)
                        dt = pd.to_datetime(result[col], errors="coerce")
                    if dt.notna().sum() >= len(result) * 0.3:
                        result[col] = dt
                        logger.debug(f"Inferred datetime type for column: {col}")
                except Exception:
                    pass
        return result

    @staticmethod
    def drop_empty_columns(df: pd.DataFrame) -> pd.DataFrame:
        """Remove columns that are entirely empty or NaN."""
        before = len(df.columns)
        result = df.dropna(axis=1, how="all")
        # Also drop columns that are all empty strings
        for col in list(result.columns):
            if result[col].astype(str).str.strip().eq("").all():
                result = result.drop(columns=[col])
        if len(result.columns) < before:
            logger.debug(f"Dropped {before - len(result.columns)} empty columns")
        return result

    @staticmethod
    def deduplicate_rows(df: pd.DataFrame) -> pd.DataFrame:
        """Remove duplicate rows."""
        before = len(df)
        result = df.drop_duplicates()
        if len(result) < before:
            logger.debug(f"Removed {before - len(result)} duplicate rows")
        return result

    def process(
        self,
        tables: List[pd.DataFrame],
        infer_types: bool = True,
        drop_empty_columns: bool = False,
        deduplicate: bool = False,
        normalize_unicode: bool = True,
    ) -> List[pd.DataFrame]:
        """
        Apply data quality transformations to a list of tables.

        Args:
            tables: List of DataFrames to process
            infer_types: Infer numeric/date types
            drop_empty_columns: Remove empty columns
            deduplicate: Remove duplicate rows
            normalize_unicode: Normalize Unicode characters

        Returns:
            List of processed DataFrames
        """
        result = []
        for df in tables:
            d = df.copy()
            if normalize_unicode:
                d = self.normalize_unicode(d)
            if drop_empty_columns:
                d = self.drop_empty_columns(d)
            if infer_types:
                d = self.infer_column_types(d)
            if deduplicate:
                d = self.deduplicate_rows(d)
            # Preserve attrs
            for k, v in df.attrs.items():
                d.attrs[k] = v
            result.append(d)
        return result


def apply_data_quality(
    tables: List[pd.DataFrame],
    infer_types: bool = True,
    drop_empty_columns_flag: bool = False,
    deduplicate: bool = False,
    normalize_unicode_flag: bool = True,
) -> List[pd.DataFrame]:
    """Apply data quality transformations."""
    processor = DataQualityProcessor()
    return processor.process(
        tables,
        infer_types=infer_types,
        drop_empty_columns=drop_empty_columns_flag,
        deduplicate=deduplicate,
        normalize_unicode=normalize_unicode_flag,
    )
