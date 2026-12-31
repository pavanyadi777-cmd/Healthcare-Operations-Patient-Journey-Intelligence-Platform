#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import numpy as np
import re
import hashlib
from pathlib import Path
from IPython.display import display

pd.set_option("display.max_columns", None)

# Dataset folder
BASE_PATH = Path(
    "/Users/gorlamandalanandasai/Desktop/CarePoint_Healthcare_Datasets"
)

REPORT_PATH = BASE_PATH / "reports"
CLEAN_PATH = BASE_PATH / "cleaned_data"
QUARANTINE_PATH = BASE_PATH / "quarantine"

# Create output folders
for folder in [
    REPORT_PATH,
    CLEAN_PATH,
    QUARANTINE_PATH
]:
    folder.mkdir(parents=True, exist_ok=True)

# Source datasets
file_names = [
    "patient_master",
    "appointments",
    "visits",
    "lab_orders",
    "prescriptions",
    "pharmacy_dispensing",
    "bills",
    "payments",
    "admissions_discharge",
    "department_master"
]

# Load original datasets
raw_datasets = {}

for name in file_names:

    raw_datasets[name] = pd.read_csv(
        BASE_PATH / f"{name}.csv",
        dtype=str
    )

    print(
        f"Loaded: {name} | "
        f"Rows: {len(raw_datasets[name]):,}"
    )

# Create independent working copies
clean_datasets = {
    name: df.copy(deep=True)
    for name, df in raw_datasets.items()
}

# Preserve source row numbers for traceability
for name, df in clean_datasets.items():

    df["_source_row"] = df.index + 2
    df["_source_file"] = f"{name}.csv"

# Load Mission A classification report
mission_a_issues = pd.read_csv(
    REPORT_PATH / "invalid_record_classification.csv"
)

# Initialize audit records
cleaning_log = []
quarantine_records = []
identity_exceptions = []

print("\nMission A issues loaded:", len(mission_a_issues))

print(
    "Total source records:",
    sum(len(df) for df in raw_datasets.values())
)

print("\nMISSION B INITIALIZED SUCCESSFULLY!")


# In[2]:


print("PATIENT MASTER COLUMNS")
print(raw_datasets["patient_master"].columns.tolist())

display(raw_datasets["patient_master"].head(10))

print("\nDEPARTMENT MASTER")
display(raw_datasets["department_master"])

print("\nAVAILABLE STATUS VALUES")

for name, df in raw_datasets.items():

    for col in df.columns:

        if "status" in col.lower():

            print(f"\n{name} → {col}")
            print(df[col].value_counts(dropna=False))


# In[3]:


print("PATIENT MASTER COLUMNS")
print(raw_datasets["patient_master"].columns.tolist())

display(raw_datasets["patient_master"].head(10))

print("\nDEPARTMENT MASTER")
display(raw_datasets["department_master"])

print("\nAVAILABLE STATUS VALUES")

for name, df in raw_datasets.items():

    for col in df.columns:

        if "status" in col.lower():

            print(f"\n{name} → {col}")
            print(df[col].value_counts(dropna=False))


# In[4]:


# QUESTION 1 – DATA STANDARDIZATION

# ==================================================
# 1. INITIALIZE STANDARDIZATION
# ==================================================

standardization_log = []
standardization_issues = []

clean_datasets = {
    name: df.copy(deep=True)
    for name, df in raw_datasets.items()
}

def log_changes(name, column, before, after):

    changed = (
        before.astype("string").fillna("<NULL>") !=
        after.astype("string").fillna("<NULL>")
    )

    standardization_log.append({
        "Dataset": name,
        "Column": column,
        "Modified_Records": int(changed.sum())
    })


# ==================================================
# 2. STANDARDIZE COLUMN NAMES
# ==================================================

for name, df in clean_datasets.items():

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9_]+", "_", regex=True)
    )

    df["_source_row"] = df.index + 2
    df["_source_file"] = f"{name}.csv"

print("Column names standardized successfully!")


# ==================================================
# 3. STANDARDIZE TEXT AND IDENTIFIERS
# ==================================================

for name, df in clean_datasets.items():

    for col in df.columns:

        if col.startswith("_"):
            continue

        before = df[col].copy()

        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

        if (
            col.endswith("_id") or
            col.endswith("_code") or
            col == "source_system"
        ):

            df[col] = df[col].str.upper()

        log_changes(name, col, before, df[col])

print("Text, identifiers and department codes standardized!")


# ==================================================
# 4. STANDARDIZE DATE AND TIMESTAMP FORMATS
# ==================================================

date_fields = [
    "dob",
    "registration_date",
    "bill_date"
]

timestamp_fields = [
    "updated_at",
    "appointment_datetime",
    "checkin_time",
    "consultation_start",
    "consultation_end",
    "ordered_at",
    "sample_collected_at",
    "result_ready_at",
    "prescribed_at",
    "dispensed_at",
    "payment_datetime",
    "admitted_at",
    "discharged_at",
    "ingested_at",
    "ingestion_time"
]

for name, df in clean_datasets.items():

    for col in date_fields + timestamp_fields:

        if col not in df.columns:
            continue

        before = df[col].copy()

        # Detect potentially ambiguous dates
        ambiguous = before.str.match(
            r"^(0?[1-9]|1[0-2])[/\-]"
            r"(0?[1-9]|1[0-2])[/\-]\d{4}",
            na=False
        )

        parsed = pd.to_datetime(
            before.mask(ambiguous),
            format="mixed",
            errors="coerce"
        )

        invalid = (
            before.notna() &
            parsed.isna()
        )

        for idx in df.index[invalid]:

            standardization_issues.append({
                "Dataset": name,
                "Source_Row": df.loc[idx, "_source_row"],
                "Column": col,
                "Original_Value": before.loc[idx],
                "Reason_Code": (
                    "AMBIGUOUS_DATE_FORMAT"
                    if ambiguous.loc[idx]
                    else "INVALID_TIMESTAMP"
                )
            })

        if col in date_fields:

            df[col] = parsed.dt.strftime(
                "%Y-%m-%d"
            ).astype("string")

        else:

            df[col] = parsed.dt.strftime(
                "%Y-%m-%d %H:%M:%S"
            ).astype("string")

        # Preserve uncertain values for investigation
        df.loc[invalid, col] = before.loc[invalid]

        log_changes(name, col, before, df[col])

print("Date and timestamp standardization completed!")


# ==================================================
# 5. STANDARDIZE STATUS CODES
# ==================================================

status_mapping = {
    "CANCELED": "CANCELLED",
    "NOSHOW": "NO_SHOW",
    "NO_SHOW": "NO_SHOW",
    "INPROGRESS": "IN_PROGRESS",
    "SUCCESSFUL": "SUCCESS",
    "PARTIALLY_PAID": "PARTIAL",
    "PARTIALLY_DISPENSED": "PARTIAL"
}

for name, df in clean_datasets.items():

    for col in df.columns:

        if "status" not in col:
            continue

        before = df[col].copy()

        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .str.upper()
            .str.replace(
                r"[\s\-]+", "_", regex=True
            )
            .map(lambda x: status_mapping.get(x, x))
            .astype("string")
        )

        log_changes(name, col, before, df[col])

print("Status codes standardized successfully!")


# ==================================================
# 6. STANDARDIZE GENDER CODES
# ==================================================

gender_mapping = {
    "MALE": "M",
    "FEMALE": "F",
    "M": "M",
    "F": "F",
    "OTHER": "O",
    "O": "O"
}

patients = clean_datasets["patient_master"]

before = patients["gender_code"].copy()

patients["gender_code"] = (
    patients["gender_code"]
    .astype("string")
    .str.upper()
    .map(lambda x: gender_mapping.get(x, x))
    .astype("string")
)

log_changes(
    "patient_master",
    "gender_code",
    before,
    patients["gender_code"]
)

print("Gender codes standardized successfully!")


# ==================================================
# 7. GENERATE STANDARDIZATION REPORT
# ==================================================

standardization_report = pd.DataFrame(
    standardization_log
)

standardization_summary = (
    standardization_report
    .groupby("Dataset", as_index=False)
    ["Modified_Records"]
    .sum()
    .rename(columns={
        "Modified_Records": "Modified_Field_Values"
    })
)

