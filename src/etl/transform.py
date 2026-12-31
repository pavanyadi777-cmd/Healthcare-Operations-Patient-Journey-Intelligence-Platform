from __future__ import annotations

import pandas as pd
from src.dq.checks import flag_unknown_departments, split_exact_duplicates, split_null_keys
from src.dq.quarantine import QuarantineManager


def clean_table(
    df: pd.DataFrame,
    table_name: str,
    keys: list[str],
    qm: QuarantineManager,
) -> pd.DataFrame:
    df, dupes = split_exact_duplicates(df)
    qm.record_rejection(table_name, "exact_duplicate", dupes, severity="WARN")

    df, null_keys = split_null_keys(df, keys)
    qm.record_rejection(table_name, "null_or_blank_key", null_keys, severity="ERROR")
    return df


def derive_dim_doctor(appointments: pd.DataFrame, dept_master: pd.DataFrame, qm: QuarantineManager) -> pd.DataFrame:
    if appointments.empty or not {"doctor_id", "department_id"}.issubset(appointments.columns):
        return pd.DataFrame(columns=["doctor_id", "department_id"])

    docs = appointments[["doctor_id", "department_id"]].dropna().copy()
    docs["doctor_id"] = docs["doctor_id"].astype(str).str.strip()
    docs["department_id"] = docs["department_id"].astype(str).str.strip()
    docs = docs[(docs["doctor_id"] != "") & (docs["department_id"] != "")]

    if not dept_master.empty and "department_id" in dept_master.columns:
        valid_docs, bad_docs = flag_unknown_departments(docs, dept_master, "department_id")
        qm.record_rejection("dim_doctor", "unknown_department_id", bad_docs, severity="WARN")
    else:
        valid_docs = docs

    return valid_docs.drop_duplicates().sort_values(["doctor_id", "department_id"]).reset_index(drop=True)


def detect_cross_source_patient_collisions(patients: pd.DataFrame) -> pd.DataFrame:
    if not {"source_system", "patient_id"}.issubset(patients.columns):
        return pd.DataFrame()
    grouped = patients.groupby("patient_id")["source_system"].nunique(dropna=True)
    colliding_ids = grouped[grouped > 1].index
    return patients[patients["patient_id"].isin(colliding_ids)].copy()
