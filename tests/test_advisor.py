import socket
from dataclasses import asdict

import numpy as np
import pytest

from ecomind.advisor import advise
from ecomind.data import METRICS, load_profiles, row
from ecomind.greenproof import task_quality
from ecomind.policy import Policy
from ecomind.router import select_config


def test_no_execution_even_with_legacy_environment(monkeypatch):
    def prohibited(*args, **kwargs):
        raise AssertionError("Network access in advisor")

    monkeypatch.setattr(socket.socket, "connect", prohibited)
    monkeypatch.setenv("ECOMIND_ENABLE_LIVE", "true")
    monkeypatch.setenv("OPENAI_API_KEY", "non-secret-test-sentinel")
    for prompt in ["125 x 8", "convert 10 km to miles", "Draft a short email"] * 2:
        r = advise(prompt, Policy(), load_profiles())
        assert r["llm_api_calls"] == 0
        assert not {"answer", "execution", "route", "cache_hit"} & r.keys()
        if not r["llm_needed"]:
            assert r["configuration"] is None and r["estimate"] is None
            assert r["potential_reduction"] is None
            assert r["local_resource"] in {"Calculator", "Unit conversion tool"}


@pytest.mark.parametrize("priority", ["energy", "carbon", "water"])
def test_lowest_eligible_approved_profile_same_date_and_length(priority):
    df, p = load_profiles(), Policy(objective=priority)
    r = advise("Draft a short email", p, df)
    selected = select_config(df, p, r["task"], r["complexity"], r["suggested_length"])
    assert r["status"] == "RECOMMENDED"
    assert r["configuration"] in p.allowed_configs
    valid = [c for c in selected["candidates"] if c["eligible"]]
    winner = next(c for c in valid if c["config"] == r["configuration"])
    assert winner["objective"] == min(c["objective"] for c in valid)
    baseline = row(df, p.baseline_config, r["suggested_length"], r["date_used"])
    candidate = row(df, r["configuration"], r["suggested_length"], r["date_used"])
    qb, _ = task_quality(baseline, r["task"])
    qc, _ = task_quality(candidate, r["task"])
    assert qc >= qb - p.quality_gap_by_difficulty[r["complexity"]]
    assert candidate.ttft_s <= p.max_ttft_s
    for metric, (col, _, _) in METRICS.items():
        assert r["estimate"][metric]["mean"] == candidate[col]
        assert r["baseline"][metric]["mean"] == baseline[col]
        assert r["potential_reduction"][metric]["abs"] == pytest.approx(baseline[col] - candidate[col])


def test_employee_automatic_date_and_missing_length():
    df = load_profiles()
    r = advise("Draft a short email", Policy(reference_date="2025-09-10"), df)
    assert r["date_used"] == str(df.date.max().date())
    missing = advise("Write an exhaustive email of 2000 words", Policy(), df)
    assert missing["status"] == "NOT_ENOUGH_DATA"
    assert missing["estimate"] is None and missing["suggested_length"] == "Extra Long"


@pytest.mark.parametrize("column", ["q_ifbench", "ttft_s", "energy_wh", "carbon_g", "water_ml"])
def test_unknown_evidence_never_recommended(column):
    df = load_profiles().copy()
    cfg = "GPT-5 mini (minimal)"
    df.loc[df.config == cfg, column] = np.nan
    assert advise("Draft a short email", Policy(allowed_configs=[cfg]), df)["status"] == "NOT_ENOUGH_DATA"


def test_obsolete_flags_not_restored_or_accepted(system):
    legacy = {**asdict(Policy()), "live_mode": True, "cache_ttl_hours": 99}
    assert "live_mode" not in asdict(Policy.from_record(legacy))
    app, client, _ = system
    m, e = client("manager@a.test"), client("employee@a.test")
    assert m.put("/api/manager/policy", json=legacy).status_code == 422
    assert m.get("/api/manager/live-status").status_code == 404
    for extra in [{"target_date": "2025-09-10"}, {"length": "Short"}, {"live": True}, {"company_id": 2}]:
        assert e.post("/api/employee/analyze", json={"prompt": "Draft an email", **extra}).status_code == 422
    assert e.get("/api/policy").status_code == 403
    with app.state.store.connection() as db:
        db.execute("CREATE TABLE usage(legacy TEXT)")
        db.execute("INSERT INTO usage VALUES('legacy private record')")
    e.post("/api/employee/analyze", json={"prompt": "125 x 8"})
    with app.state.store.connection() as db:
        assert db.execute("SELECT legacy FROM usage").fetchone()[0] == "legacy private record"


def test_empty_and_whitespace_prompts_rejected(system):
    _, client, _ = system
    e = client("employee@a.test")
    for prompt in ["", "   ", "x" * 20001]:
        assert e.post("/api/employee/analyze", json={"prompt": prompt}).status_code == 422


def test_provider_key_cannot_reach_browser_or_records(system, monkeypatch):
    sentinel = "private-key-canary-only-for-tests"
    monkeypatch.setenv("OPENAI_API_KEY", sentinel)
    _, client, _ = system
    e, m = client("employee@a.test"), client("manager@a.test")
    responses = [e.get("/employee"), m.get("/manager"), e.get("/static/app.js"), e.get("/login")]
    responses.append(e.post("/api/employee/analyze", json={"prompt": "Draft a short email"}))
    responses.extend([e.get("/api/employee/history"), m.get("/api/manager/analytics"), m.get("/api/policy")])
    assert all(sentinel not in r.text for r in responses)
    assert "OPENAI_API_KEY" not in e.get("/static/app.js").text


def test_invalid_latency_and_baseline_impact_are_not_valid_evidence():
    df = load_profiles().copy()
    cfg = "GPT-5 mini (minimal)"
    df.loc[df.config == cfg, "ttft_s"] = -1
    assert advise("Draft a short email", Policy(allowed_configs=[cfg]), df)["status"] == "NOT_ENOUGH_DATA"
    df = load_profiles().copy()
    df.loc[df.config == Policy().baseline_config, "energy_wh"] = -1
    r = advise("Draft a short email", Policy(allowed_configs=[cfg]), df)
    assert r["status"] == "RECOMMENDED"
    assert r["baseline"]["energy"]["mean"] is None
    assert r["potential_reduction"]["energy"]["pct"] is None
