import secrets
import time

import numpy as np
import pytest
from fastapi.testclient import TestClient

from ecomind.data import load_profiles
from ecomind.greenproof import INSUFFICIENT, evaluate_switch
from ecomind.policy import Policy
from ecomind.router import Cache, route_request
from ecomind.web import create_app


@pytest.fixture
def system(tmp_path):
    app = create_app(tmp_path / "test.sqlite3", load_profiles())
    pw = secrets.token_urlsafe(24)
    app.state.store.seed("Company A", "manager@a.test", pw, "employee@a.test", pw)
    app.state.store.seed("Company B", "manager@b.test", pw, "employee@b.test", pw)

    def client(email):
        c = TestClient(app)
        assert c.post("/api/login", json={"email": email, "password": pw}).status_code == 200
        c.headers["x-csrf-token"] = c.get("/api/me").json()["csrf"]
        return c

    return app, client, pw


def test_roles_and_direct_url_rejection(system):
    app, client, _ = system
    anonymous = TestClient(app)
    assert anonymous.get("/api/policy").status_code == 401
    assert anonymous.get("/manager").status_code == 401
    e, m = client("employee@a.test"), client("manager@a.test")
    for path in ["/manager", "/manager/policies", "/api/manager/analytics"]:
        assert e.get(path).status_code == 403
    assert e.put("/api/manager/policy", json={}).status_code == 403
    assert e.post("/api/manager/compare", json={}).status_code == 403
    assert m.post("/api/employee/ask", json={"prompt": "125 x 8"}).status_code == 403
    assert m.get("/manager").status_code == 200
    assert e.get("/employee").status_code == 200
    assert anonymous.post("/api/register", json={"role": "MANAGER"}).status_code == 404


def test_session_csrf_logout_and_password_storage(system):
    app, client, pw = system
    c = client("employee@a.test")
    del c.headers["x-csrf-token"]
    assert c.post("/api/employee/ask", json={"prompt": "1+1"}).status_code == 403
    c.headers["x-csrf-token"] = c.get("/api/me").json()["csrf"]
    assert (
        c.post(
            "/api/employee/ask", json={"prompt": "1+1"}, headers={"Origin": "https://attacker.test"}
        ).status_code
        == 403
    )
    assert c.post("/api/logout").status_code == 200
    assert c.get("/api/me").status_code == 401
    d = client("employee@b.test")
    with app.state.store.connection() as db:
        assert all(
            r[0].startswith("scrypt$") and pw not in r[0]
            for r in db.execute("SELECT password_hash FROM users")
        )
        assert d.cookies.get("ecomind_session") not in str(
            list(db.execute("SELECT token_hash FROM sessions"))
        )
        db.execute("UPDATE sessions SET expires=?", (time.time() - 1,))
    assert d.get("/api/me").status_code == 401


def test_company_isolation_policy_enforcement_and_records(system):
    _, client, _ = system
    ma, mb = client("manager@a.test"), client("manager@b.test")
    ea, eb = client("employee@a.test"), client("employee@b.test")
    p = ma.get("/api/policy").json()
    p["allowed_configs"] = []
    saved = ma.put("/api/manager/policy", json=p)
    assert saved.status_code == 200 and saved.json()["version"] == 2
    assert mb.get("/api/policy").json()["version"] == 1
    r = ea.post("/api/employee/ask", json={"prompt": "Draft a short email"}).json()
    assert r["route"] == "BLOCKED" and r["llm_calls"] == 0 and r["estimate"] is None
    assert r["avoided"] is None
    assert ea.post("/api/employee/ask", json={"prompt": "1+1", "company_id": 2}).status_code == 422
    assert eb.get("/api/employee/history").json() == []
    assert ma.get("/api/manager/analytics?company_id=2").json()["total"] == 1
    assert mb.get("/api/manager/analytics?company_id=1").json()["total"] == 0


