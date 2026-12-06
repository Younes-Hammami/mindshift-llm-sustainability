"""AI Model Advisor: local classification and dataset recommendations, zero execution."""

from __future__ import annotations

from dataclasses import replace
import math

import pandas as pd

from .classifier import classify
from .data import METRICS, common_date, row
from .greenproof import task_quality
from .policy import Policy, TASK_BENCHMARKS, model_family
from .router import select_config


def footprint(profile):
    if profile is None:
        return None

    def known(value):
        return float(value) if pd.notna(value) and math.isfinite(float(value)) and float(value) >= 0 else None

    return {
        metric: {"mean": known(profile[column]), "std": known(profile[std]), "unit": unit}
        for metric, (column, std, unit) in METRICS.items()
    }


def potential_reduction(baseline, estimate):
    if not baseline or not estimate:
        return None
    result = {}
    for metric, b in baseline.items():
        a, e = b["mean"], estimate[metric]["mean"]
        valid = a is not None and e is not None
        result[metric] = {
            "abs": a - e if valid else None,
            "pct": 100 * (a - e) / a if valid and a > 0 else None,
            "unit": b["unit"],
        }
    return result


def advise(prompt: str, policy: Policy, df: pd.DataFrame) -> dict:
    """Never solve the submitted task, retrieve a cached answer or access a provider."""
    classification = classify(prompt)
    policy = replace(policy, reference_date="latest")
    task, difficulty, length = (classification[k] for k in ("task", "difficulty", "length"))
    result = {
        "status": None,
        "task": task,
        "complexity": difficulty,
        "suggested_length": length,
        "llm_needed": not classification["deterministic"],
        "configuration": None,
        "local_resource": None,
        "justification": "",
        "date_used": None,
        "estimate": None,
        "baseline": None,
        "potential_reduction": None,
        "baseline_config": policy.baseline_config,
        "priority": policy.objective,
        "evidence": {},
        "llm_api_calls": 0,
        "policy_version": policy.version,
    }
    if classification["deterministic"]:
        resource = "Calculator" if task == "arithmetic" else "Unit conversion tool"
        date, _ = common_date(df, [policy.baseline_config], policy.baseline_length, None, policy.max_gap_days)
        result.update(
            status="NO_LLM_NEEDED",
            local_resource=resource,
            justification=f"This is a deterministic {'calculation' if task == 'arithmetic' else 'conversion'}. Use a {resource.lower()} rather than an LLM. EcoMind does not execute the operation.",
            date_used=str(date.date()) if date is not None else None,
            baseline=footprint(row(df, policy.baseline_config, policy.baseline_length, date))
            if date is not None
            else None,
            evidence={
                "selection": "Local rule-based classification; no model or tool was executed.",
                "reference_length": policy.baseline_length,
            },
        )
        return result
    selected = select_config(df, policy, task, difficulty, length)
    date = selected.get("date")
    result["date_used"] = str(date.date()) if date is not None else None
    base = row(df, policy.baseline_config, length, date) if date is not None else None
    result["baseline"] = footprint(base)
    candidates = selected["candidates"]
    result["evidence"] = {
        "output_length": length,
        "fallback_days": selected.get("gap"),
        "approved_count": len(policy.allowed_configs),
        "eligible_count": sum(c.get("eligible", False) for c in candidates),
        "latency_limit_s": policy.max_ttft_s,
        "quality_floor": selected.get("floor"),
        "quality_benchmarks": TASK_BENCHMARKS[task],
    }
    if selected["config"] is None:
        missing = any(model_family(c) in policy.allowed_families for c in policy.allowed_configs) and (
            not candidates
            or any(
                any(term in c.get("reason", "") for term in ("unknown", "no same-date")) for c in candidates
            )
        )
        result.update(
            status="NOT_ENOUGH_DATA" if missing else "NO_ELIGIBLE_MODEL",
            justification="There is not enough comparable task-quality, speed or environmental evidence for an approved recommendation."
            if missing
            else "No approved configuration meets all company requirements for approvals, quality, response time and environmental trade-offs. Ask your Manager to review the policy.",
        )
        return result
    config = selected["config"]
    candidate = row(df, config, length, date)
    q, benchmarks = task_quality(candidate, task)
    qb, baseline_benchmarks = task_quality(base, task)
    estimate = footprint(candidate)
    result.update(
        status="RECOMMENDED",
        configuration=config,
        estimate=estimate,
        potential_reduction=potential_reduction(result["baseline"], estimate),
        justification=f"This approved configuration meets the task-quality and response-time limits and has the lowest estimated {policy.objective} among {result['evidence']['eligible_count']} eligible configurations. EcoMind recommends it; no LLM is executed.",
    )
    result["evidence"].update(
        candidate_quality=q,
        baseline_quality=qb,
        candidate_benchmarks=benchmarks,
        baseline_benchmarks=baseline_benchmarks,
        latency_s=float(candidate.ttft_s),
    )
    return result
