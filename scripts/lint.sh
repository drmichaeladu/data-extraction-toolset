#!/bin/bash
# Lint and format code using ruff
python -m ruff check src/ tests/ --fix
python -m ruff format src/ tests/
