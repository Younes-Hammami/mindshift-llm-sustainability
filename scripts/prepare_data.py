"""Rebuild official profiles and emit a reproducible provenance report (no raw redistribution)."""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.data import BENCH_COLS, NUM_COLS, RAW, prepare


if __name__ == "__main__":
    raw = pd.read_csv(RAW, low_memory=False)
    df = prepare()
    report = {
        "source": "master_environmental_dataset.csv",
        "sha256": hashlib.sha256(RAW.read_bytes()).hexdigest(),
        "raw_rows": len(raw),
        "raw_columns": len(raw.columns),
        "processed_rows": len(df),
        "duplicate_rows_collapsed": len(raw) - len(df),
        "configs": df.config.nunique(),
        "date_min": str(df.date.min().date()),
        "date_max": str(df.date.max().date()),
        "missing_values": {c: int(df[c].isna().sum()) for c in [*BENCH_COLS.values(), *NUM_COLS.values()]},
        "rules": [
            "Missing values retained as unknown, including missing environmental values",
            "Duplicate date/config/length numeric values averaged",
            "No projection or equivalent columns used",
            "Output length never substituted; comparison fallback at most 7 days",
        ],
    }
    assert not df.duplicated(["date", "config", "length"]).any()
    (ROOT / "docs/dataset_provenance.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report, indent=2))
