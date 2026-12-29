"""PostgreSQL connections and deterministic bulk loading helpers."""

from __future__ import annotations

import os
import psycopg
from psycopg import sql

from data_generator.records import SourceRows

SOURCE_DATABASES = ("ecommerce", "crm", "erp")


def connect(database: str) -> psycopg.Connection:
    """Connect as the source writer; uv supplies credentials from the ignored .env."""
    password = os.environ.get("GENERATOR_PASSWORD")
    if not password:
        raise RuntimeError("GENERATOR_PASSWORD is not set; run through make or uv run --env-file .env")
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=database,
        user="commerce_generator",
        password=password,
        application_name="commerce_data_generator",
    )


def load_source(source: SourceRows) -> dict[str, int]:
    """Replace one source database's contents in a transaction.

    Identities are inserted explicitly for deterministic foreign keys, then their
    sequences are advanced so a later manual insert does not collide with the seed.
    """
    with connect(source.database) as conn:
        if source.tables:
            identifiers = sql.SQL(", ").join(sql.Identifier(table.name) for table in source.tables)
            conn.execute(sql.SQL("TRUNCATE {} RESTART IDENTITY CASCADE").format(identifiers))
        loaded: dict[str, int] = {}
        for table in source.tables:
            if table.rows:
                query = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
                    sql.Identifier(table.name),
                    sql.SQL(", ").join(map(sql.Identifier, table.columns)),
                    sql.SQL(", ").join(sql.Placeholder() for _ in table.columns),
                )
                # Psycopg batches parameter sets on a cursor; Connection has no executemany().
                with conn.cursor() as cursor:
                    cursor.executemany(query, table.rows)
                loaded[table.name] = len(table.rows)
                _sync_identity(conn, table.name, table.columns[0])
            else:
                loaded[table.name] = 0
    return loaded


def _sync_identity(conn: psycopg.Connection, table: str, first_column: str) -> None:
    """Keep identity sequences ahead of explicitly assigned deterministic IDs."""
    # Text primary keys, such as crm.customers, have no identity sequence to advance.
    sequence = conn.execute(
        "SELECT pg_get_serial_sequence(%s, %s)", (table, first_column)
    ).fetchone()[0]
    if sequence is None:
        return
    query = sql.SQL("SELECT setval(%s::regclass, COALESCE(MAX({}), 0) + 1, false) FROM {}").format(
        sql.Identifier(first_column), sql.Identifier(table)
    )
    conn.execute(query, (sequence,))


def table_counts(database: str) -> list[tuple[str, int]]:
    with connect(database) as conn:
        names = conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename"
        ).fetchall()
        return [
            (
                name,
                conn.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier(name))).fetchone()[0],
            )
            for (name,) in names
        ]