def test_full_journey_and_private_cache(system):
    _, client, _ = system
    m, e, other = client("manager@a.test"), client("employee@a.test"), client("employee@b.test")

    def ask(c, prompt):
        response = c.post("/api/employee/ask", json={"prompt": prompt})
        assert response.status_code == 200, response.text
        return response.json()

    assert ask(e, "125 x 8")["route"] == "LOCAL"
    assert ask(e, "125 x 8")["route"] == "CACHE"
    assert ask(other, "125 x 8")["route"] == "LOCAL"
    for _ in range(2):
        r = ask(e, "Draft a short email")
        assert r["route"] == "LLM" and r["execution"] == "SIMULATION" and r["llm_calls"] == 0
    q = "Write a Python function that parses ISO dates and handles edge cases"
    assert ask(e, q)["route"] == "BLOCKED"
    p = m.get("/api/policy").json()
    p["max_ttft_s"] = 90
    assert m.put("/api/manager/policy", json=p).status_code == 200
    assert ask(e, q)["route"] == "LLM"
    assert ask(e, "125 x 8")["route"] == "LOCAL"  # Policy change invalidates cache.
    history = e.get("/api/employee/history").json()
    assert len(history) == 7 and all("prompt" not in r for r in history)
    a = m.get("/api/manager/analytics").json()
    assert a["total"] == 7 and a["actual_llm_calls"] == 0 and a["simulations"] == 3
    assert a["impacts"]["energy"]["covered_requests"] == 6
    assert all("answer" not in r for r in a["records"])


def test_manager_comparison_tradeoffs_and_rebound(system):
    _, client, _ = system
    c = client("manager@a.test")
    b = {"current": "GPT-5 (high)", "candidate": "GPT-5 (low)", "task": "agentic", "length": "Long"}
    assert c.post("/api/manager/compare", json=b).json()["status"] == "PASS"
    assert c.post("/api/manager/compare", json={**b, "task": "coding"}).json()["status"] == "FAIL"
    assert c.post("/api/manager/compare", json={**b, "length": "Extra Long"}).json()["status"] == INSUFFICIENT
    t = c.post(
        "/api/manager/compare",
        json={**b, "current": "GPT-5 (low)", "candidate": "Kimi K2 Thinking", "task": "reasoning"},
    ).json()
    assert any("water rises" in x for x in t["tradeoffs"])
    rb = c.post(
        "/api/manager/simulate",
        json={k: v for k, v in {**b, "metric": "energy", "volume": 1000, "growth": 4}.items() if k != "task"},
    )
    assert rb.status_code == 200 and 3 < rb.json()["break_even_factor"] < 4


def test_unknown_latency_footprint_and_family_block_routing():
    df = load_profiles().copy()
    p = Policy(allowed_configs=["GPT-5 mini (minimal)"])
    for col in ["ttft_s", "energy_wh", "water_ml", "carbon_g"]:
        toy = df.copy()
        toy.loc[toy.config == p.allowed_configs[0], col] = np.nan
        assert route_request("Draft a short email", p, toy, Cache()).route == "BLOCKED"
    p.allowed_families = []
    assert route_request("Draft a short email", p, df, Cache()).route == "BLOCKED"


def test_missing_environmental_evidence_cannot_pass():
    df = load_profiles().copy()
    df.loc[df.config == "GPT-5 (low)", "water_ml"] = np.nan
    assert (
        evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "agentic", "Long", Policy())["status"]
        == INSUFFICIENT
    )


@pytest.mark.parametrize(
    "field,value", [("max_ttft_s", -1), ("max_gap_days", 8), ("objective", "cost"), ("reference_date", "bad")]
)
def test_invalid_policy_rejected(system, field, value):
    _, client, _ = system
    c = client("manager@a.test")
    p = c.get("/api/policy").json()
    p[field] = value
    assert c.put("/api/manager/policy", json=p).status_code == 422


def test_live_adapter_mock_does_not_claim_dataset_footprint(monkeypatch):
    import ecomind.router as router

    monkeypatch.setattr(router, "live_available", lambda: True)
    monkeypatch.setattr(
        router, "live_match", lambda *a: {"model": "verified-test-endpoint", "reasoning_effort": "minimal"}
    )
    monkeypatch.setattr(router, "call_live", lambda *a: {"text": "A mocked answer", "completion_tokens": 12})
    cache = Cache()
    p = Policy(live_mode=True)
    r = route_request("Draft a short email", p, load_profiles(), cache)
    assert r.execution == "LIVE" and r.llm_calls == 1 and r.estimate is None and r.avoided is None
    assert route_request("Draft a short email", p, load_profiles(), cache).route == "CACHE"


def test_routing_common_snapshot_fallback_and_no_length_substitution():
    from ecomind.router import select_config

    df = load_profiles()
    cfg = "GPT-5 mini (minimal)"
    last = df.date.max()
    toy = df[~((df.config == cfg) & (df.date == last))]
    policy = Policy(allowed_configs=[cfg], reference_date=str(last.date()))
    selected = select_config(toy, policy, "writing", "low", "Short")
    assert selected["config"] == cfg and selected["date"] < last and selected["gap"] <= 7
    assert select_config(toy, policy, "writing", "low", "Extra Long")["config"] is None


