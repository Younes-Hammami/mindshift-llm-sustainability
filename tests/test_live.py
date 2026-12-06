"""Live adapter tests use an explicit fake provider; no real network or credentials."""

import pytest

from ecomind import llm
from ecomind.data import load_profiles, row
from ecomind.policy import Policy
from ecomind.router import Cache, route_request


def test_live_preflight_then_generation_and_cache(provider):
    state, _ = provider
    cache = Cache()
    policy = Policy(live_mode=True)
    first = route_request("Draft a short email", policy, load_profiles(), cache)
    assert first.execution == "LIVE" and first.answer == "Explicitly mocked provider answer."
    assert first.llm_calls == 1 and first.estimate is None and first.avoided is None
    assert state["retrieved"] and len(state["generated"]) == 1
    kwargs = state["generated"][0]
    assert kwargs["model"] == "gpt-5-mini-2025-08-07" and kwargs["reasoning_effort"] == "minimal"
    assert route_request("Draft a short email", policy, load_profiles(), cache).route == "CACHE"
    assert len(state["generated"]) == 1


def test_live_selects_only_available_approved_endpoints(provider):
    state, _ = provider
    state["unavailable"].add("gpt-5-mini-2025-08-07")
    policy = Policy(live_mode=True, allowed_configs=["GPT-5 mini (minimal)", "GPT-5 (minimal)"])
    r = route_request("Draft a short email", policy, load_profiles(), Cache())
    assert r.execution == "LIVE" and r.config == "GPT-5 (minimal)"
    assert state["generated"][0]["model"] == "gpt-5-2025-08-07"
    state["unavailable"].add("gpt-5-2025-08-07")
    assert route_request("Draft a short email", policy, load_profiles(), Cache()).execution == "SIMULATION"
    assert len(state["generated"]) == 1


@pytest.mark.parametrize("failure,attempts", [("model_error", 0), ("generation_error", 1), ("echo_key", 1)])
def test_provider_errors_are_safe_and_not_cached(provider, failure, attempts):
    state, key = provider
    state[failure] = True
    cache = Cache()
    policy = Policy(live_mode=True)
    r = route_request("Draft a short email", policy, load_profiles(), cache)
    assert r.execution == "ERROR" and r.llm_calls == attempts
    assert r.estimate is None and r.avoided is None and key not in str(r.to_dict())
    assert cache.get("Draft a short email", policy) is None


def test_unsupported_model_or_effort_never_generates(provider):
    state, _ = provider
    for endpoint in [
        {"model": "unrelated-model", "reasoning_effort": "low"},
        {"model": "gpt-5-mini-2025-08-07", "reasoning_effort": "max"},
    ]:
        with pytest.raises(llm.LiveAPIError):
            llm.call_live(endpoint, "hello", 300)
    assert not state["generated"] and not state["retrieved"]


def test_local_cache_and_simulation_work_without_a_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(llm, "_client", lambda: pytest.fail("No provider access expected"))
    cache = Cache()
    policy = Policy(live_mode=True)
    assert route_request("125 x 8", policy, load_profiles(), cache).execution == "LOCAL"
    assert route_request("125 x 8", policy, load_profiles(), cache).execution == "CACHE"
    assert route_request("Draft a short email", policy, load_profiles(), cache).execution == "SIMULATION"


def test_manager_live_control_employee_payload_and_secret_boundary(system, provider):
    _, client, _ = system
    state, key = provider
    m, e = client("manager@a.test"), client("employee@a.test")
    for path in ["/api/catalog", "/api/policy", "/api/manager/live-status"]:
        assert e.get(path).status_code == 403
    body = {
        "approved_configs": ["GPT-5 mini (minimal)"],
        "quality_tolerance": 30,
        "latency_limit": 90,
        "live_enabled": True,
    }
    assert e.put("/api/manager/policy/simple", json=body).status_code == 403
    assert m.put("/api/manager/policy/simple", json=body).json()["live_mode"] is True
    assert m.get("/api/manager/live-status").json()["ready"] is True
    r = e.post("/api/employee/ask", json={"prompt": "Draft a short email"}).json()
    assert r["execution"] == "LIVE" and r["estimate"] is None and r["avoided"] is None
    assert (
        not {
            "length",
            "out_tokens",
            "candidates",
            "classifier",
            "difficulty",
            "policy_version",
            "reference_date",
        }
        & r.keys()
    )
    for c, paths in [
        (m, ["/api/me", "/api/policy", "/api/catalog", "/api/manager/live-status"]),
        (e, ["/api/me", "/api/employee/history", "/static/app.js", "/static/workspace.html"]),
    ]:
        for path in paths:
            assert key not in c.get(path).text
    assert key not in str(r)
    assert (
        m.put("/api/manager/policy/simple", json={**body, "live_enabled": False}).json()["live_mode"] is False
    )
    # Policy change invalidates any live cache entry, and no more generation is authorized.
    assert (
        e.post("/api/employee/ask", json={"prompt": "Draft a short email"}).json()["execution"]
        == "SIMULATION"
    )
    assert len(state["generated"]) == 1
    assert e.get("/.env").status_code == 404


def test_employee_automatic_snapshot_and_same_output_baseline(system, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    _, client, _ = system
    m, e = client("manager@a.test"), client("employee@a.test")
    policy = m.get("/api/policy").json()
    policy["reference_date"] = "2025-10-01"
    assert m.put("/api/manager/policy", json=policy).status_code == 200
    r = e.post("/api/employee/ask", json={"prompt": "Draft a short email"}).json()
    assert r["date_used"] == "2026-11-18"
    assert all(set(v) == {"mean", "unit"} for v in r["estimate"].values())
    baseline = row(load_profiles(), policy["baseline_config"], "Short", r["date_used"])
    assert r["baseline"]["energy"]["mean"] == pytest.approx(baseline.energy_wh)
    assert r["avoided"]["energy"]["abs"] == pytest.approx(
        baseline.energy_wh - r["estimate"]["energy"]["mean"]
    )
    compare = {"current": "GPT-5 (high)", "candidate": "GPT-5 (low)", "task": "agentic", "length": "Long"}
    assert m.post("/api/manager/compare", json=compare).json()["date_used"] == "2026-11-18"
    historical = m.post("/api/manager/compare", json={**compare, "target_date": "2026-11-16"}).json()
    assert historical["date_used"] == "2026-11-16" and historical["gap_days"] <= 7
