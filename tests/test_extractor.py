"""Tests for PDF extractor module."""

import pytest
from pathlib import Path

from pdf_data_extractor.core.extractor import PDFExtractor
from pdf_data_extractor.utils.exceptions import PDFExtractionError, ValidationError


class TestPDFExtractor:
    """Test cases for PDFExtractor class."""

    def test_parse_page_range_single_page(self):
        """Test parsing single page."""
        pages = PDFExtractor.parse_page_range("5", 10)
        assert pages == {5}

    def test_parse_page_range_range(self):
        """Test parsing page range."""
        pages = PDFExtractor.parse_page_range("1-5", 10)
        assert pages == {1, 2, 3, 4, 5}

    def test_parse_page_range_multiple(self):
        """Test parsing multiple ranges."""
        pages = PDFExtractor.parse_page_range("1-3,5,7-8", 10)
        assert pages == {1, 2, 3, 5, 7, 8}

    def test_parse_page_range_empty(self):
        """Test parsing empty range."""
        pages = PDFExtractor.parse_page_range("", 10)
        assert pages == set()

    def test_parse_page_range_invalid(self):
        """Test parsing invalid range."""
        pages = PDFExtractor.parse_page_range("invalid", 10)
        assert pages == set()

    def test_clean_table_row_with_data(self):
        """Test cleaning table row with data."""
        row = ["col1", "col2", "col3"]
        assert PDFExtractor._clean_table_row(row) is True

    def test_clean_table_row_empty(self):
        """Test cleaning empty table row."""
        row = ["", "", ""]
        assert PDFExtractor._clean_table_row(row) is False

    def test_clean_table_data(self):
        """Test cleaning table data."""
        table = [["col1", "col2"], ["", ""], ["val1", "val2"]]
        cleaned = PDFExtractor._clean_table_data(table)
        assert len(cleaned) == 2
        assert cleaned[0] == ["col1", "col2"]
        assert cleaned[1] == ["val1", "val2"]

    def test_validate_pdf_file_not_found(self, tmp_path):
        """Test validation with non-existent file."""
        extractor = PDFExtractor()
        fake_path = tmp_path / "nonexistent.pdf"
        with pytest.raises(FileNotFoundError):
            extractor._validate_pdf_file(fake_path)

    def test_validate_pdf_file_wrong_extension(self, tmp_path):
        """Test validation with wrong file extension."""
        extractor = PDFExtractor()
        fake_path = tmp_path / "test.txt"
        fake_path.write_text("test")
        with pytest.raises(ValidationError):
            extractor._validate_pdf_file(fake_path)
