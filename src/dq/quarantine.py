from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd


class QuarantineManager:
    def __init__(self, quarantine_dir: str | Path) -> None:
        self.quarantine_dir = Path(quarantine_dir)
        self.quarantine_dir.mkdir(parents=True, exist_ok=True)
        self.events: list[dict] = []

    def record_rejection(
        self,
        table_name: str,
        rule_name: str,
        df: pd.DataFrame,
        severity: str = "ERROR",
    ) -> None:
        if df.empty:
            return
        out = df.copy()
        out["_dq_table"] = table_name
        out["_dq_rule"] = rule_name
        out["_dq_severity"] = severity
        out["_dq_ts"] = datetime.now(timezone.utc).isoformat()

        file_path = self.quarantine_dir / f"{table_name}_{rule_name}.csv"
        write_header = not file_path.exists()
        out.to_csv(file_path, mode="a", index=False, header=write_header)

        self.events.append(
            {
                "table": table_name,
                "rule": rule_name,
                "severity": severity,
                "rows": int(len(df)),
                "file": str(file_path),
            }
        )

    def write_summary(self, filename: str = "dq_summary.jsonl") -> Path:
        summary_path = self.quarantine_dir / filename
        run_ts = datetime.now(timezone.utc).isoformat()
        with summary_path.open("a", encoding="utf-8") as f:
            for ev in self.events:
                f.write(json.dumps({"run_ts": run_ts, **ev}) + "\n")
        return summary_path
