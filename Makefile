# GitHub QA Automation Makefile

.PHONY: help install check test test-api test-ui test-integration test-smoke clean setup

help: ## Show this help message
	@echo "GitHub QA Automation - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies and setup environment
	python run_tests.py install

check: ## Check environment setup
	python run_tests.py check

setup: install check ## Complete setup (install + check)

test: ## Run all tests
	python run_tests.py test

test-api: ## Run API tests only
	python run_tests.py test --type api

test-ui: ## Run UI tests only
	python run_tests.py test --type ui

test-integration: ## Run integration tests only
	python run_tests.py test --type integration

test-smoke: ## Run smoke tests only
	python run_tests.py test --type smoke

test-headless: ## Run tests in headless mode
	python run_tests.py test --headless

test-parallel: ## Run tests in parallel
	python run_tests.py test --parallel

test-report: ## Run tests with HTML report
	python run_tests.py test --html-report

test-chromium: ## Run UI tests with Chromium browser
	python run_tests.py test --type ui --browser chromium

test-firefox: ## Run UI tests with Firefox browser
	python run_tests.py test --type ui --browser firefox

test-webkit: ## Run UI tests with WebKit browser
	python run_tests.py test --type ui --browser webkit

clean: ## Clean up test data and reports
	rm -rf reports/*.html
	rm -rf screenshots/*
	rm -rf test_data/*.json
	rm -rf logs/*.log
	@echo "Cleaned up test artifacts"

clean-all: clean ## Clean up everything including Python cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	@echo "Cleaned up all artifacts and cache files"

lint: ## Run code linting
	flake8 api/ pages/ tests/ utils/ config.py conftest.py
	pylint api/ pages/ tests/ utils/ config.py conftest.py

format: ## Format code
	black api/ pages/ tests/ utils/ config.py conftest.py
	isort api/ pages/ tests/ utils/ config.py conftest.py

type-check: ## Run type checking
	mypy api/ pages/ tests/ utils/ config.py conftest.py

ci: ## Run CI pipeline (lint + test)
	make lint
	make test-headless

dev-setup: ## Development setup with additional tools
	pip install -r requirements.txt
	pip install black isort flake8 pylint mypy
	playwright install
	@echo "Development setup completed"

docs: ## Generate documentation
	@echo "Documentation is available in README.md"
	@echo "For API documentation, run: python -m pydoc api.github_api"
	@echo "For page object documentation, run: python -m pydoc pages"

version: ## Show version information
	@echo "GitHub QA Automation Framework"
	@echo "Python version: $(shell python --version)"
	@echo "Pytest version: $(shell pytest --version)"
	@echo "Playwright version: $(shell playwright --version)"
