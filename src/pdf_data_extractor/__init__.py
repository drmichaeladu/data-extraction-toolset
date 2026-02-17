"""
PDF Data Extractor - Production-Ready Package

A modular, production-ready tool for extracting tables from PDF files
and exporting them to Excel, CSV, or JSON formats.

Example:
    >>> from pdf_data_extractor import PDFExtractor
    >>> extractor = PDFExtractor()
    >>> tables = extractor.extract("document.pdf")
    >>> extractor.export(tables, "output.xlsx")
"""

__version__ = "1.0.0"
__author__ = "Data Extraction Toolset"

from pdf_data_extractor.core.extractor import PDFExtractor
from pdf_data_extractor.core.exporter import DataExporter
from pdf_data_extractor.core.quality import DataQualityProcessor

__all__ = [
    "PDFExtractor",
    "DataExporter",
    "DataQualityProcessor",
    "__version__",
]
