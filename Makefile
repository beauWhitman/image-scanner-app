.PHONY: test test-api test-ml test-async test-cov install-dev lint format clean

# Default target
test: 
	@echo "🧪 Running all tests..."
	python -m pytest tests/ -v

# Run specific test suites
test-api:
	@echo "🧪 Running API tests..."
	python -m pytest tests/test_api.py -v

test-ml:
	@echo "🧪 Running ML tests..."
	python -m pytest tests/test_ml.py -v

test-async:
	@echo "🧪 Running async tests..."
	python -m pytest tests/test_async.py -v

# Run tests with coverage
test-cov:
	@echo "🧪 Running tests with coverage..."
	python -m pytest tests/ -v --cov=app --cov-report=term-missing --cov-report=html

# Install development dependencies
install-dev:
	@echo "📦 Installing development dependencies..."
	pip install -r requirements-dev.txt

# Lint code
lint:
	@echo "🔍 Linting code..."
	flake8 app/ tests/
	mypy app/

# Format code
format:
	@echo "🎨 Formatting code..."
	black app/ tests/

# Clean up
clean:
	@echo "🧹 Cleaning up..."
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf .pytest_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -name "*.pyc" -delete

# Docker test environment
test-docker:
	@echo "🐳 Running tests in Docker..."
	docker-compose exec api python -m pytest tests/ -v

# Help
help:
	@echo "Available targets:"
	@echo "  test        - Run all tests"
	@echo "  test-api    - Run API tests only"
	@echo "  test-ml     - Run ML tests only"
	@echo "  test-async  - Run async tests only"
	@echo "  test-cov    - Run tests with coverage"
	@echo "  install-dev - Install development dependencies"
	@echo "  lint        - Run code linting"
	@echo "  format      - Format code with black"
	@echo "  clean       - Clean up temporary files"
	@echo "  test-docker - Run tests in Docker container"
