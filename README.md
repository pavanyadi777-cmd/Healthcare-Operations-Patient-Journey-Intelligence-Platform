# Healthcare Operations & Patient Journey Intelligence Platform

## 1. Project Overview

The **Healthcare Operations & Patient Journey Intelligence Platform** is a modular Python data engineering project designed to ingest, validate, cleanse, and reconcile operational healthcare data for the **CarePoint Multi-Specialty Hospital Network**.

The project focuses on building a reliable ETL pipeline and Data Quality (DQ) framework capable of handling patient registrations, appointments, visits, lab orders, prescriptions, pharmacy dispensing, admissions/discharges, billing, and payments across multiple source systems.

The solution demonstrates how structured modular Python engineering, quarantine-based data quality gates, and idempotent incident batch replay workflows transform intentionally dirty raw operational extracts into trusted, analytics-ready datasets.

## 2. Project Objectives

- Build a modular, maintainable Python ETL pipeline (`extract`, `transform`, `load`, `incidents`).
- Ingest the 10 initial CarePoint operational CSV datasets while keeping `incident_batches/` isolated from the initial load.
- Disambiguate identities across source systems using composite keys (`source_system` + `patient_id` / `appointment_id` / `visit_id`).
- Derive a clean `dim_doctor` dimension from distinct valid `(doctor_id, department_id)` pairs.
- Detect, quarantine, and audit exact duplicates, null/blank keys, cross-source ID collisions, unknown departments, and corrupt numeric amounts.
- Support post-load incident upserts, idempotent payment replay, and isolated failure/rollback testing.
- Maintain clean version control, automated unit tests (`pytest`), and structured run logs (`dq_summary.jsonl`).

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core modular ETL and DQ implementation |
| pandas | Data ingestion, validation, transformation, and upserts |
| PyYAML | Externalized pipeline keys, paths, and DQ rules (`config/pipeline.yaml`) |
| pytest | Automated unit testing for DQ rules and incident replay |
| Git and GitHub | Version control and team collaboration |
| CSV and JSONL | Source data format, cleaned outputs, and DQ audit logs |

## 4. Overall Architecture

The project follows a layered batch-processing and quarantine architecture.

**Raw Batch CSVs → Extract → Transform & DQ Gate → Load (Outputs) / Quarantine & Audit Log**

### Raw Layer (`data/raw/`)
- Stores the 10 initial CarePoint CSV datasets (`UTF-8`, blank cells representing missing values).
- Keeps raw inputs unchanged and strictly separate from post-load `incident_batches/`.

### Processing & DQ Layer (`src/etl/`, `src/dq/`)
- Reads raw CSVs with `dtype=str` to preserve identifier integrity and prevent silent type coercion.
- Removes exact duplicates, rejects null/blank primary keys, and flags cross-source patient ID collisions without auto-merging.
- Derives `dim_doctor` by validating `(doctor_id, department_id)` pairs against `department_master.csv`.
- Routes rejected and flagged records to `quarantine/` and records structured run metrics in `dq_summary.jsonl`.

### Incident Replay Layer (`data/incident_batches/`, `src/etl/incidents.py`)
- Runs separately **after** the initial batch completes.
- Handles late lab results, bill corrections, incremental patient city updates, idempotent payment replays, and isolated corrupt-bill failure testing.

### Output Layer (`outputs/`)
- Stores cleaned, deduplicated, and post-incident updated tables ready for downstream analytics and reporting.

## 5. Dataset Scope (Initial Raw Batch)

The initial raw batch consists of 10 operational CSV files (including deliberate data quality defects) spanning September–December 2026:

| Dataset | Raw Row Count |
|---|---:|
| `patient_master.csv` | 5,272 |
| `appointments.csv` | 8,530 |
| `visits.csv` | 6,500 |
| `lab_orders.csv` | 6,500 |
| `prescriptions.csv` | 7,444 |
| `pharmacy_dispensing.csv` | 7,037 |
| `bills.csv` | 6,515 |
| `payments.csv` | 6,863 |
| `admissions_discharge.csv` | 829 |
| `department_master.csv` | 9 |

## 6. Assigned Workstreams

| Workstream | Contribution |
|---|---|
| Modular Python ETL Pipeline | Built `extract.py`, `transform.py`, `load.py`, `incidents.py`, and CLI orchestrator `pipeline.py` configured via `config/pipeline.yaml` |
| Data Quality (DQ) Framework | Built reusable checks (`checks.py`) and quarantine/audit logging (`quarantine.py`) with `dq_summary.jsonl` |
| Incident Batch Handling | Implemented upsert-by-key logic, idempotent payment replay, and isolated non-numeric bill failure testing |
| Testing & Version Control | Added `pytest` unit tests (`tests/test_dq_rules.py`) and pushed structured commits to GitHub |

## 7. Incident Batch Workflows

All 5 incident batches are executed separately after `--mode initial`:

| Incident File | Processing Logic |
|---|---|
| `lab_orders_late_result.csv` | Upsert pending lab record by `lab_order_id` and `updated_at` |
| `bills_correction.csv` | Upsert revised bill by `bill_id` and `updated_at` (with balance recalculation support) |
| `patient_master_incremental.csv` | Update patient `city` using composite key `source_system + patient_id` and `updated_at` |
| `payments_replay.csv` | Replay previously delivered payment rows idempotently (duplicates quarantined, no double-counting) |
| `bills_failure_test.csv` | Isolated non-numeric amount test; corrupt rows quarantined without corrupting production outputs |

## 8. Data Quality and Validation

Implemented and targeted DQ validations include:

- Exact duplicate detection and removal (`WARN` quarantine).
- Null or blank primary/composite key rejection (`ERROR` quarantine).
- Cross-source `patient_id` collision detection without automatic merging (`WARN` quarantine).
- Unknown `department_id` validation against `department_master.csv`.
- Non-numeric amount detection and quarantine during failure testing (`ERROR` quarantine).
- Idempotent `transaction_ref` deduplication during payment replay (`WARN` quarantine).
- Structured JSONL audit logging (`quarantine/dq_summary.jsonl`) with UTC timestamps, rule names, severities, and row counts.

## 9. Repository Structure

```text
Healthcare-Operations-Patient-Journey-Intelligence-Platform/
│
├── .gitignore
├── README.md
├── requirements.txt
├── config/
│   └── pipeline.yaml
├── data/
│   ├── raw/                  # Initial 10 CSV files (gitignored)
│   └── incident_batches/     # 5 incident batch CSVs (gitignored)
├── docs/
├── outputs/                  # Cleaned tables generated by pipeline (gitignored)
├── quarantine/               # Rejected rows & dq_summary.jsonl (gitignored)
├── src/
│   ├── __init__.py
│   ├── pipeline.py
│   ├── dq/
│   │   ├── __init__.py
│   │   ├── checks.py
│   │   └── quarantine.py
│   └── etl/
│       ├── __init__.py
│       ├── extract.py
│       ├── transform.py
│       ├── load.py
│       └── incidents.py
└── tests/
    └── test_dq_rules.py
