"""Employee side: necessity router (CACHE -> LOCAL -> LLM) and EcoReceipt.

Every receipt separates:
- what was executed (CACHE / LOCAL / LIVE call / SIMULATION, i.e. no call made)
- the basis of the footprint (dataset-matched, dataset simulation, not attributable,
  or not measured for local work)
"""

from __future__ import annotations

import hashlib
import json
import math
import time
from dataclasses import asdict, dataclass, field

import pandas as pd

from .classifier import classify
from .data import LENGTH_TOKENS, METRICS, common_date, row
from .greenproof import task_quality
from .llm import LiveAPIError, call_live, live_available, live_match, validate_endpoint
from .local_tools import solve
from .policy import Policy, model_family


@dataclass
class Receipt:
    prompt_chars: int
    route: str  # CACHE | LOCAL | LLM | BLOCKED
    execution: str  # CACHE | LOCAL | LIVE | SIMULATION
    footprint_basis: str
    answer: str
    task: str
    difficulty: str
    length: str | None
    classifier: dict
    config: str | None = None
    date_used: str | None = None
    estimate: dict | None = None  # chosen config footprint (mean, std) per metric
    baseline: dict | None = None  # baseline config footprint on the same date
    avoided: dict | None = None  # baseline - estimate, per metric
    llm_calls: int = 0  # actual API calls (classifier adds 0)
    candidates: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    tip: str | None = None
    baseline_config: str | None = None
    baseline_length: str | None = None

    def to_dict(self):
        return asdict(self)


class Cache:
    """Answers keyed by a hash of (normalized prompt, policy version). Prompts are not stored."""

    def __init__(self):
        self._d = {}

    @staticmethod
    def key(prompt: str, policy: Policy) -> str:
        # Case and internal whitespace can change code, names and quoted text.
        scope = json.dumps(asdict(policy), sort_keys=True)
        return hashlib.sha256(f"{scope}|{prompt.strip()}".encode()).hexdigest()

    def get(self, prompt, policy):
        hit = self._d.get(self.key(prompt, policy))
        if hit and time.time() - hit["t"] < policy.cache_ttl_hours * 3600:
            return hit
        return None

    def put(self, prompt, policy, answer, config, execution):
        if execution not in ("LOCAL", "LIVE"):
            return
        self._d[self.key(prompt, policy)] = {
            "t": time.time(),
            "answer": answer,
            "config": config,
            "execution": execution,
        }


def _fp(r) -> dict:
    def finite(value):
        return float(value) if pd.notna(value) and math.isfinite(float(value)) else None

    return {m: {"mean": finite(r[c]), "std": finite(r[s]), "unit": u} for m, (c, s, u) in METRICS.items()}


def _avoided(base: dict | None, est: dict | None) -> dict | None:
    if base is None:
        return None
    out = {}
    for m, b in base.items():
        e = est[m]["mean"] if est else 0.0
        known = b["mean"] is not None and e is not None
        out[m] = {
            "abs": b["mean"] - e if known else None,
            "pct": 100 * (b["mean"] - e) / b["mean"] if known and b["mean"] > 0 else None,
            "unit": b["unit"],
        }
    return out


def _ref_date(df, policy):
    return None if policy.reference_date == "latest" else policy.reference_date


def baseline_footprint(df, policy) -> tuple[dict | None, str | None]:
    d, _ = common_date(
        df, [policy.baseline_config], policy.baseline_length, _ref_date(df, policy), policy.max_gap_days
    )
    if d is None:
        return None, None
    return _fp(row(df, policy.baseline_config, policy.baseline_length, d)), d.date().isoformat()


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
            elif pd.isna(r["ttft_s"]) or not math.isfinite(float(r["ttft_s"])):
                rec["reason"] = "latency unknown"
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
        return {"config": None, "date": d, "candidates": cands, "why": "no eligible configuration"}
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


