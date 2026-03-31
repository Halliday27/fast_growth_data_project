"""Central configuration for local ingestion and loading scripts."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    project_root: Path
    raw_dir: Path
    orders_dir: Path
    duckdb_path: Path
    postgres_host: str
    postgres_port: int
    postgres_db: str
    postgres_user: str
    postgres_password: str


def load_settings() -> Settings:
    project_root = Path(__file__).resolve().parents[1]
    duckdb_path = Path(os.getenv("DUCKDB_PATH", "data/duckdb/staging.duckdb"))
    if not duckdb_path.is_absolute():
        duckdb_path = project_root / duckdb_path

    raw_dir = project_root / "data" / "raw"
    return Settings(
        project_root=project_root,
        raw_dir=raw_dir,
        orders_dir=raw_dir / "orders",
        duckdb_path=duckdb_path,
        postgres_host=os.getenv("POSTGRES_HOST", "localhost"),
        postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
        postgres_db=os.getenv("POSTGRES_DB", "order_analytics"),
        postgres_user=os.getenv("POSTGRES_USER", "order_user"),
        postgres_password=os.getenv("POSTGRES_PASSWORD", "order_password"),
    )
