from __future__ import annotations

from pathlib import Path
import pandas as pd
from src.dq.checks import split_numeric_column
from src.dq.quarantine import QuarantineManager
from src.etl.extract import read_csv_raw


def upsert_by_keys(
    base: pd.DataFrame,
    updates: pd.DataFrame,
    keys: list[str],
    ts_col: str = "updated_at",
) -> pd.DataFrame:
    combined = pd.concat([base, updates], ignore_index=True)
    if ts_col in combined.columns:
        combined["_ts"] = pd.to_datetime(combined[ts_col], errors="coerce")
        combined = combined.sort_values("_ts", na_position="first")
        combined = combined.drop_duplicates(subset=keys, keep="last").drop(columns=["_ts"])
    else:
        combined = combined.drop_duplicates(subset=keys, keep="last")
    return combined.reset_index(drop=True)


def replay_payments_idempotent(
    payments: pd.DataFrame,
    replay: pd.DataFrame,
    qm: QuarantineManager,
    ref_col: str = "transaction_ref",
) -> pd.DataFrame:
    existing_refs = set(payments[ref_col].dropna().astype(str).str.strip()) if ref_col in payments.columns else set()
    replay_refs = replay[ref_col].fillna("").astype(str).str.strip()
    dup_replay = replay[replay_refs.isin(existing_refs)].copy()
    new_replay = replay[~replay_refs.isin(existing_refs)].copy()
    qm.record_rejection("payments_replay", "duplicate_transaction_ref", dup_replay, severity="WARN")
    return pd.concat([payments, new_replay], ignore_index=True)


def run_bills_failure_test(path: Path, qm: QuarantineManager) -> pd.DataFrame:
    df = read_csv_raw(path)
    amount_col = "total_amount" if "total_amount" in df.columns else df.columns[-1]
    valid, bad, _ = split_numeric_column(df, amount_col)
    qm.record_rejection("bills_failure_test", "non_numeric_amount", bad, severity="ERROR")
    return valid
