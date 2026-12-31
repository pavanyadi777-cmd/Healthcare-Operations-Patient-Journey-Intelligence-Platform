#!/usr/bin/env python
# coding: utf-8

# In[1]:


'''DAY 10 – HEALTHCARE DATA ENGINEERING HACKATHON

 Mission A – Source Profiling and Data Discovery

Project: Healthcare Operations & Patient Journey Intelligence Platform

Contributor: Gorlamandala Nanda Sai
HCL ID: HCLTFP2262836
College ID: 23BTRCL042
Department: CSE – AI & ML

Technologies: Python, Pandas, Jupyter Notebook'''


# In[2]:


import pandas as pd
import numpy as np
import os
from pathlib import Path
from IPython.display import display

pd.set_option("display.max_columns", None)

print("Libraries imported successfully!")


# In[3]:


import pandas as pd
import numpy as np
from pathlib import Path
from IPython.display import display

# Dataset folder
BASE_PATH = Path(
    "/Users/gorlamandalanandasai/Desktop/CarePoint_Healthcare_Datasets"
)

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

# Load all datasets
datasets = {}

for name in file_names:
    file_path = BASE_PATH / f"{name}.csv"
    datasets[name] = pd.read_csv(file_path, dtype=str)

    print(f"Loaded: {name}.csv | Rows: {len(datasets[name]):,}")

print("\nAll 10 source datasets loaded successfully!")


# In[4]:


INCIDENT_PATH = BASE_PATH / "incident_batches"

incident_files = [
    "bills_correction",
    "bills_failure_test",
    "lab_orders_late_result",
    "patient_master_incremental",
    "payments_replay"
]

incident_datasets = {}

for name in incident_files:
    incident_datasets[name] = pd.read_csv(
        INCIDENT_PATH / f"{name}.csv",
        dtype=str
    )

    print(
        f"Loaded: {name}.csv | "
        f"Rows: {len(incident_datasets[name]):,}"
    )

print("\nAll incident batches loaded successfully!")


# In[5]:


overview = []

for name, df in datasets.items():
    overview.append({
        "Dataset": name,
        "Total_Rows": len(df),
        "Total_Columns": len(df.columns),
        "Missing_Values": df.isnull().sum().sum(),
        "Duplicate_Rows": df.duplicated().sum()
    })

dataset_overview = pd.DataFrame(overview)

display(dataset_overview)

print("Total Datasets:", len(datasets))
print("Total Records:", dataset_overview["Total_Rows"].sum())


# In[6]:


for name, df in datasets.items():

    print("\n" + "=" * 80)
    print(f"DATASET: {name.upper()}")
    print("=" * 80)

    display(df.head())


# In[7]:


REPORT_PATH = BASE_PATH / "reports"
CLEAN_PATH = BASE_PATH / "cleaned_data"
QUARANTINE_PATH = BASE_PATH / "quarantine"

for folder in [REPORT_PATH, CLEAN_PATH, QUARANTINE_PATH]:
    folder.mkdir(parents=True, exist_ok=True)
    print(f"Folder ready: {folder.name}")

# Save initial overview
dataset_overview.to_csv(
    REPORT_PATH / "dataset_overview.csv",
    index=False
)

print("\nDataset overview exported successfully!")


# In[8]:


## Question 1 – Load all files with Python/Pandas and create a source profiling report.
import pandas as pd
import numpy as np
from pathlib import Path
from IPython.display import display

BASE_PATH = Path(
    "/Users/gorlamandalanandasai/Desktop/CarePoint_Healthcare_Datasets"
)

REPORT_PATH = BASE_PATH / "reports"
REPORT_PATH.mkdir(exist_ok=True)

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

datasets = {}
profile = []

for name in file_names:

    df = pd.read_csv(
        BASE_PATH / f"{name}.csv",
        dtype=str
    )

    datasets[name] = df

    profile.append({
        "Dataset": name,
        "Rows": len(df),
        "Columns": len(df.columns),
        "Missing_Values": df.isna().sum().sum(),
        "Duplicate_Rows": df.duplicated().sum()
    })

source_profile = pd.DataFrame(profile)

display(source_profile)