def route_request(prompt: str, policy: Policy, df: pd.DataFrame, cache: Cache) -> Receipt:
    cls = classify(prompt)
    base_fp, base_date = baseline_footprint(df, policy)
    common = dict(
        prompt_chars=len(prompt),
        task=cls["task"],
        difficulty=cls["difficulty"],
        length=cls["length"],
        classifier=cls,
    )
    local_note = "Local / cache processing energy is not covered by the dataset (small, not zero)."

    # Determine local sufficiency before considering a compatible cached answer.
    local_answer = solve(cls["task"], prompt) if cls["deterministic"] else None
    hit = cache.get(prompt, policy)
    if hit:
        return Receipt(
            route="CACHE",
            execution="CACHE",
            footprint_basis="LLM inference avoided; " + local_note,
            answer=hit["answer"],
            config=hit["config"],
            baseline=base_fp,
            date_used=base_date,
            avoided=_avoided(base_fp, None),
            notes=[f"cached answer originally from {hit['execution']}"],
            **common,
        )
    if cls["deterministic"]:
        if local_answer is not None:
            cache.put(prompt, policy, local_answer, None, "LOCAL")
            return Receipt(
                route="LOCAL",
                execution="LOCAL",
                footprint_basis="LLM inference avoided; " + local_note,
                answer=local_answer,
                baseline=base_fp,
                date_used=base_date,
                avoided=_avoided(base_fp, None),
                **common,
            )
        cls.update(task="general", deterministic=False, difficulty="low", length="Short")
        common.update(task="general", difficulty="low", length="Short")

    sel = select_config(df, policy, cls["task"], cls["difficulty"], cls["length"])
    route, cfg, notes = "LLM", sel["config"], []
    if cfg is None:
        return Receipt(
            route="BLOCKED",
            execution="NOT EXECUTED",
            footprint_basis="No call or environmental saving claimed.",
            answer="No eligible configuration. Ask your Manager to review the policy.",
            candidates=sel["candidates"],
            notes=[sel["why"]],
            **common,
        )
    d = sel.get("date")
    r = row(df, cfg, cls["length"], d) if d is not None else None
    est = _fp(r) if r is not None else None
    if est is None:
        notes.append(f"No defensible dataset estimate for '{cfg}' at length {cls['length']}.")

    endpoint = live_match(df, cfg, d)
    if policy.live_mode and live_available():
        # Consider only scientifically eligible, explicitly approved candidates at this snapshot.
        # Never fall back to a cheaper unapproved or unrelated provider model.
        endpoint = None
        unavailable_models = set()
        for candidate in sorted(
            (c for c in sel["candidates"] if c["eligible"]), key=lambda c: (c["objective"], -c["quality"])
        ):
            match = live_match(df, candidate["config"], d)
            if match is None or match["model"] in unavailable_models:
                continue
            try:
                validate_endpoint(match)
            except LiveAPIError as exc:
                if exc.unavailable:
                    unavailable_models.add(match["model"])
                    continue
                return Receipt(
                    route="LLM",
                    execution="ERROR",
                    config=candidate["config"],
                    footprint_basis="Endpoint validation failed; impact unknown.",
                    answer=str(exc),
                    notes=[str(exc)],
                    **common,
                )
            endpoint, cfg = match, candidate["config"]
            est = _fp(row(df, cfg, cls["length"], d))
            break
    if policy.live_mode and live_available() and endpoint:
        try:
            res = call_live(endpoint, prompt, LENGTH_TOKENS[cls["length"]])
            if not isinstance(res.get("text"), str) or not res["text"].strip():
                raise ValueError("Empty provider answer")
        except Exception as exc:
            # A failed network attempt may have reached the provider. No footprint/answer claimed.
            return Receipt(
                route="LLM",
                execution="ERROR",
                footprint_basis="Provider attempt failed; impact unknown.",
                answer="The provider could not complete the request. No automatic retry was made.",
                config=cfg,
                llm_calls=int(exc.attempted) if isinstance(exc, LiveAPIError) else 1,
                notes=["Provider details are withheld to protect credentials."],
                **common,
            )
        answer, execution, calls = res["text"], "LIVE", 1
        # Provider hardware/utilization cannot be verified by an API model ID alone.
        est = None
        basis = "Live answer; dataset footprint NOT ATTRIBUTABLE to provider infrastructure."
        notes.append(
            f"Actual completion tokens: {res['completion_tokens']} "
            f"(estimate assumes {LENGTH_TOKENS[cls['length']]})."
        )
    elif policy.live_mode and live_available() and not endpoint:
        answer, execution, calls = (
            "[Not executed: no defensible live endpoint for this config]",
            "SIMULATION",
            0,
        )
        basis = "Not attributable to a live call; dataset simulation only."
    else:
        answer = (
            f"[SIMULATION - no API call made] Would run {cfg} for a {cls['length']} {cls['task']} answer."
        )
        execution, calls = "SIMULATION", 0
        basis = "Dataset simulation (no live call)."
    cache.put(prompt, policy, answer, cfg, execution)

    # baseline on the same date as the estimate (same date rule)
    base_same = None
    if d is not None:
        br = row(df, policy.baseline_config, policy.baseline_length, d)
        if br is not None:
            base_same = _fp(br)
    tip = None
    if cls["length"] in ("Long", "Extra Long") and cls["task"] in ("writing", "general"):
        tip = "Asking for a shorter answer ('brief', 'one paragraph') lets EcoMind pick a smaller output budget."
    elif cls["difficulty"] == "high":
        tip = "If you only need a quick answer, say so: lower difficulty allows a lighter reasoning effort."
    return Receipt(
        route=route,
        execution=execution,
        footprint_basis=basis,
        answer=answer,
        config=cfg,
        date_used=d.date().isoformat() if d is not None else None,
        estimate=est,
        baseline=base_same,
        avoided=_avoided(base_same, est) if est else None,
        llm_calls=calls,
        candidates=sel["candidates"],
        notes=notes,
        tip=tip,
        **common,
    )
