"""The company policy: written by the Manager, enforced by the Employee advisor."""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path

from .data import ROOT

POLICY_PATH = ROOT / "data" / "policy.json"

# Which benchmarks define quality for each task category (missing = unknown, never 0).
TASK_BENCHMARKS = {
    "coding": ["q_livecodebench", "q_scicode"],
    "reasoning": ["q_gpqa", "q_hle"],
    "writing": ["q_ifbench"],
    "long_context": ["q_lcr"],
    "agentic": ["q_tau2", "q_terminal"],
    "math": ["q_aime25"],
    "general": ["q_index"],
}


@dataclass
class Policy:
    version: int = 1
    baseline_config: str = "GPT-5 (high)"  # what the company uses today for everything
    baseline_length: str = "Long"  # no length control today
    allowed_configs: list[str] = field(
        default_factory=lambda: [
            "GPT-5 (minimal)",
            "GPT-5 (low)",
            "GPT-5 (medium)",
            "GPT-5 (high)",
            "GPT-5 mini (minimal)",
            "GPT-5 mini (medium)",
            "GPT-5 mini (high)",
            "GPT-5 nano (minimal)",
            "GPT-5 nano (medium)",
        ]
    )
    objective: str = "energy"  # energy | carbon | water
    max_quality_drop: float = 5.0  # GreenProof: points on the task benchmarks
    # Advisor: allowed task-quality gap vs baseline, by estimated difficulty
    quality_gap_by_difficulty: dict = field(
        default_factory=lambda: {"low": 30.0, "medium": 15.0, "high": 5.0}
    )
    max_ttft_s: float = 30.0  # latency SLA (time to first token)
    block_on_tradeoff: bool = False  # WaterTrap: FAIL instead of WARN
    reference_date: str = "latest"  # or "YYYY-MM-DD"
    max_gap_days: int = 7
    allowed_families: list[str] = field(default_factory=lambda: ["GPT-5", "GPT-5 mini", "GPT-5 nano"])
    min_quality_by_task: dict = field(default_factory=dict)

    @classmethod
    def from_record(cls, data):
        # Read older private databases without reviving removed execution/cache flags.
        allowed = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in data.items() if k in allowed})

    def __post_init__(self):
        if not all(
            isinstance(v, list) and all(isinstance(c, str) for c in v)
            for v in (self.allowed_configs, self.allowed_families)
        ):
            raise ValueError("Approval lists must contain configuration or family names")
        if not isinstance(self.quality_gap_by_difficulty, dict) or not isinstance(
            self.min_quality_by_task, dict
        ):
            raise ValueError("Quality thresholds must be mappings")
        if not isinstance(self.block_on_tradeoff, bool):
            raise ValueError("Policy flags must be booleans")
        if not isinstance(self.version, int) or self.version < 1:
            raise ValueError("Policy version must be a positive integer")
        if self.objective not in ("energy", "carbon", "water"):
            raise ValueError("Unknown environmental priority")
        if self.baseline_length not in ("Short", "Medium", "Long", "Extra Long"):
            raise ValueError("Unknown output length")
        if set(self.quality_gap_by_difficulty) != {"low", "medium", "high"}:
            raise ValueError("Quality gaps must cover low, medium and high difficulty")
        values = [
            self.max_ttft_s,
            self.max_quality_drop,
            *self.quality_gap_by_difficulty.values(),
            *self.min_quality_by_task.values(),
        ]
        if any(not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in values):
            raise ValueError("Thresholds must be finite and non-negative")
        if not 0 <= self.max_gap_days <= 7 or not isinstance(self.max_gap_days, int):
            raise ValueError("Historical fallback must be between zero and seven days")
        if not set(self.min_quality_by_task) <= set(TASK_BENCHMARKS):
            raise ValueError("Unknown task quality threshold")
        if not isinstance(self.reference_date, str):
            raise ValueError("Snapshot date must be text")
        if self.reference_date != "latest":
            from datetime import date

            date.fromisoformat(self.reference_date)


def model_family(config: str) -> str:
    name = re.sub(r"\s*\([^)]*\)$", "", config)
    return re.sub(r"\s+(Standard|Latency Optimized)$", "", name)


def load_policy(path: Path = POLICY_PATH) -> Policy:
    if path.exists():
        return Policy.from_record(json.loads(path.read_text()))
    return Policy()


def save_policy(p: Policy, path: Path = POLICY_PATH) -> Policy:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(p), indent=2))
    return p
