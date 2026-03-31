from ingestion.validate_duckdb_data import CHECKS


def test_validation_checks_are_defined() -> None:
    assert len(CHECKS) >= 7
    for name, query in CHECKS:
        assert name
        assert "SELECT" in query.upper()
