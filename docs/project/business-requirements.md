# Business Requirements

## Domain
CommerceCo is a fictional e-commerce retailer. The initial analytics product supports sales and returns analysis.

## Initial business questions
- What is Net Revenue by day, month, product, and customer?
- Which product categories generate the most revenue?
- What proportion of sales is later returned?
- How do order volume and average order value change over time?
- Which customers and products contribute most to sales?

## Initial metric: Net Revenue
Conceptual definition: **Gross Sales - Discounts - Returns**.

This is the approved portfolio metric contract, not a claim of a finalized accounting policy. Implementation must follow the documented event and allocation rules and wait for source-schema validation.

See the [Net Revenue Metric Contract](metrics/net-revenue-contract.md) for the approved rules and source-schema validation items.

## Rules to resolve
- How are confirmed refund events that cannot be linked to an order item validated and surfaced as exceptions?

## Reporting perspectives
- Sales cohort: associate returns with the original sale.
- Financial activity: reduce revenue on the refund date.

Both perspectives are required and must not be conflated. Sales and return events have different grains and should be modeled separately.

Taxes and shipping are initially excluded unless discovery changes the scope.
