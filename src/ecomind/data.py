"""Dataset preparation and access.

Raw CSV  ->  data/processed/profiles.parquet  (one row per date x config x length)
A "config" is a dataset `Model` name. It already encodes reasoning effort
("GPT-5 (low)") and deployment variant ("Llama 3.1 70B Latency Optimized").

Cleaning rules (all verified on the CSV):
- benchmarks are text: "76%" -> 76, "--" -> NaN (unknown, never 0), unicode minus "−" -> "-"
- tokens/s columns contain thousands separators ("1,079")
- 519 duplicate (date, Model, length) keys (DeepSeek, measured twice) -> numeric mean
- Missing footprints remain unknown; routing requires known finite footprints.
- projection / equivalent columns are NOT used (the 100B columns are 10x instead of 100x
  before 2026-10-20); scale-ups are recomputed from per-query values
- Intelligence Index was rescaled in Jan-Feb 2026 -> only ever compared on the SAME date
- infrastructure parameters (CIF, WUE) change over time for a host -> same-date comparison
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "master_environmental_dataset.csv"
PROFILES = ROOT / "data" / "processed" / "profiles.parquet"

LENGTHS = ["Short", "Medium", "Long", "Extra Long"]
LENGTH_TOKENS = {"Short": 300, "Medium": 1000, "Long": 1500, "Extra Long": 2000}

# raw column -> short name
ID_COLS = {
    "Model": "config",
    "API ID": "api_id",
    "Company": "company",
    "Size": "size",
    "Hardware": "hardware",
    "Host": "host",
    "length": "length",
    "Query Length": "out_tokens",
}
BENCH_COLS = {
    "Artificial Analysis Intelligence Index": "q_index",
    "LiveCodeBench (Coding)": "q_livecodebench",
    "SciCode (Coding)": "q_scicode",
    "GPQA Diamond (Scientific Reasoning)": "q_gpqa",
    "Humanity's Last Exam (Reasoning & Knowledge)": "q_hle",
    "IFBench (Instruction Following)": "q_ifbench",
    "AA-LCR (Long Context Reasoning)": "q_lcr",
    "AIME 2025 (Competition Math)": "q_aime25",
    "𝜏²-Bench Telecom (Agentic Tool Use)": "q_tau2",
    "Terminal-Bench Hard (Agentic Coding & Terminal Use)": "q_terminal",
}
NUM_COLS = {
    "First AnswerToken (s)": "ttft_s",
    "MedianTokens/s": "tps",
    "PUE": "pue",
    "CIF": "cif",
    "WUE (Site)": "wue_site",
    "WUE (Source)": "wue_source",
    "Mean Combined Energy (Wh)": "energy_wh",
    "Std Combined Energy (Wh)": "energy_std",
    "Mean Combined Carbon (gCO2e)": "carbon_g",
    "Std Combined Carbon (gCO2e)": "carbon_std",
    "Mean Combined Water (Site & Source, mL)": "water_ml",
    "Std Combined Water (Site & Source, mL)": "water_std",
}
METRICS = {
    "energy": ("energy_wh", "energy_std", "Wh"),
    "carbon": ("carbon_g", "carbon_std", "gCO2e"),
    "water": ("water_ml", "water_std", "mL"),
}


def _to_num(s: pd.Series) -> pd.Series:
    s = (
        s.astype(str)
        .str.replace("%", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace("−", "-", regex=False)
        .str.strip()
    )
    return pd.to_numeric(s.replace({"--": np.nan, "nan": np.nan, "": np.nan}), errors="coerce")


def prepare(raw_path: Path = RAW, out_path: Path = PROFILES) -> pd.DataFrame:
    raw = pd.read_csv(raw_path, low_memory=False)
    df = pd.DataFrame({"date": pd.to_datetime(raw["SnapshotDate"], format="%m/%d/%Y")})
    for src, dst in ID_COLS.items():
        df[dst] = raw[src]
    for src, dst in {**BENCH_COLS, **NUM_COLS}.items():
        df[dst] = _to_num(raw[src])
    key = ["date", "config", "length"]
    text = [c for c in ID_COLS.values() if c not in key]
    num = [c for c in df.columns if c not in key + text]
    df = df.groupby(key, as_index=False).agg({**{c: "first" for c in text}, **{c: "mean" for c in num}})
    df = df.sort_values(key).reset_index(drop=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out_path, index=False)
    return df


@lru_cache(maxsize=1)
def load_profiles(path: str = str(PROFILES)) -> pd.DataFrame:
    p = Path(path)
    if not p.exists():
        return prepare(out_path=p)
    return pd.read_parquet(p)


def configs(df: pd.DataFrame) -> list[str]:
    return sorted(df["config"].unique())


def row(df: pd.DataFrame, config: str, length: str, date) -> pd.Series | None:
    r = df[(df.config == config) & (df.length == length) & (df.date == pd.Timestamp(date))]
    return None if r.empty else r.iloc[0]


def common_date(df: pd.DataFrame, cfgs: list[str], length: str, target=None, max_gap_days: int = 7):
    """Nearest date to `target` on which ALL configs have a row for `length`.
    Returns (date, gap_days) or (None, None) if no date within max_gap_days.
    The output length is never substituted."""
    if not 0 <= max_gap_days <= 7:
        raise ValueError("Snapshot fallback cannot exceed seven days")
    sub = df[(df.config.isin(cfgs)) & (df.length == length)]
    counts = sub.groupby("date").config.nunique()
    dates = counts[counts == len(set(cfgs))].index
    if len(dates) == 0:
        return None, None
    target = pd.Timestamp(target) if target is not None else df["date"].max()
    gaps = np.abs((dates - target).days)
    i = int(np.argmin(gaps))
    if gaps[i] > max_gap_days:
        return None, None
    return dates[i], int(gaps[i])


if __name__ == "__main__":
    d = prepare()
    print(
        f"profiles.parquet: {d.shape[0]} rows x {d.shape[1]} cols, "
        f"{d.config.nunique()} configs, {d.date.min().date()} -> {d.date.max().date()}"
    )
