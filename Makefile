# ============================================
# CONSULTA CNPJ - Makefile
# ============================================
# Common commands for development and deployment

.PHONY: help
help: ## Show this help message
	@echo "Consulta CNPJ - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ============================================
# SETUP COMMANDS
# ============================================

.PHONY: setup
setup: ## Complete setup (backend + frontend + env)
	@echo "Setting up Consulta CNPJ..."
	@$(MAKE) setup-backend
	@$(MAKE) setup-frontend
	@$(MAKE) setup-env
	@echo "Setup complete!"

.PHONY: setup-backend
setup-backend: ## Setup backend dependencies
	@echo "Installing backend dependencies..."
	@pip install uv
	@uv sync --no-install-project
	@echo "Backend setup complete!"

.PHONY: setup-frontend
setup-frontend: ## Setup frontend dependencies
	@echo "Installing frontend dependencies..."
	@cd frontend && npm install
	@echo "Frontend setup complete!"

.PHONY: setup-env
setup-env: ## Create .env from .env.example
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo ".env file created. Please edit with your credentials."; \
	else \
		echo ".env file already exists."; \
	fi

# ============================================
# DEVELOPMENT COMMANDS
# ============================================

.PHONY: dev
dev: ## Start both backend and frontend in development mode
	@echo "Starting development servers..."
	@$(MAKE) -j2 dev-backend dev-frontend

.PHONY: dev-backend
dev-backend: ## Start backend development server
	@echo "Starting backend..."
	@uv run python backend/run.py

.PHONY: dev-frontend
dev-frontend: ## Start frontend development server
	@echo "Starting frontend..."
	@cd frontend && npm run dev

# ============================================
# DOCKER COMMANDS
# ============================================

.PHONY: docker-build
docker-build: ## Build Docker images
	@echo "Building Docker images..."
	@docker-compose build

.PHONY: docker-up
docker-up: ## Start all services with Docker
	@echo "Starting services..."
	@docker-compose up -d

.PHONY: docker-up-dev
docker-up-dev: ## Start all services including dev database
	@echo "Starting services (development mode)..."
	@docker-compose --profile development up -d

.PHONY: docker-down
docker-down: ## Stop all Docker services
	@echo "Stopping services..."
	@docker-compose down

.PHONY: docker-restart
docker-restart: ## Restart all Docker services
	@$(MAKE) docker-down
	@$(MAKE) docker-up

.PHONY: docker-logs
docker-logs: ## Show Docker logs
	@docker-compose logs -f

.PHONY: docker-logs-backend
docker-logs-backend: ## Show backend logs
	@docker-compose logs -f backend

.PHONY: docker-logs-frontend
docker-logs-frontend: ## Show frontend logs
	@docker-compose logs -f frontend

.PHONY: docker-clean
docker-clean: ## Remove all containers, images, and volumes
	@echo "Cleaning Docker resources..."
	@docker-compose down -v --rmi all
	@echo "Docker cleanup complete!"

# ============================================
# TESTING COMMANDS
# ============================================

.PHONY: test
test: ## Run all tests
	@$(MAKE) test-backend
	@$(MAKE) test-frontend

.PHONY: test-backend
test-backend: ## Run backend tests
	@echo "Running backend tests..."
	@uv run pytest tests/ -v --cov --cov-report=html

.PHONY: test-frontend
test-frontend: ## Run frontend tests
	@echo "Running frontend tests..."
	@cd frontend && npm run test

.PHONY: test-e2e
test-e2e: ## Run end-to-end tests
	@echo "Running E2E tests..."
	@cd frontend && npm run test:e2e

.PHONY: coverage
coverage: ## Generate test coverage report
	@uv run pytest tests/ --cov --cov-report=html
	@echo "Coverage report generated in htmlcov/"

# ============================================
# CODE QUALITY COMMANDS
# ============================================

.PHONY: lint
lint: ## Run linters for all code
	@$(MAKE) lint-backend
	@$(MAKE) lint-frontend

.PHONY: lint-backend
lint-backend: ## Lint backend code
	@echo "Linting backend..."
	@uv run flake8 backend/ scripts/
	@uv run mypy backend/ scripts/