source_profile.to_csv(
    REPORT_PATH / "source_profile_summary.csv",
    index=False
)

print("Total datasets loaded:", len(datasets))
print("Total records:", source_profile["Rows"].sum())
print("Source profiling report generated successfully!")


# In[9]:


## Question 2 – Report row count, columns, data types, null percentage, duplicate count and distinct business-key count for each source.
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

detailed_profile = []
key_profile = []

for name, df in datasets.items():

    inferred_df = pd.read_csv(
        BASE_PATH / f"{name}.csv",
        low_memory=False
    )

    key = business_keys[name]

    key_profile.append({
        "Dataset": name,
        "Row_Count": len(df),
        "Column_Count": len(df.columns),
        "Business_Key": key,
        "Distinct_Business_Keys": df[key].nunique(),
        "Duplicate_Rows": df.duplicated().sum(),
        "Duplicate_Key_Rows": (
            df[key].notna() &
            df[key].duplicated(keep=False)
        ).sum(),
        "Missing_Keys": df[key].isna().sum()
    })

    for column in df.columns:

        detailed_profile.append({
            "Dataset": name,
            "Column_Name": column,
            "Data_Type": str(inferred_df[column].dtype),
            "Row_Count": len(df),
            "Null_Count": df[column].isna().sum(),
            "Null_Percentage": round(
                df[column].isna().mean() * 100, 2
            ),
            "Distinct_Values": df[column].nunique()
        })

column_report = pd.DataFrame(detailed_profile)
business_key_report = pd.DataFrame(key_profile)

print("COLUMN LEVEL PROFILING")
display(column_report)

print("BUSINESS KEY AND DUPLICATE ANALYSIS")
display(business_key_report)

column_report.to_csv(
    REPORT_PATH / "column_profiling_report.csv",
    index=False
)

business_key_report.to_csv(
    REPORT_PATH / "business_key_report.csv",
    index=False
)

print("Detailed profiling reports generated successfully!")


# In[10]:


## Question 3 – Identify inconsistent date formats, invalid statuses, missing foreign keys and suspicious financial values.
# QUESTION 3 – DATA VALIDATION AND ISSUE DISCOVERY

issues = []

def record_issues(name, column, mask, reason):
    df = datasets[name]

    for idx in df.index[mask.fillna(False)]:
        issues.append({
            "Dataset": name,
            "Source_Row": idx + 2,
            "Business_Key": df.loc[idx, business_keys[name]],
            "Column": column,
            "Original_Value": df.loc[idx, column],
            "Issue": reason
        })


# ==================================================
# 1. INCONSISTENT DATE FORMATS
# ==================================================

date_columns = {
    "patient_master": [
        "dob", "registration_date", "updated_at"
    ],
    "appointments": ["appointment_datetime"],
    "visits": [
        "checkin_time", "consultation_start",
        "consultation_end"
    ],
    "lab_orders": [
        "ordered_at", "sample_collected_at",
        "result_ready_at"
    ],
    "prescriptions": ["prescribed_at"],
    "pharmacy_dispensing": ["dispensed_at"],
    "bills": ["bill_date"],
    "payments": ["payment_datetime"],
    "admissions_discharge": [
        "admitted_at", "discharged_at"
    ]
}

date_results = []

for name, columns in date_columns.items():

    df = datasets[name]

    for col in columns:

        original = df[col].str.strip()

        parsed = pd.to_datetime(
            original,
            format="mixed",
            errors="coerce"
        )

        invalid = original.notna() & parsed.isna()

        inconsistent = (
            original.notna() &
            parsed.notna() &
            ~original.str.fullmatch(
                r"\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2})?)?",
                na=False
            )
        )

        date_results.append({
            "Dataset": name,
            "Column": col,
            "Missing_Dates": original.isna().sum(),
            "Invalid_Dates": invalid.sum(),
            "Inconsistent_Formats": inconsistent.sum()
        })

        record_issues(
            name, col, invalid, "INVALID_DATE"
        )

        record_issues(
            name, col, inconsistent,
            "INCONSISTENT_DATE_FORMAT"
        )

date_report = pd.DataFrame(date_results)

