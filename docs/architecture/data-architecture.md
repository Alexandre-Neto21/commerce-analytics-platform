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
- `fct_sales`: one row per confirmed payment-to-order-item allocation. Partial payments are distributed across lines by each line's discounted net value.
- `fct_returns`: one row per confirmed refund item, explicitly linked to its affected order item. Return requests without a confirmed refund do not reduce Net Revenue.

The sales-cohort view allocates each linked refund back across the payment-date cohorts for that order item in proportion to their confirmed payment contributions. Keep this allocation explicit; do not join payment and refund events directly in a way that duplicates amounts.

Proposed dimensions:
- `dim_customers`
- `dim_products`
- `dim_date`

## Modeling principles
- Declare the grain of every fact.
- Keep confirmed payment allocations and confirmed refund items at their declared event grains.
- Avoid joins that duplicate measures across different grains.
- Use exact decimal types for money, not floating-point types.
- Make business logic explicit, tested, and documented.
