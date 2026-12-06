"""Optional live adapter. Endpoint/effort compatibility requires operator review.

Compatibility alone cannot verify infrastructure. Live footprints are not attributable;
the router only uses dataset footprints for explicitly labelled simulations.
"""

from __future__ import annotations

import os
import re
import json
from pathlib import Path

import pandas as pd

EFFORT = re.compile(r"\((minimal|low|medium|high)\)\s*$")


def live_match(df: pd.DataFrame, config: str, date=None) -> dict | None:
    """Return the live endpoint for a dataset config, or None if no defensible match."""
    m = EFFORT.search(config)
    rows = df.loc[df.config == config]
    if date is not None:
        rows = rows.loc[rows.date == pd.Timestamp(date)]
    ids = rows["api_id"].unique()
    if not m or len(ids) != 1 or not re.fullmatch(r"gpt-5(?:-mini|-nano)?-\d{4}-\d{2}-\d{2}", str(ids[0])):
        return None
    # An operator must independently verify endpoint availability and matching effort.
    path = os.getenv("ECOMIND_LIVE_MAPPING")
    if not path:
        return None
    try:
        mapping = json.loads(Path(path).read_text(encoding="utf8")).get(config, {})
    except (OSError, ValueError):
        return None
    if not (
        mapping.get("verified") is True
        and mapping.get("model") == str(ids[0])
        and mapping.get("reasoning_effort") == m.group(1)
        and mapping.get("evidence_url")
    ):
        return None
    return {"provider": "openai", "model": str(ids[0]), "reasoning_effort": m.group(1)}


def live_available() -> bool:
    if os.getenv("ECOMIND_ENABLE_LIVE") != "true" or not os.getenv("OPENAI_API_KEY"):
        return False
    try:
        import openai  # noqa: F401

        return True
    except ImportError:
        return False


def call_live(endpoint: dict, prompt: str, length_tokens: int) -> dict:
    """One real API call. Length is requested via instruction (a hard token cap would also
    cut the hidden reasoning tokens)."""
    from openai import OpenAI

    client = OpenAI(max_retries=0, timeout=45)
    resp = client.chat.completions.create(
        model=endpoint["model"],
        reasoning_effort=endpoint["reasoning_effort"],
        max_completion_tokens=length_tokens + 4096,
        messages=[
            {"role": "system", "content": f"Answer in at most about {int(length_tokens * 0.75)} words."},
            {"role": "user", "content": prompt},
        ],
    )
    u = resp.usage
    return {
        "text": resp.choices[0].message.content,
        "completion_tokens": getattr(u, "completion_tokens", None),
        "reasoning_tokens": getattr(getattr(u, "completion_tokens_details", None), "reasoning_tokens", None),
    }
