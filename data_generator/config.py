"""Configuration for deterministic local source data generation."""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class GeneratorConfig:
    # Defaults are intentionally small for a local first load; override via .env.
    seed: int = 42
    anchor_date: date = date(2025, 12, 31)
    customers: int = 50
    crm_linked_share: float = 0.7
    crm_leads: int = 10
    products: int = 30
    orders: int = 120

    @classmethod
    def from_env(cls) -> GeneratorConfig:
        """Read values injected by ``uv run --env-file`` and validate the ranges."""
        cfg = cls(
            seed=int(os.environ.get("GENERATOR_SEED", "42")),
            anchor_date=date.fromisoformat(os.environ.get("GENERATOR_ANCHOR_DATE", "2025-12-31")),
            customers=int(os.environ.get("GENERATOR_CUSTOMERS", "50")),
            crm_linked_share=float(os.environ.get("GENERATOR_CRM_LINKED_SHARE", "0.7")),
            crm_leads=int(os.environ.get("GENERATOR_CRM_LEADS", "10")),
            products=int(os.environ.get("GENERATOR_PRODUCTS", "30")),
            orders=int(os.environ.get("GENERATOR_ORDERS", "120")),
        )
        if min(cfg.customers, cfg.products, cfg.orders) < 1 or cfg.crm_leads < 0:
            raise ValueError("customers, products and orders must be positive; crm_leads cannot be negative")
        if not 0 <= cfg.crm_linked_share <= 1:
            raise ValueError("GENERATOR_CRM_LINKED_SHARE must be between 0 and 1")
        return cfg
