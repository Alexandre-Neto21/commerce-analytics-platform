"""Command-line entry points for local source generation and inspection."""

from __future__ import annotations

import argparse
import logging

from data_generator import db, seed, simulate, validate
from data_generator.config import GeneratorConfig


def main(argv: list[str] | None = None) -> int:
    # Keep destructive reseeding explicit as a subcommand instead of doing work on import.
    parser = argparse.ArgumentParser(description="Synthetic operational data for CommerceCo")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("seed", help="replace source rows with a reproducible synthetic dataset")
    simulate_parser = commands.add_parser(
        "simulate", help="add source activity and advance lifecycle states across all databases"
    )
    simulate_parser.add_argument(
        "--orders", type=int, default=simulate.ORDERS_PER_RUN,
        help=f"new e-commerce orders (default: {simulate.ORDERS_PER_RUN})",
    )
    simulate_parser.add_argument(
        "--crm-customers", type=int, default=simulate.CRM_CUSTOMERS_PER_RUN,
        help=f"new CRM-only customers (default: {simulate.CRM_CUSTOMERS_PER_RUN})",
    )
    simulate_parser.add_argument(
        "--crm-updates", type=int, default=simulate.CRM_PROFILES_PER_RUN,
        help=f"existing CRM profiles to update (default: {simulate.CRM_PROFILES_PER_RUN})",
    )
    simulate_parser.add_argument(
        "--products-repriced", type=int, default=simulate.PRODUCTS_REPRICED_PER_RUN,
        help=f"ERP products to reprice (default: {simulate.PRODUCTS_REPRICED_PER_RUN})",
    )
    simulate_parser.add_argument(
        "--products-discontinued", type=int, default=simulate.PRODUCTS_DISCONTINUED_PER_RUN,
        help=f"ERP products to discontinue (default: {simulate.PRODUCTS_DISCONTINUED_PER_RUN})",
    )
    simulate_parser.add_argument("--seed", type=int, help="fix random choices for this run")
    commands.add_parser("stats", help="show row counts for all source tables")
    commands.add_parser("check", help="check source keys and cross-database references")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    if args.command == "seed":
        seed.run(GeneratorConfig.from_env())
    elif args.command == "simulate":
        simulate.run(
            orders=args.orders,
            crm_customers=args.crm_customers,
            crm_updates=args.crm_updates,
            products_repriced=args.products_repriced,
            products_discontinued=args.products_discontinued,
            seed=args.seed,
        )
    elif args.command == "stats":
        # Each source is queried separately because they are independent databases.
        for database in db.SOURCE_DATABASES:
            print(f"\n{database}")
            for table, count in db.table_counts(database):
                print(f"  {table:<22} {count:>8,}")
    elif args.command == "check":
        return 0 if validate.run() else 1
    return 0
