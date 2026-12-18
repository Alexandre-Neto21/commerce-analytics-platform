# Data Architecture

## Planned warehouse layers
| Layer | Purpose |
|---|---|
| Landing / ingestion | Replicated operational source data |
| Staging | Source-aligned cleanup, type casting, naming |
| Intermediate | Reusable business logic |
| Marts | Business-facing facts, dimensions, aggregates |

## Initial analytical model
Proposed facts:
- `fct_sales`: one row per order item, subject to finalized revenue rules.
- `fct_returns`: one row per return event.

Proposed dimensions:
- `dim_customers`
- `dim_products`
- `dim_date`

## Modeling principles
- Declare the grain of every fact.
- Keep sales and returns at their natural event grains.
- Avoid joins that duplicate measures across different grains.
- Use exact decimal types for money, not floating-point types.
- Make business logic explicit, tested, and documented.
