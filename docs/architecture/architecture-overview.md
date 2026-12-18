# Architecture Overview

```mermaid
flowchart LR
    A[PostgreSQL source] --> B[Airbyte ingestion]
    B --> C[Snowflake landing]
    C --> D[dbt staging]
    D --> E[dbt intermediate]
    E --> F[dbt marts]
    F --> G[Power BI]
    H[Airflow orchestration] -. triggers and monitors .-> B
    H -. runs and monitors .-> D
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
