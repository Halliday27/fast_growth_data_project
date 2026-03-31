"""Validate staged DuckDB tables and fail fast on data quality issues.

Usage:
    python ingestion/validate_duckdb_data.py
"""

from __future__ import annotations

import logging
from pathlib import Path
import sys

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from ingestion.config import load_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)

CHECKS: list[tuple[str, str]] = [
    (
        "customers_raw.customer_id should not be null",
        "SELECT COUNT(*) FROM customers_raw WHERE customer_id IS NULL",
    ),
    (
        "products_raw.product_id should not be null",
        "SELECT COUNT(*) FROM products_raw WHERE product_id IS NULL",
    ),
    (
        "orders_raw.order_id should not be null",
        "SELECT COUNT(*) FROM orders_raw WHERE order_id IS NULL",
    ),
    (
        "orders_raw.order_id should be unique",
        """
        SELECT COUNT(*)
        FROM (
            SELECT order_id
            FROM orders_raw
            GROUP BY order_id
            HAVING COUNT(*) > 1
        ) duplicates
        """,
    ),
    (
        "orders_raw.quantity should be > 0",
        "SELECT COUNT(*) FROM orders_raw WHERE quantity <= 0",
    ),
    (
        "orders_raw.unit_price should be >= 0",
        "SELECT COUNT(*) FROM orders_raw WHERE unit_price < 0",
    ),
    (
        "orders_raw.order_date should be a valid date",
        "SELECT COUNT(*) FROM orders_raw WHERE try_cast(order_date AS DATE) IS NULL",
    ),
]


def main() -> None:
    settings = load_settings()
    failures: list[tuple[str, int]] = []

    import duckdb

    try:
        with duckdb.connect(str(settings.duckdb_path)) as con:
            for check_name, query in CHECKS:
                issue_count = con.execute(query).fetchone()[0]
                status = "PASS" if issue_count == 0 else "FAIL"
                
                if status == "PASS":
                     logger.info(f"[{status}] {check_name}: {issue_count} issue(s)")
                else:
                     logger.warning(f"[{status}] {check_name}: {issue_count} issue(s)")
                
                if issue_count > 0:
                    failures.append((check_name, issue_count))

        logger.info("\nValidation summary")
        logger.info("------------------")
        logger.info(f"Total checks: {len(CHECKS)}")
        logger.info(f"Failed checks: {len(failures)}")

        if failures:
            logger.error("\nData validation failed. Blocking downstream load.")
            for name, count in failures:
                logger.error(f"- {name}: {count}")
            sys.exit(1)

        logger.info("All checks passed. Safe to proceed.")

    except Exception as e:
        logger.error(f"Failed to validate data in DuckDB: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
