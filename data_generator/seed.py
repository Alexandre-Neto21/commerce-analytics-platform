"""Build and load a repeatable, small historical dataset."""

from __future__ import annotations

import logging

from data_generator import db, orders, reference
from data_generator.config import GeneratorConfig

log = logging.getLogger(__name__)


def run(cfg: GeneratorConfig) -> None:
    """Replace rows in each source database using the requested seed/config."""
    refs = reference.generate(cfg)
    ecommerce = orders.generate(cfg, refs)
    log.info(
        "Generating seed=%s anchor=%s customers=%s products=%s orders=%s",
        cfg.seed,
        cfg.anchor_date.isoformat(),
        cfg.customers,
        cfg.products,
        cfg.orders,
    )
    # Each database load is transactional. PostgreSQL does not provide one
    # transaction across these independent source databases; rerunning seed
    # after a partial failure safely rebuilds each source.
    for source in (refs.erp, refs.crm, ecommerce):
        counts = db.load_source(source)
        for table, count in counts.items():
            log.info("Loaded %s.%s: %s rows", source.database, table, count)
