# Operational Source Systems

## Scope

CommerceCo uses three independent PostgreSQL databases to represent its synthetic operational sources: `ecommerce`, `crm`, and `erp`. The databases are separate ownership boundaries, not schemas in a shared operational database. Cross-domain references are stored as source identifiers and do not use cross-database foreign keys.

This is the first local source model. It covers customer and product references, orders and order lines, confirmed payment events, and refunds linked to affected order lines. It is designed to support source lineage and later validation of the approved [Net Revenue contract](../project/metrics/net-revenue-contract.md); analytical allocation logic remains the responsibility of dbt.

## Domains and table grains

| Database | Table | Grain | Primary key | Important relationships |
|---|---|---|---|---|
| `ecommerce` | `customers` | One e-commerce account | `customer_id` | Optional `crm_customer_ref` is an identifier owned by CRM. |
| `ecommerce` | `orders` | One order | `order_id` | Optional `customer_id` references `customers`. Guest orders carry `guest_email`. |
| `ecommerce` | `order_items` | One product line on an order | `order_item_id` | `order_id` references `orders`; `(order_id, line_number)` is unique. `sku` is a logical ERP reference. |
| `ecommerce` | `payments` | One payment attempt/event record | `payment_id` | `order_id` references `orders`; `(order_id, attempt_number)` is unique. `source_event_id` is unique. |
| `ecommerce` | `refunds` | One refund event | `refund_id` | `order_id` references `orders`. `source_event_id` uniquely identifies the refund event. |
| `ecommerce` | `refund_items` | One refund allocation or unmatched refund exception | `refund_item_id` | `refund_id` references `refunds`; nullable `order_item_id` references `order_items` when known; `(refund_id, order_item_id)` is unique for linked lines. |
| `crm` | `customers` | One CRM customer record | `crm_customer_id` | May correspond to an e-commerce customer through `crm_customer_ref`; identity resolution is not enforced across databases. |
| `crm` | `customer_contacts` | One contact value for one CRM customer | `contact_id` | `crm_customer_id` references `customers`. |
| `erp` | `product_categories` | One category node | `category_id` | Optional `parent_category_id` references `product_categories`. |
| `erp` | `products` | One product/SKU | `product_id` | `category_id` references `product_categories`; `sku` is unique in ERP. |

## Initial relationship diagram

```mermaid
erDiagram
    ECOMMERCE_CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    ORDERS ||--o{ PAYMENTS : has_attempts
    ORDERS ||--o{ REFUNDS : has
    REFUNDS ||--|{ REFUND_ITEMS : contains
    ORDER_ITEMS ||--o{ REFUND_ITEMS : identifies_affected_line
    CRM_CUSTOMERS ||--o{ CUSTOMER_CONTACTS : has
    PRODUCT_CATEGORIES o|--o{ PRODUCT_CATEGORIES : parent_of
    PRODUCT_CATEGORIES ||--o{ PRODUCTS : classifies
    PRODUCTS }o..o{ ORDER_ITEMS : sku_logical_reference
    CRM_CUSTOMERS }o..o{ ECOMMERCE_CUSTOMERS : external_reference
```

The dotted relationships are logical cross-database references. PostgreSQL cannot enforce them with foreign keys across these independent databases; downstream reconciliation must surface unmatched references.

## Event identity and Net Revenue compatibility

- `payments.source_event_id` and `refunds.source_event_id` are required and unique within their source table. A retry of the same event must retain its source event ID; it must not become another confirmed financial event. Separate attempts may have separate event IDs and statuses.
- Payment confirmation is represented by a status and a confirmation timestamp. Failed attempts remain source records but do not represent confirmed payment events.
- A refund item records the affected `order_item_id` when it is known. A null link is retained as an explicit unmatched exception; it must not be assigned to a product. The refunded value is stored as an exact decimal amount.
- `refund_items` records item-level refunded amounts; a refund without a confirmed event is not treated as a confirmed reduction in the analytical metric.
- `order_items.item_discount_amount` is the total discount amount for the line. An order-level discount is stored separately on `orders` and allocated in dbt according to the approved metric contract.
- Amounts use PostgreSQL `numeric` types. Taxes and shipping are kept as source attributes if present but are not part of the initial Net Revenue contract.
- The schema does not impose a cap that prevents a confirmed refund from exceeding the remaining sale value.

The generator may create failed payment attempts and return requests that are not yet refunded. It must create stable event IDs and preserve the link from every generated refund item to its affected order item. It must not create duplicate confirmed events with the same stable ID. Lifecycle updates must change `updated_at` so a future incremental ingestion can detect changed records.

## Synthetic generator modes

- `make seed` replaces rows in all three source databases to recreate the configured historical dataset.
- `make simulate` generates source activity in all three databases. E-commerce receives new orders, order items, and authorized payment events; eligible orders, payments, and refund requests advance through their lifecycle states. CRM receives new CRM-only customers and updates to existing customer segments. ERP reprices active products and discontinues a small subset while keeping at least one active SKU. Changed rows set `updated_at`; an order advances at most one fulfillment stage per tick. Each source database commits independently. This is source-style insert/update behavior, not a SQL `MERGE` statement.
- Per-run defaults are 20 new orders, 5 CRM-only customers, 10 CRM segment updates, 3 repriced products, and 1 discontinued product. Override them with `ORDERS`, `CRM_CUSTOMERS`, `CRM_UPDATES`, `PRODUCTS_REPRICED`, and `PRODUCTS_DISCONTINUED` on the `make simulate` command.

## Ownership boundaries

- E-commerce owns account, order, order-line, payment, and refund records.
- CRM owns customer profiles and contact records. The e-commerce CRM reference is an external identifier, not a shared primary key.
- ERP owns products and product categories. E-commerce order lines store the SKU observed on the transaction; the SKU relationship is logical so historical or unmatched SKUs remain representable.
- Airbyte reads each source; Airflow coordinates the workflow; dbt performs analytical transformations, as defined in [ADR 0003](decisions/0003-separate-data-platform-responsibilities.md).

## Validation still required

- Confirm event status names and timestamp semantics against the source contract before implementing metric-dependent dbt models.
- Define how a confirmed refund event with a missing item link is surfaced as an exception. The event must not be silently assigned to a product.
- Confirm whether any source needs an explicit currency column if the project expands beyond USD.
- Review source identifiers and cross-domain matching behavior before finalizing identity-resolution logic.
