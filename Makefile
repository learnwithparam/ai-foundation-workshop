.PHONY: help setup run check test verify up down logs shell clean
.DEFAULT_GOAL := help

help: ## Show this help
	@echo "AI Foundation Workshop"
	@grep -E '^[a-z]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-8s %s\n", $$1, $$2}'

setup: ## Install packages and create your settings file
	uv sync
	@test -f .env || cp env.example .env
	@echo "Now paste your key into .env"

run: ## Open the notebooks in JupyterLab
	uv run jupyter lab

check: ## Check the writing, the code rules and the settings
	uv run python scripts/check.py

test: ## Run every notebook with a fake model. Free, no key needed
	uv run python -m unittest discover -s tests

verify: ## Run every notebook on real models. This costs money
	uv run python scripts/verify.py

up: ## Start JupyterLab in Docker on port 8888
	docker compose up -d --build

down: ## Stop the Docker container
	docker compose down

logs: ## Show the container logs
	docker compose logs -f

shell: ## Open a shell in the container
	docker compose exec lab bash

clean: ## Remove installed packages and caches
	rm -rf .venv
	find . -type d \( -name __pycache__ -o -name .ipynb_checkpoints \) -prune -exec rm -rf {} +
