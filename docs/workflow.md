# Workflow

## Layered flow

1. **Raw files** arrive in `data/raw/`.
2. **DuckDB ingestion** consolidates them into `customers_raw`, `products_raw`, and `orders_raw`.
3. **Validation** enforces quality gates.
4. **PostgreSQL load** stores validated raw records in `raw.*` tables.
5. **dbt staging** standardizes column types and names.
6. **dbt intermediate** enriches order items with dimensions.
7. **dbt marts** produces dimensional and fact outputs for analytics.
8. **Airflow DAG** orchestrates all tasks in dependency order.
