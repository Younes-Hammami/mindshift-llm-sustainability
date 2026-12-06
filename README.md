# EcoMind Enterprise

**The Right AI, Only When Needed.**

A working B2B prototype for MindShift 3.0: Managers compare LLM configurations and set company policy; Employees receive locally classified, governed LOCAL / CACHE / LLM routing and a compact Environmental Impact report. Environmental footprints are **modelled dataset estimates**, not measurements.

![AI Model Comparison](docs/screenshots/manager.png)

## Run on Windows (PowerShell, Python 3.11)

```powershell
git clone --branch feature/ecomind-final https://github.com/Younes-Hammami/mindshift-llm-sustainability.git
cd mindshift-llm-sustainability
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
New-Item -ItemType Directory -Path data/raw -Force
# Obtain the official CSV from the organisers. Adjust the source path if necessary.
Copy-Item -LiteralPath "$env:USERPROFILE\Downloads\master_environmental_dataset.csv" -Destination data/raw/master_environmental_dataset.csv
.\.venv\Scripts\python scripts/prepare_data.py
Copy-Item .env.example .env
.\.venv\Scripts\python scripts/init_db.py
.\.venv\Scripts\python -m uvicorn src.ecomind.web:app --env-file .env --host 127.0.0.1 --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000). The setup command prompts for a company, Manager email/password and Employee email/password. Use passwords of at least 12 characters. **There are no built-in credentials and no public registration.** The command refuses to replace existing companies/accounts. Use another company name and unique emails to create an isolated second demo tenant. Environment variables in `.env.example` support noninteractive setup; keep the filled `.env` local.

On Linux/macOS replace `py -3.11` with `python3.11` and `.venv\Scripts\python` with `.venv/bin/python`. No Node build step is required. For runtime-only installation use `requirements.txt`; development requirements add tests, formatting and recording. `requirements-lock.txt` pins the clean verified development environment, including transitive dependencies.

The raw CSV and derived profiles are excluded from Git because redistribution permission was not supplied. The jury needs access to the official dataset separately. Missing CSV/Parquet prevents dataset features from running; do the preparation step before launch. Re-run it and restart the server after updating the source CSV.

## Verify and reproduce

```powershell
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\ruff check src tests scripts eval
.\.venv\Scripts\ruff format --check src tests scripts eval app/streamlit_app.py
.\.venv\Scripts\python eval/run_eval.py
# Optional real browser walkthrough, screenshots and recorded video (no provider API calls):
.\.venv\Scripts\python -m playwright install chromium
.\.venv\Scripts\python scripts/record_demo.py
```

The recording uses a temporary database, synthetic users and a generated password. It does not modify your company's database. See [verification](docs/VERIFICATION.md) for actual check results and [submission checklist](SUBMISSION_CHECKLIST.md) for each official requirement.

## Two simple workspaces

**Manager: AI Model Comparison.** Choose the current model, candidate model and task, then click **Compare**. One table shows task quality, response time, energy, carbon and water. The result is **Recommended**, **Not Recommended**, or **Not Enough Data**, with a short explanation. Environmental trade-off warnings appear automatically. The original PASS / FAIL / INSUFFICIENT DATA statuses remain internal.

The same page has expandable sections:

- **Company AI policy:** searchable checkboxes for approved configurations, one quality tolerance and one response-time limit. Saving applies the tolerance to comparisons and all assistant task difficulties. Existing task-specific limits stay untouched until you save. Approval of a configuration also approves its model family; both checks remain enforced by the router. Absolute quality floors, baseline, date rules, resource priority, trade-off blocking and live authorization are preserved.
- **Simulate Higher Usage:** uses the comparison above and shows when additional requests cancel per-answer savings. No second model-selection form.
- **How our data works:** Official CSV → Cleaning → Quality/Performance/Environmental profiles → Comparison → Recommendation. Shows the actual snapshot, answer length and relevant task benchmarks. Date/length controls and detailed scientific evidence are expandable.

**Employee: Smart AI Assistant.** Enter a prompt and click **Send**. A genuine LOCAL, CACHE or LIVE result appears as **Your answer**. Otherwise the page shows a clearly labelled **SIMULATION routing decision**, or explains why no approved configuration fits. A compact **Environmental Impact** section shows energy (Wh), carbon (gCO2e), water (mL) and the fixed-model reference. Live footprints remain unattributable; local/cache processing remains unknown and excluded.

There are no dashboard menus, separate trade-off/report/history pages, candidate debug tables, confidence scores or repeated KPI panels. SQLite history, company analytics APIs and the advanced policy API are retained for reproducibility and administration. Their server-side role and tenant checks are unchanged. A policy save invalidates cached answers. No eligible configuration means no model call and no environmental saving claim.

See [UI simplification and verification](docs/SIMPLIFIED_UX.md) and the [under-three-minute demo](DEMO_RECORDING.md).

## Authentication, isolation and deployment scope

FastAPI checks each protected page and API action against an opaque, server-stored session. Cookies are HttpOnly/SameSite=Strict and expire after eight hours. Passwords use salted scrypt. State-changing authenticated actions require CSRF tokens; cross-origin writes are rejected. Tenant IDs and roles come from the database session, never request parameters. Login attempts are throttled per IP/account pair. Logout invalidates the server session. Managers see aggregated operational metadata, while answers remain in the employee's own history. Raw prompts are not stored in usage logs; cached answers and history can still contain sensitive content and the database must remain private.

This is a loopback prototype. For shared hosting terminate TLS, set `ECOMIND_COOKIE_SECURE=true`, protect database/backups, configure retention and user lifecycle controls, and use a trusted reverse proxy. Multi-worker deployment and enterprise identity/SSO have not been validated. The retired Streamlit entry point exits with the authenticated run command, so it cannot bypass authorization.

## Live API mode (optional)

Default routing is simulation and makes no API calls. Real execution requires all of:

1. Manager authorization enables `live_mode` through the protected full company-policy API (`PUT /api/manager/policy`). The simplified three-setting form preserves this flag; it does not enable provider calls.
2. Operator sets `ECOMIND_ENABLE_LIVE=true` and `OPENAI_API_KEY` locally.
3. `ECOMIND_LIVE_MAPPING` points to a local reviewed JSON mapping such as the structure below. Set `verified` to true only after verifying actual endpoint availability and the dataset's dated API ID and reasoning effort.

```json
{
  "GPT-5 (low)": {
    "verified": false,
    "model": "gpt-5-2025-08-07",
    "reasoning_effort": "low",
    "evidence_url": "https://developers.openai.com/api/docs/models/gpt-5"
  }
}
```

Keep the key and mapping out of Git. The adapter disables retries, records actual attempts and uses a timeout. Endpoint compatibility cannot prove the provider hardware/host/utilization matches the dataset, so live call footprints are **NOT ATTRIBUTABLE** and excluded from savings. This delivery made **zero real LLM calls**. The live adapter path has mocked tests; no live provider quality or availability claim is made.

## Reproduced evaluation

Fixed policy v1, snapshot 2026-11-18, 30 synthetic development prompts. Baseline A always uses GPT-5 (high), Long; B uses that same model at the routed output length. [Full results and limitations](eval/results.md), [machine-readable totals](eval/results.json), [per-request decisions](eval/decisions.csv).

- 5 LOCAL, 1 CACHE, 22 simulated LLM decisions, 2 BLOCKED; **0 actual LLM calls**.
- On the **28 served paired requests**, estimated inference energy is 47.408 Wh vs 596.719 Wh (A), a **92.06% reduction**. Carbon: 16.119 vs 202.884 gCO2e. Water: 218.924 vs 2755.561 mL.
- Benchmark proxy mean gap **-15.93 points**, worst **-27 points**. This is a policy-permitted quality trade-off, not evidence of preserved real answer quality.
- Six deterministic answers were checked: **6/6 correct**. LLM answer task success was not measured.

Blocked requests do not earn savings. Local/cache processing energy is unknown and excluded. Simulated responses are routing placeholders. Shared authorship of rules and development labels limits evaluation independence. [Methodology](docs/ENVIRONMENTAL_METHODOLOGY.md) explains date alignment, missing values, output budgets, uncertainty and excluded projection columns.

## Architecture

```text
Browser (Manager / Employee)
  -> FastAPI authenticated pages + role-checked APIs
  -> SQLite: companies, users, hashed sessions, policies, private cache, usage
  -> local classifier and safe deterministic tools
  -> dated dataset constraints -> approved configuration -> SIMULATION or optional provider
  -> Environmental Impact report -> persisted usage / protected analytics APIs

