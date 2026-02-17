"""Tests for data quality processor module."""

import pandas as pd

from pdf_data_extractor.core.quality import DataQualityProcessor


class TestDataQualityProcessor:
    """Test cases for DataQualityProcessor class."""

    def test_normalize_unicode(self):
        """Test Unicode normalization."""
        df = pd.DataFrame({"col": ["café", "naïve"]})
        result = DataQualityProcessor.normalize_unicode(df)
        assert len(result) == 2

    def test_infer_column_types_numeric(self):
        """Test numeric type inference."""
        df = pd.DataFrame({"col": ["1", "2", "3", "4", "5"]})
        result = DataQualityProcessor.infer_column_types(df)
        assert pd.api.types.is_numeric_dtype(result["col"])

    def test_drop_empty_columns(self):
        """Test dropping empty columns."""
        df = pd.DataFrame({"col1": [1, 2], "col2": ["", ""], "col3": [None, None]})
        result = DataQualityProcessor.drop_empty_columns(df)
        assert "col1" in result.columns
        assert "col2" not in result.columns or "col3" not in result.columns

    def test_deduplicate_rows(self):
        """Test deduplication."""
        df = pd.DataFrame({"col1": [1, 1, 2], "col2": [3, 3, 4]})
        result = DataQualityProcessor.deduplicate_rows(df)
        assert len(result) == 2

    def test_process_all_options(self):
        """Test processing with all options enabled."""
        df = pd.DataFrame({"col1": ["1", "1", "2"], "col2": ["", "", "val"]})
        df.attrs["origin"] = "Test"
        processor = DataQualityProcessor()
        result = processor.process(
            [df],
            infer_types=True,
            drop_empty_columns=True,
            deduplicate=True,
            normalize_unicode=True,
        )
        assert len(result) == 1
        assert result[0].attrs["origin"] == "Test"
