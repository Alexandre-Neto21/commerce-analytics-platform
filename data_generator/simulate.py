"""Add operational activity and advance lifecycle states across all sources."""

from __future__ import annotations

import logging
import random
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from faker import Faker
from psycopg import Connection

from data_generator import db

log = logging.getLogger(__name__)
UTC = timezone.utc
CENT = Decimal("0.01")
PAYMENT_METHODS = ("card", "bank_transfer", "wallet")
MAX_NEW_REFUND_REQUESTS_PER_RUN = 3
ORDERS_PER_RUN = 20
CRM_CUSTOMERS_PER_RUN = 5
CRM_PROFILES_PER_RUN = 10
PRODUCTS_REPRICED_PER_RUN = 3
PRODUCTS_DISCONTINUED_PER_RUN = 1
CRM_SEGMENTS = ("standard", "plus", "premium")


def run(
    orders: int = ORDERS_PER_RUN,
    crm_customers: int = CRM_CUSTOMERS_PER_RUN,
    crm_updates: int = CRM_PROFILES_PER_RUN,
    products_repriced: int = PRODUCTS_REPRICED_PER_RUN,
    products_discontinued: int = PRODUCTS_DISCONTINUED_PER_RUN,
    seed: int | None = None,
) -> Counter[str]:
    """Run one tick of synthetic activity across e-commerce, CRM, and ERP.

    Each source database commits independently. New IDs are database-generated;
    the optional seed fixes random choices, not timestamps or generated IDs.
    """
    if min(orders, crm_customers, crm_updates, products_repriced, products_discontinued) < 0:
        raise ValueError("simulation volumes cannot be negative")
    if orders < 1:
        raise ValueError("orders must be greater than zero")

    rng = random.Random(seed)
    fake = Faker("en_US")
    fake.seed_instance(rng.getrandbits(64))
    changes: Counter[str] = Counter()
    now = datetime.now(UTC)

    products = _update_erp(
        rng, now, changes, products_repriced, products_discontinued
    )
    if not products:
        raise RuntimeError("No active ERP products found; run make seed before make simulate")

    _update_crm(rng, fake, now, changes, crm_customers, crm_updates)
    with db.connect("ecommerce") as ecommerce:
        customers = ecommerce.execute(
            "SELECT customer_id FROM customers ORDER BY customer_id"
        ).fetchall()
        if not customers:
            raise RuntimeError("No e-commerce customers found; run make seed before make simulate")

        _advance_orders(ecommerce, rng, now, changes)
        _advance_refunds(ecommerce, rng, now, changes)
        _append_orders(ecommerce, rng, now, customers, products, orders, changes)
        _request_refunds(ecommerce, rng, now, changes)

    for action, count in sorted(changes.items()):
        log.info("%-38s %s", action, count)
    return changes


def _update_erp(
    rng: random.Random,
    now: datetime,
    changes: Counter[str],
    repriced: int,
    discontinued: int,
) -> list[tuple[str, Decimal]]:
    """Change active catalog prices and discontinue a small product subset."""
    with db.connect("erp") as erp:
        active = erp.execute(
            "SELECT product_id, sku, list_price FROM products "
            "WHERE is_active ORDER BY product_id"
        ).fetchall()
        if not active:
            return []

        repricing = rng.sample(active, min(repriced, len(active)))
        for product_id, _sku, old_price in repricing:
            factor = Decimal(str(rng.uniform(0.90, 1.15)))
            new_price = (old_price * factor).quantize(CENT, rounding=ROUND_HALF_UP)
            new_price = max(new_price, CENT)
            erp.execute(
                "UPDATE products SET list_price = %s, updated_at = %s WHERE product_id = %s",
                (new_price, now, product_id),
            )
            changes["erp products repriced"] += 1

        # Keep at least one active SKU so future simulated orders can be created.
        max_discontinued = max(0, len(active) - 1)
        retire = rng.sample(active, min(discontinued, max_discontinued))
        for product_id, _sku, _old_price in retire:
            erp.execute(
                "UPDATE products SET is_active = false, updated_at = %s WHERE product_id = %s",
                (now, product_id),
            )
            changes["erp products discontinued"] += 1

        return erp.execute(
            "SELECT sku, list_price FROM products WHERE is_active ORDER BY sku"
        ).fetchall()


