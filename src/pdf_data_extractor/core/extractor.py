"""Production-ready PDF table extraction module."""

import logging
import re
from pathlib import Path
from typing import Callable, List, Optional, Set

import pandas as pd
import pdfplumber

from pdf_data_extractor.utils.exceptions import PDFExtractionError, ValidationError
from pdf_data_extractor.utils.logger import get_logger

logger = get_logger(__name__)


class PDFExtractor:
    """Production-ready PDF table extractor with error handling and progress tracking."""

    def __init__(
        self,
        resume_on_error: bool = True,
        max_file_size_mb: int = 100,
        timeout_seconds: int = 300,
    ):
        """
        Initialize PDF extractor.

        Args:
            resume_on_error: Continue processing if a page fails
            max_file_size_mb: Maximum file size in MB
            timeout_seconds: Processing timeout in seconds
        """
        self.resume_on_error = resume_on_error
        self.max_file_size_mb = max_file_size_mb
        self.timeout_seconds = timeout_seconds

    def _validate_pdf_file(self, pdf_path: Path) -> None:
        """
        Validate PDF file before processing.

        Args:
            pdf_path: Path to PDF file

        Raises:
            ValidationError: If file is invalid
            FileNotFoundError: If file doesn't exist
        """
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        if not pdf_path.is_file():
            raise ValidationError(f"Path is not a file: {pdf_path}")

        # Check file size
        file_size_mb = pdf_path.stat().st_size / (1024 * 1024)
        if file_size_mb > self.max_file_size_mb:
            raise ValidationError(
                f"File size ({file_size_mb:.2f} MB) exceeds maximum "
                f"({self.max_file_size_mb} MB)"
            )

        # Check file extension
        if pdf_path.suffix.lower() != ".pdf":
            raise ValidationError(f"File is not a PDF: {pdf_path}")

    @staticmethod
    def parse_page_range(spec: str, max_pages: int) -> Set[int]:
        """
        Parse page range string into set of page numbers.

        Args:
            spec: Page range string (e.g., '1-50', '15,20-30')
            max_pages: Maximum page number in the PDF

        Returns:
            Set of 1-based page numbers to process. Empty = all pages.
        """
        if not spec or not str(spec).strip():
            return set()

        pages = set()
        parts = re.split(r"[,;]\s*", str(spec).strip())
        for part in parts:
            part = part.strip()
            if "-" in part:
                try:
                    a, b = part.split("-", 1)
                    start = max(1, int(a.strip()))
                    end = min(max_pages, int(b.strip()))
                    if start <= end:
                        pages.update(range(start, end + 1))
                    else:
                        logger.warning(f"Invalid page range (start > end): {part}")
                except ValueError:
                    logger.warning(f"Invalid page range format: {part}")
            else:
                try:
                    p = int(part)
                    if 1 <= p <= max_pages:
                        pages.add(p)
                    else:
                        logger.warning(f"Page number {p} out of range (1-{max_pages})")
                except ValueError:
                    logger.warning(f"Invalid page number: {part}")
        return pages

    @staticmethod
    def _clean_table_row(row: List) -> bool:
        """Check if a table row contains meaningful data."""
        if not row:
            return False
        return any(cell is not None and str(cell).strip() != "" for cell in row)

    @staticmethod
    def _clean_table_data(table: List[List]) -> List[List]:
        """Clean table data by removing empty rows and normalizing cells."""
        cleaned = []
        for row in table:
            if PDFExtractor._clean_table_row(row):
                normalized_row = [
                    str(cell).strip() if cell is not None and str(cell).strip() else ""
                    for cell in row
                ]
                cleaned.append(normalized_row)
        return cleaned

    def extract(
        self,
        pdf_path: Path,
        page_range: Optional[str] = None,
        progress_callback: Optional[Callable[[int, int, str], None]] = None,
    ) -> List[pd.DataFrame]:
        """
        Extract all tables from a PDF file.

        Args:
            pdf_path: Path to the PDF file
            page_range: Optional page range (e.g., '1-50', '15,20-30'). None = all pages.
            progress_callback: Optional callable(current, total, message) for progress.

        Returns:
            List of DataFrames, one for each extracted table

        Raises:
            PDFExtractionError: If extraction fails
            ValidationError: If PDF file is invalid
            FileNotFoundError: If PDF file doesn't exist
        """
        self._validate_pdf_file(pdf_path)
        all_tables = []

        logger.info(f"Opening PDF file: {pdf_path}")

        try:
            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                if total_pages == 0:
                    raise PDFExtractionError("PDF file contains no pages")

                pages_to_process = self.parse_page_range(page_range, total_pages)
                if not pages_to_process:
                    pages_to_process = set(range(1, total_pages + 1))

                logger.info(
                    f"Processing pages {min(pages_to_process)}-{max(pages_to_process)} "
                    f"({len(pages_to_process)} pages)"
                )

                errors = []
                for page_number, page in enumerate(pdf.pages, start=1):
                    if page_number not in pages_to_process:
                        continue

                    try:
                        tables = page.extract_tables()
                        if tables:
                            logger.debug(f"Found {len(tables)} table(s) on page {page_number}")

                        for tbl_index, table in enumerate(tables, start=1):
                            if table:
                                cleaned = self._clean_table_data(table)

                                if cleaned:
                                    df = pd.DataFrame(cleaned)

                                    # Use first row as header if it looks like headers
                                    if len(df) > 1:
                                        first_row_non_empty = sum(
                                            1
                                            for cell in df.iloc[0]
                                            if str(cell).strip() != ""
                                        )
                                        if first_row_non_empty >= len(df.columns) * 0.5:
                                            df.columns = df.iloc[0]
                                            df = df[1:].reset_index(drop=True)

                                    # Store metadata
                                    df.attrs["origin"] = f"Page_{page_number}_Table_{tbl_index}"
                                    df.attrs["page"] = page_number
                                    df.attrs["table_index"] = tbl_index

                                    all_tables.append(df)
                                    logger.debug(
                                        f"Extracted table {tbl_index} from page {page_number} "
                                        f"({len(df)} rows, {len(df.columns)} columns)"
                                    )

                        if progress_callback:
                            progress_callback(
                                page_number, total_pages, f"Page {page_number}/{total_pages}"
                            )
                        elif page_number % 10 == 0:
                            logger.info(f"Processed {page_number}/{total_pages} pages...")

                    except Exception as e:
                        error_msg = f"Error processing page {page_number}: {e}"
                        logger.warning(error_msg)
                        errors.append((page_number, str(e)))
                        if not self.resume_on_error:
                            raise PDFExtractionError(error_msg) from e

                if errors and self.resume_on_error:
                    logger.warning(
                        f"Completed with {len(errors)} error(s) on pages: "
                        f"{', '.join(str(p) for p, _ in errors)}"
                    )

        except pdfplumber.exceptions.PDFSyntaxError as e:
            raise PDFExtractionError(f"Invalid PDF file: {e}") from e
        except Exception as e:
            logger.error(f"Error opening PDF file: {e}")
            raise PDFExtractionError(f"Failed to extract tables from PDF: {e}") from e

        logger.info(f"Successfully extracted {len(all_tables)} tables from PDF")
        return all_tables


def extract_tables_from_pdf(
    pdf_path: Path,
    page_range: Optional[str] = None,
    resume_on_error: bool = True,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> List[pd.DataFrame]:
    """
    Convenience function for extracting tables from PDF.

    Args:
        pdf_path: Path to the PDF file
        page_range: Optional page range
        resume_on_error: Continue on errors
        progress_callback: Optional progress callback

    Returns:
        List of extracted DataFrames
    """
    extractor = PDFExtractor(resume_on_error=resume_on_error)
    return extractor.extract(pdf_path, page_range, progress_callback)