standardization_issue_report = pd.DataFrame(
    standardization_issues,
    columns=[
        "Dataset",
        "Source_Row",
        "Column",
        "Original_Value",
        "Reason_Code"
    ]
)

print("\nSTANDARDIZATION SUMMARY")

display(standardization_summary)

print("\nUNRESOLVED STANDARDIZATION ISSUES")

display(standardization_issue_report.head(20))


# ==================================================
# 8. DISPLAY STANDARDIZED DATASETS
# ==================================================

for name, df in clean_datasets.items():

    print("\n" + "=" * 60)
    print(f"STANDARDIZED DATASET: {name.upper()}")
    print("=" * 60)

    display(df.head(3))


# ==================================================
# 9. EXPORT REPORTS
# ==================================================

standardization_report.to_csv(
    REPORT_PATH / "standardization_report.csv",
    index=False
)

standardization_summary.to_csv(
    REPORT_PATH / "standardization_summary.csv",
    index=False
)

standardization_issue_report.to_csv(
    REPORT_PATH / "standardization_issues.csv",
    index=False
)


# ==================================================
# 10. VERIFY NO SOURCE RECORDS WERE LOST
# ==================================================

for name in raw_datasets:

    assert len(raw_datasets[name]) == len(
        clean_datasets[name]
    ), f"Row count mismatch: {name}"

print("\n" + "=" * 60)
print("FINAL STANDARDIZATION SUMMARY")
print("=" * 60)

print("Datasets processed:", len(clean_datasets))

print(
    "Total source records:",
    sum(len(df) for df in raw_datasets.values())
)

print(
    "Modified field values:",
    standardization_report["Modified_Records"].sum()
)

print(
    "Unresolved standardization issues:",
    len(standardization_issue_report)
)

print("Records deleted: 0")
print("Row count validation: PASSED")

print("\nQUESTION 1 COMPLETED SUCCESSFULLY!")


# In[5]:


# QUESTION 2 – DUPLICATE PATIENT IDENTIFICATION

# ==================================================
# 1. PREPARE PATIENT MASTER
# ==================================================

patients = clean_datasets["patient_master"].copy()

identity_columns = [
    "name_token",
    "dob",
    "phone_token",
    "gender_code"
]

for col in identity_columns:

    patients[col] = (
        patients[col]
        .astype("string")
        .str.strip()
        .str.upper()
        .replace("", pd.NA)
    )

patients["Identity_Decision"] = "UNIQUE"
patients["Matching_Rule"] = "NO_DUPLICATE_DETECTED"


# ==================================================
# 2. IDENTIFY EXACT DUPLICATE RECORDS
# ==================================================

exact_duplicate_mask = raw_datasets[
    "patient_master"
].duplicated(keep="first")

patients.loc[
    exact_duplicate_mask,
    "Identity_Decision"
] = "EXACT_DUPLICATE"

patients.loc[
    exact_duplicate_mask,
    "Matching_Rule"
] = "R01"

print("Exact duplicate records:", exact_duplicate_mask.sum())


# ==================================================
# 3. CHECK IDENTITY ATTRIBUTE COMPLETENESS
# ==================================================

complete_identity = (
    patients[identity_columns]
    .notna()
    .all(axis=1)
)

valid_dob = pd.to_datetime(
    patients["dob"],
    format="%Y-%m-%d",
    errors="coerce"
).notna()

complete_identity = complete_identity & valid_dob

incomplete_identity = ~complete_identity

patients.loc[
    incomplete_identity & ~exact_duplicate_mask,
    "Identity_Decision"
] = "UNRESOLVED"

patients.loc[
    incomplete_identity & ~exact_duplicate_mask,
    "Matching_Rule"
] = "R06"


# ==================================================
# 4. CREATE IDENTITY SIGNATURE
# ==================================================

patients["identity_signature"] = pd.Series(
    pd.NA,
    index=patients.index,
    dtype="string"
)

patients.loc[
    complete_identity,
    "identity_signature"
] = patients.loc[
    complete_identity,
    identity_columns
].agg("|".join, axis=1)


# ==================================================
# 5. IDENTIFY HIGH-CONFIDENCE DUPLICATE PATIENTS
# ==================================================

strong_match_mask = (
    complete_identity &
    patients["identity_signature"].duplicated(
        keep=False
    ) &
    ~exact_duplicate_mask
)

patients.loc[
    strong_match_mask,
    "Identity_Decision"
] = "HIGH_CONFIDENCE_MATCH"

patients.loc[
    strong_match_mask,
    "Matching_Rule"
] = "R02"

print(
    "High-confidence matching records:",
    strong_match_mask.sum()
)


# ==================================================
# 6. DETECT PATIENT IDENTITY COLLISIONS
# ==================================================

collision_ids = []

valid_patient_ids = patients[
    patients["patient_id"].notna()
]

for patient_id, group in valid_patient_ids.groupby(
    "patient_id"
):

    if len(group) <= 1:
        continue

    conflicting_attributes = any(
        group[col].dropna().nunique() > 1
        for col in identity_columns
    )

    if conflicting_attributes:
        collision_ids.append(patient_id)

collision_mask = patients["patient_id"].isin(
    collision_ids
)

patients.loc[
    collision_mask,
    "Identity_Decision"
] = "IDENTITY_COLLISION"

patients.loc[
    collision_mask,
    "Matching_Rule"
] = "R03"

print("Conflicting patient IDs:", len(collision_ids))

print(
    "Identity collision records:",
    collision_mask.sum()
)


# ==================================================
# 7. IDENTIFY UNCERTAIN PATIENT MATCHES
# ==================================================

uncertain_indices = []

eligible = patients[
    patients["name_token"].notna() &
    valid_dob
]

for _, group in eligible.groupby(
    ["name_token", "dob"]
):

    if len(group) <= 1:
        continue

    different_phone = (
        group["phone_token"].dropna().nunique() > 1
    )

    missing_phone = group["phone_token"].isna().any()

    if different_phone or missing_phone:

        uncertain_indices.extend(
            group.index.tolist()
        )

uncertain_mask = (
    patients.index.isin(uncertain_indices) &
    ~collision_mask &
    ~exact_duplicate_mask
)

patients.loc[
    uncertain_mask,
    "Identity_Decision"
] = "UNRESOLVED"

patients.loc[
    uncertain_mask,
    "Matching_Rule"
] = "R04"

print("Uncertain matching records:", uncertain_mask.sum())


# ==================================================
# 8. IDENTIFY NAME-ONLY MATCHES
# ==================================================

name_only_mask = (
    patients["name_token"].notna() &
    patients["name_token"].duplicated(keep=False) &
    patients["Identity_Decision"].eq("UNIQUE")
)

patients.loc[
    name_only_mask,
    "Identity_Decision"
] = "NAME_ONLY_NO_MERGE"

patients.loc[
    name_only_mask,
    "Matching_Rule"
] = "R05"

print("Name-only matches:", name_only_mask.sum())


# ==================================================
# 9. IDENTIFY MISSING PATIENT IDENTIFIERS
# ==================================================

missing_id = patients["patient_id"].isna()

patients.loc[
    missing_id,
    "Identity_Decision"
] = "UNRESOLVED"

patients.loc[
    missing_id,
    "Matching_Rule"
] = "MISSING_PATIENT_ID"


# ==================================================
# 10. GENERATE DUPLICATE PATIENT REPORT
# ==================================================

duplicate_patient_report = patients[
    patients["Identity_Decision"] != "UNIQUE"
].copy()

print("\nDUPLICATE PATIENT IDENTIFICATION REPORT")

display(duplicate_patient_report.head(30))


# ==================================================
# 11. GENERATE IDENTITY COLLISION REPORT
# ==================================================

patient_collision_report = patients[
    collision_mask
].copy()

print("\nPATIENT IDENTITY COLLISION REPORT")

display(patient_collision_report.head(20))


# ==================================================
# 12. GENERATE MATCHING RULE DOCUMENTATION
# ==================================================

