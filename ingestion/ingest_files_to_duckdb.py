"""Load raw CSV files into DuckDB staging tables.

Usage:
    python ingestion/ingest_files_to_duckdb.py
"""

from __future__ import annotations

from pathlib import Path

import duckdb

from ingestion.config import load_settings
from ingestion.utils import ensure_parent_dir, table_row_count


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
    orders_files = _glob_order_files(settings.orders_dir)

    if not customers_path.exists() or not products_path.exists():
        raise FileNotFoundError("Expected customers.csv and products.csv in data/raw")

    with duckdb.connect(str(settings.duckdb_path)) as con:
        # Idempotent loads: always rebuild tables from raw files.
        con.execute("DROP TABLE IF EXISTS customers_raw")
        con.execute("DROP TABLE IF EXISTS products_raw")
        con.execute("DROP TABLE IF EXISTS orders_raw")

        con.execute(
            """
            CREATE TABLE customers_raw AS
            SELECT * FROM read_csv_auto(?, header = true)
            """,
            [str(customers_path)],
        )

        con.execute(
            """
            CREATE TABLE products_raw AS
            SELECT * FROM read_csv_auto(?, header = true)
            """,
            [str(products_path)],
        )

        order_files_sql = "[" + ", ".join(f"'{f}'" for f in orders_files) + "]"
        con.execute(
            f"""
            CREATE TABLE orders_raw AS
            SELECT * FROM read_csv_auto({order_files_sql}, header = true)
            """
        )

        print("DuckDB ingestion complete:")
        print(f"- customers_raw: {table_row_count(con, 'customers_raw')} rows")
        print(f"- products_raw:  {table_row_count(con, 'products_raw')} rows")
        print(f"- orders_raw:    {table_row_count(con, 'orders_raw')} rows")
        print(f"DuckDB file: {settings.duckdb_path}")


if __name__ == "__main__":
    main()
