"""Small helper functions shared by ingestion scripts."""

from __future__ import annotations

from typing import TYPE_CHECKING
from pathlib import Path

if TYPE_CHECKING:
    import duckdb


def ensure_parent_dir(path: Path) -> None:
    """Create parent directory for a file path if it does not exist."""
    path.parent.mkdir(parents=True, exist_ok=True)


def table_row_count(con: duckdb.DuckDBPyConnection, table_name: str) -> int:
    """Return row count for a table in DuckDB."""
    return con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
