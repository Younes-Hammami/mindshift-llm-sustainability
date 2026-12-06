"""Advisor regression evaluation; no answer generation or provider calls."""

import json
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.advisor import advise
from ecomind.data import METRICS, load_profiles
from ecomind.policy import Policy
from ecomind.router import select_config


def main():
    df, policy = load_profiles(), Policy()
    rows = []
    for p in pd.read_csv(ROOT / "eval/prompts.csv").itertuples():
        r = advise(p.prompt, policy, df)
        selected = (
            select_config(df, policy, r["task"], r["complexity"], r["suggested_length"])
            if r["llm_needed"]
            else None
        )
        eligible = [c for c in selected["candidates"] if c["eligible"]] if selected else []
        valid = None
        if r["status"] == "RECOMMENDED":
            valid = r["configuration"] in policy.allowed_configs and any(
                c["config"] == r["configuration"] and c["objective"] == min(e["objective"] for e in eligible)
                for c in eligible
            )
        rec = {
            "id": p.id,
            "expected_task": p.expected_task,
            "task": r["task"],
            "expected_need": p.expected_need,
            "predicted_need": "LLM_NEEDED" if r["llm_needed"] else "NO_LLM_NEEDED",
            "status": r["status"],
            "configuration": r["configuration"],
            "length": r["suggested_length"],
            "date_used": r["date_used"],
            "llm_api_calls": r["llm_api_calls"],
            "valid_recommendation": valid,
            "quality_gap_pts": r["evidence"].get("candidate_quality", 0)
            - r["evidence"].get("baseline_quality", 0)
            if valid
            else None,
        }
        for metric in METRICS:
            rec[f"{metric}_recommended"] = r["estimate"][metric]["mean"] if valid else None
            rec[f"{metric}_baseline"] = r["baseline"][metric]["mean"] if valid and r["baseline"] else None
        rows.append(rec)
    frame = pd.DataFrame(rows)
    recommended = frame[frame.status == "RECOMMENDED"]
    summary = {
        "total_prompts": len(frame),
        "statuses": frame.status.value_counts().to_dict(),
        "task_classification_accuracy": float((frame.task == frame.expected_task).mean()),
        "necessity_classification_accuracy": float((frame.predicted_need == frame.expected_need).mean()),
        "valid_recommendations": int(recommended.valid_recommendation.sum()),
        "recommendations_checked": len(recommended),
        "llm_api_calls": int(frame.llm_api_calls.sum()),
        "baseline_config": policy.baseline_config,
        "baseline_rule": "same output length and snapshot as recommendation",
        "snapshot_dates": sorted(frame.date_used.dropna().unique().tolist()),
        "metrics": {},
    }
    lines = [
        "# AI Model Advisor evaluation",
        "",
        "Reproduce: `python eval/run_eval.py`.",
        "",
        "Thirty synthetic development prompts; labels and classifier share authorship. This is a regression demonstration, not independent validation or a generated-answer quality study. Repeated prompts are analyzed again; there is no answer cache.",
        "",
        f"Task classification: {summary['task_classification_accuracy']:.0%}; LLM-necessity classification: {summary['necessity_classification_accuracy']:.0%}.",
        f"Statuses: {summary['statuses']}. Approved, eligible, lowest-impact recommendations: {summary['valid_recommendations']}/{len(recommended)}. LLM API calls: {summary['llm_api_calls']}.",
        "",
        "Validity checks reuse the scientific engine; independent invariant and authorization tests complement these checks. Fixed default policy v1: difficulty gaps 30/15/5 points, first-token latency at most 30 seconds, energy priority.",
        "",
        "Potential modeled inference impact, only across valid recommendations paired with GPT-5 (high) at the SAME output length and snapshot. Tool suggestions and refusals earn no reduction credit.",
        "",
        "| Metric | Paired recommendations | Recommended scenario | Baseline scenario | Potential reduction |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for metric, (_, _, unit) in METRICS.items():
        valid = frame.dropna(subset=[f"{metric}_recommended", f"{metric}_baseline"])
        e, b = (float(valid[f"{metric}_{kind}"].sum()) for kind in ["recommended", "baseline"])
        pct = 100 * (b - e) / b if b else None
        summary["metrics"][metric] = {
            "unit": unit,
            "paired_recommendations": len(valid),
            "recommended": e,
            "baseline": b,
            "potential_reduction_pct": pct,
        }
        lines.append(f"| {metric} ({unit}) | {len(valid)} | {e:.3f} | {b:.3f} | {pct:.2f}% |")
    q = frame.quality_gap_pts.dropna()
    summary["benchmark_proxy"] = {
        "n": len(q),
        "mean_gap_pts": float(q.mean()),
        "worst_gap_pts": float(q.min()),
    }
    lines += [
        "",
        f"Task-benchmark proxy gap: mean {q.mean():+.2f} points; worst {q.min():+.2f}. A tolerated drop is a trade-off, not a guarantee of response quality.",
        "",
        "No answer or deterministic operation is executed. These are potential modeled differences, not measured consumption, realized savings, financial savings or task success. Classifier compute, suggested-tool processing, input context and infrastructure scaling are excluded. Dataset standard deviations describe dispersion; aggregate uncertainty is not claimed.",
        "",
        frame[["id", "task", "status", "configuration", "length", "quality_gap_pts"]].to_markdown(
            index=False
        ),
    ]
    (ROOT / "eval/results.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    (ROOT / "eval/results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")
    frame.to_csv(ROOT / "eval/decisions.csv", index=False)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
