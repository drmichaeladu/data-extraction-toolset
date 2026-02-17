"""Command-line interface for PDF Data Extractor."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from pdf_data_extractor.config.settings import Settings
from pdf_data_extractor.core.exporter import DataExporter
from pdf_data_extractor.core.extractor import PDFExtractor
from pdf_data_extractor.core.quality import DataQualityProcessor
from pdf_data_extractor.utils.logger import get_logger, setup_logging

logger = None


def collect_pdf_paths(inputs: List[str], folder: Optional[str] = None) -> List[Path]:
    """Collect PDF paths from file args and/or folder."""
    paths = []
    if folder:
        folder_path = Path(folder)
        if folder_path.is_dir():
            paths.extend(sorted(folder_path.glob("*.pdf")))
        else:
            logger.warning(f"Folder not found: {folder}")
    for inp in inputs or []:
        p = Path(inp)
        if p.is_file() and p.suffix.lower() == ".pdf":
            paths.append(p)
        elif p.is_dir():
            paths.extend(sorted(p.glob("*.pdf")))
    return list(dict.fromkeys(paths))  # dedupe preserving order


def main() -> None:
    """Main CLI entry point."""
    global logger

    settings = Settings()
    parser = argparse.ArgumentParser(
        description="Extract tables from PDF and export to Excel, CSV, or JSON"
    )
    parser.add_argument(
        "pdf_files",
        nargs="*",
        default=None,
        help="Path(s) to input PDF(s) or folder(s) with PDFs",
    )
    parser.add_argument(
        "-f",
        "--folder",
        default=None,
        help="Process all PDFs in this folder",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help=f"Output file path (default: {settings.get('default_output')})",
    )
    parser.add_argument(
        "-m",
        "--merge-from",
        default=None,
        help="Origin to start merging from (e.g., Page_15_Table_1). Use 'auto' for auto-detect.",
    )
    parser.add_argument(
        "--no-merge",
        action="store_true",
        help="Export all tables separately (no merging)",
    )
    parser.add_argument(
        "--format",
        "-F",
        dest="output_format",
        choices=["excel", "csv", "json"],
        default="excel",
        help="Output format (default: excel)",
    )
    parser.add_argument(
        "--pages",
        default=None,
        help="Page range, e.g. 1-50 or 15,20-30",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be done without writing files",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Show table summary only, no export",
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Stop on first page error (default: resume)",
    )
    parser.add_argument(
        "--no-infer-types",
        action="store_true",
        help="Disable numeric/date type inference",
    )
    parser.add_argument(
        "--drop-empty-columns",
        action="store_true",
        help="Remove entirely empty columns",
    )
    parser.add_argument(
        "--deduplicate",
        action="store_true",
        help="Remove duplicate rows",
    )
    parser.add_argument(
        "--log-file",
        default=None,
        help="Write logs to this file",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default=None,
        help="Set logging level",
    )

    args = parser.parse_args()

    # Setup logging
    log_file = Path(args.log_file) if args.log_file else settings.log_file
    log_level = args.log_level or settings.log_level
    setup_logging(level=log_level, log_file=log_file)
    logger = get_logger("pdf_data_extractor.cli")

    # Collect PDF paths
    pdf_paths = collect_pdf_paths(
        args.pdf_files or [],
        args.folder or settings.get("folder"),
    )
    if not pdf_paths:
        default_pdf = settings.get("default_pdf", "")
        p = Path(default_pdf)
        if p.exists():
            pdf_paths = [p]
        else:
            logger.error(
                "No PDF files found. Specify files, a folder, or ensure default PDF exists."
            )
            sys.exit(1)

    # Initialize processors
    extractor = PDFExtractor(resume_on_error=not args.no_resume)
    quality_processor = DataQualityProcessor()
    exporter = DataExporter()

    # Process configuration
    out_format = args.output_format or settings.get("export_format", "excel")
    merge_point = (
        None if args.merge_from == "auto" else (args.merge_from or settings.get("merge_from"))
    )
    no_merge_flag = args.no_merge or settings.get("no_merge", False)
    page_range_val = args.pages or settings.get("page_range")
    infer = (
        not args.no_infer_types
        if args.no_infer_types is not None
        else settings.get("infer_types", True)
    )
    drop_empty = args.drop_empty_columns or settings.get("drop_empty_columns", False)
    dedup = args.deduplicate or settings.get("deduplicate", False)

    try:
        all_tables = []
        for pdf_path in pdf_paths:
            # Determine output path
            if args.output:
                op = Path(args.output)
                if len(pdf_paths) > 1:
                    output_path = op.parent / f"{op.stem}_{pdf_path.stem}{op.suffix}"
                else:
                    output_path = op
            else:
                base = settings.get("default_output", "PDF_extracted_tables.xlsx")
                ext = (
                    ".xlsx"
                    if out_format == "excel"
                    else (".csv" if out_format == "csv" else ".json")
                )
                output_path = Path(base).parent / f"{Path(base).stem}_{pdf_path.stem}{ext}"

            def progress_cb(current: int, total: int, msg: str) -> None:
                try:
                    from tqdm import tqdm

                    if not hasattr(progress_cb, "_pbar"):
                        progress_cb._pbar = tqdm(total=total, desc="Pages", unit="page")
                    progress_cb._pbar.n = current
                    progress_cb._pbar.refresh()
                except ImportError:
                    pass

            if args.dry_run:
                logger.info(f"[DRY RUN] Would process {pdf_path} -> {output_path}")
                continue

            # Extract tables
            tables = extractor.extract(
                pdf_path,
                page_range=page_range_val,
                progress_callback=progress_cb,
            )
            if hasattr(progress_cb, "_pbar"):
                try:
                    progress_cb._pbar.close()
                except Exception:
                    pass

            # Apply data quality
            tables = quality_processor.process(
                tables,
                infer_types=infer,
                drop_empty_columns=drop_empty,
                deduplicate=dedup,
            )

            if args.preview:
                for i, df in enumerate(tables[:5]):
                    logger.info(
                        f"Table {i + 1}: {df.attrs.get('origin', '?')} - "
                        f"{len(df)} rows x {len(df.columns)} cols"
                    )
                if len(tables) > 5:
                    logger.info(f"... and {len(tables) - 5} more tables")
                continue

            if not tables:
                logger.warning(f"No tables found in {pdf_path}")
                continue

            # Export
            if out_format == "csv":
                exporter.export_to_csv(
                    tables, output_path, merge_from=merge_point, no_merge=no_merge_flag
                )
            elif out_format == "json":
                exporter.export_to_json(
                    tables, output_path, merge_from=merge_point, no_merge=no_merge_flag
                )
            else:
                exporter.export_to_excel(
                    tables, output_path, merge_from=merge_point, no_merge=no_merge_flag
                )

            all_tables.extend(tables)
            logger.info(f"Extraction complete: {len(tables)} tables -> {output_path}")

        if not args.dry_run and not args.preview and all_tables:
            logger.info(f"Total: {len(all_tables)} tables extracted from {len(pdf_paths)} PDF(s)")

    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
