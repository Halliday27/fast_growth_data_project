# Runbook

## Common run sequence

```bash
python ingestion/ingest_files_to_duckdb.py
python ingestion/validate_duckdb_data.py
python ingestion/load_raw_to_postgres.py
cd dbt_project && DBT_PROFILES_DIR=. dbt run && DBT_PROFILES_DIR=. dbt test
```

## Troubleshooting

### Validation fails
- Read the failing check output from `validate_duckdb_data.py`.
- Fix source CSV values in `data/raw/`.
- Re-run ingestion and validation.

### PostgreSQL connection error
- Confirm Docker container is running: `docker compose ps`.
- Verify `.env` connection values.

### dbt cannot find profile
- Run dbt commands from `dbt_project/`.
- Set `DBT_PROFILES_DIR=.` to use local `profiles.yml`.

### Airflow task fails
- Run each script manually to isolate where failure begins.
- Confirm Python dependencies are installed in Airflow runtime.
