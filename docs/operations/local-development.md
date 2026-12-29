# Local Development

## Status

The local PostgreSQL source environment, historical seed, and e-commerce lifecycle simulation are implemented. Airbyte, Snowflake, Airflow, dbt, and Power BI setup remains planned and is not covered by the commands below.

## Prerequisites

For clean-computer installation steps on Windows, macOS, or Linux, start with the [Getting Started guide](../getting-started.md).

- Git
- Docker Engine or Docker Desktop with Docker Compose v2
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- GNU Make

Run `make doctor` to check Git, Docker, Docker Compose, and uv availability. The check does not start services or validate credentials.

## First setup

```bash
make setup
```

This creates `.env` from `.env.example` if needed and syncs the Python project from `pyproject.toml` and `uv.lock` into `.venv`. Edit the local PostgreSQL password placeholders in `.env` before starting the database. `.env` is ignored by Git and must not be committed.

The Makefile passes `.env` to generator commands through `uv run --env-file`; there is no need to source `.env` or activate `.venv` manually. Run Python commands through `make` or `uv run --locked --env-file .env ...` so they use the locked environment and project configuration.

## PostgreSQL and synthetic data

```bash
make postgres-up
make seed
make simulate
make simulate ORDERS=5 CRM_CUSTOMERS=2 CRM_UPDATES=3 PRODUCTS_REPRICED=2 PRODUCTS_DISCONTINUED=1 SIM_SEED=21
make check
make stats
make postgres-down
```

- `make postgres-up` starts PostgreSQL and waits for its health check. It creates `ecommerce`, `crm`, and `erp` on first startup with an empty volume.
- `make seed` replaces rows in all three source databases using values from `.env`. Defaults are a fixed seed, 50 e-commerce customers, 10 CRM-only leads, 30 products, and 120 orders. Change `GENERATOR_SEED`, `GENERATOR_ANCHOR_DATE`, and the `GENERATOR_*` counts in `.env` to reproduce another dataset or adjust its size.
- `make simulate` uses small defaults to add activity to all three sources: 20 new pending e-commerce orders, 5 CRM-only customers, 10 CRM segment updates, 3 ERP price changes, and 1 product discontinuation. It also advances eligible order/payment/refund states and may create up to three line-linked refund requests. Updates set `updated_at`; event IDs remain stable as payment/refund states advance. Run `make seed` first. Each source database commits independently. Override counts with `ORDERS=n`, `CRM_CUSTOMERS=n`, `CRM_UPDATES=n`, `PRODUCTS_REPRICED=n`, or `PRODUCTS_DISCONTINUED=n`; optionally set `SIM_SEED=n` to fix random choices. The seed does not fix IDs or timestamps.
- `make check` checks cross-database CRM and SKU references and confirms payment/refund source event IDs are unique. PostgreSQL constraints validate table-level keys and relationships during loading. Confirmed refunds without an item link are reported as exceptions and are not assigned to a product.
- `make stats` prints exact source table row counts.
- `make postgres-down` stops the service and keeps the volume.
- `make postgres-psql DB=ecommerce` opens `psql` as the generator role; use `DB=crm` or `DB=erp` for the other databases.
- `make postgres-logs` follows container logs.
- `make postgres-reset` asks for confirmation, deletes the local PostgreSQL volume, and creates empty source databases. This permanently removes local source data. Use it when changing initialization scripts because those scripts run only when the data directory is empty.

The generator rebuilds each database transactionally, but PostgreSQL does not provide one transaction across the three separate databases. If a load fails partway through, rerun `make seed`; each source is truncated and rebuilt from the same configuration.

## Source model and access

The three databases follow the [operational source model](../architecture/source-systems.md) and [local PostgreSQL ADR](../architecture/decisions/0004-use-three-postgres-databases-locally.md). The `commerce_generator` role owns source data. `commerce_reader` is read-only and reserved for Airbyte. The PostgreSQL port is bound to localhost.

The Compose initialization scripts create databases, roles, tables, constraints, indexes, and reader grants. They do not update an already initialized volume. Review the reset command above before changing the source DDL.

## Security and data handling

- Use synthetic data only. Generated customer email addresses use reserved example domains.
- Keep `.env`, passwords, private keys, and tokens out of version control and logs.
- Keep `.env.example` values as placeholders and use separate local passwords for PostgreSQL roles.
- The local database is for development; one PostgreSQL process does not provide production isolation or availability.

## Future components

When a component is implemented, add its runnable commands to the root `Makefile` and this guide together. Airbyte is expected to own source ingestion, Airflow workflow orchestration, and dbt analytical transformation. Do not document planned commands as runnable until their configuration exists.
