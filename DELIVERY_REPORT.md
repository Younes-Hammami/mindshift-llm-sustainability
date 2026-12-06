# EcoMind Enterprise delivery

Delivered December 6, 2026. The implementation is committed and pushed to the requested development branch, with an open pull request. The default branch has not been merged or overwritten.

- Repository: https://github.com/Younes-Hammami/mindshift-llm-sustainability
- Development branch: `feature/ecomind-final`
- Pull request: https://github.com/Younes-Hammami/mindshift-llm-sustainability/pull/1 (OPEN, targets `main`)
- Implementation commit: `b8bf853` - `feat: deliver authenticated EcoMind sustainability prototype`
- Verification/dependency commit: `8ac2343` - `test: document clean setup and lock verified dependencies`
- The final documentation commit records this report and verified PR link; `git log --oneline origin/main..HEAD` lists the complete delivery history without a self-referential hash in this file.

## Requirement status

| Requirement | Status | Evidence | Remaining action |
|---|---|---|---|
| Working authenticated two-role prototype | DONE | `src/ecomind/web.py`, `storage.py`; real-browser recording; 33 passing tests | None for prototype |
| Secure passwords, sessions/logout, protected Manager pages/actions | DONE | scrypt, HttpOnly/SameSite cookies, CSRF; authorization/expiry/logout tests | Shared production hosting needs the hardening described in README |
| Company isolation and private Employee history/cache | DONE | Two-tenant tests, session-derived company IDs, Manager metadata excludes answers | None |
| Manager comparison, trade-offs, volume simulator and company policy | DONE | Scientific tests and recorded PASS/FAIL/INSUFFICIENT, carbon/water conflict, 3.34x break-even and SLA policy loop | None |
| Employee local classification and LOCAL/CACHE/LLM routing | DONE | Deterministic computation, private compatible cache, dataset selection, explicit SIMULATION/BLOCKED | No provider key or verified endpoint mapping was supplied; live execution is optional |
| Manager approvals enforced with no forbidden fallback | DONE | Empty/family approvals, floors/SLA, cache invalidation, no baseline escape tests | None |
| Actual official dataset used | DONE | `docs/dataset_provenance.json`: 59,926 input rows, 109 columns, 59,407 profiles, 82 configurations | Jury obtains official CSV from organisers and places it per README; redistribution permission was not supplied |
| Unknowns preserved; dated/bucket-matched calculations; bounded fallback; excluded projections | DONE | Core tests; five missing-footprint rows retained; common snapshot <=7 days; source column mapping | None |
| Real record analytics and AI Usage Reports | DONE | SQLite usage APIs, tests, screenshots/video | None |
| README, dependencies, licence, ignored local credentials/data | DONE | README, requirements/lock, LICENSE, .gitignore/.env.example; tracked-file checks | Keep real .env/database private |
| Reproducible evaluation and methodology | DONE | `eval/results.md`, `results.json`, `decisions.csv`; `docs/ENVIRONMENTAL_METHODOLOGY.md` | Respect the quality and service-coverage limitations |
| Preserved required real LLM answer quality | PARTIAL | Benchmark constraints and six deterministic answer checks only | Obtain authorized actual LLM answers and independent task-success evaluation; current benchmark mean gap is -15.93 points |
| Presentation materials | DONE | `docs/presentation/EcoMind_Enterprise_Final_FR.pptx`, 16 slides reused and updated; all renders inspected | Team submits file/link through the competition channel |
| Recorded real demonstration | DONE | `docs/demo/ecomind-walkthrough.webm`, 66 seconds, 1440x960, VP9/25fps; actual running app | Team supplies the recording/link to organisers. Silent automated capture; add narration if desired |
| Data/source disclosure | DONE | EXTERNAL_SOURCES.md | No extra environmental dataset was added |
| Branch, commits, push and pull request | DONE | Remote branch and PR #1; Git history above | Review/merge is left to the team |
| Jury-accessible GitHub link | PARTIAL | Repository exists and authenticated collaborator access is verified; visibility remains PRIVATE | Owner must grant jury access or choose public visibility, then verify their access |
| Final portal submission/human pitch | BLOCKED | No competition submission portal or jury identity was supplied | Team submits GitHub/video/slides in the official channel and presents; no submission or jury acceptance is claimed |

See SUBMISSION_CHECKLIST.md for each official preselection criterion, distinguished from the additional product requests.

## Exact setup and run commands

For a fresh checkout, PowerShell and Python 3.11:

```powershell
git clone --branch feature/ecomind-final https://github.com/Younes-Hammami/mindshift-llm-sustainability.git
cd mindshift-llm-sustainability
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-lock.txt
New-Item -ItemType Directory -Path data/raw -Force
Copy-Item -LiteralPath "$env:USERPROFILE\Downloads\master_environmental_dataset.csv" -Destination data/raw/master_environmental_dataset.csv
.\.venv\Scripts\python scripts/prepare_data.py
Copy-Item .env.example .env
.\.venv\Scripts\python scripts/init_db.py
.\.venv\Scripts\python -m uvicorn src.ecomind.web:app --env-file .env --host 127.0.0.1 --port 8000
```

Adjust the dataset source path if needed. Account setup prompts for company/emails/passwords; no shared default password exists. The lock is the exact verified Windows/Python 3.11 development environment. On other platforms use `requirements-dev.txt` if a locked platform package is unavailable.

The current workspace is already installed and has local demo accounts generated in ignored `.env`, an initialized SQLite database and prepared profiles. Its loopback app is running at http://127.0.0.1:8000. Read `.env` locally for the generated Manager/Employee login credentials. Do not copy this file to GitHub. After restarting the computer, run the last uvicorn command from the project root; do not reinitialize the existing demo company.

## Actual verification results

- `python scripts/prepare_data.py`: PASS, genuine official CSV and provenance SHA256. 519 duplicate keys averaged; five unknown-footprint rows remain unknown.
- `python -m pytest -q`: **33 passed**, including the fresh independent environment (15.45 seconds).
- `ruff check src tests scripts eval` and `ruff format --check src tests scripts eval app/streamlit_app.py`: PASS.
- JavaScript syntax checks: PASS for login/workspace scripts; HTML/CSS/JS formatted with Prettier 3.6.2.
- `pip check`: no broken requirements in the clean environment; dependencies frozen to requirements-lock.txt.
- Clean setup: PASS. Exported only staged source, placed CSV separately, prepared profiles, initialized accounts through the documented script, launched the server with `.env`, and verified login/direct-page refusal/LOCAL/CACHE/logout. Recomputed evaluation JSON matched the delivered results exactly.
- Actual Chromium browser walkthrough: PASS, zero JavaScript page errors. Desktop and mobile login captures checked. The video is an actual application recording, with simulation labels visible and no provider call.
- Presentation: package/layout/font/import checks passed with zero findings; all 16 slides rendered and inspected. Original file in Downloads preserved.
- Git whitespace and tracked-file exclusion/obvious-secret scans: PASS. Raw CSV, Parquet, local .env/database/caches/virtual environments are excluded. This is a scoped verification, not a comprehensive security audit.

Full verification: `docs/VERIFICATION.md`.

## Evaluation results

| Measure | Result |
|---|---|
| Total prompts | 30 synthetic development prompts |
| Routes | 5 LOCAL, 1 CACHE, 22 LLM, 2 BLOCKED |
| Actual provider calls / simulated LLM decisions | 0 / 22 |
| Paired served coverage | 28/30; refused requests earn no savings |
| Snapshot / fixed-model baseline A | 2026-11-18 / GPT-5 (high), Long |
| Estimated inference energy | 47.408 vs 596.719 Wh, 92.06% lower |
| Estimated inference carbon | 16.119 vs 202.884 gCO2e, 92.06% lower |
| Estimated inference water | 218.924 vs 2755.561 mL, 92.06% lower |
| Benchmark-quality proxy | Mean -15.93 points, worst -27.00, n=22 |
| Actual deterministic task success | 6/6 expected answers |
| Actual LLM answer task success | Not evaluated |

Modelled footprints are not electricity/water measurements. Local/cache processing remains unknown and excluded. Baseline B, date/length assumptions, development-label bias and uncertainty limits are documented in the results and methodology. Live API calls have no attributed dataset footprint because infrastructure cannot be verified from a model API ID.

## Actual pages and materials

- Login: `docs/screenshots/login.png` and `login-mobile.png`.
- Manager: `docs/screenshots/manager.png`, comparison: `comparison.png`.
- Employee/report: `docs/screenshots/employee.png`.
- Presentation: `docs/presentation/EcoMind_Enterprise_Final_FR.pptx`.
- Recorded demo: `docs/demo/ecomind-walkthrough.webm` and sequence in DEMO_RECORDING.md.

Remaining mandatory handoff actions are jury access and actual competition-channel submission of repository/video/slides. Real LLM quality preservation remains unproven and must not be asserted in the pitch.