def _update_crm(
    rng: random.Random,
    fake: Faker,
    now: datetime,
    changes: Counter[str],
    new_customers: int,
    profile_updates: int,
) -> None:
    """Add CRM-only prospects and update segments on existing profiles."""
    with db.connect("crm") as crm:
        current = crm.execute(
            "SELECT crm_customer_id, segment FROM customers ORDER BY crm_customer_id"
        ).fetchall()
        if profile_updates and current:
            for crm_customer_id, segment in rng.sample(current, min(profile_updates, len(current))):
                alternatives = tuple(value for value in CRM_SEGMENTS if value != segment)
                next_segment = rng.choice(alternatives or CRM_SEGMENTS)
                crm.execute(
                    "UPDATE customers SET segment = %s, updated_at = %s "
                    "WHERE crm_customer_id = %s",
                    (next_segment, now, crm_customer_id),
                )
                changes["crm customer segments updated"] += 1

        for _ in range(new_customers):
            crm_customer_id = f"CRM-SIM-{uuid4().hex[:16].upper()}"
            full_name = fake.name()
            email = f"sim-{uuid4().hex[:16].lower()}@example.net"
            crm.execute(
                "INSERT INTO customers (crm_customer_id, full_name, segment, status) "
                "VALUES (%s, %s, %s, 'active')",
                (crm_customer_id, full_name, rng.choice(CRM_SEGMENTS)),
            )
            crm.execute(
                "INSERT INTO customer_contacts "
                "(crm_customer_id, contact_type, contact_value, is_primary) "
                "VALUES (%s, 'email', %s, true)",
                (crm_customer_id, email),
            )
            changes["crm customers new"] += 1
            changes["crm customer contacts new"] += 1


def _advance_orders(
    conn: Connection, rng: random.Random, now: datetime, changes: Counter[str]
) -> None:
    """Move open orders forward; payment confirmation remains a separate event state."""
    # Take the fulfillment snapshot before payment updates. An order can advance
    # by at most one lifecycle stage per simulation tick.
    paid = conn.execute(
        "SELECT order_id FROM orders WHERE order_status = 'paid' ORDER BY order_id"
    ).fetchall()
    shipped = conn.execute(
        "SELECT order_id FROM orders WHERE order_status = 'shipped' ORDER BY order_id"
    ).fetchall()
    pending = conn.execute(
        "SELECT o.order_id FROM orders o WHERE o.order_status = 'pending_payment' "
        "AND EXISTS (SELECT 1 FROM payments p WHERE p.order_id = o.order_id "
        "AND p.payment_status = 'authorized') ORDER BY o.order_id"
    ).fetchall()
    for (order_id,) in pending:
        roll = rng.random()
        target = "paid" if roll < 0.75 else "cancelled" if roll < 0.85 else None
        if target is None:
            continue
        if target == "paid":
            conn.execute(
                "UPDATE orders SET order_status = 'paid', updated_at = %s WHERE order_id = %s",
                (now, order_id),
            )
            conn.execute(
                "UPDATE payments SET payment_status = 'confirmed', confirmed_at = %s, "
                "updated_at = %s WHERE order_id = %s AND payment_status = 'authorized'",
                (now, now, order_id),
            )
            changes["orders pending_payment -> paid"] += 1
            changes["payments authorized -> confirmed"] += 1
        else:
            conn.execute(
                "UPDATE orders SET order_status = 'cancelled', cancelled_at = %s, "
                "updated_at = %s WHERE order_id = %s",
                (now, now, order_id),
            )
            conn.execute(
                "UPDATE payments SET payment_status = 'failed', updated_at = %s "
                "WHERE order_id = %s AND payment_status = 'authorized'",
                (now, order_id),
            )
            changes["orders pending_payment -> cancelled"] += 1
            changes["payments authorized -> failed"] += 1

    # Shipped/delivered are fulfillment updates; no new payment event is created.
    for source, target, chance, open_orders in (
        ("paid", "shipped", 0.60, paid),
        ("shipped", "delivered", 0.50, shipped),
    ):
        for (order_id,) in open_orders:
            if rng.random() < chance:
                conn.execute(
                    "UPDATE orders SET order_status = %s, updated_at = %s WHERE order_id = %s",
                    (target, now, order_id),
                )
                changes[f"orders {source} -> {target}"] += 1


def _advance_refunds(
    conn: Connection, rng: random.Random, now: datetime, changes: Counter[str]
) -> None:
    """Advance requests; only confirmed records carry a refund confirmation time."""
    pending = conn.execute(
        "SELECT refund_id, refund_status FROM refunds "
        "WHERE refund_status IN ('requested', 'approved') ORDER BY refund_id"
    ).fetchall()
    for refund_id, status in pending:
        roll = rng.random()
        target = None
        if status == "requested":
            target = "approved" if roll < 0.60 else "rejected" if roll < 0.70 else None
        elif roll < 0.60:
            target = "confirmed"
        if target is None:
            continue
        confirmed_at = now if target == "confirmed" else None
        conn.execute(
            "UPDATE refunds SET refund_status = %s, confirmed_at = %s, updated_at = %s "
            "WHERE refund_id = %s",
            (target, confirmed_at, now, refund_id),
        )
        changes[f"refunds {status} -> {target}"] += 1


