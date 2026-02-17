# Migration Guide

## From Legacy Code to Modular Package

This guide helps you migrate from the old flat file structure to the new modular package structure.

### Old Structure

```
PDF data extractor/
├── PDF-Data-Extractor.py
├── pdf_extractor.py
├── excel_exporter.py
├── data_quality.py
├── config.py
└── app_streamlit.py
```

### New Structure

```
src/pdf_data_extractor/
├── core/
│   ├── extractor.py
│   ├── exporter.py
│   └── quality.py
├── config/
│   └── settings.py
├── utils/
│   ├── exceptions.py
│   └── logger.py
└── cli.py
```

## Import Changes

### Old Imports

```python
from pdf_extractor import extract_tables_from_pdf
from excel_exporter import export_tables_to_excel
from data_quality import apply_data_quality
from config import load_config
```

### New Imports

```python
from pdf_data_extractor import PDFExtractor, DataExporter, DataQualityProcessor
from pdf_data_extractor.config import Settings, load_settings
from pdf_data_extractor.core.extractor import extract_tables_from_pdf
from pdf_data_extractor.core.exporter import export_tables_to_excel
from pdf_data_extractor.core.quality import apply_data_quality
```

## Code Migration Examples

### Example 1: Basic Extraction

**Old:**
```python
from pdf_extractor import extract_tables_from_pdf
tables = extract_tables_from_pdf("document.pdf")
```

**New:**
```python
from pdf_data_extractor import PDFExtractor
extractor = PDFExtractor()
tables = extractor.extract("document.pdf")
```

### Example 2: Export

**Old:**
```python
from excel_exporter import export_tables_to_excel
export_tables_to_excel(tables, "output.xlsx")
```

**New:**
```python
from pdf_data_extractor import DataExporter
exporter = DataExporter()
exporter.export_to_excel(tables, "output.xlsx")
```

### Example 3: Configuration

**Old:**
```python
from config import load_config
config = load_config()
log_level = config.get("log_level")
```

**New:**
```python
from pdf_data_extractor.config import Settings
settings = Settings()
log_level = settings.log_level
```

## Backward Compatibility

The package maintains backward compatibility with convenience functions:

```python
# These still work
from pdf_data_extractor.core.extractor import extract_tables_from_pdf
from pdf_data_extractor.core.exporter import export_tables_to_excel
from pdf_data_extractor.core.quality import apply_data_quality
```

## CLI Changes

### Old CLI

```bash
python PDF-Data-Extractor.py document.pdf -o output.xlsx
```

### New CLI

```bash
# After installation
pdf-extract document.pdf -o output.xlsx

# Or directly
python -m pdf_data_extractor.cli document.pdf -o output.xlsx
```

## Configuration File

The `config.yaml` format remains the same, but now supports environment variables:

```bash
# Old: Only config.yaml
# New: config.yaml + environment variables
export PDF_EXTRACT_LOG_LEVEL=DEBUG
```

## Benefits of Migration

1. **Better Organization**: Clear module separation
2. **Type Safety**: Full type hints throughout
3. **Error Handling**: Custom exceptions for better error messages
4. **Logging**: Enhanced logging with colors and file support
5. **Testing**: Comprehensive test suite
6. **CI/CD**: Automated testing and deployment
7. **Documentation**: Complete API documentation
8. **Installation**: Installable as a package via pip
