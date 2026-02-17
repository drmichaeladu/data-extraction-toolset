"""Tests for data exporter module."""

import pandas as pd
import pytest
from pathlib import Path

from pdf_data_extractor.core.exporter import DataExporter


class TestDataExporter:
    """Test cases for DataExporter class."""

    def test_sanitize_sheet_name(self):
        """Test sheet name sanitization."""
        assert DataExporter.sanitize_sheet_name("Test/Sheet") == "Test_Sheet"
        assert DataExporter.sanitize_sheet_name("A" * 50) == "A" * 31

    def test_merge_dataframes(self):
        """Test merging dataframes."""
        df1 = pd.DataFrame({"col1": [1, 2], "col2": [3, 4]})
        df1.attrs["origin"] = "Table1"
        df2 = pd.DataFrame({"col1": [5, 6], "col2": [7, 8]})
        df2.attrs["origin"] = "Table2"

        merged = DataExporter.merge_dataframes([df1, df2], add_source_column=True)
        assert len(merged) == 4
        assert "Source" in merged.columns
        assert merged["Source"].iloc[0] == "Table1"

    def test_auto_detect_merge_point(self):
        """Test auto-detection of merge point."""
        df1 = pd.DataFrame({"col1": [1]})
        df1.attrs["origin"] = "Page_10_Table_1"
        df2 = pd.DataFrame({"col1": [2]})
        df2.attrs["origin"] = "Page_15_Table_1"

        idx = DataExporter.auto_detect_merge_point([df1, df2])
        assert idx == 1

    def test_export_to_csv_no_tables(self, tmp_path):
        """Test CSV export with no tables."""
        exporter = DataExporter()
        output_path = tmp_path / "output.csv"
        exporter.export_to_csv([], output_path)
        # Should not raise error, just log warning

    def test_export_to_json_no_tables(self, tmp_path):
        """Test JSON export with no tables."""
        exporter = DataExporter()
        output_path = tmp_path / "output.json"
        exporter.export_to_json([], output_path)
        # Should not raise error, just log warning
