# Business Context and Problems

## CommerceCo

CommerceCo is a fictional direct-to-consumer e-commerce business created for this portfolio project. It operates in one market and one functional currency, with no marketplace operations. All entities and source records are fictional or synthetic; the platform is for learning and demonstration, not production use.

Operational information is split across three independently owned PostgreSQL systems:

| System | Business domain | Example records |
|---|---|---|
| E-commerce | Transactions | Orders, order items, payments, returns/refunds linked to affected order items |
| CRM | Customer relationships | Customers, profiles, contact information |
| ERP | Product catalog | Products, categories, product attributes |

Each system is the source of truth for its domain. The analytics platform must integrate their data while preserving source identifiers and transaction-level traceability.

## Business Problems

- Sales, customer, and product information is fragmented across operational systems.
- In the initial business scenario, revenue reporting is inconsistent because event treatment differs across reports.
- Analysts need to trace reported amounts back to order items, payments, and return events.
- Historical analysis is limited when operational changes overwrite or obscure prior states.
- Cross-system identifiers and records may not align, creating consistency and identity-resolution work.
- Reporting and data validation require manual effort.

These are target business problems for the fictional scenario, not measured findings from a real organization.

## Desired Outcomes

The initial platform should provide a unified analytical view, a documented Net Revenue contract, traceability to source events, useful historical analysis, validated datasets, and less manual reporting. The metric formula is conceptually `Gross Sales - Discounts - Returns`; its event rules and edge cases are defined separately before implementation.

## Initial Analytical Questions

- How do sales and returns change over time?
- Which products and categories contribute to sales?
- How do customer and product views reconcile across source systems?
- How do return events affect sales-cohort and financial-activity reporting?

See [Business Requirements](business-requirements.md) for the requirement baseline and remaining source-schema validation.
