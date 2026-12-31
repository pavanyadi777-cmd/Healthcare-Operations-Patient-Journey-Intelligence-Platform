from __future__ import annotations

from pathlib import Path
import pandas as pd


def save_outputs(tables: dict[str, pd.DataFrame], output_dir: str | Path) -> None:
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(out_path / f"{name}.csv", index=False)
