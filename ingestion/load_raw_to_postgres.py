"""Load validated DuckDB raw tables into PostgreSQL raw schema.

Usage:
    python ingestion/load_raw_to_postgres.py
"""

from __future__ import annotations

import io
import logging
from pathlib import Path
import sys

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import duckdb
import psycopg2
from psycopg2 import sql

from ingestion.config import load_settings 

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


def _ensure_database_exists() -> None:
    settings = load_settings()
    try:
        conn = psycopg2.connect(
            host=settings.postgres_host,
            port=settings.postgres_port,
            user=settings.postgres_user,
            password=settings.postgres_password,
            dbname="postgres",
        )
        try:
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s",
                    (settings.postgres_db,),
                )
                exists = cur.fetchone() is not None
                if not exists:
                    cur.execute(
                        sql.SQL("CREATE DATABASE {}").format(
                            sql.Identifier(settings.postgres_db)
                        )
                    )
                    logger.info(f"Created PostgreSQL database: {settings.postgres_db}")
        finally:
            conn.close()
    except Exception as e:
        logger.error(f"Failed to ensure database exists: {e}")
        sys.exit(1)


def _copy_dataframe_to_table(
    cur: psycopg2.extensions.cursor,
    schema_name: str,
    table_name: str,
    dataframe,
) -> None:
    table_identifier = sql.SQL("{}.{}").format(
        sql.Identifier(schema_name),
        sql.Identifier(table_name),
    )
    cur.execute(sql.SQL("TRUNCATE TABLE {}").format(table_identifier))

    if dataframe.empty:
        return

    column_list = sql.SQL(", ").join(sql.Identifier(column) for column in dataframe.columns)

    buffer = io.StringIO()
    dataframe.to_csv(buffer, index=False, header=False, na_rep="\\N")
    buffer.seek(0)

    copy_statement = sql.SQL(
        "COPY {} ({}) FROM STDIN WITH (FORMAT CSV, NULL '\\N')"
    ).format(table_identifier, column_list)
    cur.copy_expert(copy_statement.as_string(cur), buffer)


def main() -> None:
    settings = load_settings()
    
    logger.info("Ensuring PostgreSQL database exists...")
    _ensure_database_exists()

    try:
        with duckdb.connect(str(settings.duckdb_path)) as con:
            logger.info("Fetching data from DuckDB...")
            customers_df = con.execute("SELECT * FROM customers_raw").fetchdf()
            products_df = con.execute("SELECT * FROM products_raw").fetchdf()
            orders_df = con.execute("SELECT * FROM orders_raw").fetchdf()

        pg_conn = psycopg2.connect(
            host=settings.postgres_host,
            port=settings.postgres_port,
            user=settings.postgres_user,
            password=settings.postgres_password,
            dbname=settings.postgres_db,
        )
        try:
            logger.info("Initializing PostgreSQL tables...")
            with pg_conn.cursor() as cur:
                cur.execute("CREATE SCHEMA IF NOT EXISTS raw")

                init_sql_path = settings.project_root / "sql" / "init_postgres.sql"
                cur.execute(init_sql_path.read_text(encoding="utf-8"))

                logger.info("Loading tables into PostgreSQL...")
                _copy_dataframe_to_table(cur, "raw", "customers", customers_df)
                _copy_dataframe_to_table(cur, "raw", "products", products_df)
                _copy_dataframe_to_table(cur, "raw", "orders", orders_df)

            pg_conn.commit()
            
            logger.info("Loaded raw tables into PostgreSQL schema raw")
            logger.info(f"- raw.customers: {len(customers_df)} rows")
            logger.info(f"- raw.products:  {len(products_df)} rows")
            logger.info(f"- raw.orders:    {len(orders_df)} rows")

        finally:
            pg_conn.close()

    except Exception as e:
        logger.error(f"Failed to load data to PostgreSQL: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
