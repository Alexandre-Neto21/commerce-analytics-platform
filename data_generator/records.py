"""Small typed containers for rows destined for source tables."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class TableRows:
    # Column order mirrors the INSERT target in the matching PostgreSQL table.
    name: str
    columns: tuple[str, ...]
    rows: list[tuple[Any, ...]] = field(default_factory=list)


@dataclass
class SourceRows:
    # One SourceRows value maps to one database, never to a cross-db transaction.
    database: str
    tables: list[TableRows]

    def table(self, name: str) -> TableRows:
        return next(table for table in self.tables if table.name == name)


@dataclass
class ReferenceData:
    ecommerce_customers: TableRows
    crm: SourceRows
    erp: SourceRows
    product_skus: tuple[str, ...]
