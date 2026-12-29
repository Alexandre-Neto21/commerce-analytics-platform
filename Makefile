# Developer commands for Commerce Analytics Platform.
# Run `make` or `make help` to list available commands.

SHELL := /bin/bash
.SHELLFLAGS := -e -o pipefail -c
.DEFAULT_GOAL := help

REQUIRED_TOOLS := git docker uv
ENV_FILE := .env
COMPOSE_FILE := infrastructure/postgres/compose.yaml
# Compose and uv both read the same ignored local env file; no shell sourcing is needed.
COMPOSE := docker compose --env-file $(ENV_FILE) -f $(COMPOSE_FILE)
GENERATOR := uv run --locked --env-file $(ENV_FILE) python -m data_generator

.PHONY: help doctor setup check-env postgres-up postgres-down postgres-ps postgres-logs postgres-psql postgres-reset seed simulate stats check

help: ## Show available commands
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / {printf "  %-16s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

doctor: ## Check whether Git, Docker, Docker Compose, and uv are installed
	@missing=0; \
	for tool in $(REQUIRED_TOOLS); do \
		if command -v "$$tool" >/dev/null 2>&1; then \
			printf '  %-10s %s\n' "$$tool" "available"; \
		else \
			printf '  %-10s %s\n' "$$tool" "missing"; \
			missing=1; \
		fi; \
	done; \
	if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then \
		printf '  %-10s %s\n' 'compose' 'available'; \
	else \
		printf '  %-10s %s\n' 'compose' 'missing'; \
		missing=1; \
	fi; \
	if [ "$$missing" -ne 0 ]; then \
		echo 'Install the missing tools listed in docs/operations/local-development.md.'; \
		exit 1; \
	fi

setup: ## Sync the locked Python environment and create .env from placeholders if missing
	@if [ ! -f $(ENV_FILE) ]; then cp .env.example $(ENV_FILE); echo 'Created .env from .env.example; replace local password placeholders.'; fi
	uv sync --locked

# Internal guard shared by commands that need Compose interpolation.
check-env:
	@test -f $(ENV_FILE) || { echo 'Missing .env. Run make setup and replace its local password placeholders.'; exit 1; }

postgres-up: check-env ## Start PostgreSQL and wait until initialization completes
	$(COMPOSE) up -d --wait

postgres-down: check-env ## Stop PostgreSQL while keeping its local data volume
	$(COMPOSE) down

postgres-ps: check-env ## Show PostgreSQL container status
	$(COMPOSE) ps

postgres-logs: check-env ## Follow PostgreSQL logs (Ctrl+C to exit)
	$(COMPOSE) logs -f postgres

DB ?= ecommerce
postgres-psql: check-env ## Open psql as the generator role; choose DB=ecommerce|crm|erp
	$(COMPOSE) exec postgres psql -U commerce_generator -d $(DB)

# Compose down -v removes the named data volume, so require a typed confirmation first.
postgres-reset: check-env ## Delete the local PostgreSQL volume and recreate empty source databases
	@read -r -p 'This permanently deletes local source data. Type yes to continue: ' answer && [ "$$answer" = yes ] || { echo 'Cancelled.'; exit 1; }
	$(COMPOSE) down -v
	$(COMPOSE) up -d --wait

# seed truncates and rebuilds rows; it does not preserve data entered by hand.
seed: check-env postgres-up ## Replace source rows with reproducible synthetic data
	$(GENERATOR) seed

# Each tick changes all three operational source databases using the generator defaults.
simulate: check-env postgres-up ## Add activity across e-commerce, CRM, and ERP; override volumes with ORDERS=n CRM_CUSTOMERS=n CRM_UPDATES=n PRODUCTS_REPRICED=n PRODUCTS_DISCONTINUED=n SIM_SEED=n
	$(GENERATOR) simulate $(if $(ORDERS),--orders $(ORDERS)) $(if $(CRM_CUSTOMERS),--crm-customers $(CRM_CUSTOMERS)) $(if $(CRM_UPDATES),--crm-updates $(CRM_UPDATES)) $(if $(PRODUCTS_REPRICED),--products-repriced $(PRODUCTS_REPRICED)) $(if $(PRODUCTS_DISCONTINUED),--products-discontinued $(PRODUCTS_DISCONTINUED)) $(if $(SIM_SEED),--seed $(SIM_SEED))

stats: check-env ## Show row counts for all source tables
	$(GENERATOR) stats

check: check-env ## Check source event IDs and cross-database references
	$(GENERATOR) check
