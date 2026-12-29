# Local Development

## Status
The project is in its documentation and architecture phase. The root `Makefile` currently provides `make help` and `make doctor`; additional commands will be added as project components become executable.

## Planned prerequisites
Git, Docker and Docker Compose, Python (version to be pinned), Snowflake account, `abctl`, dbt Core with Snowflake adapter, and Apache Airflow (version and deployment configuration to be pinned).

## Security
- Create a local `.env` from `.env.example` only when an implemented component requires it, and replace placeholders before use.
- Never commit `.env`, private keys, passwords, or tokens.
- Keep secrets out of logs, command output, screenshots, and documentation. Use least-privilege credentials and managed secret storage in deployed environments.
- Rotate credentials if they may have been exposed.
- Use synthetic data only.
- Avoid granting unnecessary permissions.

Apply DevOps and DataOps practices across the project: automate repeatable workflows, keep configuration and pipeline changes reviewable, and add suitable data quality checks as data components are implemented.

## Developer commands
- Run `make help` to list the available project commands.
- Run `make doctor` to check that Git, Docker, Docker Compose, and Python 3 are available on the local machine. This checks tool availability only; it does not start services or validate credentials.
- Keep the root `Makefile` and this guide in sync as infrastructure, ingestion, orchestration, dbt, and analytics commands are implemented. Add commands only when their underlying configuration is present and runnable.

No current component consumes `.env`; no local environment file or external account is needed for the current documentation work.
