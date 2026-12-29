# Getting Started

> **Status:** The project is in its documentation and architecture phase. The local stack and data platform components are not implemented yet. Keep this guide aligned with the commands that are actually available.

## Quick start

1. Clone the repository and enter its directory.
2. Read the [project overview](../README.md) and [architecture overview](architecture/architecture-overview.md).
3. Run `make help` to see the available developer commands.
4. Run `make doctor` to check local readiness for the planned development stack.
5. Review the [requirements](project/requirements.md), [scope and roadmap](project/scope-and-roadmap.md), and [delivery criteria](project/delivery-criteria.md) before proposing implementation work.

```bash
git clone <repository-url>
cd commerce-analytics-platform
make help
make doctor
```

`make doctor` checks for Git, Docker, Docker Compose, and Python 3. It does not start containers, install dependencies, or verify external accounts. At this stage, Docker and Python are readiness checks for planned implementation work, not prerequisites for reading or editing the documentation.

## Project map

| Area | Purpose | Current state |
|---|---|---|
| `docs/project/` | Business context, requirements, roadmap, delivery criteria, and metric definitions | In progress |
| `docs/architecture/` | Architecture views and decision records | Initial decisions recorded |
| `docs/operations/` | Local development guidance and operational runbooks | Starter guidance only |
| `infrastructure/` | Planned local services and infrastructure as code | Not implemented |
| `ingestion/` | Planned ingestion assets and guidance | Not implemented |
| `orchestration/` | Planned Airflow workflows | Not implemented |
| `dbt/` | Planned dbt transformations | Not implemented |
| `analytics/` | Planned BI assets and product documentation | Not implemented |

## Before making a change

- Check the relevant requirement and architecture decision before choosing a technical approach.
- Keep business rules, especially unresolved Net Revenue edge cases, explicit rather than filling gaps by assumption.
- Preserve component ownership: Airbyte ingests, Airflow orchestrates, and dbt transforms.
- Use synthetic data. Never commit `.env` files, credentials, private keys, tokens, or sensitive data; keep secrets out of logs and documentation.
- Use least-privilege credentials. Store deployed secrets in an appropriate managed secret store.
- When adding runnable component commands, update the root `Makefile` and [local development guide](operations/local-development.md) together.
- Add component-appropriate validation and data quality checks as executable pipelines are introduced.

## Local configuration

No local service configuration is needed yet. `.env.example` contains placeholders for planned components; create a local `.env` only when an implemented component's instructions require it, and never commit that file.

See [Local Development](operations/local-development.md) for current tool checks and security guidance.
