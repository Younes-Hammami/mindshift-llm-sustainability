"""Dataset-only eligibility and lowest-impact configuration selection. No execution adapter."""

import math
import pandas as pd
from .data import METRICS, common_date, row
from .greenproof import task_quality
from .policy import Policy, model_family


def _ref_date(df, policy):
    return None if policy.reference_date == "latest" else policy.reference_date


def select_config(df, policy: Policy, task: str, difficulty: str, length: str) -> dict:
    """Eligible = allowed AND same-date data AND known task quality >= floor AND latency SLA
    Choose the lowest objective; tie -> higher quality. No fallback to an unapproved config."""
    dates = [
        common_date(df, [policy.baseline_config, cfg], length, _ref_date(df, policy), policy.max_gap_days)
        for cfg in policy.allowed_configs
        if model_family(cfg) in policy.allowed_families
    ]
    dates = [(d, gap) for d, gap in dates if d is not None]
    if not dates:
        return {
            "config": None,
            "date": None,
            "candidates": [],
            "why": f"no common approved/baseline data for length '{length}' within {policy.max_gap_days} days",
        }
    # All candidates are then compared on ONE date; constraints never trigger a search for an older easier pass.
    d, gap = min(dates, key=lambda pair: (pair[1], pair[0]))
    base = row(df, policy.baseline_config, length, d)
    qb, _ = task_quality(base, task)
    if qb is None:
        return {
            "config": None,
            "date": d,
            "candidates": [],
            "why": f"baseline quality unknown for task '{task}'",
        }
    floor = max(qb - policy.quality_gap_by_difficulty[difficulty], policy.min_quality_by_task.get(task, 0))
    col = METRICS[policy.objective][0]
    cands = []
    for cfg in policy.allowed_configs:
        r = row(df, cfg, length, d)
        rec = {"config": cfg, "eligible": False}
        if model_family(cfg) not in policy.allowed_families:
            rec["reason"] = "model family is not approved"
        elif r is None:
            rec["reason"] = "no same-date data"
        else:
            q, _ = task_quality(r, task)
            rec.update(quality=q, ttft_s=float(r["ttft_s"]), objective=float(r[col]))
            if q is None:
                rec["reason"] = "task quality unknown"
            elif q < floor:
                rec["reason"] = f"quality {q:.1f} < floor {floor:.1f}"
            elif pd.isna(r["ttft_s"]) or not math.isfinite(float(r["ttft_s"])) or r["ttft_s"] < 0:
                rec["reason"] = "latency unknown or invalid"
            elif any(
                pd.isna(r[c]) or not math.isfinite(float(r[c])) or r[c] < 0 for c, _, _ in METRICS.values()
            ):
                rec["reason"] = "environmental footprint unknown or invalid"
            elif r["ttft_s"] > policy.max_ttft_s:
                rec["reason"] = f"latency {r['ttft_s']:.0f}s > SLA"
            elif policy.block_on_tradeoff and any(pd.isna(base[c]) for c, _, _ in METRICS.values()):
                rec["reason"] = "baseline environmental trade-off evidence unknown"
            elif policy.block_on_tradeoff and any(r[c] > base[c] for c, _, _ in METRICS.values()):
                rec["reason"] = "environmental trade-off blocked by policy"
            else:
                rec.update(eligible=True, reason="eligible")
        cands.append(rec)
    ok = [c for c in cands if c["eligible"]]
    if not ok:
        return {
            "config": None,
            "date": d,
            "gap": gap,
            "floor": floor,
            "baseline_quality": qb,
            "candidates": cands,
            "why": "no eligible configuration",
        }
    best = min(ok, key=lambda c: (c["objective"], -c["quality"]))
    return {
        "config": best["config"],
        "date": d,
        "gap": gap,
        "candidates": cands,
        "floor": floor,
        "baseline_quality": qb,
        "why": f"lowest {policy.objective} among {len(ok)} eligible",
    }
