"""Load validated DuckDB raw tables into PostgreSQL raw schema.

Usage:
    python ingestion/load_raw_to_postgres.py
"""

from __future__ import annotations

import duckdb
from sqlalchemy import create_engine, text

from ingestion.config import load_settings


def _postgres_url() -> str:
    settings = load_settings()
    return (
        f"postgresql+psycopg2://{settings.postgres_user}:{settings.postgres_password}"
        f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
    )


def main() -> None:
    settings = load_settings()

    with duckdb.connect(str(settings.duckdb_path)) as con:
        customers_df = con.execute("SELECT * FROM customers_raw").fetchdf()
        products_df = con.execute("SELECT * FROM products_raw").fetchdf()
        orders_df = con.execute("SELECT * FROM orders_raw").fetchdf()

    engine = create_engine(_postgres_url())

    with engine.begin() as connection:
        connection.execute(text("CREATE SCHEMA IF NOT EXISTS raw"))

    customers_df.to_sql("customers", engine, schema="raw", if_exists="replace", index=False)
    products_df.to_sql("products", engine, schema="raw", if_exists="replace", index=False)
    orders_df.to_sql("orders", engine, schema="raw", if_exists="replace", index=False)

    print("Loaded raw tables into PostgreSQL schema raw")
    print(f"- raw.customers: {len(customers_df)} rows")
    print(f"- raw.products:  {len(products_df)} rows")
    print(f"- raw.orders:    {len(orders_df)} rows")


if __name__ == "__main__":
    main()
