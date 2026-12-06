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
