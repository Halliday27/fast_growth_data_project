"""Load raw CSV files into DuckDB staging tables.

Usage:
    python ingestion/ingest_files_to_duckdb.py
"""

from __future__ import annotations

import logging
from pathlib import Path
import sys

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import duckdb

from ingestion.config import load_settings
from ingestion.utils import ensure_parent_dir, table_row_count 

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


def _glob_order_files(orders_dir: Path) -> list[str]:
    files = sorted(str(path) for path in orders_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"No order CSV files found under {orders_dir}")
    return files


def main() -> None:
    settings = load_settings()
    ensure_parent_dir(settings.duckdb_path)

    customers_path = settings.raw_dir / "customers.csv"
    products_path = settings.raw_dir / "products.csv"
    
    try:
        orders_files = _glob_order_files(settings.orders_dir)
    except FileNotFoundError as e:
        logger.error(e)
        sys.exit(1)

    if not customers_path.exists() or not products_path.exists():
        logger.error("Expected customers.csv and products.csv in data/raw")
        sys.exit(1)

    try:
        with duckdb.connect(str(settings.duckdb_path)) as con:
            # Idempotent loads: always rebuild tables from raw files.
            logger.info("Dropping existing tables...")
            con.execute("DROP TABLE IF EXISTS customers_raw")
            con.execute("DROP TABLE IF EXISTS products_raw")
            con.execute("DROP TABLE IF EXISTS orders_raw")

            logger.info("Ingesting customers...")
            con.execute(
                """
                CREATE TABLE customers_raw AS
                SELECT * FROM read_csv_auto(?, header = true)
                """,
                [str(customers_path)],
            )

            logger.info("Ingesting products...")
            con.execute(
                """
                CREATE TABLE products_raw AS
                SELECT * FROM read_csv_auto(?, header = true)
                """,
                [str(products_path)],
            )

            logger.info("Ingesting orders...")
            order_files_sql = "[" + ", ".join(f"'{f}'" for f in orders_files) + "]"
            con.execute(
                f"""
                CREATE TABLE orders_raw AS
                SELECT * FROM read_csv_auto({order_files_sql}, header = true)
                """
            )

            logger.info("DuckDB ingestion complete:")
            logger.info(f"- customers_raw: {table_row_count(con, 'customers_raw')} rows")
            logger.info(f"- products_raw:  {table_row_count(con, 'products_raw')} rows")
            logger.info(f"- orders_raw:    {table_row_count(con, 'orders_raw')} rows")
            logger.info(f"DuckDB file: {settings.duckdb_path}")

    except Exception as e:
        logger.error(f"Failed to ingest data into DuckDB: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
