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

This is not yet a finalized accounting policy. Rules must be agreed and documented before implementation.

## Rules to resolve
- Revenue recognition: payment, shipment, or delivery?
- How are partial payments and multiple payment attempts handled?
- How are order-level discounts allocated to items?
- How are cancellations after payment treated?
- How are partial returns and multiple return events represented?
- Are returns attributed to original sale date, refund date, or both in separate views?
- Which timezone governs reporting dates?
- Which currency is used, and how are monetary values stored?

## Reporting perspectives
- Sales cohort: associate returns with the original sale.
- Financial activity: reduce revenue on the refund date.

These perspectives must not be conflated. Sales and return events have different grains and should be modeled separately.

Taxes and shipping are initially excluded unless discovery changes the scope.
