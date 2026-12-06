"""Server-only OpenAI adapter with explicit compatibility and runtime endpoint checks.

A dated model ID and reasoning setting verify API compatibility, never infrastructure
or environmental attribution. No alternative model is silently substituted.
"""

from __future__ import annotations

import os
from datetime import date
import re

import pandas as pd

EFFORT = re.compile(r"\((minimal|low|medium|high)\)\s*$")
# Reviewed against the OpenAI GPT-5 family guide. New families need an explicit review.
CAPABILITIES = {
    model: frozenset({"minimal", "low", "medium", "high"})
    for model in ("gpt-5-2025-08-07", "gpt-5-mini-2025-08-07", "gpt-5-nano-2025-08-07")
}
EVIDENCE_URL = "https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5"


class LiveAPIError(RuntimeError):
    def __init__(self, message, *, attempted=False, unavailable=False):
        super().__init__(message)
        self.attempted, self.unavailable = attempted, unavailable


def _client():
    from openai import OpenAI

    return OpenAI(max_retries=0, timeout=30)


def live_match(df: pd.DataFrame, config: str, date=None) -> dict | None:
    """Match the exact dataset ID/effort to reviewed API capabilities, without network I/O."""
    match = EFFORT.search(config)
    rows = df.loc[df.config == config]
    if date is not None:
        rows = rows.loc[rows.date == pd.Timestamp(date)]
    ids = rows.api_id.dropna().unique()
    if not match or len(ids) != 1:
        return None
    model, effort = str(ids[0]), match.group(1)
    if effort not in CAPABILITIES.get(model, ()):
        return None
    return {"provider": "openai", "model": model, "reasoning_effort": effort}


def live_available() -> bool:
    # Optional operator kill switch is respected. Key alone is never company authorization.
    return (
        bool(os.getenv("OPENAI_API_KEY"))
        and os.getenv("ECOMIND_ENABLE_LIVE", "true").strip().lower() == "true"
    )


def live_status() -> dict:
    """Only non-secret readiness metadata, for the protected Manager setting."""
    if not os.getenv("OPENAI_API_KEY"):
        return {
            "ready": False,
            "message": "Live answers need a server API key. Employees can still use local tools and saved answers.",
        }
    if os.getenv("ECOMIND_ENABLE_LIVE", "true").strip().lower() != "true":
        return {"ready": False, "message": "Live execution is disabled by the server administrator."}
    return {
        "ready": True,
        "message": "Server configured. Approved model availability is checked before each live request.",
    }


def validate_endpoint(endpoint: dict):
    """Check supported reasoning and account-visible dated endpoint, before generation."""
    model, effort = endpoint.get("model"), endpoint.get("reasoning_effort")
    if effort not in CAPABILITIES.get(model, ()):
        raise LiveAPIError("This model and reasoning setting have no verified API match.", unavailable=True)
    try:
        metadata = _client().models.retrieve(model)
    except Exception as exc:
        from openai import NotFoundError, PermissionDeniedError

        if isinstance(exc, (NotFoundError, PermissionDeniedError)):
            raise LiveAPIError(
                "The approved model is unavailable to this API account.", unavailable=True
            ) from None
        raise LiveAPIError(
            "The provider could not validate model access. Ask your Manager to check server configuration."
        ) from None
    if metadata.id != model:
        raise LiveAPIError("The provider returned a different model ID.", unavailable=True)
    shutdown = getattr(metadata, "shutdown_date", None)
    if shutdown:
        try:
            expired = date.fromisoformat(str(shutdown)[:10]) <= date.today()
        except ValueError:
            expired = True
        if expired:
            raise LiveAPIError("The approved model endpoint has been retired.", unavailable=True)


def call_live(endpoint: dict, prompt: str, length_tokens: int) -> dict:
    """One genuine generation attempt after endpoint validation. No retries or raw errors."""
    validate_endpoint(endpoint)
    try:
        response = _client().chat.completions.create(
            model=endpoint["model"],
            reasoning_effort=endpoint["reasoning_effort"],
            max_completion_tokens=length_tokens + 4096,
            messages=[
                {"role": "system", "content": f"Answer in at most about {int(length_tokens * 0.75)} words."},
                {"role": "user", "content": prompt},
            ],
        )
        text = response.choices[0].message.content
        # An alias/unrelated response cannot be represented as this approved configuration.
        if response.model != endpoint["model"]:
            raise ValueError("Unexpected provider model")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("No actual answer")
        if os.getenv("OPENAI_API_KEY") and os.environ["OPENAI_API_KEY"] in text:
            raise ValueError("Unsafe provider response")
        return {"text": text, "completion_tokens": getattr(response.usage, "completion_tokens", None)}
    except Exception:
        raise LiveAPIError(
            "The provider could not complete the answer. No automatic retry was made.", attempted=True
        ) from None
