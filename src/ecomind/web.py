"""Authenticated HTTP boundary. Tenant and role always come from the stored session."""

import hmac
import math
import os
from dataclasses import asdict, replace
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from .data import LENGTHS, configs, load_profiles
from .greenproof import evaluate_switch, rebound
from .policy import Policy, TASK_BENCHMARKS, model_family
from .advisor import advise
from .storage import Store

ROOT = Path(__file__).resolve().parents[2]


def clean(value):
    if isinstance(value, pd.DataFrame):
        return clean(value.to_dict(orient="records"))
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if hasattr(value, "item"):
        return clean(value.item())
    return value


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)


class Prompt(BaseModel):
    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(min_length=1, max_length=20000)


class Compare(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current: str
    candidate: str
    task: str
    length: str
    target_date: str | None = None


class SimplePolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    approved_configs: list[str] = Field(max_length=100)
    quality_tolerance: float = Field(ge=0, allow_inf_nan=False)
    latency_limit: float = Field(ge=0, allow_inf_nan=False)
    priority: str | None = None


class Simulation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    current: str
    candidate: str
    length: str
    metric: str = "energy"
    volume: float = Field(gt=0, le=1e12, allow_inf_nan=False)
    growth: float = Field(gt=0, le=1000, allow_inf_nan=False)
    target_date: str | None = None


def create_app(db_path=None, profiles=None):
    app = FastAPI(title="EcoMind Enterprise", docs_url=None, redoc_url=None, openapi_url=None)
    store = Store(db_path)
    app.state.store = store
    app.mount("/static", StaticFiles(directory=ROOT / "app/static"), name="static")

    def dataset():
        return profiles if profiles is not None else load_profiles()

    @app.middleware("http")
    async def security(request, call_next):
        if request.method in {"POST", "PUT", "DELETE", "PATCH"}:
            origin = request.headers.get("origin")
            if origin and urlparse(origin).netloc != request.headers.get("host"):
                return JSONResponse({"detail": "Cross-origin request rejected"}, status_code=403)
            if request.headers.get("sec-fetch-site") == "cross-site":
                return JSONResponse({"detail": "Cross-site request rejected"}, status_code=403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        )
        return response

    def auth(request: Request):
        user = store.principal(request.cookies.get("ecomind_session", ""))
        if not user:
            raise HTTPException(401, "Sign in to continue")
        if request.method not in {"GET", "HEAD"}:
            if not hmac.compare_digest(request.headers.get("x-csrf-token", ""), user["csrf"]):
                raise HTTPException(403, "Invalid CSRF token")
        return user

    def manager(user=Depends(auth)):
        if user["role"] != "MANAGER":
            raise HTTPException(403, "Manager access required")
        return user

    def employee(user=Depends(auth)):
        if user["role"] != "EMPLOYEE":
            raise HTTPException(403, "Employee access required")
        return user

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/")
    def root(request: Request):
        u = store.principal(request.cookies.get("ecomind_session", ""))
        return RedirectResponse("/" + u["role"].lower() if u else "/login")

    @app.get("/login")
    def login_page():
        return FileResponse(ROOT / "app/static/login.html")

    @app.get("/manager")
    @app.get("/manager/{page:path}")
    def manager_page(page: str = "", user=Depends(manager)):
        return FileResponse(ROOT / "app/static/workspace.html")

    @app.get("/employee")
    @app.get("/employee/{page:path}")
    def employee_page(page: str = "", user=Depends(employee)):
        return FileResponse(ROOT / "app/static/workspace.html")

    @app.post("/api/login")
    def login(body: Login, request: Request):
        token = store.login(body.email, body.password, request.client.host)
        if not token:
            raise HTTPException(401, "Invalid credentials or too many attempts. Try again later.")
        response = JSONResponse({"role": store.principal(token)["role"]})
        response.set_cookie(
            "ecomind_session",
            token,
            httponly=True,
            samesite="strict",
            max_age=28800,
            secure=os.getenv("ECOMIND_COOKIE_SECURE", "false") == "true",
        )
        return response

    @app.post("/api/logout")
    def logout(request: Request, user=Depends(auth)):
        store.logout(request.cookies.get("ecomind_session", ""))
        response = JSONResponse({"ok": True})
        response.delete_cookie("ecomind_session")
        return response

    @app.get("/api/me")
    def me(user=Depends(auth)):
        return user

    @app.get("/api/catalog")
    def catalog(user=Depends(manager)):
        df = dataset()
        return {
            "configs": configs(df),
            "families": sorted({model_family(c) for c in configs(df)}),
            "tasks": list(TASK_BENCHMARKS),
            "lengths": LENGTHS,
            "date_min": str(df.date.min().date()),
            "date_max": str(df.date.max().date()),
            "rows": len(df),
        }

    @app.get("/api/policy")
    def policy(user=Depends(manager)):
        return asdict(store.policy(user["company_id"]))

    @app.put("/api/manager/policy")
    def save_policy(body: dict, user=Depends(manager)):
        try:
            p = Policy(**body)
            all_configs = set(configs(dataset()))
            if p.baseline_config not in all_configs or not set(p.allowed_configs) <= all_configs:
                raise ValueError("Unknown dataset configuration")
            if not set(p.allowed_families) <= {model_family(c) for c in all_configs}:
                raise ValueError("Unknown model family")
            if not isinstance(p.block_on_tradeoff, bool):
                raise ValueError("Policy flags must be booleans")
            return asdict(store.save_policy(user["company_id"], p))
        except (ValueError, TypeError, KeyError) as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.put("/api/manager/policy/simple")
    def save_simple_policy(body: SimplePolicy, user=Depends(manager)):
        if not set(body.approved_configs) <= set(configs(dataset())):
            raise HTTPException(422, "Choose configurations from the official dataset")
        # Edit only the visible settings; retain baseline, absolute floors, date rules,
        # optimization priority and trade-off blocking.
        p = asdict(store.policy(user["company_id"]))
        approved = list(dict.fromkeys(body.approved_configs))
        p.update(
            allowed_configs=approved,
            allowed_families=sorted({model_family(c) for c in approved}),
            max_quality_drop=body.quality_tolerance,
            quality_gap_by_difficulty={d: body.quality_tolerance for d in ("low", "medium", "high")},
            max_ttft_s=body.latency_limit,
        )
        if body.priority is not None:
            if body.priority not in {"energy", "carbon", "water"}:
                raise HTTPException(422, "Choose energy, carbon or water")
            p["objective"] = body.priority
        return asdict(store.save_policy(user["company_id"], Policy(**p)))

    def compare_result(body, user):
        if body.task not in TASK_BENCHMARKS or body.length not in LENGTHS:
            raise HTTPException(422, "Unknown task or output length")
        try:
            return clean(
                evaluate_switch(
                    dataset(),
                    body.current,
                    body.candidate,
                    body.task,
                    body.length,
                    replace(store.policy(user["company_id"]), reference_date="latest"),
                    body.target_date,
                )
            )
        except (ValueError, TypeError) as exc:
            raise HTTPException(422, "Invalid comparison date") from exc

    @app.post("/api/manager/compare")
    def compare(body: Compare, user=Depends(manager)):
        return compare_result(body, user)

    @app.post("/api/manager/simulate")
    def simulate(body: Simulation, user=Depends(manager)):
        if body.metric not in {"energy", "carbon", "water"}:
            raise HTTPException(422, "Unknown environmental metric")
        result = compare_result(
            Compare(
                current=body.current,
                candidate=body.candidate,
                length=body.length,
                task="general",
                target_date=body.target_date,
            ),
            user,
        )
        if result["metrics"] is None:
            raise HTTPException(422, result["explanation"])
        m = next(r for r in result["metrics"] if r["metric"] == body.metric)
        try:
            rb = rebound(m["current"], m["candidate"], body.volume, sorted({1, 1.5, 2, 3, 4, 5, body.growth}))
            return clean(
                {
                    **rb,
                    "date_used": result["date_used"],
                    "unit": m["unit"],
                    "metric": body.metric,
                    "length": body.length,
                }
            )
        except (ValueError, TypeError) as exc:
            raise HTTPException(422, "Impact data is missing or invalid") from exc

    @app.post("/api/employee/analyze")
    @app.post("/api/employee/ask", include_in_schema=False)
    def analyze(body: Prompt, user=Depends(employee)):
        if not body.prompt.strip():
            raise HTTPException(422, "Enter a prompt to analyze")
        p = store.policy(user["company_id"])
        recommendation = clean(advise(body.prompt, p, dataset()))
        store.record_advice(user, p, recommendation)
        return recommendation

    @app.get("/api/employee/history")
    def history(user=Depends(employee)):
        return store.advice_history(user)

    @app.get("/api/manager/analytics")
    def analytics(user=Depends(manager)):
        records = store.advice_history(user, company=True)
        statuses = {
            status: sum(r["status"] == status for r in records)
            for status in ["RECOMMENDED", "NO_LLM_NEEDED", "NOT_ENOUGH_DATA", "NO_ELIGIBLE_MODEL"]
        }
        return {
            "total_analyses": len(records),
            "statuses": statuses,
            "llm_api_calls": 0,
            "scope": "Recommendations only; no LLM or deterministic tool is executed.",
            "records": [
                {k: r[k] for k in ["id", "created", "status", "task", "configuration", "policy_version"]}
                for r in records
            ],
        }

    return app


app = create_app()
