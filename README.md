# PDF Data Extractor

**Production-ready PDF table extraction tool with Excel, CSV, and JSON export capabilities**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![CI](https://github.com/drmichaeladu/data-extraction-toolset/actions/workflows/ci.yml/badge.svg)](https://github.com/drmichaeladu/data-extraction-toolset/actions/workflows/ci.yml)

A modular, production-ready Python package for extracting tables from PDF files and exporting them to Excel, CSV, or JSON formats. Designed with enterprise-grade error handling, logging, and configuration management.

## Features

- ✅ **Modular Architecture**: Clean separation of concerns with well-organized modules
- ✅ **Production-Ready**: Comprehensive error handling, logging, and validation
- ✅ **Multiple Export Formats**: Excel, CSV, and JSON support
- ✅ **Smart Table Merging**: Automatic or manual table merging with source tracking
- ✅ **Data Quality Processing**: Type inference, deduplication, Unicode normalization
- ✅ **Page Range Support**: Extract tables from specific page ranges
- ✅ **Batch Processing**: Process multiple PDFs or entire folders
- ✅ **Progress Tracking**: Built-in progress callbacks with tqdm support
- ✅ **Configuration Management**: YAML config files and environment variable support
- ✅ **Type Hints**: Full type annotation support
- ✅ **Comprehensive Testing**: Unit tests with pytest
- ✅ **CI/CD Ready**: GitHub Actions workflow included

## Installation

### From PyPI (when published)

```bash
pip install pdf-data-extractor
```

### From Source

```bash
git clone https://github.com/drmichaeladu/data-extraction-toolset.git
cd data-extraction-toolset
pip install -e .
```

### With Optional Dependencies

```bash
# With Streamlit web UI support
pip install pdf-data-extractor[streamlit]

# With development dependencies
pip install pdf-data-extractor[dev]
```

## Quick Start

### Command Line Interface

```bash
# Extract from a PDF file
pdf-extract document.pdf -o output.xlsx

# Process multiple PDFs
pdf-extract file1.pdf file2.pdf -o results.xlsx

# Process all PDFs in a folder
pdf-extract -f /path/to/pdfs -o output.xlsx

# Export to CSV with specific page range
pdf-extract document.pdf --pages 1-50 -F csv -o output.csv

# Export to JSON with auto-merge
pdf-extract document.pdf --merge-from auto -F json -o output.json
```

### Python API

```python
from pathlib import Path
from pdf_data_extractor import PDFExtractor, DataExporter, DataQualityProcessor

# Initialize components
extractor = PDFExtractor(resume_on_error=True)
quality_processor = DataQualityProcessor()
exporter = DataExporter()

# Extract tables from PDF
pdf_path = Path("document.pdf")
tables = extractor.extract(pdf_path, page_range="1-50")

# Apply data quality processing
tables = quality_processor.process(
    tables,
    infer_types=True,
    deduplicate=True,
    drop_empty_columns=True
)

# Export to Excel
output_path = Path("output.xlsx")
exporter.export_to_excel(
    tables,
    output_path,
    merge_from="Page_15_Table_1",
    no_merge=False
)
```

### Streamlit Web UI

```bash
# Install with streamlit support
pip install pdf-data-extractor[streamlit]

# Run the web UI
streamlit run -m pdf_data_extractor.app_streamlit
```

## Configuration

### YAML Configuration File

Create a `config.yaml` file:

```yaml
default_pdf: "path/to/default.pdf"
default_output: "output.xlsx"
merge_from: "Page_15_Table_1"
export_format: "excel"
page_range: null
resume_on_error: true
infer_types: true
drop_empty_columns: false
deduplicate: false
log_level: "INFO"
log_file: "extraction.log"
max_file_size_mb: 100
timeout_seconds: 300
```

### Environment Variables

Override configuration with environment variables (prefixed with `PDF_EXTRACT_`):

```bash
export PDF_EXTRACT_LOG_LEVEL=DEBUG
export PDF_EXTRACT_MAX_FILE_SIZE_MB=200
export PDF_EXTRACT_TIMEOUT_SECONDS=600
```

## CLI Options

| Option | Description |
|--------|-------------|
| `pdf_files` | Path(s) to input PDF(s) or folder(s) |
| `-f`, `--folder` | Process all PDFs in folder |
| `-o`, `--output` | Output file path |
| `-m`, `--merge-from` | Origin to start merging from (or 'auto') |
| `--no-merge` | Export all tables separately |
| `-F`, `--format` | Output format: excel, csv, or json |
| `--pages` | Page range (e.g., 1-50 or 15,20-30) |
| `--dry-run` | Show planned actions without executing |
| `--preview` | Show table summary only |
| `--no-resume` | Stop on first page error |
| `--no-infer-types` | Disable type inference |
| `--drop-empty-columns` | Remove empty columns |
| `--deduplicate` | Remove duplicate rows |
| `--log-file` | Write logs to file |
| `--log-level` | Set logging level (DEBUG, INFO, WARNING, ERROR) |

## Architecture

```
pdf_data_extractor/
├── core/              # Core extraction and processing modules
│   ├── extractor.py   # PDF table extraction
│   ├── exporter.py    # Multi-format export
│   └── quality.py     # Data quality processing
├── config/            # Configuration management
│   └── settings.py    # Settings with env var support
├── utils/             # Utilities
│   ├── exceptions.py  # Custom exceptions
│   └── logger.py      # Enhanced logging
└── cli.py             # Command-line interface
```

## Development

### Setup Development Environment

```bash
git clone https://github.com/drmichaeladu/data-extraction-toolset.git
cd data-extraction-toolset
pip install -e ".[dev]"
```

### Run Tests

```bash
pytest tests/ -v --cov=src/pdf_data_extractor
```

### Code Quality

```bash
# Using Makefile (recommended)
make lint          # Check for linting errors
make lint-fix      # Auto-fix linting errors
make format        # Format code
make format-check  # Check formatting
make check         # Run all checks

# Or using Python module directly
python -m ruff check src/ tests/ --fix
python -m ruff format src/ tests/

# Type checking
python -m mypy src/
```

## Production Deployment

### Docker

#### Quick Start with Docker Compose

```bash
# Start Streamlit web UI
docker-compose up pdf-extractor-web

# Access at http://localhost:8501
```

#### Build and Run Manually

```bash
# Build CLI image
docker build -t pdf-data-extractor:latest -f Dockerfile .

# Build Streamlit web UI image
docker build -t pdf-data-extractor:streamlit -f Dockerfile.streamlit .

# Run CLI container
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  pdf-data-extractor:latest \
  python -m pdf_data_extractor.cli /app/input/file.pdf -o /app/output/result.xlsx

# Run Streamlit web UI
docker run --rm -p 8501:8501 \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  pdf-data-extractor:streamlit
```

#### Production Deployment

```bash
# Use production compose file
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

See `docker/README.md` for detailed Docker deployment instructions.

### Environment Variables for Production

```bash
export PDF_EXTRACT_LOG_LEVEL=INFO
export PDF_EXTRACT_LOG_FILE=/var/log/pdf-extractor.log
export PDF_EXTRACT_MAX_FILE_SIZE_MB=500
export PDF_EXTRACT_TIMEOUT_SECONDS=600
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues, questions, or contributions, please open an issue on GitHub.

## Changelog

### Version 1.0.0
- Initial production release
- Modular architecture
- Comprehensive error handling
- Multiple export formats
- Configuration management
- CI/CD pipeline
- Full test coverage
