from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd
from src.dq.quarantine import QuarantineManager
from src.etl.extract import extract_initial_batch, load_config, read_csv_raw
from src.etl.incidents import replay_payments_idempotent, run_bills_failure_test, upsert_by_keys
from src.etl.load import save_outputs
from src.etl.transform import clean_table, derive_dim_doctor, detect_cross_source_patient_collisions


def run_initial(cfg: dict) -> None:
    qm = QuarantineManager(cfg["paths"]["quarantine_dir"])
    raw = extract_initial_batch(cfg["paths"]["raw_dir"])
    if not raw:
        raise FileNotFoundError(f"No initial CSVs found in {cfg['paths']['raw_dir']}")

    keys = cfg["keys"]
    cleaned: dict[str, pd.DataFrame] = {}

    for name, df in raw.items():
        if name == "department_master":
            cleaned[name] = df.drop_duplicates().copy()
        elif name == "patient_master":
            cleaned[name] = clean_table(df, name, keys["patient"], qm)
            collisions = detect_cross_source_patient_collisions(cleaned[name])
            qm.record_rejection("patient_master", "cross_source_id_collision", collisions, severity="WARN")
        elif name == "appointments":
            cleaned[name] = clean_table(df, name, keys["appointment"], qm)
        elif name == "visits":
            cleaned[name] = clean_table(df, name, keys["visit"], qm)
        elif name == "lab_orders":
            cleaned[name] = clean_table(df, name, keys["lab_order"], qm)
        elif name == "bills":
            cleaned[name] = clean_table(df, name, keys["bill"], qm)
        elif name == "payments":
            cleaned[name] = clean_table(df, name, keys["payment_ref"], qm)
        else:
            cleaned[name] = df.drop_duplicates().copy()

    appts = cleaned.get("appointments", raw.get("appointments", pd.DataFrame(columns=["doctor_id", "department_id"])))
    depts = cleaned.get("department_master", raw.get("department_master", pd.DataFrame(columns=["department_id"])))
    cleaned["dim_doctor"] = derive_dim_doctor(appts, depts, qm)

    save_outputs(cleaned, cfg["paths"]["output_dir"])
    qm.write_summary()


def run_incident(cfg: dict, batch: str) -> None:
    qm = QuarantineManager(cfg["paths"]["quarantine_dir"])
    inc_dir = Path(cfg["paths"]["incident_dir"])
    out_dir = Path(cfg["paths"]["output_dir"])
    keys = cfg["keys"]

    if batch == "lab_orders_late_result":
        base = read_csv_raw(out_dir / "lab_orders.csv")
        inc = read_csv_raw(inc_dir / "lab_orders_late_result.csv")
        save_outputs({"lab_orders": upsert_by_keys(base, inc, keys["lab_order"])}, out_dir)
    elif batch == "bills_correction":
        base = read_csv_raw(out_dir / "bills.csv")
        inc = read_csv_raw(inc_dir / "bills_correction.csv")
        save_outputs({"bills": upsert_by_keys(base, inc, keys["bill"])}, out_dir)
    elif batch == "patient_master_incremental":
        base = read_csv_raw(out_dir / "patient_master.csv")
        inc = read_csv_raw(inc_dir / "patient_master_incremental.csv")
        save_outputs({"patient_master": upsert_by_keys(base, inc, keys["patient"])}, out_dir)
    elif batch == "payments_replay":
        base = read_csv_raw(out_dir / "payments.csv")
        inc = read_csv_raw(inc_dir / "payments_replay.csv")
        save_outputs({"payments": replay_payments_idempotent(base, inc, qm)}, out_dir)
    elif batch == "bills_failure_test":
        run_bills_failure_test(inc_dir / "bills_failure_test.csv", qm)
    else:
        raise ValueError(f"Unknown incident batch: {batch}")

    qm.write_summary()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["initial", "incident"], required=True)
    parser.add_argument("--batch", default="")
    parser.add_argument("--config", default="config/pipeline.yaml")
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.mode == "initial":
        run_initial(cfg)
    else:
        run_incident(cfg, args.batch)


if __name__ == "__main__":
    main()
