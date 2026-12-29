# Architecture Overview

![Commerce Analytics Platform architecture](diagrams/architecture-overview.drawio.svg)

The [editable diagrams.net source](diagrams/architecture-overview.drawio.svg) shows the three independent operational databases, data flow, component boundaries, and orchestration. Solid arrows represent data flow; dashed arrows represent orchestration.

```mermaid
flowchart LR
    A[PostgreSQL E-commerce] --> B[Airbyte ingestion]
    C[PostgreSQL CRM] --> B
    D[PostgreSQL ERP] --> B
    B --> E[Snowflake landing]
    E --> F[dbt staging]
    F --> G[dbt intermediate]
    G --> H[dbt marts]
    H --> I[Power BI]
    J[Airflow orchestration] -. triggers and monitors .-> B
    J -. runs and monitors .-> F
```

## Component responsibilities
| Component | Responsibility |
|---|---|
| PostgreSQL | Simulated operational source |
| Docker | Reproducible local services |
| Airbyte | Extract and replicate data; own connector sync state |
| Snowflake | Analytical storage and compute |
| Airflow | Coordinate dependencies, retries, timeouts, and recovery |
| dbt Core | Business transformations, tests, and documentation |
| Power BI | Business analytics consumption |

## Important implementation notes
- Evaluate `abctl` for local Airbyte deployment and test connectivity to the local PostgreSQL source early.
- Airflow's official Docker Compose quick-start is a local learning setup, not a production blueprint.
- Do not assume the Snowflake destination creates immutable raw history. Verify connector behavior and document the landing strategy.
- Pin versions and validate compatibility before committing configuration.
