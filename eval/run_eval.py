"""Deterministic evaluation; no network calls, no runtime company policy."""

import json
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.data import METRICS, load_profiles, row
from ecomind.greenproof import task_quality
from ecomind.policy import Policy
from ecomind.router import Cache, route_request


def main():
    df, policy, cache = load_profiles(), Policy(live_mode=False), Cache()
    prompts = pd.read_csv(ROOT / "eval/prompts.csv")
    rows = []
    expected_answers = {1: "1000", 2: "58.5", 3: "125", 4: "6.214 mi", 5: "22.22 C", 28: "1000"}
    for _, p in prompts.iterrows():
        r = route_request(p.prompt, policy, df, cache)
        baseline_b = (
            row(df, policy.baseline_config, r.length, r.date_used) if r.length and r.date_used else None
        )
        gap = None
        if r.route == "LLM" and r.estimate and baseline_b is not None:
            selected = row(df, r.config, r.length, r.date_used)
            qc, _ = task_quality(selected, r.task)
            qb, _ = task_quality(baseline_b, r.task)
            if qc is not None and qb is not None:
                gap = qc - qb
        rec = {
            "id": int(p.id),
            "expected_route_original": p.expected_route,
            "route": r.route,
            "expected_task": p.expected_task,
            "task": r.task,
            "config": r.config,
            "length": r.length,
            "execution": r.execution,
            "actual_llm_calls": r.llm_calls,
            "simulated_llm_decision": int(r.execution == "SIMULATION"),
            "quality_gap_pts": gap,
            "date_used": r.date_used,
            "local_task_success": r.answer == expected_answers[p.id] if p.id in expected_answers else None,
        }
        for metric, (column, _, _) in METRICS.items():
            served = r.route in ("LOCAL", "CACHE") or r.estimate is not None
            rec[f"{metric}_ecomind"] = (r.estimate[metric]["mean"] if r.estimate else 0) if served else None
            rec[f"{metric}_A"] = r.baseline[metric]["mean"] if r.baseline else None
            rec[f"{metric}_B"] = (
                float(baseline_b[column])
                if baseline_b is not None
                else (r.baseline[metric]["mean"] if r.baseline else None)
            )
        rows.append(rec)
    frame = pd.DataFrame(rows)
    summary = {
        "total_prompts": len(rows),
        "routes": frame.route.value_counts().to_dict(),
        "actual_llm_calls": int(frame.actual_llm_calls.sum()),
        "simulated_llm_decisions": int(frame.simulated_llm_decision.sum()),
        "baseline_config": policy.baseline_config,
        "baseline_length": policy.baseline_length,
        "snapshot_dates": sorted(frame.date_used.dropna().unique().tolist()),
        "metrics": {},
    }
    lines = [
        "# Reproducible evaluation",
        "",
        "Run `python eval/run_eval.py`. Policy is fixed to default v1 and live execution is disabled.",
        "",
        "Development prompts are synthetic and supplied with the original prototype. Original route labels are retained, including labels invalidated by the security fixes (simulation cache and unsafe fallback). This is not a held-out quality study.",
        "",
        f"Total prompts: {len(rows)}. Routes: {summary['routes']}. Actual API calls: {summary['actual_llm_calls']}. Simulated LLM decisions: {summary['simulated_llm_decisions']}.",
        "",
        f"Fixed baseline A: {policy.baseline_config}, {policy.baseline_length} for every request. Baseline B: same model at the routed output length, or the baseline budget for deterministic tasks. Dates: {summary['snapshot_dates']}.",
        "",
        "| Metric | Paired served prompts | EcoMind | Baseline A | Saving vs A | Baseline B | Saving vs B |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for metric, (_, _, unit) in METRICS.items():
        valid = frame.dropna(subset=[f"{metric}_ecomind", f"{metric}_A", f"{metric}_B"])
        e, a, b = [float(valid[f"{metric}_{suffix}"].sum()) for suffix in ["ecomind", "A", "B"]]
        summary["metrics"][metric] = {
            "unit": unit,
            "covered_prompts": len(valid),
            "ecomind": e,
            "baseline_A": a,
            "baseline_B": b,
            "saving_A_pct": 100 * (a - e) / a,
            "saving_B_pct": 100 * (b - e) / b,
        }
        lines.append(
            f"| {metric} ({unit}) | {len(valid)} | {e:.3f} | {a:.3f} | {100 * (a - e) / a:.2f}% | {b:.3f} | {100 * (b - e) / b:.2f}% |"
        )
    q = frame.quality_gap_pts.dropna()
    local = frame.local_task_success.dropna()
    summary["quality_proxy"] = {"n": len(q), "mean_gap_pts": float(q.mean()), "worst_gap_pts": float(q.min())}
    summary["local_task_success"] = {"passed": int(local.sum()), "evaluated": len(local)}
    lines += [
        "",
        f"Benchmark proxy: mean gap {q.mean():+.2f} pts; worst {q.min():+.2f} pts across {len(q)} LLM decisions. This shows a quality trade-off, not preserved quality.",
        f"Actual deterministic answer success: {int(local.sum())}/{len(local)} checked against explicit expected answers. No LLM answer task success was measured.",
        f"Agreement with original labels: routes {(frame.route == frame.expected_route_original).mean():.1%}; task categories {(frame.task == frame.expected_task).mean():.1%}. Labels and classifier share authorship; agreement is not independent validation.",
        "",
        "All footprints are modelled LLM inference estimates. Blocked requests and missing or unattributable footprints earn no savings. Served-only comparisons do not establish equal service coverage: inspect the blocked count. Local/cache processing is excluded and unknown. Simulated decisions have no generated answer. Standard deviations are dispersion, not confidence intervals; aggregate uncertainty is not claimed.",
        "",
        frame[
            [
                "id",
                "route",
                "execution",
                "task",
                "config",
                "length",
                "actual_llm_calls",
                "quality_gap_pts",
                "local_task_success",
            ]
        ].to_markdown(index=False),
    ]
    (ROOT / "eval/results.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    (ROOT / "eval/results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    frame.to_csv(ROOT / "eval/decisions.csv", index=False)
    print("\n".join(lines[:18]))


if __name__ == "__main__":
    main()
