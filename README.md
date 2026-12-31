Healthcare Operations & Patient Journey Intelligence Platform

1. Project Overview

The Healthcare Operations & Patient Journey Intelligence Platform is an end-to-end data engineering project built for the CarePoint Multi-Specialty Hospital Network (Day 10 Healthcare Data Engineering Hackathon).

The platform processes fictitious operational healthcare data spanning patient registration, appointments, clinical visits, lab orders, prescriptions, pharmacy dispensing, billing, payments, and inpatient admissions/discharges. It focuses on building a modular Python ETL pipeline and a comprehensive Data Quality (DQ) & Quarantine framework to transform deliberately dirty raw CSV inputs into trusted, analytics-ready datasets.

2. Project Objectives

Build a modular, maintainable Python ETL architecture (extract, transform, load, incidents).

Ingest the 10 initial CarePoint raw CSV datasets separately from the 5 post-load incident batches.

Disambiguate cross-source entity identity using source_system alongside primary keys.

Derive a clean Doctor dimension from valid (doctor_id, department_id) pairs embedded in appointments.

Detect, quarantine, and audit deliberate data defects without silently corrupting downstream tables.

Support idempotent upserts, payment replay deduplication, and isolated failure/rollback testing for incident batches.

Establish automated unit tests using pytest to verify core DQ and incident rules.

3. Technology Stack

Technology

Purpose

Python 3.12

Core programming language for ETL and DQ framework

Pandas

Tabular data ingestion, transformation, validation, and deduplication

PyYAML

Externalized pipeline configuration (config/pipeline.yaml)

Pytest

Automated unit testing for DQ rules and idempotent replays

JSONL / CSV

Structured quarantine outputs and DQ run audit logging

Git & GitHub

Version control and collaborative repository management

4. Overall Architecture

The pipeline follows a clear, layered data flow separating initial raw ingestion from post-load incident processing:

Raw CSVs (data/raw/) → Extract (dtype=str) → Transform & DQ Checks → Clean Outputs (outputs/)
                                                   ↓
                                    Quarantine & Audit Logs (quarantine/)

Incident Batches (data/incident_batches/) → Isolated Incident Runner → Upsert / Idempotent Replay / Quarantine

Raw Layer (data/raw/)

Stores the 10 initial CarePoint CSV files (UTF-8 encoded, synthetic INR amounts, dates spanning Sep–Dec 2026).

Preserves original identifiers using dtype=str during extraction to prevent formatting loss.

Deliberately excludes incident_batches/ from the initial load.

Transformation & Data Quality Layer (src/etl/, src/dq/)

Removes exact duplicates and routes blank/null primary keys to quarantine.

Flags cross-source patient_id collisions across source_system values without auto-merging.

Validates department_id values against department_master.csv when deriving dim_doctor.

Logs every rejected/suspect record with table name, rule name, severity (WARN/ERROR), and UTC timestamp.

Output Layer (outputs/)

Stores cleaned, deduplicated tables ready for downstream analytics and reporting.

Includes derived dim_doctor.csv built from valid distinct (doctor_id, department_id) pairs.

5. Initial Dataset Scope

File

Raw Row Count

Notes

patient_master.csv

5,272

Disambiguated by source_system + patient_id

appointments.csv

8,530

Source for derived dim_doctor

visits.csv

6,500

Disambiguated by source_system + visit_id

lab_orders.csv

6,500

Keyed by lab_order_id

prescriptions.csv

7,444

Medication orders

pharmacy_dispensing.csv

7,037

Dispensed quantities (includes under/over dispensing)

bills.csv

6,515

Keyed by bill_id

payments.csv

6,863

Keyed by transaction_ref

admissions_discharge.csv

829

Inpatient admission & discharge events

department_master.csv

9

Reference table for valid departments

6. Assigned Engineering Workstreams

Workstream

Contribution

Modular Python ETL Pipeline

Built clean separation of extract.py, transform.py, load.py, incidents.py, and CLI orchestrator pipeline.py configured via config/pipeline.yaml.

Data Quality & Quarantine Framework

Implemented reusable rule checks (checks.py), a QuarantineManager (quarantine.py) writing rule-scoped CSVs and dq_summary.jsonl, and pytest unit tests.

