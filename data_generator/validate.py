"""Focused source checks for keys and cross-database logical references."""

from __future__ import annotations

from data_generator import db


def run() -> bool:
    """Print validation results and return False when a check fails."""
    # The logical CRM and ERP references cross databases, so compare their key sets in Python.
    with db.connect("ecommerce") as ecommerce, db.connect("crm") as crm, db.connect("erp") as erp:
        crm_ids = {row[0] for row in crm.execute("SELECT crm_customer_id FROM customers")}
        skus = {row[0] for row in erp.execute("SELECT sku FROM products")}
        customer_refs = [row[0] for row in ecommerce.execute(
            "SELECT crm_customer_ref FROM customers WHERE crm_customer_ref IS NOT NULL"
        )]
        order_skus = [row[0] for row in ecommerce.execute("SELECT DISTINCT sku FROM order_items")]
        unlinked_customer_refs = sum(ref not in crm_ids for ref in customer_refs)
        unknown_skus = sum(sku not in skus for sku in order_skus)
        unlinked_confirmed_refunds = ecommerce.execute(
            "SELECT count(*) FROM refund_items i JOIN refunds r USING (refund_id) "
            "WHERE r.refund_status = 'confirmed' AND i.order_item_id IS NULL"
        ).fetchone()[0]
        duplicate_payment_ids = ecommerce.execute(
            "SELECT count(*) FROM (SELECT source_event_id FROM payments GROUP BY source_event_id "
            "HAVING count(*) > 1) duplicates"
        ).fetchone()[0]
        duplicate_refund_ids = ecommerce.execute(
            "SELECT count(*) FROM (SELECT source_event_id FROM refunds GROUP BY source_event_id "
            "HAVING count(*) > 1) duplicates"
        ).fetchone()[0]

    results = (
        ("CRM references resolve", unlinked_customer_refs),
        ("Order SKUs resolve", unknown_skus),
        ("Duplicate payment event IDs", duplicate_payment_ids),
        ("Duplicate refund event IDs", duplicate_refund_ids),
    )
    for label, count in results:
        print(f"{'PASS' if count == 0 else 'FAIL'}  {label}: {count}")
    # This open business exception is reported but not assigned or treated as a product match.
    if unlinked_confirmed_refunds:
        print(
            "INFO  Confirmed refund items without an order line: "
            f"{unlinked_confirmed_refunds} (surface as exceptions; no product allocation is inferred)"
        )
    return all(count == 0 for _, count in results)
