# Commerce Analytics Platform

An end-to-end analytics engineering portfolio project for a fictional e-commerce company, CommerceCo.

## Business objective
Build a reliable analytics platform to understand sales, customers, products, payments, and returns. The initial analytics product focuses on a documented **Net Revenue** metric.

## Planned architecture
- PostgreSQL: operational source
- Docker: local development infrastructure
- Airbyte: ingestion and replication
- Snowflake: analytical warehouse
- Apache Airflow: workflow orchestration
- dbt Core: transformations, tests, and documentation
- Power BI: analytics consumption

See [Architecture Overview](docs/architecture/architecture-overview.md).

## Repository structure
- `docs/`: project, business, architecture, data, and operational documentation
- `infrastructure/`: local infrastructure and infrastructure-as-code
- `ingestion/`: ingestion assets
- `orchestration/`: Airflow DAGs
- `transformations/`: dbt project
- `analytics/`: BI assets and product documentation

## Status
Initial setup and business discovery. Local setup instructions will be added as infrastructure is implemented.

## Principles
1. Document business definitions before encoding them.
2. Declare the grain of every analytical model.
3. Treat data quality as part of development.
4. Separate ingestion, orchestration, and transformation responsibilities.
5. Never commit credentials or sensitive data.
6. Document material technical decisions.
7. Accurately distinguish portfolio work from professional production experience.

All entities and data are fictional or synthetic. See [Project Charter](docs/project/project-charter.md) and [Scope and Roadmap](docs/project/scope-and-roadmap.md).

## License
MIT. See [LICENSE](LICENSE).
