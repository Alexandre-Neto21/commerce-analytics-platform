# Net Revenue Metric Contract

- Status: Approved business rules — source-schema validation pending
- Owner: CommerceCo analytics product
- Currency: USD, two decimal places
- Reporting timezone: UTC

## Purpose

Provide one traceable definition for sales and returns reporting. Keep the sales-cohort view distinct from financial activity so users can answer both “what did this sales period ultimately earn?” and “what revenue activity posted in this period?”

## Metric

**Net Revenue = Gross Sales − Discounts − Returns**

The metric is calculated at the confirmed payment-to-order-line allocation grain for sales and confirmed refund-item grain for reductions:

- **Gross Sales:** quantity multiplied by the transaction unit selling price before discounts.
- **Discounts:** item discounts plus the allocated share of order-level discounts.
- **Returns:** the value of confirmed refunds associated with sales, including a cancellation refund. A return with no confirmed refund does not reduce Net Revenue.

For a partial payment, allocate the payment to order lines by each line's discounted net value. Allocate the corresponding gross-sales and discount components using the same share so their difference equals the recognized payment amount.

Taxes and shipping are excluded from the initial metric. Store monetary values using exact decimal arithmetic in USD with two decimal places.

## Agreed Rules

| Topic | Rule |
|---|---|
| Recognition event | Recognize each amount when payment is confirmed. Failed payment attempts do not count. |
| Partial payments | Allocate each confirmed payment across order lines proportionally to each line's net value after discounts. |
| Order-level discounts | Allocate proportionally across order items using each item's pre-discount gross value. Assign residual cents by largest fractional remainder; break ties by the lowest stable `order_item_id`. |
| Reporting date | Use UTC for payment-confirmation and refund event dates. |
| Return perspectives | Publish both sales-cohort and financial-activity views; do not combine their date attribution. |
| Cancellation after payment | Reduce Net Revenue only when a refund is confirmed; show the impact in both reporting perspectives. |
| Return amount | Use only the value actually refunded and confirmed. A return without a confirmed refund has no reduction yet. |
| Return-to-product mapping | Require each refund/return item to link explicitly to its affected `order_item_id`; do not infer product allocation from order-level totals. |
| Refund above remaining sale | Report the full confirmed refund; Net Revenue may become negative. |
| Event deduplication | Count each unique confirmed payment or refund event once using its stable source event identifier. The source schema must provide these identifiers. |

## Reporting Perspectives

- **Sales cohort:** attribute each confirmed payment amount to its confirmation date. Allocate a later refund for a line back across that line's payment-date cohorts in proportion to their confirmed payment contributions. Historical cohort totals can change as later refunds arrive.
- **Financial activity:** record each confirmed payment amount on its confirmation date and each confirmed refund on its refund-confirmation date.

For both views, preserve separate sale and return events and their natural grains. Do not join multiple payment or return events directly to order lines in a way that duplicates amounts.

## Source Schema Validation Before Implementation

1. Validate that source schemas can provide stable payment/refund event IDs and explicit refund-item links to `order_item_id`.
2. Define source-level validation and exception handling for a confirmed refund that cannot be linked to an order item. It must not be silently assigned to a product.

See [worked examples and reconciliation](net-revenue-examples.md) for calculations using the approved business rules.