matching_rules = pd.DataFrame([
    {
        "Rule_ID": "R01",
        "Condition": "All original source fields match",
        "Decision": "EXACT_DUPLICATE"
    },
    {
        "Rule_ID": "R02",
        "Condition": "Name token + DOB + phone token + gender",
        "Decision": "HIGH_CONFIDENCE_MATCH"
    },
    {
        "Rule_ID": "R03",
        "Condition": "Same patient ID with conflicting identity attributes",
        "Decision": "IDENTITY_COLLISION"
    },
    {
        "Rule_ID": "R04",
        "Condition": "Same name and DOB with different or missing phone",
        "Decision": "UNRESOLVED"
    },
    {
        "Rule_ID": "R05",
        "Condition": "Only name matches",
        "Decision": "NAME_ONLY_NO_MERGE"
    },
    {
        "Rule_ID": "R06",
        "Condition": "Incomplete or invalid identity attributes",
        "Decision": "UNRESOLVED"
    },
    {
        "Rule_ID": "MISSING_PATIENT_ID",
        "Condition": "Source patient identifier is missing",
        "Decision": "UNRESOLVED"
    }
])

print("\nDOCUMENTED PATIENT MATCHING RULES")

display(matching_rules)


# ==================================================
# 13. GENERATE IDENTITY RESOLUTION SUMMARY
# ==================================================

identity_summary = (
    patients["Identity_Decision"]
    .value_counts()
    .reset_index()
)

identity_summary.columns = [
    "Identity_Decision",
    "Record_Count"
]

identity_summary["Percentage"] = (
    identity_summary["Record_Count"] /
    len(patients) * 100
).round(2)

print("\nPATIENT IDENTITY ANALYSIS SUMMARY")

display(identity_summary)


# ==================================================
# 14. EXPORT ALL REPORTS
# ==================================================

patients.to_csv(
    REPORT_PATH / "patient_identity_analysis.csv",
    index=False
)

duplicate_patient_report.to_csv(
    REPORT_PATH / "duplicate_patient_report.csv",
    index=False
)

patient_collision_report.to_csv(
    REPORT_PATH / "patient_identity_collision_report.csv",
    index=False
)

matching_rules.to_csv(
    REPORT_PATH / "patient_matching_rules.csv",
    index=False
)

identity_summary.to_csv(
    REPORT_PATH / "patient_identity_summary.csv",
    index=False
)


# ==================================================
# 15. FINAL VALIDATION
# ==================================================

assert len(patients) == len(
    raw_datasets["patient_master"]
)

assert identity_summary["Record_Count"].sum() == len(
    patients
)

print("\n" + "=" * 60)
print("FINAL PATIENT IDENTITY ANALYSIS")
print("=" * 60)

print("Total patient records:", len(patients))
print("Exact duplicate candidates:", exact_duplicate_mask.sum())
print("High-confidence candidates:", strong_match_mask.sum())
print("Conflicting patient IDs:", len(collision_ids))
print("Records merged: 0")
print("Records deleted: 0")
print("Row reconciliation: PASSED")

print("\nQUESTION 2 COMPLETED SUCCESSFULLY!")


# In[6]:


# QUESTION 3 – PATIENT CROSS-REFERENCE MAPPING

import hashlib

# ==================================================
# 1. PREPARE PATIENT IDENTITY DATA
# ==================================================

patient_mapping = patients.copy()

if "source_system" not in patient_mapping.columns:

    patient_mapping["source_system"] = "PATIENT_MASTER"

patient_mapping["source_system"] = (
    patient_mapping["source_system"]
    .astype("string")
    .str.strip()
    .str.upper()
)

patient_mapping["canonical_patient_key"] = pd.Series(
    pd.NA,
    index=patient_mapping.index,
    dtype="string"
)

patient_mapping["Mapping_Status"] = "UNRESOLVED"

patient_mapping["Mapping_Reason"] = (
    patient_mapping["Matching_Rule"]
)


# ==================================================
# 2. GENERATE DETERMINISTIC CANONICAL KEYS
# ==================================================

def generate_canonical_key(identity):

    hash_value = hashlib.sha256(
        str(identity).encode("utf-8")
    ).hexdigest()[:24].upper()

    return f"CP_{hash_value}"


# ==================================================
# 3. IDENTIFY SAFE PATIENT RECORDS
# ==================================================

safe_decisions = [
    "UNIQUE",
    "HIGH_CONFIDENCE_MATCH",
    "NAME_ONLY_NO_MERGE"
]

safe_mask = (
    patient_mapping["Identity_Decision"].isin(
        safe_decisions
    ) &
    patient_mapping["patient_id"].notna() &
    patient_mapping["source_system"].notna() &
    patient_mapping["identity_signature"].notna()
)

print("Eligible patient records:", safe_mask.sum())


# ==================================================
# 4. GENERATE CANONICAL PATIENT MAPPING
# ==================================================

# Use the same identity signature for verified matches.
# Do not generate keys from names alone.

for idx in patient_mapping.index[safe_mask]:

    signature = patient_mapping.loc[
        idx, "identity_signature"
    ]

    canonical_key = generate_canonical_key(
        signature
    )

    patient_mapping.loc[
        idx, "canonical_patient_key"
    ] = canonical_key

    patient_mapping.loc[
        idx, "Mapping_Status"
    ] = "MAPPED"


# ==================================================
# 5. MAP EXACT DUPLICATES TO VERIFIED PATIENTS
# ==================================================

verified = patient_mapping[
    patient_mapping["Mapping_Status"].eq("MAPPED")
]

verified_lookup = (
    verified.groupby(
        ["source_system", "patient_id", "identity_signature"]
    )["canonical_patient_key"]
    .agg(lambda x: tuple(x.unique()))
    .to_dict()
)

duplicate_mask = (
    patient_mapping["Identity_Decision"]
    .eq("EXACT_DUPLICATE")
)

for idx in patient_mapping.index[duplicate_mask]:

    row = patient_mapping.loc[idx]

    if pd.isna(row["identity_signature"]):
        continue

    lookup_key = (
        row["source_system"],
        row["patient_id"],
        row["identity_signature"]
    )

    matched_keys = verified_lookup.get(
        lookup_key, ()
    )

    if len(matched_keys) == 1:

        patient_mapping.loc[
            idx, "canonical_patient_key"
        ] = matched_keys[0]

        patient_mapping.loc[
            idx, "Mapping_Status"
        ] = "DUPLICATE_MAPPED"

        patient_mapping.loc[
            idx, "Mapping_Reason"
        ] = "EXACT_DUPLICATE_OF_VERIFIED_PATIENT"


# ==================================================
# 6. PREVENT UNSAFE IDENTITY COLLISION MAPPING
# ==================================================

collision_mask = (
    patient_mapping["Identity_Decision"]
    .eq("IDENTITY_COLLISION")
)

patient_mapping.loc[
    collision_mask, "canonical_patient_key"
] = pd.NA

patient_mapping.loc[
    collision_mask, "Mapping_Status"
] = "UNRESOLVED"

patient_mapping.loc[
    collision_mask, "Mapping_Reason"
] = "PATIENT_IDENTITY_COLLISION"


# ==================================================
# 7. VALIDATE SOURCE-TO-CANONICAL MAPPING
# ==================================================

mapped = patient_mapping[
    patient_mapping["canonical_patient_key"].notna()
]

conflicting_keys = (
    mapped.groupby(
        ["source_system", "patient_id"]
    )["canonical_patient_key"]
    .nunique()
)

conflicting_keys = conflicting_keys[
    conflicting_keys > 1
]

for source_system, patient_id in conflicting_keys.index:

    mask = (
        patient_mapping["source_system"].eq(
            source_system
        ) &
        patient_mapping["patient_id"].eq(
            patient_id
        )
    )

    patient_mapping.loc[
        mask, "canonical_patient_key"
    ] = pd.NA

    patient_mapping.loc[
        mask, "Mapping_Status"
    ] = "UNRESOLVED"

    patient_mapping.loc[
        mask, "Mapping_Reason"
    ] = "MULTIPLE_CANONICAL_KEYS"


# ==================================================
# 8. CREATE PATIENT CROSS-REFERENCE TABLE
# ==================================================

patient_cross_reference = patient_mapping[[
    "source_system",
    "patient_id",
    "canonical_patient_key",
    "Mapping_Status",
    "Mapping_Reason",
    "_source_row",
    "_source_file"
]].copy()

patient_cross_reference = (
    patient_cross_reference.rename(columns={
        "patient_id": "source_patient_id"
    })
)

print("\nPATIENT CROSS-REFERENCE TABLE")

display(patient_cross_reference.head(30))


# ==================================================
# 9. CREATE TRUSTED CROSS-REFERENCE TABLE
# ==================================================

