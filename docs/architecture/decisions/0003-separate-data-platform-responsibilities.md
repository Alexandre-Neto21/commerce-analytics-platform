# ADR 0003: Separate Ingestion, Orchestration, and Transformation

- Status: Accepted
- Date: 2026-12-28

## Context

The platform needs repeatable source replication, coordinated workflows, and maintainable business logic. Combining these responsibilities would make ownership, lineage, and failure handling harder to explain and operate. This separation is an architectural boundary; exact deployment modes and integration APIs remain open until tested.

## Decision drivers

- Give ingestion state, workflow dependencies, and business logic clear owners.
- Keep transformations testable and documented independently of orchestration code.
- Make end-to-end retries and failures observable without duplicating scheduler ownership.

## Decision

Assign source extraction and replication to Airbyte, workflow coordination to Apache Airflow, and analytical transformations, tests, and documentation to dbt Core. Airbyte owns connector synchronization state. Airflow triggers and monitors synchronization and dbt work; it does not implement business transformations.

## Alternatives considered

- Custom Airflow tasks for extraction and transformation would reduce tool count, but would place connector behavior and business logic in workflow code.
- Airbyte-owned scheduling for the whole workflow would leave dependencies on dbt and downstream validations outside the central workflow coordinator.
- Independent schedules in Airbyte and Airflow could be simpler initially, but would create overlapping ownership and make retries and run order less clear.

## Consequences

Failures and retries must be handled at the appropriate component boundary, with Airflow coordinating end-to-end dependencies. Airbyte retains connector-level sync state; dbt owns transformation logic and model tests. The components add local setup, credential management, and compatibility work. Exact deployment topology, interfaces, and versions remain implementation details to validate.

## Validation

Prototype local PostgreSQL connectivity with Airbyte, validate the Snowflake destination's update/delete behavior, and verify Airflow can trigger and monitor Airbyte and dbt using supported interfaces. Confirm that retries do not duplicate or skip data and that component failures are visible in the workflow. Update this ADR if validation shows the responsibility boundaries cannot be implemented reliably with the chosen tools.