Official CSV -> preparation + provenance -> Parquet profiles
```

Core scientific modules retain their original names: `data.py`, `greenproof.py`, `router.py`, `classifier.py`, `local_tools.py`, `policy.py`, `llm.py`. `storage.py` and `web.py` add the secure application boundary. `scripts/init_db.py` creates accounts. `scripts/prepare_data.py` validates dataset processing. [External sources](EXTERNAL_SOURCES.md) documents supplied materials and technical references. Software is MIT licensed; the licence does not grant redistribution rights over the organisers' dataset.

## Submission materials

- [Final French presentation, 16 editable slides](docs/presentation/EcoMind_Enterprise_Final_FR.pptx), reusing the existing deck with corrected architecture/results.
- [Real recorded application walkthrough](docs/demo/ecomind-walkthrough.webm), silent automated browser capture. It shows actual application behavior; generated LLM responses are explicitly simulations.
- [Demo sequence and replay instructions](DEMO_RECORDING.md).
- [Screenshots](docs/screenshots/): login, mobile workspaces, comparison, data explanation and Employee impact report.
- [Delivery report](DELIVERY_REPORT.md) and [mandatory checklist](SUBMISSION_CHECKLIST.md).

The repository was private at verification. The owner must provide the jury access or choose public visibility; no visibility change or competition-portal submission is performed by this application workflow.
