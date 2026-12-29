# ADR 0001: Preserve Operational Domain Ownership

- Status: Accepted
- Date: 2026-12-28

## Context

CommerceCo's operational data belongs to three independently owned domains: e-commerce (orders, items, payments, and returns), CRM (customers and contact details), and ERP (products and categories). Analytics must combine these records without obscuring their origins or changing operational ownership. This is a synthetic portfolio system, so the source layout is a modeling choice rather than a claim about an existing company.

## Decision drivers

- Preserve the source of truth and ownership boundary for each domain.
- Make cross-system lineage and reconciliation possible.
- Keep the source environment reproducible for local learning.

## Decision

Represent the domains as three independent PostgreSQL source databases. Each remains the source of truth for its domain. The analytics platform integrates replicated copies and preserves source identity and lineage through the analytical layers. Cross-domain identity resolution belongs in analytics and must not silently overwrite source identifiers.

## Alternatives considered

- One shared operational database would simplify local setup, but would blur domain ownership and make the integration exercise less representative.
- One pre-denormalized source would make reporting simpler, but would hide source boundaries and weaken lineage and reconciliation.

## Consequences

Cross-domain analytics must resolve identifiers and consistency across sources. Models should retain source keys and declare their grain. Separate local databases add setup work and do not provide production-grade isolation or availability. No source precedence rule is implied for conflicting customer or product attributes.

## Validation

Validate the source schemas and cross-system keys when the synthetic PostgreSQL model is designed. Document unresolved identity and consistency rules before transformation implementation. Revisit the decision if the source model cannot represent independent ownership or if local setup becomes disproportionate to the learning objective.
