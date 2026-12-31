from __future__ import annotations

from pathlib import Path
import pandas as pd
import yaml

INITIAL_FILES = [
    "patient_master",
    "appointments",
    "visits",
    "lab_orders",
    "prescriptions",
    "pharmacy_dispensing",
    "bills",
    "payments",
    "admissions_discharge",
    "department_master",
]


def load_config(path: str | Path = "config/pipeline.yaml") -> dict:
    with Path(path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def read_csv_raw(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=True, encoding="utf-8")


def extract_initial_batch(raw_dir: str | Path) -> dict[str, pd.DataFrame]:
    raw_path = Path(raw_dir)
    tables: dict[str, pd.DataFrame] = {}
    for name in INITIAL_FILES:
        file_path = raw_path / f"{name}.csv"
        if file_path.exists():
            tables[name] = read_csv_raw(file_path)
    return tables
