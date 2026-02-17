"""Custom exceptions for PDF Data Extractor."""


class PDFExtractionError(Exception):
    """Base exception for PDF extraction errors."""

    pass


class ExportError(Exception):
    """Exception raised during data export operations."""

    pass


class ConfigurationError(Exception):
    """Exception raised for configuration-related errors."""

    pass


class ValidationError(Exception):
    """Exception raised for validation errors."""

    pass


class FileNotFoundError(Exception):
    """Exception raised when a required file is not found."""

    pass
