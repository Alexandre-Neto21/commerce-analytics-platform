# Local Development

## Status
Instructions will be completed as infrastructure is implemented.

## Planned prerequisites
Git, Docker and Docker Compose, Python (version to be pinned), Snowflake account, `abctl`, dbt Core with Snowflake adapter, and Apache Airflow (version and deployment configuration to be pinned).

## Security
- Copy `.env.example` to a local `.env` and replace placeholders.
- Never commit `.env`, private keys, passwords, or tokens.
- Use synthetic data only.
- Avoid granting unnecessary permissions.
