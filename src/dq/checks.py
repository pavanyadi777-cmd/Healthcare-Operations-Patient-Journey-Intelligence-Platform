from __future__ import annotations

import pandas as pd


def split_null_keys(df: pd.DataFrame, keys: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    missing = df[keys].isna().any(axis=1) | (df[keys].apply(lambda s: s.astype(str).str.strip().eq("")).any(axis=1))
    return df[~missing].copy(), df[missing].copy()


def split_exact_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    dup_mask = df.duplicated(keep="first")
    return df[~dup_mask].copy(), df[dup_mask].copy()


def split_numeric_column(df: pd.DataFrame, col: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    parsed = pd.to_numeric(df[col], errors="coerce")
    bad_mask = df[col].notna() & parsed.isna()
    return df[~bad_mask].copy(), df[bad_mask].copy(), parsed[~bad_mask]


def flag_unknown_departments(
    df: pd.DataFrame,
    dept_master: pd.DataFrame,
    dept_col: str = "department_id",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    valid_ids = set(dept_master["department_id"].dropna().astype(str).str.strip())
    vals = df[dept_col].fillna("").astype(str).str.strip()
    bad_mask = ~vals.isin(valid_ids)
    return df[~bad_mask].copy(), df[bad_mask].copy()