def _append_orders(
    conn: Connection,
    rng: random.Random,
    now: datetime,
    customers: list[tuple[int]],
    products: list[tuple[str, Decimal]],
    order_count: int,
    changes: Counter[str],
) -> None:
    """Insert new pending orders, lines, and an authorized payment attempt."""
    for _ in range(order_count):
        customer_id = rng.choice(customers)[0]
        # Historical order timestamps with current created_at values model late arrival.
        order_ts = now - timedelta(days=rng.randint(1, 30))
        line_count = rng.choices((1, 2, 3, 4), weights=(45, 32, 16, 7), k=1)[0]
        lines: list[tuple[str, int, Decimal, Decimal]] = []
        subtotal = Decimal("0.00")

        for _line in range(line_count):
            sku, list_price = rng.choice(products)
            quantity = rng.choices((1, 2, 3), weights=(78, 18, 4), k=1)[0]
            unit_price = Decimal(list_price)
            discount_rate = Decimal(rng.choice((0, 0, 0, 5, 10))) / 100
            item_discount = (unit_price * quantity * discount_rate).quantize(
                CENT, rounding=ROUND_HALF_UP
            )
            lines.append((sku, quantity, unit_price, item_discount))
            subtotal += unit_price * quantity - item_discount

        order_discount = (
            (subtotal * Decimal("0.05")).quantize(CENT, rounding=ROUND_HALF_UP)
            if rng.random() < 0.15
            else Decimal("0.00")
        )
        amount_due = subtotal - order_discount
        order_number = f"ORD-{uuid4().hex[:20].upper()}"
        order_id = conn.execute(
            "INSERT INTO orders "
            "(order_number, customer_id, order_status, order_ts, coupon_code, "
            "order_discount_amount, shipping_amount) "
            "VALUES (%s, %s, 'pending_payment', %s, %s, %s, 0) RETURNING order_id",
            (order_number, customer_id, order_ts, "SIMULATED5" if order_discount else None, order_discount),
        ).fetchone()[0]
        changes["orders new"] += 1

        for line_number, (sku, quantity, unit_price, item_discount) in enumerate(lines, start=1):
            conn.execute(
                "INSERT INTO order_items "
                "(order_id, line_number, sku, quantity, unit_price, item_discount_amount) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (order_id, line_number, sku, quantity, unit_price, item_discount),
            )
            changes["order_items new"] += 1

        # One stable event moves from authorized to confirmed/failed on later ticks.
        conn.execute(
            "INSERT INTO payments "
            "(order_id, source_event_id, attempt_number, payment_method, payment_status, amount) "
            "VALUES (%s, %s, 1, %s, 'authorized', %s)",
            (order_id, f"PAY-{order_id:08d}-A1", rng.choice(PAYMENT_METHODS), amount_due),
        )
        changes["payments authorized new"] += 1


def _request_refunds(
    conn: Connection, rng: random.Random, now: datetime, changes: Counter[str]
) -> None:
    """Create a few line-linked requests for recently delivered orders without a request."""
    candidates = conn.execute(
        "SELECT o.order_id FROM orders o WHERE o.order_status = 'delivered' "
        "AND o.updated_at >= %s - interval '30 days' "
        "AND NOT EXISTS (SELECT 1 FROM refunds r WHERE r.order_id = o.order_id) "
        "ORDER BY o.order_id",
        (now,),
    ).fetchall()
    if not candidates:
        return
    selected = rng.sample(candidates, min(MAX_NEW_REFUND_REQUESTS_PER_RUN, len(candidates)))
    for (order_id,) in selected:
        items = conn.execute(
            "SELECT order_item_id, quantity, unit_price, item_discount_amount "
            "FROM order_items WHERE order_id = %s ORDER BY line_number",
            (order_id,),
        ).fetchall()
        if not items:
            continue
        order_item_id, quantity, unit_price, item_discount = rng.choice(items)
        quantity_refunded = rng.randint(1, quantity)
        line_net = unit_price * quantity - item_discount
        refund_amount = (line_net * quantity_refunded / quantity).quantize(
            CENT, rounding=ROUND_HALF_UP
        )
        source_event_id = f"REF-{uuid4().hex.upper()}"
        refund_id = conn.execute(
            "INSERT INTO refunds (order_id, source_event_id, refund_status) "
            "VALUES (%s, %s, 'requested') RETURNING refund_id",
            (order_id, source_event_id),
        ).fetchone()[0]
        conn.execute(
            "INSERT INTO refund_items "
            "(refund_id, order_item_id, quantity_refunded, refund_amount) "
            "VALUES (%s, %s, %s, %s)",
            (refund_id, order_item_id, quantity_refunded, refund_amount),
        )
        changes["refund requests new"] += 1
