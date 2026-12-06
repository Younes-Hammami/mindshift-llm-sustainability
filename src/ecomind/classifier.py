"""Local, rule-based prompt classifier. Costs 0 LLM calls (by design: never use an LLM
to decide whether an LLM is needed)."""

from __future__ import annotations

import re

ARITH = re.compile(r"^[\d\s.,+\-*/()%x×÷^]+$")
CONVERT = re.compile(
    r"convert\s+(-?[\d.]+)\s*(km|miles?|kg|lbs?|pounds?|°?c|celsius|°?f|fahrenheit)"
    r"\s+(?:to|in)\s+(km|miles?|kg|lbs?|pounds?|°?c|celsius|°?f|fahrenheit)",
    re.I,
)

TASK_KEYWORDS = [  # first match wins
    (
        "coding",
        r"\b(code|python|javascript|java|sql|function|bug|stack ?trace|regex|script|compile|"
        r"class|refactor|unit test|api endpoint)\b|```",
    ),
    ("math", r"\b(integral|derivative|equation|probability|solve for|theorem)\b"),
    ("long_context", r"\b(summari[sz]e|summary of|tl;?dr)\b"),
    ("agentic", r"\b(automate|workflow|multi-step plan|use the tools?)\b"),
    (
        "writing",
        r"\b(email|e-mail|draft|rewrite|rephrase|translate|letter|proofread|reply to|"
        r"linkedin post|cover letter|tone)\b",
    ),
    ("reasoning", r"\b(why|analy[sz]e|compare|evaluate|trade-?offs?|pros and cons|explain)\b"),
]
HARD = (
    r"\b(prove|optimi[sz]e|architecture|design a|complex|rigorous|edge cases|step[- ]by[- ]step|in depth)\b"
)
SHORT = r"\b(brief|briefly|short|court|courte|bref|brièvement|une phrase|one sentence|one line|in a few words|yes or no|subject line|title)\b"
LONG = r"\b(detailed|in depth|comprehensive|full report|essay|thorough)\b"
EXTRA = r"\b(exhaustive|2000 words|very long)\b"


def _strip(text: str) -> str:
    t = re.sub(r"^(what is|what's|calculate|compute|how much is)\s+", "", text.strip().lower())
    return t.rstrip(" ?=.!")


def classify(text: str) -> dict:
    t = text.strip()
    low = t.lower()
    core = _strip(t)
    reasons = []
    # deterministic tasks -> non-LLM resource recommendation (no execution)
    if core and ARITH.match(core) and re.search(r"[+\-*/x×÷^%]", core) and re.search(r"\d", core):
        return {
            "task": "arithmetic",
            "deterministic": True,
            "difficulty": "low",
            "length": None,
            "confidence": 0.95,
            "reasons": ["pure arithmetic expression"],
        }
    if CONVERT.fullmatch(low.rstrip(" ?.！!")):
        return {
            "task": "unit_conversion",
            "deterministic": True,
            "difficulty": "low",
            "length": None,
            "confidence": 0.9,
            "reasons": ["unit conversion pattern"],
        }
    task = "general"
    for name, pat in TASK_KEYWORDS:
        if re.search(pat, low):
            task = name
            reasons.append(f"keyword match -> {name}")
            break
    if task == "general" and len(t) > 1500:
        task = "long_context"
        reasons.append("long input -> long_context")
    if re.search(HARD, low) or len(t) > 800:
        difficulty = "high"
    elif len(t) < 120 and task in ("general", "writing"):
        difficulty = "low"
    else:
        difficulty = "medium"
    reasons.append(f"difficulty={difficulty}")
    if re.search(EXTRA, low):
        length = "Extra Long"
    elif re.search(LONG, low):
        length = "Long"
    elif re.search(SHORT, low):
        length = "Short"
    else:
        length = "Medium"
    reasons.append(f"output length bucket={length}")
    conf = 0.8 if task != "general" else 0.5
    return {
        "task": task,
        "deterministic": False,
        "difficulty": difficulty,
        "length": length,
        "confidence": conf,
        "reasons": reasons,
    }