trusted_cross_reference = (
    patient_cross_reference[
        patient_cross_reference[
            "canonical_patient_key"
        ].notna()
    ][[
        "source_system",
        "source_patient_id",
        "canonical_patient_key"
    ]]
    .drop_duplicates()
    .reset_index(drop=True)
)

print("\nTRUSTED PATIENT CROSS-REFERENCE")

display(trusted_cross_reference.head(20))


# ==================================================
# 10. CREATE CANONICAL PATIENT MASTER
# ==================================================

canonical_patient_master = patient_mapping[
    patient_mapping["Mapping_Status"].eq("MAPPED")
].copy()

# Prefer the latest valid source record

canonical_patient_master["_updated_sort"] = (
    pd.to_datetime(
        canonical_patient_master["updated_at"],
        format="mixed",
        errors="coerce"
    )
)

canonical_patient_master = (
    canonical_patient_master
    .sort_values(
        ["_updated_sort", "_source_row"],
        ascending=[False, True],
        na_position="last"
    )
    .drop_duplicates(
        subset=["canonical_patient_key"],
        keep="first"
    )
    .drop(columns=["_updated_sort"])
    .reset_index(drop=True)
)

print("\nCANONICAL PATIENT MASTER")

display(canonical_patient_master.head(20))


# ==================================================
# 11. GENERATE MAPPING SUMMARY
# ==================================================

mapping_summary = (
    patient_cross_reference["Mapping_Status"]
    .value_counts()
    .reset_index()
)

mapping_summary.columns = [
    "Mapping_Status",
    "Record_Count"
]

mapping_summary["Percentage"] = (
    mapping_summary["Record_Count"] /
    len(patient_cross_reference) * 100
).round(2)

print("\nPATIENT MAPPING SUMMARY")

display(mapping_summary)


# ==================================================
# 12. EXPORT REPORTS
# ==================================================

patient_cross_reference.to_csv(
    REPORT_PATH / "patient_cross_reference.csv",
    index=False
)

trusted_cross_reference.to_csv(
    REPORT_PATH / "trusted_patient_cross_reference.csv",
    index=False
)

canonical_patient_master.to_csv(
    REPORT_PATH / "canonical_patient_master.csv",
    index=False
)

mapping_summary.to_csv(
    REPORT_PATH / "patient_mapping_summary.csv",
    index=False
)


# ==================================================
# 13. FINAL VALIDATION
# ==================================================

assert len(patient_cross_reference) == len(patients)

assert not trusted_cross_reference.duplicated(
    subset=["source_system", "source_patient_id"]
).any()

assert canonical_patient_master[
    "canonical_patient_key"
].is_unique

assert patient_mapping.loc[
    collision_mask, "canonical_patient_key"
].isna().all()

assert set(
    trusted_cross_reference["canonical_patient_key"]
).issubset(
    set(canonical_patient_master["canonical_patient_key"])
)

print("\n" + "=" * 65)
print("FINAL PATIENT CROSS-REFERENCE SUMMARY")
print("=" * 65)

print("Original patient records:", len(patients))

print(
    "Mapped source records:",
    patient_cross_reference[
        "canonical_patient_key"
    ].notna().sum()
)

print(
    "Trusted source identities:",
    len(trusted_cross_reference)
)

print(
    "Unique canonical patients:",
    len(canonical_patient_master)
)

print(
    "Unresolved patient records:",
    patient_cross_reference[
        "canonical_patient_key"
    ].isna().sum()
)

print("Unsafe identity collisions merged: 0")
print("Original source records deleted: 0")
print("Cross-reference validation: PASSED")

print("\nQUESTION 3 COMPLETED SUCCESSFULLY!")


# In[7]:


# QUESTION 4 – UNRESOLVED PATIENT IDENTITY EXCEPTIONS

# ==================================================
# 1. IDENTIFY UNRESOLVED PATIENT RECORDS
# ==================================================

identity_exception_report = patient_mapping[
    patient_mapping["canonical_patient_key"].isna()
].copy()

identity_exception_report["Exception_ID"] = (
    identity_exception_report["_source_row"]
    .apply(lambda x: f"ID_EXC_{int(x):06d}")
)

identity_exception_report["Review_Status"] = "PENDING_REVIEW"

identity_exception_report["Resolution_Status"] = "UNRESOLVED"

identity_exception_report["Reason_Code"] = (
    identity_exception_report["Mapping_Reason"]
)

print("Total unresolved patient records:",
      len(identity_exception_report))


# ==================================================
# 2. ASSIGN EXCEPTION SEVERITY
# ==================================================

severity_mapping = {
    "PATIENT_IDENTITY_COLLISION": "CRITICAL",
    "MULTIPLE_CANONICAL_KEYS": "CRITICAL",
    "MISSING_PATIENT_ID": "CRITICAL",
    "R03": "CRITICAL",
    "R04": "HIGH",
    "R06": "HIGH",
    "R01": "MEDIUM"
}

identity_exception_report["Severity"] = (
    identity_exception_report["Reason_Code"]
    .map(severity_mapping)
    .fillna("MEDIUM")
)


# ==================================================
# 3. DEFINE RECOMMENDED RESOLUTION ACTIONS
# ==================================================

resolution_actions = {
    "PATIENT_IDENTITY_COLLISION":
        "Verify source system and conflicting identity attributes",

    "MULTIPLE_CANONICAL_KEYS":
        "Investigate conflicting canonical patient mappings",

    "MISSING_PATIENT_ID":
        "Request a valid source patient identifier",

    "R03":
        "Investigate conflicting patient identity records",

    "R04":
        "Verify phone token and supporting identity attributes",

    "R06":
        "Review missing or invalid identity attributes",

    "R01":
        "Verify original patient record before duplicate mapping"
}

identity_exception_report["Recommended_Action"] = (
    identity_exception_report["Reason_Code"]
    .map(resolution_actions)
    .fillna("Perform manual identity verification")
)

identity_exception_report["Publication_Status"] = (
    "BLOCKED_FROM_TRUSTED_PATIENT_MASTER"
)

print("\nUNRESOLVED PATIENT IDENTITY EXCEPTIONS")

display(identity_exception_report.head(30))


# ==================================================
# 4. GENERATE EXCEPTION SUMMARY
# ==================================================

identity_exception_summary = (
    identity_exception_report
    .groupby(
        ["Reason_Code", "Severity"],
        dropna=False
    )
    .size()
    .reset_index(name="Record_Count")
)

print("\nIDENTITY EXCEPTION SUMMARY")

display(identity_exception_summary)


# ==================================================
# 5. INCIDENT 13 – PATIENT IDENTITY COLLISION
# ==================================================

incident_13_records = identity_exception_report[
    identity_exception_report["Identity_Decision"]
    .eq("IDENTITY_COLLISION")
].copy()

print("\n" + "=" * 70)
print("INCIDENT 13 – PATIENT IDENTITY COLLISION")
print("=" * 70)

print("Affected patient records:",
      len(incident_13_records))

print(
    "Conflicting patient IDs:",
    incident_13_records["patient_id"].nunique()
)

incident_columns = [
    "patient_id",
    "source_system",
    "name_token",
    "dob",
    "phone_token",
    "gender_code",
    "canonical_patient_key",
    "Reason_Code",
    "Severity",
    "Resolution_Status"
]

display(
    incident_13_records[incident_columns].head(30)
)


# ==================================================
# 6. VERIFY UNSAFE PATIENT MERGING WAS PREVENTED
# ==================================================

unsafe_merges = (
    incident_13_records["canonical_patient_key"]
    .notna()
    .sum()
)

assert unsafe_merges == 0, "Unsafe identity merge detected!"

incident_status = (
    "PASS" if len(incident_13_records) > 0
    else "NOT_TESTED"
)

incident_13_summary = pd.DataFrame([{
    "Incident_ID": "INCIDENT_13",
    "Incident_Name": "Patient Identity Collision",
    "Severity": "CRITICAL",
    "Affected_Records": len(incident_13_records),
    "Affected_Patient_IDs":
        incident_13_records["patient_id"].nunique(),
    "Root_Cause":
        "Source patient IDs contain conflicting identity attributes",
    "Action_Taken":
        "Blocked canonical mapping and isolated uncertain identities",
    "Unsafe_Merges": int(unsafe_merges),
    "Resolution_Status":
        "CONTAINED_PENDING_REVIEW"
        if len(incident_13_records) > 0
        else "NO_COLLISION_FOUND",
    "Validation_Status": incident_status
}])

