#!/bin/bash
set -e

mkdir -p /app/input /app/output

if [ "$1" = "streamlit" ]; then
    exec streamlit run src/pdf_data_extractor/app_streamlit.py \
        --server.port=8501 \
        --server.address=0.0.0.0 \
        --server.headless=true \
        --server.enableCORS=false \
        --server.enableXsrfProtection=false
elif [ "$1" = "cli" ]; then
    shift
    exec python -m pdf_data_extractor.cli "$@"
else
    exec "$@"
fi
