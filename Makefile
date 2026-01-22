# LeetCode FastAPI Development Makefile

.PHONY: help install dev test lint format clean docker-build docker-run docker-dev

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies using Poetry
	poetry install

dev: ## Run development server with hot reload
	poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

test: ## Run all tests
	poetry run pytest

test-unit: ## Run unit tests only
	poetry run pytest tests/unit -v

test-integration: ## Run integration tests only
	poetry run pytest tests/integration -v

test-property: ## Run property-based tests only
	poetry run pytest tests/property -v

test-cov: ## Run tests with coverage report
	poetry run pytest --cov=app --cov-report=html --cov-report=term

lint: ## Run linting tools
	poetry run flake8 app tests
	poetry run mypy app

format: ## Format code using black and isort
	poetry run black app tests
	poetry run isort app tests

format-check: ## Check code formatting
	poetry run black --check app tests
	poetry run isort --check-only app tests

clean: ## Clean up cache and temporary files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf htmlcov/
	rm -rf dist/
	rm -rf build/

docker-build: ## Build Docker image
	docker build -f Dockerfile.python -t leetcode-fastapi:latest .

docker-run: ## Run Docker container
	docker-compose -f docker-compose.python.yml up leetcode-fastapi

docker-dev: ## Run Docker container in development mode
	docker-compose -f docker-compose.python.yml --profile dev up leetcode-fastapi-dev

docker-stop: ## Stop Docker containers
	docker-compose -f docker-compose.python.yml down

pre-commit-install: ## Install pre-commit hooks
	poetry run pre-commit install

pre-commit-run: ## Run pre-commit hooks on all files
	poetry run pre-commit run --all-files