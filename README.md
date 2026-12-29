# Commerce Analytics Platform

An end-to-end analytics engineering portfolio project for a fictional e-commerce company, CommerceCo.

## Business objective
Build a reliable analytics platform to understand sales, customers, products, payments, and returns. The initial analytics product focuses on a documented **Net Revenue** metric.

## Planned architecture
- PostgreSQL: three independent operational source databases (e-commerce, CRM, and ERP)
- Docker: local development infrastructure
- Airbyte: ingestion and replication
- Snowflake: analytical warehouse
- Apache Airflow: workflow orchestration
- dbt Core: transformations, tests, and documentation
- Power BI: analytics consumption

See the [Architecture Overview](docs/architecture/architecture-overview.md). Airbyte owns ingestion, Airflow orchestrates workflows, and dbt owns analytical transformations.

## Architecture diagram

![Commerce Analytics Platform architecture](docs/architecture/diagrams/architecture-overview.drawio.svg)

The [diagrams.net SVG](docs/architecture/diagrams/architecture-overview.drawio.svg) includes editable diagram data.

## Project documentation
- [Getting started](docs/getting-started.md)
- [Business context and problems](docs/project/business-context-and-problems.md)
- [Functional and non-functional requirements](docs/project/requirements.md)
- [Definition of Ready and Definition of Done](docs/project/delivery-criteria.md)
- [Net Revenue contract](docs/project/metrics/net-revenue-contract.md) and [worked examples](docs/project/metrics/net-revenue-examples.md)
- [Architecture Decision Records](docs/architecture/decisions/README.md)
- [Operational source model](docs/architecture/source-systems.md)

## Repository structure
- `docs/`: project, business, architecture, data, and operational documentation
- `infrastructure/`: local infrastructure and infrastructure-as-code
- `data_generator/`: synthetic operational source data
- `ingestion/`: ingestion assets
- `orchestration/`: Airflow DAGs
- `dbt/`: dbt project
- `analytics/`: BI assets and product documentation

## Status
The business and architecture foundation is documented, and the local PostgreSQL source environment, reproducible seed, and e-commerce lifecycle simulation are implemented. Airbyte, Snowflake setup, Airflow, dbt, and Power BI remain planned; local setup instructions are updated as each component becomes runnable.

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
