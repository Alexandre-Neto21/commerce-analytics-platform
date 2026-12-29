# Net Revenue Examples and Reconciliation

These examples use USD and illustrate proportional discount and payment allocation plus the two reporting perspectives. Refunds are confirmed and linked to the affected order item. Source event IDs are assumed unique in these examples.

## Example Order

Order `O-100` has two lines and a 10.00 USD order-level discount:

| Line | Quantity × unit price | Gross sales (USD) | Allocated discount (USD) | Net sale amount (USD) |
|---|---:|---:|---:|---:|
| `L-1` | 2 × 20.00 | 40.00 | 4.00 | 36.00 |
| `L-2` | 1 × 60.00 | 60.00 | 6.00 | 54.00 |
| **Total** |  | **100.00** | **10.00** | **90.00** |

Allocation: 10.00 × (40.00 / 100.00) = 4.00 USD for `L-1`; 10.00 × (60.00 / 100.00) = 6.00 USD for `L-2`.

## Partial Payment Allocation

Assume a failed 90.00 USD payment attempt is followed by two confirmed payments: 40.00 USD on `2026-01-10 15:00 UTC`, then 50.00 USD on `2026-01-12 12:00 UTC`. The failed attempt is excluded. Confirmed payments are allocated to each line in proportion to that line's 36.00/54.00 USD net sale value:

| Confirmed payment | `L-1` allocation | `L-2` allocation | Net Revenue recognized |
|---|---:|---:|---:|
| 40.00 USD on 2026-01-10 | 16.00 USD | 24.00 USD | 40.00 USD |
| 50.00 USD on 2026-01-12 | 20.00 USD | 30.00 USD | 50.00 USD |
| **Total** | **36.00 USD** | **54.00 USD** | **90.00 USD** |

This demonstrates payment-to-line allocation. A later line-linked refund is allocated back across these payment-date cohorts in proportion to the confirmed payment contributions for that line.

## Sale With No Return

If a payment of 90.00 USD is confirmed on `2026-01-10 15:00 UTC`, both views report 90.00 USD of Net Revenue for that sale date. Reconciliation:

`100.00 USD Gross Sales − 10.00 USD Discounts − 0.00 USD Returns = 90.00 USD Net Revenue`

## Refund Across Payment Cohorts

Assume line `L-2` is later refunded 54.00 USD on `2026-02-03 09:30 UTC`, and that refund item links to `L-2`. Its confirmed payment contributions were 24.00 USD on January 10 and 30.00 USD on January 12. Allocate the refund to those cohorts in the same proportions.

| View | 2026-01-10 (payment-confirmation date) | 2026-01-12 (payment-confirmation date) | 2026-02-03 (refund date) | Cumulative result (USD) |
|---|---:|---:|---:|---:|
| Sales cohort | 16.00 after 24.00 of refund impact | 20.00 after 30.00 of refund impact | No separate cohort posting | 36.00 across both payment cohorts |
| Financial activity | +40.00 sale | +50.00 sale | −54.00 refund | 36.00 |

Reconciliation across the lifecycle:

`100.00 USD Gross Sales − 10.00 USD Discounts − 54.00 USD Returns = 36.00 USD Net Revenue`

The example's confirmed refund equals the line's discounted sale amount. The next example shows how a confirmed refund above the remaining sale amount is reported.

## Confirmed Refund Above Remaining Sale

If a line has 10.00 USD of remaining Net Revenue and a linked confirmed refund of 12.00 USD, report the full refund:

`10.00 USD remaining Net Revenue − 12.00 USD confirmed refund = −2.00 USD Net Revenue`

Do not cap the refund at the remaining sale amount. Keep the refund event traceable so the negative balance can be investigated or explained.

## Reconciliation Checks

- Allocated order-level discounts sum to the source order-level discount; residual cents follow the largest-remainder rule with `order_item_id` as tie-breaker.
- Sale-line net amounts sum to the order's sale amount: `36.00 + 54.00 = 90.00 USD`.
- Financial-activity Net Revenue across the lifecycle equals sales-cohort Net Revenue for this example: `40.00 + 50.00 − 54.00 = 36.00 USD`.
- A source-to-mart reconciliation should compare gross sales, discounts, and refund events separately before comparing the final net amount; a matching total alone can hide offsetting errors.
