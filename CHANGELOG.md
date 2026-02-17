# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-17

### Added
- **Modular Package Structure**: Complete refactoring into production-ready package
  - Core modules: `extractor.py`, `exporter.py`, `quality.py`
  - Configuration management with environment variable support
  - Enhanced logging system with colored output
  - Custom exception hierarchy

- **CLI Interface**: Command-line tool with comprehensive options
  - Batch processing support
  - Page range selection
  - Multiple export formats (Excel, CSV, JSON)
  - Progress tracking
  - Dry-run and preview modes

- **Streamlit Web UI**: Production-ready web interface
  - File upload support
  - Real-time processing
  - Table preview
  - Multiple export options

- **Testing Infrastructure**: Comprehensive test suite
  - 20 unit tests covering all core functionality
  - Pytest configuration
  - Test coverage setup

- **CI/CD Pipeline**: GitHub Actions workflow
  - Multi-platform testing (Linux, Windows, macOS)
  - Multiple Python versions (3.8-3.11)
  - Code quality checks (ruff, mypy)

- **Documentation**: Complete documentation suite
  - Comprehensive README
  - Migration guide for legacy code
  - Project structure documentation
  - API documentation

- **Configuration Management**:
  - YAML configuration file support
  - Environment variable overrides
  - Default settings with validation

### Changed
- **Breaking**: Complete restructure from flat file organization to modular package
- **Breaking**: Import paths changed to `pdf_data_extractor.*`
- Improved error handling throughout
- Enhanced logging with file and console support
- Better type hints and documentation

### Removed
- Legacy `PDF data extractor/` directory
- Old flat file structure
- Duplicate code and files

### Fixed
- Parameter shadowing (`format` → `output_format`)
- Import path issues
- Configuration loading edge cases

## [Unreleased]

### Planned
- Docker containerization
- Additional export formats
- Performance optimizations
- Extended test coverage