7. Data Quality Conditions Covered

The CarePoint raw dataset contains deliberate operational defects. This framework targets:

Exact duplicate records across core entities.

Null or blank primary/composite keys.

Cross-source patient_id collisions (flagged for review, never auto-merged).

Unknown or inactive department_id references during dim_doctor derivation.

Duplicate transaction_ref entries on payment replays.

Non-numeric / corrupt bill amounts (bills_failure_test.csv) isolated and quarantined.

Planned/extensible rules: admission/discharge chronology validation, bill arithmetic mismatch checks, negative payment detection, and multi-attribute patient alias candidate matching.

8. Incident Batch Handling

Incident batches are executed separately after the initial raw load using --mode incident --batch <name>:

Incident File

Processing Strategy

lab_orders_late_result.csv

Upsert pending lab orders by lab_order_id ordered by updated_at.

bills_correction.csv

Upsert revised bills by bill_id ordered by updated_at (with balance recalculation).

patient_master_incremental.csv

Update patient city by source_system + patient_id ordered by updated_at.

payments_replay.csv

Idempotent replay using transaction_ref; duplicates are quarantined to prevent double counting.

bills_failure_test.csv

Isolated failure/rollback exercise; corrupt non-numeric amounts are quarantined cleanly.

9. How to Run

1. Install Dependencies & Run Tests

pip install -r requirements.txt
PYTHONPATH=. pytest -q


2. Place Dataset Files

Copy the 10 initial CSVs into data/raw/

Copy the 5 incident batch CSVs into data/incident_batches/

3. Run Initial Batch Load

PYTHONPATH=. python3 -m src.pipeline --mode initial


4. Run Incident Batches (Post-Load)

for b in lab_orders_late_result bills_correction patient_master_incremental payments_replay bills_failure_test; do
  PYTHONPATH=. python3 -m src.pipeline --mode incident --batch "$b"
done


10. Repository Structure

Healthcare-Operations-Patient-Journey-Intelligence-Platform/
├── config/
│   └── pipeline.yaml           # Paths, keys, and DQ thresholds
├── data/
│   ├── raw/                    # Initial 10 raw CSVs (gitignored)
│   └── incident_batches/       # 5 incident batch CSVs (gitignored)
├── docs/                       # Hackathon reference documentation
├── outputs/                    # Cleaned tables & dim_doctor (gitignored)
├── quarantine/                 # Rejected rows & dq_summary.jsonl (gitignored)
├── src/
│   ├── etl/
│   │   ├── extract.py          # Config & raw CSV extraction (dtype=str)
│   │   ├── transform.py        # Deduplication, collisions, dim_doctor
│   │   ├── load.py             # Output writer
│   │   └── incidents.py        # Upserts, idempotent replay, failure test
│   ├── dq/
│   │   ├── checks.py           # Reusable DQ validation rules
│   │   └── quarantine.py       # QuarantineManager & JSONL audit logger
│   └── pipeline.py             # CLI entrypoint (--mode initial | incident)
├── tests/
│   └── test_dq_rules.py        # Unit tests for DQ & replay idempotency
├── .gitignore
├── requirements.txt
└── README.md


11. Implementation Notes & Limitations

All data is synthetic, fictitious operational data (random seed 20261230); tokens do not represent real names or phone numbers.

Raw CSVs, generated outputs, and quarantine artifacts are excluded from Git via .gitignore to keep the repository lightweight.

Incident batch execution is demonstrated via controlled CLI batch commands rather than a continuously deployed streaming service.

12. Learning Outcomes

Designing modular, config-driven Python ETL pipelines.

Separating initial raw ingestion from post-load incident replays and upserts.

Handling cross-source identity collisions safely without blind auto-merging.

Building audit-friendly quarantine workflows with JSONL summary logging.

Verifying idempotency and failure isolation with pytest.

13. Conclusion

The Healthcare Operations & Patient Journey Intelligence Platform demonstrates a structured, auditable approach to cleaning and operationalizing messy multi-source healthcare data using modular Python ETL and automated Data Quality controls.

Project Type: Team Data Engineering Hackathon Project (Day 10)

Domain: Healthcare Operations & Patient Journey Analytics

Tech Stack: Python, Pandas, PyYAML, Pytest

Version Control: GitHub
