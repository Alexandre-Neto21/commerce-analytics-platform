"""Generate order, payment, and line-linked refund events."""

from __future__ import annotations

import random
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP

from data_generator.config import GeneratorConfig
from data_generator.records import ReferenceData, SourceRows, TableRows

UTC = timezone.utc
CENT = Decimal("0.01")
PAYMENT_METHODS = ("card", "bank_transfer", "wallet")


def generate(cfg: GeneratorConfig, reference: ReferenceData) -> SourceRows:
    """Generate line-level orders and distinct payment/refund event records."""
    rng = random.Random(f"{cfg.seed}:orders")
    customers = reference.ecommerce_customers.rows
    skus = reference.product_skus
    orders = TableRows(
        "orders",
        ("order_id", "order_number", "customer_id", "guest_email", "order_status", "order_ts", "coupon_code", "order_discount_amount", "shipping_amount", "cancelled_at", "created_at", "updated_at"),
    )
    items = TableRows(
        "order_items",
        ("order_item_id", "order_id", "line_number", "sku", "quantity", "unit_price", "item_discount_amount", "created_at", "updated_at"),
    )
    payments = TableRows(
        "payments",
        ("payment_id", "order_id", "source_event_id", "attempt_number", "payment_method", "payment_status", "amount", "confirmed_at", "created_at", "updated_at"),
    )
    refunds = TableRows(
        "refunds",
        ("refund_id", "order_id", "source_event_id", "refund_status", "confirmed_at", "created_at", "updated_at"),
    )
    refund_items = TableRows(
        "refund_items",
        ("refund_item_id", "refund_id", "order_item_id", "quantity_refunded", "refund_amount", "created_at", "updated_at"),
    )

    first_day = cfg.anchor_date - timedelta(days=364)
    # Include the anchor date while keeping every generated event at or before it.
    for order_id in range(1, cfg.orders + 1):
        order_day = first_day + timedelta(days=rng.randrange(365))
        order_ts = datetime.combine(order_day, time(hour=rng.randrange(8, 20), minute=rng.randrange(60)), UTC)
        status = rng.choices(
            ("delivered", "shipped", "paid", "pending_payment", "cancelled"),
            weights=(65, 12, 8, 7, 8),
            k=1,
        )[0]
        customer_id = rng.choice(customers)[0]
        item_count = rng.choices((1, 2, 3, 4), weights=(45, 32, 16, 7), k=1)[0]
        line_data: list[tuple[int, Decimal, int]] = []
        subtotal = Decimal("0.00")
        for line_number in range(1, item_count + 1):
            order_item_id = len(items.rows) + 1
            quantity = rng.choices((1, 2, 3), weights=(78, 18, 4), k=1)[0]
            unit_price = Decimal(rng.randrange(500, 25_000)) / Decimal(100)
            item_discount = (unit_price * quantity * Decimal(rng.choice((0, 0, 0, 5, 10))) / 100).quantize(CENT, rounding=ROUND_HALF_UP)
            line_net = max(Decimal("0.00"), unit_price * quantity - item_discount)
            created = order_ts
            items.rows.append((order_item_id, order_id, line_number, rng.choice(skus), quantity, unit_price, item_discount, created, created))
            line_data.append((order_item_id, line_net, quantity))
            subtotal += line_net
        order_discount = (subtotal * Decimal("0.05")).quantize(CENT, rounding=ROUND_HALF_UP) if rng.random() < 0.15 else Decimal("0.00")
        # The order discount stays on orders; dbt will allocate it per the metric contract.
        total = subtotal - order_discount
        cancelled_at = order_ts + timedelta(hours=4) if status == "cancelled" else None
        orders.rows.append(
            (order_id, f"ORD-{order_id:08d}", customer_id, None, status, order_ts, "WELCOME5" if order_discount else None, order_discount, Decimal("0.00"), cancelled_at, order_ts, order_ts)
        )

        paid = status in ("delivered", "shipped", "paid") or (status == "cancelled" and rng.random() < 0.35)
        attempt = 1
        if paid and rng.random() < 0.15:
            # A failed attempt gets its own stable source event ID; a later success is a new event.
            payments.rows.append((len(payments.rows) + 1, order_id, f"PAY-{order_id:08d}-A1", attempt, rng.choice(PAYMENT_METHODS), "failed", max(total, CENT), None, order_ts, order_ts))
            attempt += 1
        if paid:
            confirmed_at = order_ts + timedelta(minutes=rng.randrange(2, 180))
            # Multiple confirmed events are partial payments whose amounts add back to this order.
            payment_count = 2 if total >= Decimal("0.02") and rng.random() < 0.2 else 1
            first_payment = (total / payment_count).quantize(CENT, rounding=ROUND_HALF_UP) if payment_count == 2 else total
            amounts = [first_payment, total - first_payment] if payment_count == 2 else [total]
            for amount in amounts:
                payments.rows.append((len(payments.rows) + 1, order_id, f"PAY-{order_id:08d}-A{attempt}", attempt, rng.choice(PAYMENT_METHODS), "confirmed", amount, confirmed_at, order_ts, confirmed_at))
                attempt += 1
        elif status == "pending_payment" or status == "cancelled":
            payments.rows.append((len(payments.rows) + 1, order_id, f"PAY-{order_id:08d}-A1", 1, rng.choice(PAYMENT_METHODS), "failed", max(total, CENT), None, order_ts, order_ts))

        refund_base = cancelled_at or order_ts
        confirmed_refund_at = _event_time_before_anchor(rng, refund_base, cfg)
        if paid and line_data and confirmed_refund_at and (status == "cancelled" or rng.random() < 0.10):
            # Refund item links are explicit; the generator never infers a line from order totals.
            refund_id = len(refunds.rows) + 1
            refund_item_id, line_net, quantity = rng.choice(line_data)
            amount = line_net if status == "cancelled" else (line_net * Decimal("0.5")).quantize(CENT, rounding=ROUND_HALF_UP)
            refunds.rows.append((refund_id, order_id, f"REF-{order_id:08d}-01", "confirmed", confirmed_refund_at, confirmed_refund_at, confirmed_refund_at))
            refund_items.rows.append((len(refund_items.rows) + 1, refund_id, refund_item_id, quantity, amount, confirmed_refund_at, confirmed_refund_at))
        elif status == "delivered" and rng.random() < 0.04:
            requested_at = _event_time_before_anchor(rng, order_ts, cfg, max_days=60)
            if requested_at is None:
                continue
            refunds.rows.append((len(refunds.rows) + 1, order_id, f"REF-{order_id:08d}-01", "requested", None, requested_at, requested_at))

    return SourceRows("ecommerce", [
        reference.ecommerce_customers,
        orders,
        items,
        payments,
        refunds,
        refund_items,
    ])


def _event_time_before_anchor(
    rng: random.Random,
    base: datetime,
    cfg: GeneratorConfig,
    max_days: int = 24,
) -> datetime | None:
    """Choose a later event timestamp before the configured history boundary.

    A recent order may have no room for a later event; in that case return None
    instead of generating data beyond the anchor date.
    """
    exclusive_end = datetime.combine(cfg.anchor_date + timedelta(days=1), time.min, UTC)
    remaining_seconds = int((exclusive_end - base).total_seconds()) - 1
    if remaining_seconds < 60 * 60:
        return None
    upper_seconds = min(remaining_seconds, max_days * 24 * 60 * 60)
    return base + timedelta(seconds=rng.randrange(60 * 60, upper_seconds + 1))
