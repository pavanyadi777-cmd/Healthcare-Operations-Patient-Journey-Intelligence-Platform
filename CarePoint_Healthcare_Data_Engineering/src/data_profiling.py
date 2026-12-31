
import pandas as pd
import os

DATA_FOLDER = "data"
REPORT_FOLDER = "documentation"

os.makedirs(REPORT_FOLDER, exist_ok=True)

files = sorted(
    file for file in os.listdir(DATA_FOLDER)
    if file.endswith(".csv")
)

report = []

print("\nCAREPOINT HEALTHCARE - DATA PROFILING")
print("=" * 60)

for file in files:

    file_path = os.path.join(DATA_FOLDER, file)
    df = pd.read_csv(file_path)

    id_column = df.columns[0]

    missing_values = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    duplicate_ids = int(
        df[id_column].dropna().duplicated().sum()
    )

    report.append({
        "Dataset": file,
        "Total Records": len(df),
        "Missing Values": missing_values,
        "Duplicate Rows": duplicate_rows,
        "Duplicate IDs": duplicate_ids
    })

    print(f"\nDataset: {file}")
    print(f"Total Records: {len(df)}")
    print(f"Missing Values: {missing_values}")
    print(f"Duplicate Rows: {duplicate_rows}")
    print(f"Duplicate IDs: {duplicate_ids}")

report_df = pd.DataFrame(report)

report_path = os.path.join(
    REPORT_FOLDER,
    "data_quality_report.csv"
)

report_df.to_csv(report_path, index=False)

print("\n" + "=" * 60)
print("DATA PROFILING COMPLETED")
print(f"Report saved to: {report_path}")
