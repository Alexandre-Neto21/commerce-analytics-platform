# ADR 0004: Use Three PostgreSQL Databases in One Local Service

- Status: Accepted
- Date: 2026-12-29

## Context

CommerceCo's operational source domains are independently owned e-commerce, CRM, and ERP systems. Local development needs a reproducible PostgreSQL environment without obscuring those ownership boundaries. The accepted [ADR 0001](0001-preserve-operational-domain-ownership.md) requires three independent source databases; it does not prescribe how many local containers host them.

## Decision drivers

- Preserve three distinct source databases and their independent ownership.
- Keep local setup small enough for routine development.
- Allow each source to have separate credentials and grants where needed.
- Keep the topology explicitly local and avoid implying production-grade isolation.

## Decision

Run one PostgreSQL service in Docker Compose with three databases: `ecommerce`, `crm`, and `erp`. Initialize the databases, source roles, tables, constraints, indexes, and grants from versioned scripts mounted into the official PostgreSQL image's initialization directory. Initialization scripts run only when the PostgreSQL data directory is empty.

The generator role owns and writes source objects. A separate read-only role is reserved for Airbyte source access. Secrets are supplied through an untracked local `.env` file and are not stored in Compose or SQL scripts.

## Alternatives considered

- Three PostgreSQL containers would more closely separate local service processes and failure modes, but add resource use and setup for the current learning scope.
- One database with three schemas would be simpler to initialize, but would weaken the independent database boundary in ADR 0001 and would not exercise separate source connections.

## Consequences

The local environment is simpler to start while preserving database-level separation. The databases still share one PostgreSQL process, host, and resource limit; this is not production isolation. A schema change does not automatically rerun initialization scripts against an existing volume, so the local reset procedure must explain how to recreate an empty environment and that doing so deletes local data.

## Validation

Validate startup from a clean volume, verify that all three databases and expected tables exist, confirm the generator can write and the reader role can read but not write, and confirm that initialization is not rerun against an existing volume. Revisit the topology if later local testing requires independent service failure or network isolation.
