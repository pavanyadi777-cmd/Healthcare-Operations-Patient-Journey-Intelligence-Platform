
import os
import getpass
import pandas as pd
import mysql.connector

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

print("CAREPOINT HEALTHCARE DATA WAREHOUSE")
print("=" * 45)

password = getpass.getpass("Enter MySQL root password: ")

# Read CSV files
files = {
    "patients": "patient_master.csv",
    "departments": "department_master.csv",
    "appointments": "appointments.csv",
    "visits": "visits.csv",
    "labs": "lab_orders.csv",
    "prescriptions": "prescriptions.csv",
    "dispensing": "pharmacy_dispensing.csv",
    "admissions": "admissions_discharge.csv",
    "bills": "bills.csv",
    "payments": "payments.csv"
}

data = {}

for name, filename in files.items():
    path = os.path.join(DATA_DIR, filename)
    data[name] = pd.read_csv(path, dtype=str)
    print(f"Read {filename}: {len(data[name])} rows")

# Remove duplicate source IDs
id_columns = {
    "patients": "patient_id",
    "departments": "department_id",
    "appointments": "appointment_id",
    "visits": "visit_id",
    "labs": "lab_order_id",
    "prescriptions": "prescription_id",
    "dispensing": "dispense_id",
    "admissions": "admission_id",
    "bills": "bill_id",
    "payments": "payment_id"
}

for name, id_col in id_columns.items():
    df = data[name]
    df = df.dropna(subset=[id_col])
    df = df.drop_duplicates(subset=[id_col], keep="last")
    data[name] = df

# Create Doctor records from distinct appointment doctor IDs
data["doctors"] = (
    data["appointments"][["doctor_id"]]
    .dropna()
    .drop_duplicates()
)

# Convert date and timestamp columns
date_columns = {
    "patients": ["dob", "registration_date", "updated_at"],
    "appointments": ["appointment_datetime"],
    "visits": [
        "checkin_time", "consultation_start", "consultation_end"
    ],
    "labs": ["ordered_at", "sample_collected_at",
             "result_ready_at", "updated_at"],
    "prescriptions": ["prescribed_at"],
    "dispensing": ["dispensed_at"],
    "admissions": ["admitted_at", "discharged_at"],
    "bills": ["bill_date", "updated_at"],
    "payments": ["payment_datetime"]
}

for name, columns in date_columns.items():
    for column in columns:
        data[name][column] = pd.to_datetime(
            data[name][column], errors="coerce"
        )

# Convert numeric columns
numeric_columns = {
    "prescriptions": ["prescribed_quantity"],
    "dispensing": ["dispensed_quantity"],
    "bills": [
        "consultation_charge", "lab_charge",
        "pharmacy_charge", "discount", "net_amount"
    ],
    "payments": ["amount"]
}

for name, columns in numeric_columns.items():
    for column in columns:
        data[name][column] = pd.to_numeric(
            data[name][column], errors="coerce"
        )

# Prepare the database connection
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=password,
    database="carepoint_healthcare"
)

cursor = conn.cursor()

# Convert pandas values into MySQL-compatible values
def convert_value(value):
    if pd.isna(value):
        return None
    if hasattr(value, "to_pydatetime"):
        return value.to_pydatetime()
    if hasattr(value, "item"):
        return value.item()
    return value

# Clear invalid foreign-key references while retaining the records
def validate_reference(child, column, parent, parent_column):
    valid_ids = set(
        data[parent][parent_column].dropna().tolist()
    )

    invalid = (
        child[column].notna()
        & ~child[column].isin(valid_ids)
    )

    count = int(invalid.sum())
    child.loc[invalid, column] = None

    if count:
        print(f"Unmatched {column} references set to NULL: {count}")

# Validate relationships
validate_reference(data["appointments"], "patient_id",
                   "patients", "patient_id")
validate_reference(data["appointments"], "department_id",
                   "departments", "department_id")
validate_reference(data["appointments"], "doctor_id",
                   "doctors", "doctor_id")

validate_reference(data["visits"], "appointment_id",
                   "appointments", "appointment_id")
validate_reference(data["visits"], "patient_id",
                   "patients", "patient_id")
validate_reference(data["visits"], "department_id",
                   "departments", "department_id")

validate_reference(data["labs"], "visit_id",
                   "visits", "visit_id")
validate_reference(data["prescriptions"], "visit_id",
                   "visits", "visit_id")
validate_reference(data["dispensing"], "prescription_id",
                   "prescriptions", "prescription_id")
validate_reference(data["admissions"], "patient_id",
                   "patients", "patient_id")
validate_reference(data["admissions"], "visit_id",
                   "visits", "visit_id")
validate_reference(data["bills"], "visit_id",
                   "visits", "visit_id")
validate_reference(data["payments"], "bill_id",
                   "bills", "bill_id")

# Target tables and their corresponding source data
load_plan = [
    ("Department", "departments"),
    ("Patient", "patients"),
    ("Doctor", "doctors"),
    ("Appointment", "appointments"),
    ("Visit", "visits"),
    ("Lab_Order", "labs"),
    ("Prescription", "prescriptions"),
    ("Pharmacy_Dispensing", "dispensing"),
    ("Admission", "admissions"),
    ("Bill", "bills"),
    ("Payment", "payments")
]

try:
    # One transaction for the complete warehouse load
    conn.start_transaction()

    for table, name in load_plan:
        df = data[name].copy()

        columns = list(df.columns)
        column_sql = ", ".join(f"`{c}`" for c in columns)
        placeholders = ", ".join(["%s"] * len(columns))

        # Update existing source records if the script is rerun
        updates = ", ".join(
            f"`{c}` = VALUES(`{c}`)" for c in columns
        )

        sql = f"""
            INSERT INTO `{table}` ({column_sql})
            VALUES ({placeholders})
            ON DUPLICATE KEY UPDATE {updates}
        """

        rows = [
            tuple(convert_value(v) for v in row)
            for row in df.itertuples(index=False, name=None)
        ]

        if rows:
            cursor.executemany(sql, rows)

        print(f"Loaded {table}: {len(rows)} source records")

    conn.commit()
    print("\nSUCCESS: All warehouse loads committed.")

except Exception as error:
    conn.rollback()
    print("\nERROR: Warehouse load failed.")
    print("Transaction rolled back:", error)

finally:
    cursor.close()
    conn.close()
    print("Database connection closed.")
