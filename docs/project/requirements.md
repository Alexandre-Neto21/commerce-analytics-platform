# Functional and Non-Functional Requirements

## Purpose and Status

This is the initial requirements baseline for the Commerce Analytics Platform portfolio project. Requirements describe intended demonstrable behavior, not production service guarantees. Net Revenue business rules are approved in the [metric contract](metrics/net-revenue-contract.md); implementation depends on validating the required source event IDs and line links.

## Functional Requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| FR-01 | Represent the e-commerce, CRM, and ERP domains as independent synthetic PostgreSQL sources with documented entities and ownership. | Source model and ERD identify each domain, its tables, keys, and grain; refund items link to affected order items and payment/refund events have stable IDs. |
| FR-02 | Ingest source data into Snowflake while retaining enough source identity and ingestion metadata for traceability. | A representative source record can be followed from landing data to its analytical output. |
| FR-03 | Transform integrated data through documented staging, intermediate, and mart responsibilities using dbt. | Models declare grain and business logic; dependencies and tests are documented. |
| FR-04 | Publish a single documented Net Revenue definition and its components for the initial analytics product. | Contract specifies event timing, discounts, returns, cancellations, payment treatment, date attribution, currency, and exclusions; examples reconcile to source events, including line-linked refunds and negative Net Revenue where confirmed refunds exceed the remaining sale. |
| FR-05 | Support distinct sales-cohort and financial-activity views for return impact. | Reporting definitions state which event date each view uses and prevent combining the perspectives ambiguously. |
| FR-06 | Provide a Power BI product for initial sales and returns analysis. | Documented report questions and measures can be answered from the approved marts. |
| FR-07 | Validate analytical data and metric outputs with automated checks and reconciliation. | Relevant dbt tests and reconciliation examples pass on synthetic data, with failures visible to the workflow. |
| FR-08 | Coordinate ingestion, transformation, and validation as a repeatable workflow. | The documented workflow exposes step outcomes and can be rerun without unintended duplication or skipped data. |

## Non-Functional Requirements

| ID | Requirement | Acceptance evidence |
|---|---|---|
| NFR-01 | Reproducibility: source generation and supported workflows must be repeatable from documented configuration. | Setup and execution instructions work from a clean clone using synthetic data. |
| NFR-02 | Traceability: analytical values must retain lineage to source records and transformation logic. | A reviewer can trace a sampled metric result to relevant source events and dbt models. |
| NFR-03 | Data quality: business-critical datasets must have checks for applicable keys, relationships, validity, and metric reconciliation. | Tests and reconciliation cases are documented and executed as part of the relevant workflow. |
| NFR-04 | Security: credentials are external to version control, access follows least privilege where supported, and data is synthetic. | No secrets or real customer data are committed; access requirements and local configuration are documented. |
| NFR-05 | Maintainability: ingestion, orchestration, and transformation have distinct ownership, with material decisions documented. | Repository structure and workflow preserve the boundaries in the accepted ADRs; changes update related documentation. |
| NFR-06 | Operability: workflow failures and validation failures can be identified and investigated. | Run instructions and a runbook explain status, logs, and recovery for implemented components. |
| NFR-07 | Cost awareness: cloud resources and account-specific requirements are documented and constrained for a personal project. | Setup documentation records cost controls and resource cleanup steps before cloud workflows are used. |

No numeric latency, availability, recovery-time, or throughput SLO is set because this is not a production service. Revisit measurable targets only if the project scope changes.

## Open Dependencies

- Validate stable payment/refund event IDs and explicit refund-item links to order items before implementing metric-dependent parts of FR-04, FR-05, and FR-07.
- Validate source schemas, event keys, and cross-system identity rules before finalizing FR-01 and FR-02 implementation details.
- Define component versions and local/cloud setup steps before claiming FR-08 or NFR-01 are implemented.

See [Business Context and Problems](business-context-and-problems.md), [Business Requirements](business-requirements.md), and the [Architecture Decision Records](../architecture/decisions/README.md).
