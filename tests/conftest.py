from types import SimpleNamespace
import httpx
from openai import NotFoundError
from ecomind import llm
import secrets

import pytest
from fastapi.testclient import TestClient
from ecomind.data import load_profiles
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


@pytest.fixture
def provider(monkeypatch):
    key = "test-only-" + secrets.token_urlsafe(20)
    monkeypatch.setenv("OPENAI_API_KEY", key)
    monkeypatch.setenv("ECOMIND_ENABLE_LIVE", "true")
    state = {
        "retrieved": [],
        "generated": [],
        "unavailable": set(),
        "model_error": False,
        "generation_error": False,
        "echo_key": False,
    }

    def retrieve(model):
        state["retrieved"].append(model)
        if state["model_error"]:
            raise RuntimeError(key)
        if model in state["unavailable"]:
            raise NotFoundError(
                "not available",
                response=httpx.Response(
                    404, request=httpx.Request("GET", "https://api.openai.com/v1/models/test")
                ),
                body={},
            )
        return SimpleNamespace(id=model, shutdown_date=None)

    def generate(**kwargs):
        state["generated"].append(kwargs)
        if state["generation_error"]:
            raise RuntimeError(key)
        return SimpleNamespace(
            model=kwargs["model"],
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=key if state["echo_key"] else "Explicitly mocked provider answer."
                    )
                )
            ],
            usage=SimpleNamespace(completion_tokens=8),
        )

    monkeypatch.setattr(
        llm,
        "_client",
        lambda: SimpleNamespace(
            models=SimpleNamespace(retrieve=retrieve),
            chat=SimpleNamespace(completions=SimpleNamespace(create=generate)),
        ),
    )
    return state, key
