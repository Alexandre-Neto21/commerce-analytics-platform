# Scope and Roadmap

Work is managed in Jira through epics, stories, and sprint goals.

## Workstreams
1. Business discovery and architecture
2. Local platform and synthetic source data
3. Airbyte ingestion and Snowflake landing
4. Airflow orchestration
5. dbt analytics engineering
6. Data quality, governance, and security
7. DataOps, CI/CD, and infrastructure
8. Analytics product, observability, and AI-assisted workflows

## Delivery sequence
| Stage | Outcome |
|---|---|
| Foundation | Repository, documentation, architecture decisions |
| Business discovery | Metric definitions and source requirements |
| Source platform | PostgreSQL schema and synthetic data |
| Ingestion | Airbyte synchronization into Snowflake |
| Orchestration | Airflow coordinates ingestion, dbt, and validation |
| Transformation | dbt staging, intermediate, and marts |
| Trust and operations | Quality, access controls, runbooks, CI |
| Consumption | Power BI product and portfolio demonstration |

Sprint-level scope and acceptance criteria are maintained in Jira. Update this document when scope changes.

The local source platform stage now has a documented operational model, a Docker Compose PostgreSQL service for three source databases, a reproducible historical load, and an e-commerce simulation that inserts new orders and advances eligible order/payment/refund states. New CRM/ERP activity, Airbyte ingestion, and the remaining platform stages are still future work.

Use the repository's [Definition of Ready and Definition of Done](delivery-criteria.md) when preparing and closing Jira tasks. Keep each task's acceptance criteria specific to its outcome.
