# Docker Deployment Guide

This directory contains Docker-related files and documentation for containerized deployment.

## Quick Start

### Using Docker Compose (Recommended)

#### Development Mode
```bash
# Start Streamlit web UI
docker-compose up pdf-extractor-web

# Access at http://localhost:8501
```

#### Production Mode
```bash
# Start with production settings
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Using Docker Directly

#### Build Images
```bash
# Build CLI image
docker build -t pdf-data-extractor:latest -f Dockerfile .

# Build Streamlit image
docker build -t pdf-data-extractor:streamlit -f Dockerfile.streamlit .
```

#### Run CLI Container
```bash
# Mount input/output directories
docker run --rm \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  pdf-data-extractor:latest \
  python -m pdf_data_extractor.cli /app/input/file.pdf -o /app/output/result.xlsx
```

#### Run Streamlit Container
```bash
docker run --rm -p 8501:8501 \
  -v $(pwd)/input:/app/input:ro \
  -v $(pwd)/output:/app/output \
  pdf-data-extractor:streamlit
```

## Directory Structure

```
.
├── input/          # Place PDF files here (read-only)
├── output/         # Extracted tables will be saved here
└── config.yaml     # Optional configuration file
```

## Environment Variables

- `PDF_EXTRACT_LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `PDF_EXTRACT_LOG_FILE`: Path to log file
- `PDF_EXTRACT_MAX_FILE_SIZE_MB`: Maximum PDF file size in MB
- `PDF_EXTRACT_TIMEOUT_SECONDS`: Processing timeout

## Volume Mounts

- `/app/input`: Input directory (read-only recommended)
- `/app/output`: Output directory (read-write)
- `/app/config.yaml`: Configuration file (optional)

## Health Checks

The Streamlit container includes a health check that verifies the web UI is responding.

## Production Considerations

1. Use `docker-compose.prod.yml` for production
2. Set appropriate resource limits
3. Use volume mounts for persistent storage
4. Configure logging appropriately
5. Use secrets management for sensitive data
6. Set up monitoring and alerting