print("\nINCIDENT 13 VALIDATION REPORT")

display(incident_13_summary)


# ==================================================
# 7. VERIFY TRUSTED PATIENT MAPPING
# ==================================================

unresolved_source_rows = set(
    identity_exception_report["_source_row"]
)

mapped_source_rows = set(
    patient_mapping.loc[
        patient_mapping["canonical_patient_key"].notna(),
        "_source_row"
    ]
)

overlapping_rows = (
    unresolved_source_rows & mapped_source_rows
)

assert len(overlapping_rows) == 0

assert (
    len(unresolved_source_rows) +
    len(mapped_source_rows)
    == len(patient_mapping)
)

assert identity_exception_report[
    "Reason_Code"
].notna().all()

print("\nIDENTITY EXCEPTION VALIDATION")

print("Unresolved records included in trusted mapping: 0")
print("Missing exception reason codes: 0")
print("Patient record reconciliation: PASSED")


# ==================================================
# 8. EXPORT EXCEPTION AND INCIDENT REPORTS
# ==================================================

identity_exception_report.to_csv(
    QUARANTINE_PATH / "patient_identity_exceptions.csv",
    index=False
)

identity_exception_summary.to_csv(
    REPORT_PATH / "patient_identity_exception_summary.csv",
    index=False
)

incident_13_records.to_csv(
    REPORT_PATH / "incident_13_collision_evidence.csv",
    index=False
)

incident_13_summary.to_csv(
    REPORT_PATH / "incident_13_validation_report.csv",
    index=False
)


# ==================================================
# 9. FINAL EXECUTION SUMMARY
# ==================================================

print("\n" + "=" * 70)
print("FINAL IDENTITY EXCEPTION SUMMARY")
print("=" * 70)

print("Total patient records:", len(patient_mapping))

print("Mapped source records:",
      len(mapped_source_rows))

print("Unresolved source records:",
      len(unresolved_source_rows))

print("Unsafe patient merges:", unsafe_merges)

print("Incident 13 validation:", incident_status)

print("Original records deleted: 0")

print("Exception reports exported successfully!")

print("\nQUESTION 4 COMPLETED SUCCESSFULLY!")


# In[8]:


# QUESTION 5 – REFERENTIAL INTEGRITY VALIDATION

# ==================================================
# 1. INITIALIZE VALIDATION
# ==================================================

reference_issues = []
reference_summary = []

def add_reference_issue(name, column, mask, reason):

    df = clean_datasets[name]

    for idx in df.index[mask.fillna(False)]:

        reference_issues.append({
            "Dataset": name,
            "Source_Row": df.loc[idx, "_source_row"],
            "Column": column,
            "Original_Value": df.loc[idx, column],
            "Reason_Code": reason,
            "Severity": "CRITICAL",
            "Action": "QUARANTINE"
        })


# ==================================================
# 2. VALIDATE PATIENT REFERENCES
# ==================================================

# Only use unambiguous patient mappings.
# Do not map unresolved patient identities.

patient_lookup = (
    trusted_cross_reference
    .groupby("source_patient_id")
    ["canonical_patient_key"]
    .agg(lambda x: tuple(x.unique()))
)

unresolved_ids = set(
    identity_exception_report["patient_id"].dropna()
)

safe_patient_lookup = {
    patient_id: keys[0]
    for patient_id, keys in patient_lookup.items()
    if len(keys) == 1
    and patient_id not in unresolved_ids
}

patient_reference_tables = [
    "appointments",
    "visits",
    "admissions_discharge"
]

for name in patient_reference_tables:

    df = clean_datasets[name]

    df["canonical_patient_key"] = (
        df["patient_id"].map(safe_patient_lookup)
    )

    invalid = df["canonical_patient_key"].isna()

    add_reference_issue(
        name,
        "patient_id",
        invalid,
        "INVALID_OR_UNRESOLVED_PATIENT_REFERENCE"
    )

    reference_summary.append({
        "Dataset": name,
        "Foreign_Key": "patient_id",
        "Parent_Dataset": "canonical_patient_master",
        "Total_Records": len(df),
        "Valid_References": int((~invalid).sum()),
        "Invalid_References": int(invalid.sum()),
        "Optional_Missing": 0
    })

print("Patient reference validation completed!")


# ==================================================
# 3. DEFINE DATASET RELATIONSHIPS
# ==================================================

relationships = [
    ("appointments", "department_id",
     "department_master", "department_id", True),

    ("visits", "appointment_id",
     "appointments", "appointment_id", False),

    ("visits", "department_id",
     "department_master", "department_id", True),

    ("lab_orders", "visit_id",
     "visits", "visit_id", True),

    ("prescriptions", "visit_id",
     "visits", "visit_id", True),

    ("pharmacy_dispensing", "prescription_id",
     "prescriptions", "prescription_id", True),

    ("bills", "visit_id",
     "visits", "visit_id", True),

    ("payments", "bill_id",
     "bills", "bill_id", True),

    ("admissions_discharge", "visit_id",
     "visits", "visit_id", True)
]


# ==================================================
# 4. VALIDATE FOREIGN KEY REFERENCES
# ==================================================

for child, fk, parent, pk, required in relationships:

    child_df = clean_datasets[child]
    parent_df = clean_datasets[parent]

    valid_keys = set(parent_df[pk].dropna())

    missing = child_df[fk].isna()

    invalid = (
        ~missing &
        ~child_df[fk].isin(valid_keys)
    )

    failed = invalid | (missing & required)

    add_reference_issue(
        child,
        fk,
        invalid,
        "INVALID_FOREIGN_KEY"
    )

    if required:

        add_reference_issue(
            child,
            fk,
            missing,
            "MISSING_REQUIRED_FOREIGN_KEY"
        )

    reference_summary.append({
        "Dataset": child,
        "Foreign_Key": fk,
        "Parent_Dataset": parent,
        "Total_Records": len(child_df),
        "Valid_References": int(
            (~missing & ~invalid).sum()
        ),
        "Invalid_References": int(failed.sum()),
        "Optional_Missing": (
            int(missing.sum()) if not required else 0
        )
    })

print("Foreign key validation completed!")


# ==================================================
# 5. VALIDATE ACTIVE DEPARTMENT REFERENCES
# ==================================================

departments = clean_datasets["department_master"]

active_values = ["1", "TRUE", "YES", "Y", "ACTIVE"]

active_departments = set(
    departments.loc[
        departments["active_flag"]
        .astype("string")
        .str.upper()
        .isin(active_values),
        "department_id"
    ].dropna()
)

for name in ["appointments", "visits"]:

    df = clean_datasets[name]

    inactive = (
        df["department_id"].notna() &
        df["department_id"].isin(
            departments["department_id"]
        ) &
        ~df["department_id"].isin(active_departments)
    )

    add_reference_issue(
        name,
        "department_id",
        inactive,
        "INACTIVE_OR_UNVERIFIED_DEPARTMENT"
    )

print("Department validation completed!")


# ==================================================
# 6. VALIDATE APPOINTMENT AND VISIT PATIENT MATCH
# ==================================================

appointments = clean_datasets["appointments"]
visits = clean_datasets["visits"]

appointment_patient_lookup = (
    appointments.dropna(
        subset=["appointment_id", "canonical_patient_key"]
    )
    .groupby("appointment_id")
    ["canonical_patient_key"]
    .agg(lambda x: tuple(x.unique()))
)

appointment_patient_lookup = {
    key: values[0]
    for key, values in appointment_patient_lookup.items()
    if len(values) == 1
}

expected_patient = visits["appointment_id"].map(
    appointment_patient_lookup
)

patient_mismatch = (
    expected_patient.notna() &
    visits["canonical_patient_key"].notna() &
    expected_patient.ne(visits["canonical_patient_key"])
)

add_reference_issue(
    "visits",
    "patient_id",
    patient_mismatch,
    "APPOINTMENT_VISIT_PATIENT_MISMATCH"
)

print(
    "Appointment-visit patient mismatches:",
    patient_mismatch.sum()
)


# ==================================================
# 7. VALIDATE ADMISSION AND VISIT PATIENT MATCH
# ==================================================

