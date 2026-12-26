.PHONY: install lint format format-check type-check test check site

# Install Python and Node dependencies and the pre-commit hooks
install:
	uv sync --locked
	npm ci
	uv run pre-commit install

# Lint the Python code
lint:
	uv run ruff check

# Format the Python code
format:
	uv run ruff format

# Check formatting without changing files
format-check:
	uv run ruff format --check

# Check types with mypy in strict mode
type-check:
	uv run mypy src tests

# Run the tests
test:
	uv run pytest

# Run all non-mutating checks and the tests
check: lint format-check type-check test

# Build the Observable site
site:
	npm run build