def test_absolute_quality_floor_enforced_in_routing_and_comparison():
    df = load_profiles()
    policy = Policy(min_quality_by_task={"writing": 1000, "agentic": 1000})
    assert route_request("Draft a short email", policy, df, Cache()).route == "BLOCKED"
    assert evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "agentic", "Long", policy)["status"] == "FAIL"


def test_missing_environmental_values_retained():
    df = load_profiles()
    assert len(df) == 59407
    assert df.energy_wh.isna().sum() == 5


def test_conversion_with_additional_task_is_not_silently_short_circuited():
    from ecomind.classifier import classify

    assert not classify("convert 10 km to miles and draft an email about the result")["deterministic"]


def test_simple_policy_keeps_scientific_and_live_safeguards(system):
    _, client, _ = system
    manager = client("manager@a.test")
    original = manager.get("/api/policy").json()
    original.update(
        live_mode=True,
        block_on_tradeoff=True,
        reference_date="2026-11-16",
        min_quality_by_task={"general": 25},
        max_gap_days=3,
        objective="water",
    )
    assert manager.put("/api/manager/policy", json=original).status_code == 200
    saved = manager.put(
        "/api/manager/policy/simple",
        json={"approved_configs": ["Llama 3.1 70B Standard"], "quality_tolerance": 7, "latency_limit": 90},
    )
    assert saved.status_code == 200
    p = saved.json()
    assert p["allowed_configs"] == ["Llama 3.1 70B Standard"]
    assert p["allowed_families"] == ["Llama 3.1 70B"]
    assert p["max_quality_drop"] == 7 and set(p["quality_gap_by_difficulty"].values()) == {7}
    assert p["max_ttft_s"] == 90
    for field in [
        "live_mode",
        "block_on_tradeoff",
        "reference_date",
        "max_gap_days",
        "min_quality_by_task",
        "objective",
        "baseline_config",
        "baseline_length",
        "cache_ttl_hours",
    ]:
        assert p[field] == original[field]
    assert client("manager@b.test").get("/api/policy").json()["version"] == 1


def test_simple_policy_authorization_and_input_validation(system):
    app, client, _ = system
    path = "/api/manager/policy/simple"
    body = {"approved_configs": [], "quality_tolerance": 5, "latency_limit": 30}
    assert TestClient(app).put(path, json=body).status_code == 401
    assert client("employee@a.test").put(path, json=body).status_code == 403
    manager = client("manager@a.test")
    for invalid in [
        {"quality_tolerance": -1},
        {"latency_limit": -1},
        {"approved_configs": ["invented model"]},
        {"live_mode": True},
        {"company_id": 2},
    ]:
        assert manager.put(path, json={**body, **invalid}).status_code == 422
    del manager.headers["x-csrf-token"]
    assert manager.put(path, json=body).status_code == 403


def test_simple_policy_to_employee_impact_and_cache_invalidation(system):
    _, client, _ = system
    manager, employee = client("manager@a.test"), client("employee@a.test")

    def ask(prompt):
        r = employee.post("/api/employee/ask", json={"prompt": prompt})
        assert r.status_code == 200
        return r.json()

    assert ask("125 x 8")["route"] == "LOCAL"
    assert ask("125 x 8")["route"] == "CACHE"
    body = {"approved_configs": ["GPT-5 mini (minimal)"], "quality_tolerance": 30, "latency_limit": 90}
    assert manager.put("/api/manager/policy/simple", json=body).status_code == 200
    assert ask("125 x 8")["route"] == "LOCAL"
    r = ask("Draft a short email")
    assert r["config"] == body["approved_configs"][0] and r["execution"] == "SIMULATION"
    assert r["estimate"] and r["baseline"] and r["llm_calls"] == 0
    assert r["baseline_config"] == "GPT-5 (high)" and r["baseline_length"] == "Long"
    assert ask("Draft a short email")["route"] == "LLM"
    assert manager.put("/api/manager/policy/simple", json={**body, "approved_configs": []}).status_code == 200
    blocked = ask("Draft a short email")
    assert blocked["route"] == "BLOCKED" and blocked["estimate"] is None and blocked["avoided"] is None