print("=" * 70)
print("1. DATE FORMAT VALIDATION")
print("=" * 70)

display(date_report)


# ==================================================
# 2. INVALID STATUS IDENTIFICATION
# ==================================================

# Proposed business status rules.
# Review unexpected values before cleaning.

status_rules = {
    "appointments": (
        "status",
        ["SCHEDULED", "BOOKED", "COMPLETED",
         "CANCELLED", "NO_SHOW", "CONFIRMED",
         "RESCHEDULED", "PENDING", "CHECKED_IN"]
    ),
    "visits": (
        "visit_status",
        ["COMPLETED", "IN_PROGRESS", "CANCELLED",
         "CHECKED_IN", "PENDING", "OPEN", "CLOSED"]
    ),
    "lab_orders": (
        "lab_status",
        ["ORDERED", "PENDING", "COMPLETED",
         "RESULT_READY", "SAMPLE_COLLECTED",
         "CANCELLED", "PROCESSING"]
    ),
    "prescriptions": (
        "prescription_status",
        ["ACTIVE", "COMPLETED", "CANCELLED",
         "PENDING", "ISSUED", "PRESCRIBED"]
    ),
    "pharmacy_dispensing": (
        "dispense_status",
        ["DISPENSED", "PARTIAL", "COMPLETED",
         "PENDING", "CANCELLED", "PARTIALLY_DISPENSED"]
    ),
    "bills": (
        "bill_status",
        ["PAID", "UNPAID", "PARTIAL",
         "PENDING", "CANCELLED", "ISSUED",
         "OPEN", "CLOSED", "CORRECTED",
         "PARTIALLY_PAID", "GENERATED"]
    ),
    "payments": (
        "payment_status",
        ["SUCCESS", "SUCCESSFUL", "COMPLETED",
         "FAILED", "PENDING", "REFUNDED"]
    ),
    "admissions_discharge": (
        "discharge_status",
        ["ADMITTED", "DISCHARGED", "PENDING",
         "ACTIVE", "NOT_DISCHARGED"]
    )
}

status_results = []

for name, (col, allowed) in status_rules.items():

    df = datasets[name]

    normalized = (
        df[col]
        .str.strip()
        .str.upper()
        .str.replace(r"[\s-]+", "_", regex=True)
        .replace({
            "CANCELED": "CANCELLED",
            "NOSHOW": "NO_SHOW"
        })
    )

    unexpected = (
        normalized.notna() &
        ~normalized.isin(allowed)
    )

    inconsistent = (
        df[col].notna() &
        df[col].ne(normalized) &
        normalized.isin(allowed)
    )

    status_results.append({
        "Dataset": name,
        "Status_Column": col,
        "Missing_Status": df[col].isna().sum(),
        "Inconsistent_Status": inconsistent.sum(),
        "Unexpected_Status": unexpected.sum(),
        "Unexpected_Values": ", ".join(
            sorted(normalized[unexpected].unique())
        )
    })

    record_issues(
        name, col, unexpected,
        "UNEXPECTED_STATUS_REVIEW"
    )

    record_issues(
        name, col, inconsistent,
        "INCONSISTENT_STATUS"
    )

    record_issues(
        name, col, df[col].isna(),
        "MISSING_STATUS"
    )

status_report = pd.DataFrame(status_results)

print("\n" + "=" * 70)
print("2. STATUS VALIDATION")
print("=" * 70)

display(status_report)


# ==================================================
# 3. MISSING FOREIGN KEY IDENTIFICATION
# ==================================================

relationships = [
    ("appointments", "patient_id",
     "patient_master", "patient_id", True),

    ("appointments", "department_id",
     "department_master", "department_id", True),

    ("visits", "patient_id",
     "patient_master", "patient_id", True),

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

    ("admissions_discharge", "patient_id",
     "patient_master", "patient_id", True),

    ("admissions_discharge", "visit_id",
     "visits", "visit_id", True)
]

fk_results = []

