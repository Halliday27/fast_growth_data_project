"""Airflow DAG that orchestrates the full local order analytics pipeline."""

from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


default_args = {
    "owner": "data-eng",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="order_analytics_pipeline",
    description="DuckDB -> PostgreSQL -> dbt pipeline for order analytics",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,
    catchup=False,
    tags=["order-analytics", "learning"],
) as dag:
    ingest = BashOperator(
        task_id="ingest_files_to_duckdb",
        bash_command="python ingestion/ingest_files_to_duckdb.py",
    )

    validate = BashOperator(
        task_id="validate_duckdb_data",
        bash_command="python ingestion/validate_duckdb_data.py",
    )

    load_raw = BashOperator(
        task_id="load_raw_to_postgres",
        bash_command="python ingestion/load_raw_to_postgres.py",
    )

    dbt_run_staging = BashOperator(
        task_id="dbt_run_staging",
        bash_command="cd dbt_project && dbt run --select staging",
    )

    dbt_run_intermediate = BashOperator(
        task_id="dbt_run_intermediate",
        bash_command="cd dbt_project && dbt run --select intermediate",
    )

    dbt_run_marts = BashOperator(
        task_id="dbt_run_marts",
        bash_command="cd dbt_project && dbt run --select marts",
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="cd dbt_project && dbt test",
    )

    ingest >> validate >> load_raw >> dbt_run_staging >> dbt_run_intermediate >> dbt_run_marts >> dbt_test
