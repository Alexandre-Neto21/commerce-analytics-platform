# Project Charter

## Purpose
Build a realistic end-to-end analytics platform for a fictional e-commerce business. This is a hands-on learning environment and public engineering portfolio.

## Business problem
CommerceCo needs consistent, reliable, documented data to analyze sales performance, customer behavior, product performance, payments, and returns. See [Business Context and Problems](business-context-and-problems.md) for the fictional operating context and problem statement.

## Initial outcome
Deliver a trusted sales analytics data product centered on Net Revenue, with traceable transformations, automated quality checks, and a Power BI consumption layer.

## Scope
- Model a synthetic e-commerce operational database.
- Generate synthetic customers, products, orders, payments, and returns.
- Ingest source data into Snowflake.
- Orchestrate ingestion, dbt transformations, and validations.
- Build documented staging, intermediate, and mart models.
- Define and test sales and returns metrics.
- Publish an initial Power BI product.
- Add CI, operational documentation, and portfolio materials.

## Out of scope initially
Real customer data, production-grade high availability, real-time streaming, payment processing, customer-facing application features, and Databricks implementation.

## Success criteria
- A clean clone can be configured using repository documentation.
- Source data can be generated and ingested repeatably.
- The end-to-end workflow can be run and monitored.
- Core dbt models have documented grains and passing tests.
- Net Revenue is defined consistently and reconciled to source events.
- The analytics product answers documented business questions.
- No credentials or sensitive data are committed.

## Constraints
This is a personal project using fictional entities and synthetic data. Local infrastructure is for learning, not production deployment. Cloud costs and free-tier limitations must be considered.
