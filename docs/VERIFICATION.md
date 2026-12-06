# Verification record

Verified on December 6, 2026, Windows, Python 3.11. The complete original source ZIP was imported on `feature/ecomind-final` from the repository's initial README commit `df65298`; no teammate working tree was present and the default branch was not modified.

## Application and scientific checks

| Check | Actual result | Evidence |
|---|---|---|
| Real CSV preparation | PASS: 59,926 x 109 input; 59,407 profiles; 519 duplicate keys collapsed; five missing-footprint records preserved | `scripts/prepare_data.py`, `dataset_provenance.json` |
| Python tests | PASS: **33 passed**; clean environment run 15.45 seconds | `tests/test_core.py`, `tests/test_security.py` |
| Comparison / trade-offs / usage simulator | PASS: task-dependent PASS/FAIL, missing-length INSUFFICIENT, carbon/water conflict, break-even between 3x and 4x | Test suite and browser assertions |
| Authentication / authorization | PASS: Manager and Employee login, direct unauthorized page/API 403, anonymous 401, CSRF/cross-origin rejection, expiry and logout | Security tests and clean launch |
| Company isolation | PASS: two tenants, policy and usage isolation, spoofed company parameter cannot change scope | Security tests |
| Policy enforcement | PASS: empty approvals block; 30s to 90s SLA changes coding selection; family, missing quality/latency/footprint, absolute floor and date limits enforced | Security tests, video |
| LOCAL / CACHE / LLM simulation / report | PASS: actual deterministic answers, compatible cache, repeated simulation never cached, no unauthorized baseline fallback | Tests, actual recorded browser journey |
| Persisted history and analytics | PASS: exact record counts and per-tenant scope, Manager metadata excludes private answers | Security tests, screenshots |
| Actual compatible provider path | Mocked adapter test PASS, **no real provider call made** | Live execution is optional; compatibility mapping/operator/key gates required |
| Python formatting and lint | PASS: `ruff format --check` and `ruff check` | `pyproject.toml` scoped lint configuration |
| JavaScript syntax | PASS: `node --check app/static/app.js` and `login.js` | Local Node syntax checks |
| Browser behavior | PASS: real Chromium journey, **zero JavaScript page errors**; actual Manager/Employee pages | `scripts/record_demo.py`, screenshots and WebM |
| Responsive login | PASS: 390 x 844 viewport, no horizontal overflow; desktop 1440 x 960 | `screenshots/login-mobile.png`, `login.png` |
| Presentation | PASS: original 16-slide structure/design reused, package/layout/font/import checks with zero findings; all 16 slide renders inspected | `presentation/EcoMind_Enterprise_Final_FR.pptx`; bundled Artifact Tool used, no native PowerPoint execution claim |
| Video file | Actual VP9 WebM, **66 seconds**, 1440x960, 25 fps; frame decoded and visually checked | `demo/ecomind-walkthrough.webm`; silent automated recording |
| Secret/runtime-data exclusion | PASS on tracked files: no raw/derived dataset, virtual environment, database, local .env or obvious API/token/private-key pattern | `.gitignore`, `scripts/check_repository.py`; this is a scoped check, not a security audit |
| Software dependency consistency | PASS: `pip check` reported no broken requirements | Fresh independent virtual environment; exact packages in `requirements-lock.txt` |

## Clean setup

Exported only Git-index files into a separate clean directory, with a fresh virtual environment installed using `requirements-dev.txt`. Copied the official CSV separately as required by README, regenerated Parquet/provenance, ran all 33 tests, and reproduced `eval/results.json` **exactly**. No existing processed profiles, accounts, caches or company policy were used.

Ran `scripts/init_db.py` through environment configuration with generated passwords, copied `.env.example`, launched `uvicorn src.ecomind.web:app --env-file .env --host 127.0.0.1 --port 8019`, verified health/login, Employee authentication, Manager-page 403, LOCAL answer `1000`, repeat CACHE and logout invalidation. The clean smoke server was closed afterward.

The working workspace additionally has a local demo server on port 8000 and locally generated company credentials in ignored `.env`. These credentials are not committed or included in this report.

## Evaluation

30 prompts: 5 LOCAL, 1 CACHE, 22 LLM/SIMULATION, 2 BLOCKED, 0 actual provider calls. Snapshot 2026-11-18. For 28 served paired requests: 47.408 Wh vs 596.719 Wh, 16.119 vs 202.884 gCO2e, 218.924 vs 2755.561 mL, giving 92.06% lower estimated inference impact vs fixed GPT-5 (high), Long. Baseline B and per-request detail are in `eval/results.*` and `eval/decisions.csv`.

Six deterministic answers passed expected-value checks. LLM benchmark proxy mean gap -15.93 points, worst -27.00. No actual LLM answers were assessed; preserved real answer quality is **not established**. Blocked requests and unknown/unattributable values earn no savings. Local/cache processing is outside the estimated inference boundary.

## Remaining external delivery checks

GitHub remains private. Authenticated collaborator access is verified; jury access is not. The owner must share access or choose public visibility and verify the jury's link. Final competition-portal uploads, narrated presentation and human stage delivery are not claimed. See DELIVERY_REPORT.md and SUBMISSION_CHECKLIST.md for final remote links and remaining actions.