.PHONY: lint-frontend
lint-frontend: ## Lint frontend code
	@echo "Linting frontend..."
	@cd frontend && npm run lint

.PHONY: format
format: ## Format all code
	@$(MAKE) format-backend
	@$(MAKE) format-frontend

.PHONY: format-backend
format-backend: ## Format backend code
	@echo "Formatting backend..."
	@uv run black backend/ scripts/
	@uv run isort backend/ scripts/

.PHONY: format-frontend
format-frontend: ## Format frontend code
	@echo "Formatting frontend..."
	@cd frontend && npm run format

.PHONY: check
check: ## Run all checks (lint, format, test)
	@$(MAKE) format
	@$(MAKE) lint
	@$(MAKE) test

# ============================================
# DATABASE COMMANDS
# ============================================

.PHONY: db-connect
db-connect: ## Connect to database via psql
	@psql "postgresql://$(RECEITA_DB_USER):$(RECEITA_DB_PASSWORD)@$(RECEITA_DB_HOST):$(RECEITA_DB_PORT)/$(RECEITA_DB_NAME)"

.PHONY: db-test-connection
db-test-connection: ## Test database connection
	@echo "Testing database connection..."
	@uv run python -c "import asyncio; from backend.app.core.database import Database; asyncio.run(Database().test_connection())"

# ============================================
# SCRIPTS COMMANDS
# ============================================

.PHONY: process-cnpj
process-cnpj: ## Run CNPJ batch processor
	@echo "Processing CNPJs..."
	@uv run python scripts/processar_cnpjs.py

# ============================================
# CLEANUP COMMANDS
# ============================================

.PHONY: clean
clean: ## Clean all build artifacts and caches
	@echo "Cleaning build artifacts..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete
	@find . -type f -name "*.pyo" -delete
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@rm -rf htmlcov/ .coverage
	@cd frontend && rm -rf .nuxt/ .output/ dist/ node_modules/.cache 2>/dev/null || true
	@echo "Cleanup complete!"

.PHONY: clean-all
clean-all: clean docker-clean ## Clean everything including Docker resources
	@echo "Deep cleaning..."
	@rm -rf frontend/node_modules
	@rm -rf .venv
	@echo "Deep cleanup complete!"

# ============================================
# GIT COMMANDS
# ============================================

.PHONY: git-setup
git-setup: ## Setup git hooks and configurations
	@echo "Setting up git..."
	@git config core.autocrlf false
	@git config core.eol lf
	@echo "Git configuration complete!"

# ============================================
# DEPLOYMENT COMMANDS
# ============================================

.PHONY: build
build: ## Build for production
	@echo "Building for production..."
	@$(MAKE) docker-build
	@echo "Build complete!"

.PHONY: deploy-staging
deploy-staging: ## Deploy to staging (customize as needed)
	@echo "Deploying to staging..."
	@# Add your staging deployment commands here
	@echo "Staging deployment complete!"

.PHONY: deploy-production
deploy-production: ## Deploy to production (customize as needed)
	@echo "Deploying to production..."
	@# Add your production deployment commands here
	@echo "Production deployment complete!"

# ============================================
# UTILITY COMMANDS
# ============================================

.PHONY: version
version: ## Show versions of tools
	@echo "Tool Versions:"
	@echo "  Python: $$(python --version 2>&1)"
	@echo "  Node: $$(node --version 2>&1)"
	@echo "  uv: $$(uv --version 2>&1)"
	@echo "  Docker: $$(docker --version 2>&1)"
	@echo "  Docker Compose: $$(docker-compose --version 2>&1)"

.PHONY: ports
ports: ## Show ports in use by the application
	@echo "Application Ports:"
	@echo "  Backend API: http://localhost:8000"
	@echo "  Backend Docs: http://localhost:8000/docs"
	@echo "  Frontend: http://localhost:3000"
	@echo "  PostgreSQL: localhost:5432"

# ============================================
# DEFAULT TARGET
# ============================================

.DEFAULT_GOAL := help