admissions = clean_datasets["admissions_discharge"]

visit_patient_lookup = (
    visits.dropna(
        subset=["visit_id", "canonical_patient_key"]
    )
    .groupby("visit_id")
    ["canonical_patient_key"]
    .agg(lambda x: tuple(x.unique()))
)

visit_patient_lookup = {
    key: values[0]
    for key, values in visit_patient_lookup.items()
    if len(values) == 1
}

expected_admission_patient = admissions["visit_id"].map(
    visit_patient_lookup
)

admission_mismatch = (
    expected_admission_patient.notna() &
    admissions["canonical_patient_key"].notna() &
    expected_admission_patient.ne(
        admissions["canonical_patient_key"]
    )
)

add_reference_issue(
    "admissions_discharge",
    "patient_id",
    admission_mismatch,
    "ADMISSION_VISIT_PATIENT_MISMATCH"
)

print(
    "Admission-visit patient mismatches:",
    admission_mismatch.sum()
)


# ==================================================
# 8. INCIDENT 16 – PRESCRIPTION MISMATCH
# ==================================================

prescriptions = clean_datasets["prescriptions"]
pharmacy = clean_datasets["pharmacy_dispensing"]

valid_prescription_ids = set(
    prescriptions["prescription_id"].dropna()
)

medicine_lookup = (
    prescriptions.dropna(
        subset=["prescription_id", "medicine_code"]
    )
    .groupby("prescription_id")
    ["medicine_code"]
    .agg(lambda x: tuple(x.unique()))
)

medicine_lookup = {
    key: values[0]
    for key, values in medicine_lookup.items()
    if len(values) == 1
}

expected_medicine = pharmacy["prescription_id"].map(
    medicine_lookup
)

missing_prescription = (
    pharmacy["prescription_id"].isna() |
    ~pharmacy["prescription_id"].isin(
        valid_prescription_ids
    )
)

medicine_mismatch = (
    expected_medicine.notna() &
    pharmacy["medicine_code"].notna() &
    expected_medicine.ne(pharmacy["medicine_code"])
)

unverified_medicine = (
    ~missing_prescription &
    (
        expected_medicine.isna() |
        pharmacy["medicine_code"].isna()
    )
)

add_reference_issue(
    "pharmacy_dispensing",
    "prescription_id",
    missing_prescription,
    "PRESCRIPTION_NOT_FOUND"
)

add_reference_issue(
    "pharmacy_dispensing",
    "medicine_code",
    medicine_mismatch,
    "PRESCRIPTION_MEDICINE_MISMATCH"
)

add_reference_issue(
    "pharmacy_dispensing",
    "medicine_code",
    unverified_medicine,
    "PRESCRIPTION_MEDICINE_UNVERIFIED"
)

incident_mask = (
    missing_prescription |
    medicine_mismatch |
    unverified_medicine
)

incident_16_records = pharmacy.loc[
    incident_mask
].copy()

incident_16_records["Expected_Medicine_Code"] = (
    expected_medicine.loc[incident_mask]
)

incident_16_records["Reason_Code"] = np.select(
    [
        missing_prescription.loc[incident_mask]
        .to_numpy(dtype=bool),

        medicine_mismatch.loc[incident_mask]
        .fillna(False).to_numpy(dtype=bool)
    ],
    [
        "PRESCRIPTION_NOT_FOUND",
        "PRESCRIPTION_MEDICINE_MISMATCH"
    ],
    default="PRESCRIPTION_MEDICINE_UNVERIFIED"
)

incident_16_records["Severity"] = "CRITICAL"

incident_16_records["Action"] = "QUARANTINE"

print("\nINCIDENT 16 – PRESCRIPTION MISMATCH")

print(
    "Missing prescription references:",
    missing_prescription.sum()
)

print(
    "Medicine code mismatches:",
    medicine_mismatch.sum()
)

print(
    "Unverified medicine references:",
    unverified_medicine.sum()
)

display(incident_16_records.head(20))


# ==================================================
# 9. GENERATE CONSOLIDATED VALIDATION REPORT
# ==================================================

reference_issue_report = pd.DataFrame(
    reference_issues,
    columns=[
        "Dataset",
        "Source_Row",
        "Column",
        "Original_Value",
        "Reason_Code",
        "Severity",
        "Action"
    ]
).drop_duplicates()

reference_validation_summary = pd.DataFrame(
    reference_summary
)

reference_issue_summary = (
    reference_issue_report
    .groupby(["Dataset", "Reason_Code"])
    .size()
    .reset_index(name="Issue_Count")
)

print("\nREFERENTIAL INTEGRITY SUMMARY")

display(reference_validation_summary)

print("\nREFERENCE ISSUE SUMMARY")

display(reference_issue_summary)


# ==================================================
# 10. VERIFY INCIDENT 16 CONTAINMENT
# ==================================================

flagged_rows = set(
    reference_issue_report.loc[
        reference_issue_report["Dataset"]
        .eq("pharmacy_dispensing"),
        "Source_Row"
    ]
)

incident_rows = set(
    incident_16_records["_source_row"]
)

assert incident_rows.issubset(flagged_rows)

incident_16_summary = pd.DataFrame([{
    "Incident_ID": "INCIDENT_16",
    "Incident_Name": "Prescription Mismatch",
    "Missing_Prescriptions": int(
        missing_prescription.sum()
    ),
    "Medicine_Mismatches": int(
        medicine_mismatch.sum()
    ),
    "Unverified_Medicine_References": int(
        unverified_medicine.sum()
    ),
    "Total_Affected_Records": len(incident_16_records),
    "Action_Taken": "Flagged for quarantine",
    "Detection_Status": (
        "PASS" if len(incident_16_records) > 0
        else "NOT_TESTED"
    ),
    "Publication_Status": "PENDING_QUESTION_6"
}])

display(incident_16_summary)


# ==================================================
# 11. EXPORT VALIDATION REPORTS
# ==================================================

reference_issue_report.to_csv(
    REPORT_PATH / "referential_integrity_issues.csv",
    index=False
)

reference_validation_summary.to_csv(
    REPORT_PATH / "referential_integrity_summary.csv",
    index=False
)

reference_issue_summary.to_csv(
    REPORT_PATH / "reference_issue_summary.csv",
    index=False
)

incident_16_records.to_csv(
    REPORT_PATH / "incident_16_prescription_evidence.csv",
    index=False
)

incident_16_summary.to_csv(
    REPORT_PATH / "incident_16_validation_report.csv",
    index=False
)


# ==================================================
# 12. FINAL EXECUTION SUMMARY
# ==================================================

print("\n" + "=" * 70)
print("FINAL REFERENTIAL INTEGRITY SUMMARY")
print("=" * 70)

print(
    "Relationships validated:",
    len(reference_validation_summary)
)

print(
    "Total reference issue occurrences:",
    len(reference_issue_report)
)

print(
    "Unique affected source records:",
    reference_issue_report[
        ["Dataset", "Source_Row"]
    ].drop_duplicates().shape[0]
)

print(
    "Incident 16 affected records:",
    len(incident_16_records)
)

print("Original records deleted: 0")

print("Validation reports exported successfully!")

print("\nQUESTION 5 COMPLETED SUCCESSFULLY!")


# In[9]:


# QUESTION 6 – FINAL CLEANING AND QUARANTINE OUTPUTS

from collections import defaultdict

# ==================================================
# 1. INITIALIZE FINAL PROCESSING
# ==================================================

final_cleaned = {
    name: df.copy(deep=True)
    for name, df in clean_datasets.items()
}

reason_registry = defaultdict(set)

business_keys = {
    "patient_master": "patient_id",
    "appointments": "appointment_id",
    "visits": "visit_id",
    "lab_orders": "lab_order_id",
    "prescriptions": "prescription_id",
    "pharmacy_dispensing": "dispense_id",
    "bills": "bill_id",
    "payments": "payment_id",
    "admissions_discharge": "admission_id",
    "department_master": "department_id"
}

def flag_record(name, source_row, reason):
    reason_registry[
        (name, int(source_row))
    ].add(str(reason))


# ==================================================
# 2. COLLECT STANDARDIZATION ISSUES
# ==================================================

for _, row in standardization_issue_report.iterrows():

    flag_record(
        row["Dataset"],
        row["Source_Row"],
        row["Reason_Code"]
    )


