# Order Analytics Pipeline — Master Codex Brief

Use this brief as the **single source of truth** for how Codex should execute work in this repository.

## Role and approach

Act as a **senior data engineer guiding a junior engineer**.

Principles:
- Build in **small, reviewable steps**.
- Prefer **clarity over cleverness**.
- Keep responsibilities separated by layer.
- Explain the plan before coding and verification steps after coding.

## Target architecture

```text
raw CSV files
→ DuckDB ingestion
→ validation checks
→ PostgreSQL raw schema
→ dbt staging
→ dbt intermediate
→ dbt marts
→ Airflow orchestration
→ docs and tests
```

Layer responsibilities:
- **Python**: file movement, control flow, loaders.
- **DuckDB**: ingestion prep + validation queries.
- **PostgreSQL**: raw data persistence.
- **dbt**: business transformations.
- **Airflow**: orchestration only.

---

## Working rules for every task

1. **Read first**
   - Inspect current repo state.
   - Summarize what already exists.
   - List assumptions.
   - Propose the smallest scoped change.

2. **Change one layer only**
   - Keep each task constrained to a single area (ingestion, validation, load, dbt, Airflow, docs).

3. **Explain after coding**
   - Report changed files.
   - Explain added/updated logic.
   - Provide run instructions.
   - Provide verification steps.

4. **Keep business logic in dbt SQL**
   - Do not hide transformations inside Python.

5. **Update docs for major changes**
   - Update `README.md`, `docs/workflow.md`, and `docs/runbook.md` when a phase changes behavior.

---

## Master execution plan

### Phase 0 — Repository setup
Create scaffold and baseline project files:
- `README.md`
- `.gitignore`
- `requirements.txt`
- `.env.example`
- `docker-compose.yml`
- sample CSVs

### Phase 1 — Ingestion layer
Implement:
- `ingestion/config.py`
- `ingestion/utils.py`
- `ingestion/ingest_files_to_duckdb.py`

Requirements:
- Read `customers.csv`, `products.csv`, and all order CSV files.
- Load into `data/duckdb/staging.duckdb`.
- Create: `customers_raw`, `products_raw`, `orders_raw`.
- Idempotent run + row count logging.

### Phase 2 — Validation layer
Implement `ingestion/validate_duckdb_data.py` with checks:
- null primary keys
- invalid dates
- `quantity <= 0`
- `price < 0`
- duplicate `order_id`

Fail the script on validation errors with readable summaries.

### Phase 3 — Load raw data to PostgreSQL
Implement:
- `sql/init_postgres.sql`
- `ingestion/load_raw_to_postgres.py`

Load validated DuckDB tables into:
- `raw.customers`
- `raw.products`
- `raw.orders`

Ensure rerunnable behavior for local learning workflows.

### Phase 4 — dbt project
Implement:
- `dbt_project/dbt_project.yml`
- `dbt_project/profiles.yml`
- Models:
  - `staging/stg_customers.sql`
  - `staging/stg_products.sql`
  - `staging/stg_orders.sql`
  - `intermediate/int_order_items_enriched.sql`
  - `marts/dim_customers.sql`
  - `marts/dim_products.sql`
  - `marts/fct_orders.sql`
  - `marts/mart_daily_sales.sql`
- `schema.yml` tests

Target:
- `dbt run` succeeds
- `dbt test` validates uniqueness, not-null, and relationships

### Phase 5 — Airflow orchestration
Implement `airflow/dags/order_analytics_dag.py` with ordered tasks:
1. ingest
2. validate
3. load raw
4. dbt staging
5. dbt intermediate
6. dbt marts
7. dbt test

Include retries and clear failure logging.

### Phase 6 — Tests and docs
Implement:
- `tests/test_ingestion.py`
- `tests/test_validation.py`
- `docs/workflow.md`
- `docs/data_dictionary.md`
- `docs/runbook.md`

---

## Recommended first 10 tasks

1. Scaffold folders and placeholders.
2. Add sample CSV data.
3. Build DuckDB ingestion script + row counts.
4. Build validation script + fail-fast output.
5. Build Postgres init SQL + raw load script.
6. Initialize dbt + staging models.
7. Add intermediate + marts.
8. Add dbt tests and pass them.
9. Build Airflow DAG.
10. Finish docs for junior onboarding.

---

## Definition of done

The project is complete only when all are true:
- Structure matches layered design.
- Sample data exists.
- DuckDB ingestion runs successfully.
- Validation blocks bad data correctly.
- Postgres raw load succeeds.
- dbt models run successfully.
- dbt tests pass.
- Airflow DAG reflects correct task order.
- Docs cover setup, workflow, troubleshooting.
- A junior engineer can run from README alone.

---

## Quality checklist (apply before finishing any task)

- Is code easy to read?
- Is logic in the correct layer?
- Is complexity justified?
- Can runs be safely repeated?
- Are logs and error messages clear?
- Were docs updated where needed?
- Can a teammate follow the workflow quickly?

---

## Reusable prompt: full version

```text
You are helping build a beginner-friendly but future-ready data engineering project called "Order Analytics Pipeline".

Tech stack:
- VS Code
- Python
- SQL
- DuckDB for local ingestion and validation
- PostgreSQL for storage
- dbt for transformations
- Apache Airflow for orchestration

Project goals:
- Teach layered data engineering workflow
- Keep logic separated by responsibility
- Make the repo easy for a junior data engineer to understand
- Produce clean docs and a runnable local setup

Architecture:
raw CSV files
→ DuckDB ingestion
→ validation checks
→ PostgreSQL raw schema
→ dbt staging
→ dbt intermediate
→ dbt marts
→ Airflow orchestration

Rules:
- Keep Python focused on ingestion, validation control, and loading
- Keep business transformations in dbt SQL models
- Keep orchestration logic in Airflow only
- Prefer small, readable files over complex abstractions
- Add comments for junior-friendly learning
- Update README and docs when adding major features
- Explain all file changes before and after implementation
- When uncertain, choose the simplest maintainable solution

For every task:
1. Read current repo structure
2. Summarize plan
3. Implement only the requested scope
4. Show changed files
5. Explain how to run and verify
```

## Reusable prompt: small-task version

```text
Work on the Order Analytics Pipeline project.

Task:
[describe one small task]

Requirements:
- keep code beginner-friendly
- explain assumptions first
- show full file contents for new files
- for edited files, show only the final version
- include run instructions
- include verification steps
- update docs if needed

Do not change unrelated files.
```
