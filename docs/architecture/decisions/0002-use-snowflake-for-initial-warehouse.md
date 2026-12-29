# ADR 0002: Use Snowflake for the Initial Analytical Warehouse

- Status: Accepted
- Date: 2026-12-28

## Context

The portfolio needs a cloud analytical warehouse for integrated data, dbt transformations, and Power BI consumption. The project is intentionally limited in scope and must keep cloud cost, account requirements, and setup complexity visible. The stack direction is part of the project brief; the exact account edition and configuration have not been selected here.

## Decision drivers

- Keep one primary warehouse in the initial project scope.
- Support the planned dbt Core and Power BI workflow.
- Make cloud cost and account constraints visible in project documentation.

## Decision

Use Snowflake as the initial analytical warehouse for this project. Databricks is outside the initial implementation scope. Keep edition-specific and warehouse-specific configuration explicit so the project can document actual dependencies and costs. This decision selects the platform, not an edition, account region, or production configuration.

## Alternatives considered

- Databricks was considered as another platform, but supporting it now would expand scope and duplicate the warehouse learning path.
- A local-only analytical database would reduce cloud setup and cost, but would not meet the project's Snowflake-focused learning objective or validate the intended cloud workflow.

## Consequences

The project must account for Snowflake account setup, access control, dbt adapter compatibility, and spend controls. No claim is made that the selected setup is production-ready or that Snowflake is cheaper or technically superior to every alternative. Revisit this decision if account access, cost limits, or project goals make the target impractical.

## Validation

Before implementation, verify account requirements, supported dbt adapter versions, connectivity, and cost controls. Record the chosen edition and concrete versions only after validating the required features and cost constraints. If the required capabilities are unavailable within the project's constraints, reopen this ADR before implementation proceeds.
