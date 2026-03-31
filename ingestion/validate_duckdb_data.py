"""Validate staged DuckDB tables and fail fast on data quality issues.

Usage:
    python ingestion/validate_duckdb_data.py
"""

from __future__ import annotations

import sys


from ingestion.config import load_settings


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

    with duckdb.connect(str(settings.duckdb_path)) as con:
        for check_name, query in CHECKS:
            issue_count = con.execute(query).fetchone()[0]
            status = "PASS" if issue_count == 0 else "FAIL"
            print(f"[{status}] {check_name}: {issue_count} issue(s)")
            if issue_count > 0:
                failures.append((check_name, issue_count))

    print("\nValidation summary")
    print("------------------")
    print(f"Total checks: {len(CHECKS)}")
    print(f"Failed checks: {len(failures)}")

    if failures:
        print("\nData validation failed. Blocking downstream load.")
        for name, count in failures:
            print(f"- {name}: {count}")
        sys.exit(1)

    print("All checks passed. Safe to proceed.")


if __name__ == "__main__":
    main()
