# Healthcare Operations & Patient Journey Intelligence Platform

Modular Python ETL pipeline and Data Quality (DQ) framework for the CarePoint Multi-Specialty Hospital Network dataset.

## Structure
- `data/raw/` — Initial 10 CSV files (raw batch)
- `data/incident_batches/` — 5 incident batch CSVs (run separately after initial load)
- `src/etl/` — Extract, transform, load, and incident replay/upsert modules
- `src/dq/` — Data quality checks and quarantine routing
- `tests/` — Unit tests for DQ rules and transformations
