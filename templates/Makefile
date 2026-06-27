# Makefile for {{PROJECT_NAME}}
# Common commands: make test, make lint, make build, make clean

.PHONY: help install dev-install test test-watch lint format typecheck build clean docker-build docker-up docker-down release

PYTHON ?= python3
PIP ?= pip

help:  ## Show this help
	@awk 'BEGIN {FS = ":.*##"; printf "Usage:\n  make \033[36m<target>\033[0m\n\nTargets:\n"} \
	/^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

install:  ## Install package (user mode)
	$(PIP) install -e .

dev-install:  ## Install with dev dependencies
	$(PIP) install -e ".[dev]"
	@command -v pre-commit >/dev/null 2>&1 && pre-commit install || echo "pre-commit not installed, skipping hook setup"

test:  ## Run tests
	$(PYTHON) -m pytest tests/ -v

test-watch:  ## Run tests in watch mode
	$(PYTHON) -m pytest-watch tests/

lint:  ## Lint with ruff
	ruff check .

format:  ## Format code with ruff
	ruff format .
	ruff check --fix .

typecheck:  ## Type check (if using mypy/pyright)
	$(PYTHON) -m mypy src/ || echo "mypy not configured, skipping"

build:  ## Build package
	$(PYTHON) -m build

clean:  ## Clean build artifacts
	rm -rf build/ dist/ *.egg-info/ __pycache__/ .pytest_cache/ .ruff_cache/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

docker-build:  ## Build Docker image
	docker compose build

docker-up:  ## Start Docker services
	docker compose up -d

docker-down:  ## Stop Docker services
	docker compose down

release:  ## Cut a new release (usage: make release VERSION=v0.X.0)
	@test -n "$(VERSION)" || (echo "Usage: make release VERSION=v0.X.0" && exit 1)
	@echo "Releasing $(VERSION)..."
	@git add CHANGELOG.md
	@git commit -m "chore: release $(VERSION)" || true
	@git tag $(VERSION)
	@git push origin main --tags
	@echo "Release $(VERSION) tagged. GitHub Actions will publish."
