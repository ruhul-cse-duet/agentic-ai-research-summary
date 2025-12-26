.PHONY: help install dev-install run docker-build docker-up docker-down docker-logs clean test lint format

# Default target
help:
	@echo "Available commands:"
	@echo "  make install       - Install production dependencies"
	@echo "  make dev-install   - Install development dependencies"
	@echo "  make run           - Run the Flask application locally"
	@echo "  make docker-build  - Build Docker images"
	@echo "  make docker-up     - Start Docker containers"
	@echo "  make docker-down   - Stop Docker containers"
	@echo "  make docker-logs   - View Docker logs"
	@echo "  make clean         - Remove cache and temporary files"
	@echo "  make test          - Run tests"
	@echo "  make lint          - Run code linters"
	@echo "  make format        - Format code"

# Install production dependencies
install:
	pip install -r requirements.txt

# Install development dependencies
dev-install:
	pip install -r requirements-dev.txt

# Run the application locally
run:
	python app.py

# Build Docker images
docker-build:
	docker-compose build

# Start Docker containers
docker-up:
	docker-compose up -d
	@echo "Services started. Access at http://localhost:5000"
	@echo "View logs with: make docker-logs"

# Stop Docker containers
docker-down:
	docker-compose down

# View Docker logs
docker-logs:
	docker-compose logs -f

# Restart Docker containers
docker-restart:
	docker-compose restart

# Pull Ollama model
ollama-pull:
	docker exec ollama-server ollama pull llama2:7b

# Clean cache and temporary files
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info

# Run tests
test:
	pytest -v

# Run tests with coverage
test-cov:
	pytest --cov=agents --cov=services --cov=routes --cov-report=html --cov-report=term

# Run linters
lint:
	flake8 agents services routes config utils app.py
	pylint agents services routes config utils app.py

# Format code
format:
	black agents services routes config utils app.py
	isort agents services routes config utils app.py

# Type checking
type-check:
	mypy agents services routes config utils app.py

# Setup environment
setup:
	cp .env.example .env
	@echo "Created .env file. Please update with your configuration."

# Install pre-commit hooks
pre-commit-install:
	pre-commit install

# Run pre-commit on all files
pre-commit-run:
	pre-commit run --all-files