for child, fk, parent, pk, required in relationships:

    child_df = datasets[child]
    parent_df = datasets[parent]

    child_keys = child_df[fk].str.strip().str.upper()

    valid_keys = set(
        parent_df[pk]
        .dropna()
        .str.strip()
        .str.upper()
    )

    missing = child_keys.isna() | child_keys.eq("")

    invalid = (
        ~missing &
        ~child_keys.isin(valid_keys)
    )

    fk_results.append({
        "Child_Dataset": child,
        "Foreign_Key": fk,
        "Parent_Dataset": parent,
        "Required": required,
        "Missing_References": missing.sum(),
        "Invalid_References": invalid.sum()
    })

    record_issues(
        child, fk, invalid,
        "INVALID_FOREIGN_KEY"
    )

    if required:
        record_issues(
            child, fk, missing,
            "MISSING_FOREIGN_KEY"
        )
    else:
        record_issues(
            child, fk, missing,
            "OPTIONAL_LINK_REVIEW"
        )

fk_report = pd.DataFrame(fk_results)

print("\n" + "=" * 70)
print("3. FOREIGN KEY VALIDATION")
print("=" * 70)

display(fk_report)


# ==================================================
# 4. SUSPICIOUS FINANCIAL VALUES
# ==================================================

financial_results = []

financial_columns = {
    "bills": [
        "consultation_charge",
        "lab_charge",
        "pharmacy_charge",
        "discount",
        "net_amount"
    ],
    "payments": ["amount"]
}

for name, columns in financial_columns.items():

    df = datasets[name]

    for col in columns:

        numeric = pd.to_numeric(
            df[col], errors="coerce"
        )

        negative = numeric.lt(0)

        invalid = (
            df[col].notna() &
            numeric.isna()
        )

        financial_results.append({
            "Dataset": name,
            "Column": col,
            "Negative_Values": negative.sum(),
            "Invalid_Numeric_Values": invalid.sum(),
            "Missing_Values": df[col].isna().sum()
        })

        record_issues(
            name, col, negative,
            "NEGATIVE_FINANCIAL_VALUE"
        )

        record_issues(
            name, col, invalid,
            "INVALID_NUMERIC_VALUE"
        )

        record_issues(
            name, col, df[col].isna(),
            "MISSING_FINANCIAL_VALUE"
        )

financial_report = pd.DataFrame(financial_results)


# Validate calculated bill amount

bills = datasets["bills"].copy()

for col in financial_columns["bills"]:
    bills[col] = pd.to_numeric(
        bills[col], errors="coerce"
    )

bills["gross_amount"] = (
    bills["consultation_charge"] +
    bills["lab_charge"] +
    bills["pharmacy_charge"]
)

bills["expected_net_amount"] = (
    bills["gross_amount"] - bills["discount"]
)

bills["difference"] = (
    bills["net_amount"] -
    bills["expected_net_amount"]
).round(2)

bill_mismatch = bills["difference"].abs().gt(0.01)

invalid_discount = (
    bills["discount"] > bills["gross_amount"]
)

record_issues(
    "bills", "net_amount", bill_mismatch,
    "BILL_AMOUNT_MISMATCH"
)

record_issues(
    "bills", "discount", invalid_discount,
    "DISCOUNT_EXCEEDS_GROSS_AMOUNT"
)

billing_mismatch_report = bills.loc[
    bill_mismatch | invalid_discount
].copy()

print("\n" + "=" * 70)
print("4. FINANCIAL VALIDATION")
print("=" * 70)

display(financial_report)

print("Incorrect bill totals:", bill_mismatch.sum())
print("Excessive discounts:", invalid_discount.sum())

display(billing_mismatch_report.head(10))


# ==================================================
# 5. CONSOLIDATED ISSUE REPORT
# ==================================================

issue_report = pd.DataFrame(
    issues,
    columns=[
        "Dataset", "Source_Row", "Business_Key",
        "Column", "Original_Value", "Issue"
    ]
)

issue_summary = (
    issue_report
    .groupby(["Dataset", "Issue"])
    .size()
    .reset_index(name="Issue_Count")
)

print("\n" + "=" * 70)
print("CONSOLIDATED DATA QUALITY ISSUES")
print("=" * 70)

display(issue_summary)

print("Total issue occurrences:", len(issue_report))

