"""Generate stable customer, CRM, category, and product reference rows."""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from faker import Faker

from data_generator.config import GeneratorConfig
from data_generator.records import ReferenceData, SourceRows, TableRows

UTC = timezone.utc
CATEGORIES = ("Apparel", "Electronics", "Home", "Outdoors", "Beauty", "Books")
BRANDS = ("CommerceCo", "Northstar", "Common Goods", "Acme Works", "Field & Form")


def generate(cfg: GeneratorConfig) -> ReferenceData:
    """Generate stable IDs and matching CRM/SKU references from a named RNG stream."""
    rng = random.Random(f"{cfg.seed}:reference")
    fake = Faker("en_US")
    fake.seed_instance(rng.getrandbits(64))
    created_at = datetime.combine(cfg.anchor_date - timedelta(days=365), datetime.min.time(), UTC)

    crm_customers = TableRows(
        "customers",
        ("crm_customer_id", "full_name", "segment", "status", "created_at", "updated_at"),
    )
    crm_contacts = TableRows(
        "customer_contacts",
        ("contact_id", "crm_customer_id", "contact_type", "contact_value", "is_primary", "created_at", "updated_at"),
    )
    ecommerce_customers = TableRows(
        "customers",
        ("customer_id", "email", "first_name", "last_name", "phone", "crm_customer_ref", "created_at", "updated_at"),
    )

    for customer_id in range(1, cfg.customers + 1):
        first, last = fake.first_name(), fake.last_name()
        email = f"customer{customer_id}.{first.lower()}@example.com"
        crm_ref = None
        if rng.random() < cfg.crm_linked_share:
            # CRM and e-commerce keep separate IDs; the link is a source attribute only.
            crm_ref = f"CRM-{customer_id:07d}"
            crm_customers.rows.append(
                (crm_ref, f"{first} {last}", rng.choice(("standard", "plus", "premium")), "active", created_at, created_at)
            )
            crm_contacts.rows.append(
                (len(crm_contacts.rows) + 1, crm_ref, "email", email, True, created_at, created_at)
            )
        ecommerce_customers.rows.append(
            (customer_id, email, first, last, f"+1-202-555-01{customer_id % 100:02d}", crm_ref, created_at, created_at)
        )

    for lead_number in range(1, cfg.crm_leads + 1):
        # These CRM-only records exercise the one-way nature of the cross-system link.
        crm_ref = f"CRM-LEAD-{lead_number:05d}"
        first, last = fake.first_name(), fake.last_name()
        crm_customers.rows.append(
            (crm_ref, f"{first} {last}", rng.choice(("standard", "plus", "premium")), "active", created_at, created_at)
        )
        crm_contacts.rows.append(
            (len(crm_contacts.rows) + 1, crm_ref, "email", f"lead{lead_number}@example.net", True, created_at, created_at)
        )

    categories = TableRows(
        "product_categories",
        ("category_id", "category_code", "category_name", "parent_category_id", "created_at", "updated_at"),
    )
    for category_id, name in enumerate(CATEGORIES, start=1):
        categories.rows.append((category_id, f"CAT-{category_id:02d}", name, None, created_at, created_at))

    products = TableRows(
        "products",
        ("product_id", "sku", "product_name", "category_id", "brand", "list_price", "is_active", "created_at", "updated_at"),
    )
    for product_id in range(1, cfg.products + 1):
        category_id = (product_id - 1) % len(CATEGORIES) + 1
        price = Decimal(rng.randrange(500, 50_000)) / Decimal(100)
        name = f"{fake.word().title()} {CATEGORIES[category_id - 1]} {product_id}"
        products.rows.append(
            (product_id, f"CC-{product_id:06d}", name, category_id, rng.choice(BRANDS), price, True, created_at, created_at)
        )

    return ReferenceData(
        ecommerce_customers=ecommerce_customers,
        crm=SourceRows("crm", [crm_customers, crm_contacts]),
        erp=SourceRows("erp", [categories, products]),
        product_skus=tuple(row[1] for row in products.rows),
    )