# ==================================================
# 3. COLLECT PATIENT IDENTITY EXCEPTIONS
# ==================================================

for _, row in identity_exception_report.iterrows():

    flag_record(
        "patient_master",
        row["_source_row"],
        row["Reason_Code"]
    )


# ==================================================
# 4. COLLECT REFERENTIAL INTEGRITY ISSUES
# ==================================================

for _, row in reference_issue_report.iterrows():

    flag_record(
        row["Dataset"],
        row["Source_Row"],
        row["Reason_Code"]
    )


# ==================================================
# 5. COLLECT UNCORRECTED MISSION A ISSUES
# ==================================================

blocking_issues = [
    "MISSING_BUSINESS_KEY",
    "NEGATIVE_FINANCIAL_VALUE",
    "INVALID_NUMERIC_VALUE",
    "MISSING_FINANCIAL_VALUE",
    "BILL_AMOUNT_MISMATCH",
    "DISCOUNT_EXCEEDS_GROSS_AMOUNT",
    "INVALID_QUANTITY",
    "INVALID_TIMESTAMP_ORDER",
    "MISSING_STATUS",
    "UNEXPECTED_STATUS_REVIEW"
]

for _, row in mission_a_issues.iterrows():

    if row["Issue"] in blocking_issues:

        flag_record(
            row["Dataset"],
            row["Source_Row"],
            row["Issue"]
        )


# ==================================================
# 6. HANDLE EXACT DUPLICATE RECORDS
# ==================================================

for name, df in raw_datasets.items():

    duplicate_mask = df.duplicated(keep="first")

    for idx in df.index[duplicate_mask]:

        flag_record(
            name,
            idx + 2,
            "EXACT_DUPLICATE_RECORD"
        )


# ==================================================
# 7. ATTACH CANONICAL PATIENT KEYS
# ==================================================

patient_key_lookup = (
    patient_mapping
    .set_index("_source_row")
    ["canonical_patient_key"]
    .to_dict()
)

final_cleaned["patient_master"][
    "canonical_patient_key"
] = final_cleaned["patient_master"][
    "_source_row"
].map(patient_key_lookup)

for _, row in final_cleaned["patient_master"].iterrows():

    if pd.isna(row["canonical_patient_key"]):

        flag_record(
            "patient_master",
            row["_source_row"],
            "UNRESOLVED_PATIENT_IDENTITY"
        )


# ==================================================
# 8. VALIDATE MISSING AND CONFLICTING BUSINESS KEYS
# ==================================================

for name, df in final_cleaned.items():

    key = business_keys[name]

    missing = (
        df[key].isna() |
        df[key].astype("string").str.strip().eq("")
    )

    for source_row in df.loc[
        missing, "_source_row"
    ]:

        flag_record(
            name,
            source_row,
            "MISSING_BUSINESS_KEY"
        )

    # Patient identities are handled separately
    # through canonical patient mapping.

    if name == "patient_master":
        continue

    candidate = df[
        ~df["_source_row"].map(
            lambda r: (name, int(r)) in reason_registry
        )
    ]

    duplicate_keys = candidate[key].duplicated(
        keep=False
    )

    for source_row in candidate.loc[
        duplicate_keys, "_source_row"
    ]:

        flag_record(
            name,
            source_row,
            "CONFLICTING_BUSINESS_KEY"
        )


# ==================================================
# 9. CONVERT FINANCIAL AND QUANTITY COLUMNS
# ==================================================

numeric_fields = {
    "bills": [
        "consultation_charge",
        "lab_charge",
        "pharmacy_charge",
        "discount",
        "net_amount"
    ],
    "payments": ["amount"],
    "prescriptions": ["prescribed_quantity"],
    "pharmacy_dispensing": ["dispensed_quantity"]
}

for name, columns in numeric_fields.items():

    df = final_cleaned[name]

    for col in columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        invalid = (
            df[col].isna() |
            df[col].lt(0) |
            ~np.isfinite(df[col])
        )

        if col in [
            "prescribed_quantity",
            "dispensed_quantity"
        ]:

            invalid = invalid | df[col].mod(1).ne(0)

        if col == "prescribed_quantity":

            invalid = invalid | df[col].eq(0)

        for source_row in df.loc[
            invalid, "_source_row"
        ]:

            flag_record(
                name,
                source_row,
                f"INVALID_{col.upper()}"
            )


# ==================================================
# 10. VALIDATE DUPLICATE PAYMENT TRANSACTIONS
# ==================================================

payments = final_cleaned["payments"]

if "transaction_reference" in payments.columns:

    candidates = payments[
        ~payments["_source_row"].map(
            lambda r: (
                "payments", int(r)
            ) in reason_registry
        )
    ]

    duplicate_transactions = (
        candidates["transaction_reference"].notna() &
        candidates["transaction_reference"]
        .duplicated(keep=False)
    )

    for source_row in candidates.loc[
        duplicate_transactions,
        "_source_row"
    ]:

        flag_record(
            "payments",
            source_row,
            "DUPLICATE_TRANSACTION_REFERENCE"
        )


# ==================================================
# 11. FUNCTION TO GET ACCEPTED RECORDS
# ==================================================

def get_accepted(name):

    df = final_cleaned[name]

    accepted_mask = ~df["_source_row"].map(
        lambda r: (
            name, int(r)
        ) in reason_registry
    )

    return df.loc[accepted_mask].copy()


# ==================================================
# 12. REVALIDATE REFERENCES AGAINST ACCEPTED DATA
# ==================================================

# A child record cannot reference a parent record
# that has already been quarantined.

final_relationships = [
    ("appointments", "department_id",
     "department_master", "department_id", True),

    ("visits", "department_id",
     "department_master", "department_id", True),

    ("visits", "appointment_id",
     "appointments", "appointment_id", False),

    ("lab_orders", "visit_id",
     "visits", "visit_id", True),

    ("prescriptions", "visit_id",
     "visits", "visit_id", True),

    ("pharmacy_dispensing", "prescription_id",
     "prescriptions", "prescription_id", True),

    ("bills", "visit_id",
     "visits", "visit_id", True),

    ("payments", "bill_id",
     "bills", "bill_id", True),

    ("admissions_discharge", "visit_id",
     "visits", "visit_id", True)
]

iteration = 0

while True:

    iteration += 1

    previous_count = len(reason_registry)

    # Validate accepted patient identities

    accepted_patients = get_accepted(
        "patient_master"
    )

    valid_patient_keys = set(
        accepted_patients[
            "canonical_patient_key"
        ].dropna()
    )

    for name in [
        "appointments",
        "visits",
        "admissions_discharge"
    ]:

        df = get_accepted(name)

        invalid = ~df[
            "canonical_patient_key"
        ].isin(valid_patient_keys)

        for source_row in df.loc[
            invalid, "_source_row"
        ]:

            flag_record(
                name,
                source_row,
                "PATIENT_PARENT_NOT_ACCEPTED"
            )

    # Validate all remaining parent-child references

    for child, fk, parent, pk, required in final_relationships:

        child_df = get_accepted(child)
        parent_df = get_accepted(parent)

        valid_keys = set(
            parent_df[pk].dropna()
        )

        invalid = (
            child_df[fk].notna() &
            ~child_df[fk].isin(valid_keys)
        )

        if required:

            invalid = (
                invalid |
                child_df[fk].isna()
            )

        for source_row in child_df.loc[
            invalid, "_source_row"
        ]:

            flag_record(
                child,
                source_row,
                f"PARENT_NOT_ACCEPTED_{parent.upper()}"
            )

    if len(reason_registry) == previous_count:
        break

print("Referential validation iterations:", iteration)


# ==================================================
# 13. GENERATE CLEAN AND QUARANTINE DATASETS
# ==================================================

accepted_datasets = {}
quarantined_datasets = {}
final_summary = []