print(
    "Total affected source records:",
    issue_report[
        ["Dataset", "Source_Row"]
    ].drop_duplicates().shape[0]
)


# ==================================================
# 6. EXPORT ALL VALIDATION REPORTS
# ==================================================

reports = {
    "date_validation_report.csv": date_report,
    "status_validation_report.csv": status_report,
    "foreign_key_validation_report.csv": fk_report,
    "financial_validation_report.csv": financial_report,
    "billing_mismatch_report.csv": billing_mismatch_report,
    "source_issue_report.csv": issue_report,
    "source_issue_summary.csv": issue_summary
}

for filename, report in reports.items():

    report.to_csv(
        REPORT_PATH / filename,
        index=False
    )

    print(f"Exported: {filename}")

print("\nQUESTION 3 COMPLETED SUCCESSFULLY!")
print("Reports saved at:", REPORT_PATH)


# In[11]:


# QUESTION 4 – SOURCE-TO-TARGET MAPPING AND BUSINESS GRAIN

# ==================================================
# 1. DEFINE TARGET TABLES AND BUSINESS GRAIN
# ==================================================

table_mapping = {
    "patient_master": (
        "Patient",
        "One patient record per source patient identity"
    ),
    "appointments": (
        "Appointment",
        "One appointment per appointment ID"
    ),
    "visits": (
        "Visit",
        "One hospital visit per visit ID"
    ),
    "lab_orders": (
        "Lab_Order",
        "One laboratory test order per lab order ID"
    ),
    "prescriptions": (
        "Prescription",
        "One medicine prescription per prescription ID"
    ),
    "pharmacy_dispensing": (
        "Pharmacy_Dispensing",
        "One medicine dispensing event per dispense ID"
    ),
    "bills": (
        "Bill",
        "One bill per bill ID"
    ),
    "payments": (
        "Payment",
        "One payment transaction per payment ID"
    ),
    "admissions_discharge": (
        "Admission",
        "One inpatient admission per admission ID"
    ),
    "department_master": (
        "Department",
        "One hospital department per department ID"
    )
}


# ==================================================
# 2. DEFINE TARGET DATA TYPES
# ==================================================

financial_fields = [
    "consultation_charge",
    "lab_charge",
    "pharmacy_charge",
    "discount",
    "net_amount",
    "amount"
]

quantity_fields = [
    "prescribed_quantity",
    "dispensed_quantity"
]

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
    "ingestion_time",
    "ingested_at"
]

def get_target_type(column):

    if column in financial_fields:
        return "DECIMAL(12,2)"

    elif column in quantity_fields:
        return "INT"

    elif column in date_fields:
        return "DATE"

    elif column in timestamp_fields:
        return "DATETIME"

    elif column == "active_flag":
        return "BOOLEAN"

    elif column.endswith("_id"):
        return "VARCHAR(50)"

    elif "status" in column:
        return "VARCHAR(30)"

    elif column == "gender_code":
        return "VARCHAR(20)"

    elif column.endswith("_code"):
        return "VARCHAR(50)"

    else:
        return "VARCHAR(255)"


# ==================================================
# 3. DEFINE TRANSFORMATION RULES
# ==================================================

def get_transformation(column):

    if column == "patient_id":
        return (
            "Standardize source ID and resolve "
            "canonical patient identity"
        )

    elif column in financial_fields:
        return (
            "Convert to decimal and validate "
            "financial values"
        )

    elif column in quantity_fields:
        return (
            "Convert to integer and validate quantity"
        )

    elif column in date_fields:
        return "Standardize to YYYY-MM-DD"

    elif column in timestamp_fields:
        return "Standardize to YYYY-MM-DD HH:MM:SS"

    elif "status" in column:
        return "Normalize using approved status mapping"

    elif column.endswith("_id"):
        return "Trim spaces and standardize identifier"

    elif column == "active_flag":
        return "Convert valid source flags to Boolean"

    elif column.endswith("_code"):
        return "Trim and standardize code"

    else:
        return "Trim whitespace and handle missing values"


# ==================================================
# 4. GENERATE COLUMN-LEVEL SOURCE-TO-TARGET MAPPING
# ==================================================

mapping_records = []

for name, df in datasets.items():

    target_table, grain = table_mapping[name]

    for column in df.columns:

        key_role = "ATTRIBUTE"

        if column == business_keys[name]:
            key_role = "SOURCE BUSINESS KEY"

        elif column.endswith("_id"):
            key_role = "REFERENCE / IDENTIFIER"

        mapping_records.append({
            "Source_File": f"{name}.csv",
            "Source_Column": column,
            "Source_Data_Type": str(df[column].dtype),
            "Target_Table": target_table,
            "Target_Column": column.lower().strip(),
            "Target_Data_Type": get_target_type(column),
            "Key_Role": key_role,
            "Transformation_Rule": get_transformation(column),
            "Business_Grain": grain
        })

source_target_mapping = pd.DataFrame(mapping_records)

print("=" * 70)
print("SOURCE-TO-TARGET MAPPING")
print("=" * 70)

display(source_target_mapping)


# ==================================================
# 5. GENERATE BUSINESS GRAIN REPORT
# ==================================================

grain_records = []

for name, df in datasets.items():

    target_table, grain = table_mapping[name]

    grain_records.append({
        "Source_File": f"{name}.csv",
        "Target_Table": target_table,
        "Business_Key": business_keys[name],
        "Business_Grain": grain,
        "Total_Source_Rows": len(df),
        "Distinct_Business_Keys": df[
            business_keys[name]
        ].nunique()
    })

business_grain_report = pd.DataFrame(grain_records)

print("\n" + "=" * 70)
print("BUSINESS GRAIN REPORT")
print("=" * 70)

display(business_grain_report)


# ==================================================
# 6. DOCUMENT DERIVED WAREHOUSE TABLES AND KEYS
# ==================================================

derived_mapping = pd.DataFrame([
    {
        "Target_Table": "Patient",
        "Target_Column": "canonical_patient_key",
        "Source": "Patient identity resolution",
        "Rule": "Generate canonical patient key"
    },
    {
        "Target_Table": "Patient_Cross_Reference",
        "Target_Column": "canonical_patient_key",
        "Source": "patient_master.csv",
        "Rule": "Map source system and patient ID to canonical key"
    },
    {
        "Target_Table": "Doctor",
        "Target_Column": "doctor_id",
        "Source": "appointments.csv",
        "Rule": "Extract distinct valid doctor identifiers"
    }
])

print("\nDERIVED WAREHOUSE MAPPING")

display(derived_mapping)


# ==================================================
# 7. EXPORT REPORTS
# ==================================================

source_target_mapping.to_csv(
    REPORT_PATH / "source_to_target_mapping.csv",
    index=False
)

business_grain_report.to_csv(
    REPORT_PATH / "business_grain_report.csv",
    index=False
)

derived_mapping.to_csv(
    REPORT_PATH / "derived_warehouse_mapping.csv",
    index=False
)

print("\nReports generated successfully!")

print("Total source datasets:", len(datasets))
print("Total mapped columns:", len(source_target_mapping))

print("\nQUESTION 4 COMPLETED SUCCESSFULLY!")


# In[12]:


# QUESTION 5 – INVALID RECORD CLASSIFICATION

# ==================================================
# 1. COLLECT PREVIOUSLY IDENTIFIED ISSUES
# ==================================================

classification_report = issue_report.copy()

additional_issues = []

def add_issue(name, column, mask, reason):

    df = datasets[name]

    for idx in df.index[mask.fillna(False)]:

        additional_issues.append({
            "Dataset": name,
            "Source_Row": idx + 2,
            "Business_Key": df.loc[idx, business_keys[name]],
            "Column": column,
            "Original_Value": df.loc[idx, column],
            "Issue": reason
        })


# ==================================================
# 2. IDENTIFY MISSING AND DUPLICATE BUSINESS KEYS
# ==================================================

for name, df in datasets.items():

    key = business_keys[name]

    missing_key = (
        df[key].isna() |
        df[key].str.strip().eq("")
    )

    exact_duplicates = df.duplicated(keep="first")

    normalized_key = df[key].str.strip().str.upper()

    duplicate_keys = (
        ~missing_key &
        normalized_key.duplicated(keep=False) &
        ~exact_duplicates
    )

    add_issue(
        name, key, missing_key,
        "MISSING_BUSINESS_KEY"
    )

    add_issue(
        name, key, exact_duplicates,
        "EXACT_DUPLICATE_RECORD"
    )

    add_issue(
        name, key, duplicate_keys,
        "DUPLICATE_BUSINESS_KEY"
    )


# ==================================================
# 3. IDENTIFY INVALID QUANTITIES
# ==================================================

quantity_rules = {
    "prescriptions": "prescribed_quantity",
    "pharmacy_dispensing": "dispensed_quantity"
}

for name, column in quantity_rules.items():

    df = datasets[name]

    quantity = pd.to_numeric(
        df[column], errors="coerce"
    )

    invalid = (
        quantity.isna() |
        quantity.lt(0) |
        quantity.mod(1).ne(0)
    )

    if name == "prescriptions":
        invalid = invalid | quantity.eq(0)

    add_issue(
        name, column, invalid,
        "INVALID_QUANTITY"
    )


# ==================================================
# 4. IDENTIFY INVALID TIMESTAMP ORDER
# ==================================================

chronology_rules = [
    ("visits", "checkin_time", "consultation_start"),
    ("visits", "consultation_start", "consultation_end"),
    ("lab_orders", "ordered_at", "sample_collected_at"),
    ("lab_orders", "sample_collected_at", "result_ready_at"),
    ("admissions_discharge", "admitted_at", "discharged_at")
]

for name, start_col, end_col in chronology_rules:

    df = datasets[name]

    start = pd.to_datetime(
        df[start_col],
        format="mixed",
        errors="coerce"
    )

    end = pd.to_datetime(
        df[end_col],
        format="mixed",
        errors="coerce"
    )

    invalid = (
        start.notna() &
        end.notna() &
        end.lt(start)
    )

    add_issue(
        name, end_col, invalid,
        "INVALID_TIMESTAMP_ORDER"
    )


# ==================================================
# 5. COMBINE ALL IDENTIFIED ISSUES
# ==================================================

classification_report = pd.concat(
    [
        classification_report,
        pd.DataFrame(
            additional_issues,
            columns=issue_report.columns
        )
    ],
    ignore_index=True
).drop_duplicates()


# ==================================================
# 6. DEFINE CLASSIFICATION RULES
# ==================================================

classification_rules = {

    # Correctable records
    "INCONSISTENT_STATUS": "Corrected",

    # Records requiring quarantine
    "INVALID_DATE": "Quarantined",
    "INVALID_FOREIGN_KEY": "Quarantined",
    "MISSING_FOREIGN_KEY": "Quarantined",
    "NEGATIVE_FINANCIAL_VALUE": "Quarantined",
    "INVALID_NUMERIC_VALUE": "Quarantined",
    "MISSING_FINANCIAL_VALUE": "Quarantined",
    "BILL_AMOUNT_MISMATCH": "Quarantined",
    "DISCOUNT_EXCEEDS_GROSS_AMOUNT": "Quarantined",
    "INVALID_QUANTITY": "Quarantined",
    "INVALID_TIMESTAMP_ORDER": "Quarantined",

    # Records requiring further investigation
    "INCONSISTENT_DATE_FORMAT": "Unresolved",
    "UNEXPECTED_STATUS_REVIEW": "Unresolved",
    "MISSING_STATUS": "Unresolved",
    "DUPLICATE_BUSINESS_KEY": "Unresolved",
    "OPTIONAL_LINK_REVIEW": "Unresolved",

    # Records proposed for rejection
    "MISSING_BUSINESS_KEY": "Rejected",
    "EXACT_DUPLICATE_RECORD": "Rejected"
}

classification_report["Classification"] = (
    classification_report["Issue"]
    .map(classification_rules)
    .fillna("Unresolved")
)

classification_report["Processing_Status"] = (
    "Pending Mission B"
)


# ==================================================
# 7. DEFINE RECOMMENDED ACTIONS
# ==================================================

action_mapping = {
    "Corrected": "Apply safe standardization",
    "Quarantined": "Isolate record and validate",
    "Unresolved": "Investigate before accepting",
    "Rejected": "Exclude from trusted data and retain evidence"
}

classification_report["Recommended_Action"] = (
    classification_report["Classification"]
    .map(action_mapping)
)

print("=" * 70)
print("INVALID RECORD CLASSIFICATION REPORT")
print("=" * 70)

display(classification_report.head(30))


# ==================================================
# 8. ASSIGN ONE CLASSIFICATION PER SOURCE ROW
# ==================================================

# Highest priority takes precedence when a row
# contains multiple issues.

priority = {
    "Corrected": 1,
    "Unresolved": 2,
    "Quarantined": 3,
    "Rejected": 4
}

classification_report["Priority"] = (
    classification_report["Classification"]
    .map(priority)
)

record_classification = (
    classification_report
    .sort_values("Priority", ascending=False)
    .drop_duplicates(
        subset=["Dataset", "Source_Row"]
    )
    .copy()
)


# ==================================================
# 9. CLASSIFICATION SUMMARY
# ==================================================

categories = [
    "Corrected",
    "Quarantined",
    "Unresolved",
    "Rejected"
]

classification_summary = pd.crosstab(
    record_classification["Dataset"],
    record_classification["Classification"]
).reindex(
    index=list(datasets.keys()),
    columns=categories,
    fill_value=0
)

classification_summary["Total_Affected"] = (
    classification_summary[categories].sum(axis=1)
)

classification_summary = (
    classification_summary.reset_index()
)

print("\nCLASSIFICATION SUMMARY")

display(classification_summary)


# ==================================================
# 10. SOURCE RECORD RECONCILIATION
# ==================================================

reconciliation_records = []

for name, df in datasets.items():

    affected = record_classification[
        record_classification["Dataset"] == name
    ]

    counts = affected["Classification"].value_counts()

    corrected = int(counts.get("Corrected", 0))
    quarantined = int(counts.get("Quarantined", 0))
    unresolved = int(counts.get("Unresolved", 0))
    rejected = int(counts.get("Rejected", 0))

    total = len(df)

    no_detected_issues = total - len(affected)

    accounted = (
        no_detected_issues +
        corrected +
        quarantined +
        unresolved +
        rejected
    )

    reconciliation_records.append({
        "Dataset": name,
        "Total_Source_Records": total,
        "No_Detected_Issues": no_detected_issues,
        "Corrected_Proposed": corrected,
        "Quarantined_Proposed": quarantined,
        "Unresolved": unresolved,
        "Rejected_Proposed": rejected,
        "Total_Accounted": accounted,
        "Difference": total - accounted,
        "Reconciliation_Status":
            "PASS" if total == accounted else "FAIL"
    })

reconciliation_report = pd.DataFrame(
    reconciliation_records
)

print("\nSOURCE RECORD RECONCILIATION")

display(reconciliation_report)


# ==================================================
# 11. EXPORT CLASSIFICATION REPORTS
# ==================================================

classification_report.to_csv(
    REPORT_PATH / "invalid_record_classification.csv",
    index=False
)

record_classification.to_csv(
    REPORT_PATH / "record_level_classification.csv",
    index=False
)

classification_summary.to_csv(
    REPORT_PATH / "classification_summary.csv",
    index=False
)

reconciliation_report.to_csv(
    REPORT_PATH / "source_record_reconciliation.csv",
    index=False
)


# ==================================================
# 12. FINAL VALIDATION
# ==================================================

assert reconciliation_report["Difference"].eq(0).all()

print("\n" + "=" * 70)
print("MISSION A – FINAL EXECUTION SUMMARY")
print("=" * 70)

print("Total datasets:", len(datasets))

print(
    "Total source records:",
    sum(len(df) for df in datasets.values())
)

print(
    "Total detected issue occurrences:",
    len(classification_report)
)

print(
    "Total affected records:",
    len(record_classification)
)

print("Original source records deleted: 0")
print("Source reconciliation: PASSED")
print("All classification reports exported!")

print("\nQUESTION 5 COMPLETED SUCCESSFULLY!")
print("MISSION A – COMPLETED!")


# In[ ]:




