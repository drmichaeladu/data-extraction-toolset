.PHONY: help build build-streamlit up down logs clean test

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Build CLI Docker image
	docker build -t pdf-data-extractor:latest -f Dockerfile .

build-streamlit: ## Build Streamlit Docker image
	docker build -t pdf-data-extractor:streamlit -f Dockerfile.streamlit .

build-all: build build-streamlit ## Build all Docker images

up: ## Start Streamlit web UI with docker-compose
	docker-compose up pdf-extractor-web

up-prod: ## Start production deployment
	docker-compose -f docker-compose.prod.yml up -d

down: ## Stop all containers
	docker-compose down

down-prod: ## Stop production containers
	docker-compose -f docker-compose.prod.yml down

logs: ## View container logs
	docker-compose logs -f pdf-extractor-web

logs-prod: ## View production logs
	docker-compose -f docker-compose.prod.yml logs -f

clean: ## Remove containers and images
	docker-compose down --rmi all
	docker-compose -f docker-compose.prod.yml down --rmi all

test: ## Run tests in container
	docker run --rm pdf-data-extractor:latest pytest tests/

shell: ## Open shell in container
	docker run --rm -it pdf-data-extractor:latest /bin/bash

shell-streamlit: ## Open shell in Streamlit container
	docker run --rm -it pdf-data-extractor:streamlit /bin/bash

lint: ## Lint code with ruff
	python -m ruff check src/ tests/

lint-fix: ## Lint and auto-fix code
	python -m ruff check src/ tests/ --fix

format: ## Format code with ruff
	python -m ruff format src/ tests/

format-check: ## Check code formatting
	python -m ruff format src/ tests/ --check

check: lint format-check ## Run all checks (lint + format check)
