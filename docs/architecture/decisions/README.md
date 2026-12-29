# Architecture Decision Records

ADRs capture significant technical decisions, their context, options, and consequences.

## Naming
`NNNN-short-decision-title.md`

## Template
```markdown
# ADR NNNN: Decision title
- Status: Proposed | Accepted | Superseded
- Date: YYYY-MM-DD

## Context
What problem are we addressing?

## Decision drivers
Which criteria matter for this decision?

## Decision
State the decision and its scope.

## Alternatives considered
List real alternatives and why they were selected or rejected.

## Consequences
Benefits, trade-offs, and follow-up actions.

## Validation
How and when will assumptions or implementation details be verified?
```

Create an ADR when a decision materially affects architecture, operations, security, cost, or maintainability. Record the decision and alternatives that were actually considered; keep unvalidated implementation hypotheses Proposed or list them as validation work rather than presenting them as accepted facts. Distinguish an accepted project direction from implementation details that still need validation.

## Initial decisions

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-preserve-operational-domain-ownership.md) | Preserve independent operational domain ownership and source lineage | Accepted |
| [0002](0002-use-snowflake-for-initial-warehouse.md) | Use Snowflake as the initial analytical warehouse | Accepted |
| [0003](0003-separate-data-platform-responsibilities.md) | Separate ingestion, orchestration, and transformation responsibilities | Accepted |
| [0004](0004-use-three-postgres-databases-locally.md) | Use three PostgreSQL databases in one local service | Accepted |

The initial source tables and grains are documented in the [operational source model](../source-systems.md).
