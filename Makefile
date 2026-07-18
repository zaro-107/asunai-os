.PHONY: help setup install dev-api dev-web dev test lint format clean docker-up docker-down migrate seed

help:
	@echo "AsunAI OS Development Commands"
	@echo "==============================="
	@echo "setup          - Initial project setup"
	@echo "install        - Install all dependencies"
	@echo "dev-api        - Start FastAPI development server"
	@echo "dev-web        - Start Next.js development server"
	@echo "dev            - Start all services (API + Web)"
	@echo "test           - Run all tests"
	@echo "test-api       - Run backend tests"
	@echo "test-web       - Run frontend tests"
	@echo "lint           - Run all linters"
	@echo "lint-py        - Run Python linter"
	@echo "lint-ts        - Run TypeScript linter"
	@echo "format         - Format all code"
	@echo "format-py      - Format Python code"
	@echo "format-ts      - Format TypeScript code"
	@echo "clean          - Clean build artifacts and cache"
	@echo "docker-up      - Start Docker services (PostgreSQL, Redis, etc.)"
	@echo "docker-down    - Stop Docker services"
	@echo "migrate        - Run database migrations"
	@echo "seed           - Seed database with sample data"

setup:
	@echo "Setting up AsunAI OS project..."
	bash scripts/setup.sh

install:
	@echo "Installing Python dependencies..."
	cd apps/api && pip install -e .
	@echo "Installing package dependencies..."
	cd packages/config && pip install -e .
	cd packages/shared && pip install -e .
	cd packages/database && pip install -e .
	cd packages/auth && pip install -e .
	cd packages/ai-core && pip install -e .
	cd packages/ai-agents && pip install -e .
	cd packages/workflows && pip install -e .
	cd packages/rules && pip install -e .
	cd packages/analytics && pip install -e .
	cd services/integration && pip install -e .
	cd services/plugin-engine && pip install -e .
	cd services/rag && pip install -e .
	cd services/simulation && pip install -e .
	cd services/forecasting && pip install -e .
	@echo "Installing Node.js dependencies..."
	cd packages/ui && npm install
	cd apps/web && npm install

dev-api:
	cd apps/api && uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev-web:
	cd apps/web && npm run dev

dev: docker-up
	@echo "Starting AsunAI OS in development mode..."
	@echo "API: http://localhost:8000"
	@echo "Web: http://localhost:3000"
	@echo "Docs: http://localhost:8000/docs"

test:
	cd apps/api && pytest
	cd apps/web && npm test

test-api:
	cd apps/api && pytest

test-web:
	cd apps/web && npm test

lint: lint-py lint-ts
	@echo "All linting checks passed!"

lint-py:
	@echo "Linting Python code..."
	cd apps/api && ruff check .
	cd apps/api && mypy .

lint-ts:
	@echo "Linting TypeScript code..."
	cd packages/ui && npm run lint
	cd apps/web && npm run lint

format: format-py format-ts
	@echo "All code formatted!"

format-py:
	@echo "Formatting Python code..."
	cd apps/api && ruff format .
	cd apps/api && black .

format-ts:
	@echo "Formatting TypeScript code..."
	cd packages/ui && npm run format
	cd apps/web && npm run format

clean:
	@echo "Cleaning build artifacts..."
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name node_modules -exec rm -rf {} +
	find . -type d -name .next -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	find . -type f -name '.DS_Store' -delete

docker-up:
	@echo "Starting Docker services..."
	docker-compose up -d

docker-down:
	@echo "Stopping Docker services..."
	docker-compose down

migrate:
	@echo "Running database migrations..."
	bash scripts/migrate.sh

seed:
	@echo "Seeding database..."
	bash scripts/seed.sh
