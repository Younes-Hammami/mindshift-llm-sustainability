import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ecomind.data import _to_num, common_date, load_profiles  # noqa: E402
from ecomind.greenproof import FAIL, INSUFFICIENT, PASS, evaluate_switch, rebound  # noqa: E402
from ecomind.llm import live_match  # noqa: E402
from ecomind.policy import Policy  # noqa: E402
from ecomind.router import Cache, route_request  # noqa: E402


@pytest.fixture(scope="module")
def df():
    return load_profiles()


# ---------- data
def test_parsing_keeps_missing_as_unknown():
    s = _to_num(pd.Series(["76%", "--", "−11", "1,079"]))
    assert s[0] == 76 and np.isnan(s[1]) and s[2] == -11 and s[3] == 1079


def test_no_duplicate_keys(df):
    assert not df.duplicated(["date", "config", "length"]).any()


def test_common_date_never_substitutes_length(df):
    # Extra Long stops in July 2026 -> nothing within 7 days of the last snapshot
    d, _ = common_date(df, ["GPT-5 (high)", "GPT-5 (low)"], "Extra Long", "2026-11-18", 7)
    assert d is None


def test_common_date_fallback_within_7_days():
    toy = pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-01-01", "2026-01-01", "2026-01-05"]),
            "config": ["A", "B", "A"],
            "length": ["Long"] * 3,
        }
    )
    d, gap = common_date(toy, ["A", "B"], "Long", "2026-01-06", 7)
    assert str(d.date()) == "2026-01-01" and gap == 5
    assert common_date(toy, ["A", "B"], "Long", "2026-01-20", 7) == (None, None)


# ---------- GreenProof / WaterTrap / ReboundGuard (verified CSV cases, 2026-11-18, Long)
def test_greenproof_is_task_dependent(df):
    p = Policy()
    assert evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "agentic", "Long", p)["status"] == PASS
    assert evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "coding", "Long", p)["status"] == FAIL


def test_deployment_variant_pass(df):
    r = evaluate_switch(
        df, "Llama 3.1 70B Standard", "Llama 3.1 70B Latency Optimized", "coding", "Long", Policy()
    )
    assert r["status"] == PASS and r["metrics"].set_index("metric").loc["energy", "change_%"] < -85


def test_insufficient_when_no_length(df):
    r = evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "agentic", "Extra Long", Policy())
    assert r["status"] == INSUFFICIENT


def test_missing_benchmark_is_insufficient_not_zero():
    base = {
        "date": pd.Timestamp("2026-01-01"),
        "length": "Long",
        "ttft_s": 1.0,
        "q_index": 40.0,
        "energy_wh": 2.0,
        "energy_std": 0.1,
        "carbon_g": 1.0,
        "carbon_std": 0.1,
        "water_ml": 5.0,
        "water_std": 0.1,
    }
    toy = pd.DataFrame(
        [
            {**base, "config": "A", "q_tau2": 50.0, "q_terminal": 30.0},
            {**base, "config": "B", "q_tau2": 60.0, "q_terminal": np.nan, "energy_wh": 1.0},
        ]
    )
    assert evaluate_switch(toy, "A", "B", "agentic", "Long", Policy())["status"] == INSUFFICIENT


def test_watertrap_kimi_case(df):
    r = evaluate_switch(df, "GPT-5 (low)", "Kimi K2 Thinking", "reasoning", "Long", Policy())
    assert any(a.startswith("water rises") for a in r["tradeoffs"])
    assert (
        evaluate_switch(
            df, "GPT-5 (low)", "Kimi K2 Thinking", "reasoning", "Long", Policy(block_on_tradeoff=True)
        )["status"]
        == FAIL
    )


def test_rebound_break_even():
    rb = rebound(21.31, 6.38, 1000)
    assert rb["break_even_factor"] == pytest.approx(21.31 / 6.38)
    assert rb["break_even_volume"] == pytest.approx(1000 * 21.31 / 6.38)


# ---------- Employee routing
def test_local_route_makes_no_llm_call(df):
    r = route_request("125 x 8", Policy(), df, Cache())
    assert r.route == "LOCAL" and r.answer == "1000" and r.llm_calls == 0 and r.estimate is None


def test_unsafe_expression_is_not_evaluated(df):
    r = route_request("__import__('os').system('ls')", Policy(), df, Cache())
    assert r.route != "LOCAL"


def test_repeat_hits_cache(df):
    c, p = Cache(), Policy()
    route_request("125 x 8", p, df, c)
    assert route_request("125 x 8", p, df, c).route == "CACHE"


def test_simulation_is_never_cached(df):
    c, p = Cache(), Policy()
    route_request("Explain why the sky is blue", p, df, c)
    assert route_request("Explain why the sky is blue", p, df, c).execution == "SIMULATION"
    assert c.get("Explain why the sky is blue", p) is None


def test_policy_change_changes_route(df):
    q = "Write a Python function that parses ISO dates and handles edge cases"
    assert route_request(q, Policy(max_ttft_s=30), df, Cache()).route == "BLOCKED"
    r = route_request(q, Policy(max_ttft_s=90), df, Cache())
    assert r.route == "LLM" and r.config == "GPT-5 mini (high)"


# ---------- LIVE vs SIMULATION
def test_live_match_requires_api_id_and_effort(df, tmp_path, monkeypatch):
    import json

    mapping = tmp_path / "mapping.json"
    mapping.write_text(
        json.dumps(
            {
                "GPT-5 (low)": {
                    "verified": True,
                    "model": "gpt-5-2025-08-07",
                    "reasoning_effort": "low",
                    "evidence_url": "https://developers.openai.com/api/docs/models/gpt-5",
                }
            }
        )
    )
    monkeypatch.setenv("ECOMIND_LIVE_MAPPING", str(mapping))
    assert live_match(df, "GPT-5 (low)") == {
        "provider": "openai",
        "model": "gpt-5-2025-08-07",
        "reasoning_effort": "low",
    }
    assert live_match(df, "Kimi K2 Thinking") is None


def test_no_key_means_simulation(df, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    r = route_request("Draft a short email confirming Tuesday's meeting", Policy(live_mode=True), df, Cache())
    assert r.execution == "SIMULATION" and r.llm_calls == 0
