from pathlib import Path

from ingestion.config import load_settings


def test_raw_data_files_exist() -> None:
    settings = load_settings()
    assert (settings.raw_dir / "customers.csv").exists()
    assert (settings.raw_dir / "products.csv").exists()
    assert any(Path(settings.orders_dir).glob("*.csv"))
