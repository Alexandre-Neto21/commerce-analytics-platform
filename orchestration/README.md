# Orchestration

This directory will contain Apache Airflow DAGs and supporting code.

Airflow coordinates the workflow: trigger and monitor Airbyte syncs, execute dbt, and run downstream validations. Connector-level sync state remains owned by Airbyte.
