# Developer commands for Commerce Analytics Platform.
# Run `make` or `make help` to list available commands.

SHELL := /bin/bash
.SHELLFLAGS := -e -o pipefail -c
.DEFAULT_GOAL := help

REQUIRED_TOOLS := git docker python3

.PHONY: help doctor

help: ## Show available commands
	@awk 'BEGIN {FS = ":.*## "} /^[a-zA-Z_-]+:.*## / {printf "  %-16s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

doctor: ## Check whether the foundational local development tools are installed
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