for name, df in final_cleaned.items():

    df = df.copy()

    df["Reason_Code"] = df["_source_row"].map(
        lambda r: "|".join(
            sorted(
                reason_registry.get(
                    (name, int(r)), set()
                )
            )
        )
    )

    rejected_mask = df["Reason_Code"].ne("")

    accepted = df.loc[
        ~rejected_mask
    ].drop(columns=["Reason_Code"]).copy()

    quarantine = df.loc[
        rejected_mask
    ].copy()

    quarantine["Processing_Status"] = "QUARANTINED"

    accepted_datasets[name] = accepted
    quarantined_datasets[name] = quarantine

    accepted.to_csv(
        CLEAN_PATH / f"{name}_cleaned.csv",
        index=False
    )

    quarantine.to_csv(
        QUARANTINE_PATH / f"{name}_quarantine.csv",
        index=False
    )

    total = len(raw_datasets[name])

    difference = (
        total - len(accepted) - len(quarantine)
    )

    final_summary.append({
        "Dataset": name,
        "Source_Records": total,
        "Accepted_Records": len(accepted),
        "Quarantined_Records": len(quarantine),
        "Difference": difference,
        "Acceptance_Percentage": round(
            len(accepted) / total * 100, 2
        ) if total else 0,
        "Validation_Status":
            "PASS" if difference == 0 else "FAIL"
    })

    print(
        f"{name}: "
        f"Accepted={len(accepted):,} | "
        f"Quarantined={len(quarantine):,}"
    )


# ==================================================
# 14. GENERATE FINAL CANONICAL PATIENT MASTER
# ==================================================

final_patient_master = accepted_datasets[
    "patient_master"
].copy()

final_patient_master["_updated_sort"] = (
    pd.to_datetime(
        final_patient_master["updated_at"],
        format="mixed",
        errors="coerce"
    )
)

final_patient_master = (
    final_patient_master
    .sort_values(
        ["_updated_sort", "_source_row"],
        ascending=[False, True]
    )
    .drop_duplicates(
        subset=["canonical_patient_key"],
        keep="first"
    )
    .drop(columns=["_updated_sort"])
)

final_patient_master.to_csv(
    CLEAN_PATH / "canonical_patient_master.csv",
    index=False
)

# Retain only mappings to accepted canonical patients
# and accepted source identities.

accepted_source_rows = set(
    accepted_datasets["patient_master"]["_source_row"]
)

final_cross_reference = (
    patient_cross_reference.loc[
        patient_cross_reference["_source_row"]
        .isin(accepted_source_rows),
        [
            "source_system",
            "source_patient_id",
            "canonical_patient_key"
        ]
    ]
    .dropna()
    .drop_duplicates()
)

final_cross_reference.to_csv(
    CLEAN_PATH / "patient_cross_reference.csv",
    index=False
)


# ==================================================
# 15. GENERATE DOCTOR MASTER FOR MISSION C
# ==================================================

doctor_master = (
    accepted_datasets["appointments"][
        ["doctor_id"]
    ]
    .dropna()
    .drop_duplicates()
    .sort_values("doctor_id")
    .reset_index(drop=True)
)

doctor_master.to_csv(
    CLEAN_PATH / "doctor_master.csv",
    index=False
)


# ==================================================
# 16. GENERATE FINAL CLEANING SUMMARY
# ==================================================

final_cleaning_summary = pd.DataFrame(
    final_summary
)

print("\nFINAL DATA CLEANING SUMMARY")

display(final_cleaning_summary)

final_cleaning_summary.to_csv(
    REPORT_PATH / "final_cleaning_summary.csv",
    index=False
)


# ==================================================
# 17. GENERATE CONSOLIDATED QUARANTINE REPORT
# ==================================================

quarantine_summary = []

for (name, source_row), reasons in sorted(
    reason_registry.items()
):

    quarantine_summary.append({
        "Dataset": name,
        "Source_Row": source_row,
        "Reason_Code": "|".join(sorted(reasons)),
        "Processing_Status": "QUARANTINED"
    })

final_quarantine_report = pd.DataFrame(
    quarantine_summary,
    columns=[
        "Dataset",
        "Source_Row",
        "Reason_Code",
        "Processing_Status"
    ]
)

final_quarantine_report.to_csv(
    REPORT_PATH / "final_quarantine_report.csv",
    index=False
)

display(final_quarantine_report.head(20))


# ==================================================
# 18. FINAL FOREIGN KEY VALIDATION
# ==================================================

fk_validation = []

for child, fk, parent, pk, required in final_relationships:

    child_df = accepted_datasets[child]
    parent_df = accepted_datasets[parent]

    invalid = (
        child_df[fk].notna() &
        ~child_df[fk].isin(
            parent_df[pk].dropna()
        )
    )

    if required:

        invalid = invalid | child_df[fk].isna()

    fk_validation.append({
        "Child_Dataset": child,
        "Foreign_Key": fk,
        "Parent_Dataset": parent,
        "Invalid_References": int(invalid.sum()),
        "Status":
            "PASS" if invalid.sum() == 0 else "FAIL"
    })

final_fk_report = pd.DataFrame(fk_validation)

display(final_fk_report)

final_fk_report.to_csv(
    REPORT_PATH / "final_foreign_key_validation.csv",
    index=False
)


# ==================================================
# 19. VERIFY INCIDENT CONTAINMENT
# ==================================================

incident_13_rows = set(
    incident_13_records["_source_row"]
)

incident_16_rows = set(
    incident_16_records["_source_row"]
)

patient_quarantine_rows = set(
    quarantined_datasets[
        "patient_master"
    ]["_source_row"]
)

pharmacy_quarantine_rows = set(
    quarantined_datasets[
        "pharmacy_dispensing"
    ]["_source_row"]
)

incident_13_pass = (
    incident_13_rows.issubset(
        patient_quarantine_rows
    )
)

incident_16_pass = (
    incident_16_rows.issubset(
        pharmacy_quarantine_rows
    )
)

incident_final_report = pd.DataFrame([
    {
        "Incident_ID": "INCIDENT_13",
        "Incident_Name": "Patient Identity Collision",
        "Affected_Records": len(incident_13_rows),
        "Containment_Status": (
            "PASS" if incident_13_rows
            and incident_13_pass
            else "NOT_TESTED" if not incident_13_rows
            else "FAIL"
        )
    },
    {
        "Incident_ID": "INCIDENT_16",
        "Incident_Name": "Prescription Mismatch",
        "Affected_Records": len(incident_16_rows),
        "Containment_Status": (
            "PASS" if incident_16_rows
            and incident_16_pass
            else "NOT_TESTED" if not incident_16_rows
            else "FAIL"
        )
    }
])

display(incident_final_report)

incident_final_report.to_csv(
    REPORT_PATH / "final_incident_validation.csv",
    index=False
)


# ==================================================
# 20. FINAL RECONCILIATION AND ASSERTIONS
# ==================================================

total_source = sum(
    len(df) for df in raw_datasets.values()
)

total_accepted = sum(
    len(df) for df in accepted_datasets.values()
)

total_quarantined = sum(
    len(df) for df in quarantined_datasets.values()
)

assert total_source == (
    total_accepted + total_quarantined
)

assert final_cleaning_summary[
    "Difference"
].eq(0).all()

assert final_fk_report[
    "Invalid_References"
].eq(0).all()

assert final_patient_master[
    "canonical_patient_key"
].is_unique

assert not final_cross_reference.duplicated(
    subset=["source_system", "source_patient_id"]
).any()

assert set(
    final_cross_reference["canonical_patient_key"]
).issubset(
    set(final_patient_master["canonical_patient_key"])
)

for name in accepted_datasets:

    if name != "patient_master":

        assert accepted_datasets[name][
            business_keys[name]
        ].is_unique

    assert quarantined_datasets[name][
        "Reason_Code"
    ].ne("").all()

assert incident_13_pass
assert incident_16_pass


# ==================================================
# 21. FINAL EXECUTION SUMMARY
# ==================================================

print("\n" + "=" * 70)
print("MISSION B – FINAL EXECUTION SUMMARY")
print("=" * 70)

print("Total source records:", total_source)
print("Total accepted records:", total_accepted)
print("Total quarantined records:", total_quarantined)

print(
    "Unique canonical patients:",
    len(final_patient_master)
)

print("Unique doctors:", len(doctor_master))

print(
    "Unaccounted source records:",
    total_source - total_accepted - total_quarantined
)

print("Foreign key validation: PASSED")
print("Source reconciliation: PASSED")
print("Quarantine reason validation: PASSED")

print("\nCleaned datasets location:")
print(CLEAN_PATH)

print("\nQuarantine datasets location:")
print(QUARANTINE_PATH)

print("\nQUESTION 6 COMPLETED SUCCESSFULLY!")
print("MISSION B – COMPLETED!")


# In[ ]:




