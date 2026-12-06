# EcoMind Enterprise — AI Model Advisor

**Yasmine Affes · Younes Hammami · MindShift 3.0**

EcoMind helps a Manager compare configurations and an Employee choose an approved model or a non-LLM resource. It never answers the prompt, executes a tool, calls an LLM or needs an API key. Environmental differences are potential modeled scenarios from the official dataset.

## Run the prototype

Requires Python 3.11. From the repository:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
```

Obtain the organisers' `master_environmental_dataset.csv` and place it in `data/raw/`. Raw and derived data are excluded from Git pending redistribution rights. An authorised copy is needed to reproduce the implemented integration.

```powershell
python scripts/prepare_data.py
python scripts/init_db.py
python -m uvicorn src.ecomind.web:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000/login**. Use the two account emails/passwords entered during setup. Passwords are prompted privately (12+ characters); there are no public default credentials. Setup refuses to replace existing accounts. Optional `.env.example` → `.env` supports local setup; start Uvicorn with `--env-file .env` to use it. Existing accounts and policies remain in the private database. Legacy execution/cache records are preserved but never read by the Advisor.

For HTTPS hosting set `ECOMIND_COOKIE_SECURE=true`. The documented loopback HTTP demo uses false. There is no signup or client role switch. The retired Streamlit launcher is not the application entry point.

## Two simple pages

**Manager — AI Model Comparison:** select current/candidate models and task, then Compare. See benchmark quality, first-token latency, energy, carbon, water and automatic WaterTrap warnings. Expand Company AI policy to save approved configurations, quality tolerance, latency and environmental priority. ReboundGuard is Simulate Higher Usage. How our data works explains provenance. Historical dates/output buckets stay in advanced Manager options.

**Employee — AI Model Advisor:** enter a task and click Analyze Prompt. Local rules estimate category, complexity and output length. Arithmetic/conversions recommend a tool without solving the operation. Other tasks receive the lowest-impact approved configuration satisfying known benchmark, latency and footprint requirements. See potential impact vs a matched company baseline, or NOT ENOUGH DATA / NO ELIGIBLE MODEL. Technical evidence is expandable. There are no execution controls or simulated answers.

## Scientific contract

The official CSV has 59,926 rows, 109 columns and 82 configurations. Cleaning produces 59,407 profiles: 519 duplicate keys averaged, five missing-footprint profiles kept unknown. Snapshots: 2025-09-10–2026-11-18. Compare on one snapshot/output bucket; fallback is at most seven days. Employees use automatic snapshots. Constraints are never relaxed to force a recommendation.

Quality benchmarks are proxies, not answer-success guarantees. Short/Medium/Long/Extra Long are dataset output assumptions (300/1000/1500/2000 tokens). Unknown is never zero. Standard deviations describe dispersion, not confidence intervals. Reductions are potential modeled inference differences, not measured consumption or realized financial savings.

## Architecture

```mermaid
flowchart LR
  M[Authenticated Manager] --> C[Comparison and company policy]
  E[Authenticated Employee] --> A[Local classification]
  A --> T[Non-LLM tool recommendation]
  A --> F[Approved configuration filter]
  CSV[Official CSV] --> P[Clean scientific profiles]
  P --> C
  P --> F
  C --> DB[(Tenant-scoped SQLite policy)]
  DB --> F
  F --> R[Quality + latency + complete footprints]
  R --> O[Lowest environmental priority]
  O --> I[Advice and potential impact vs matched baseline]
```

FastAPI serves the existing HTML/CSS/JavaScript app. Stored sessions determine role/company. Passwords use salted scrypt; opaque session tokens are stored hashed and expire after eight hours. HttpOnly/SameSite cookies, CSRF and origin checks remain enforced. Advice records exclude raw prompts and task answers. No provider adapter, answer cache, gateway, RAG or chat generation is included.

## Verify and present

```powershell
python -m pytest -q
python -m ruff check src tests scripts eval
python eval/run_eval.py
python scripts/check_repository.py
python -m playwright install chromium
python scripts/record_demo.py
```

The recorder requires Windows French Microsoft Hortense Desktop and uses a temporary company, actual browser pixels and synthetic French narration. It does not change your policy.

- [HTML pitch](presentation/EcoMind_Pitch_FR.html), [PDF backup](presentation/EcoMind_Pitch_FR.pdf): 5:15 presentation + 1:15 demo + 0:30 conclusion = 7:00. Open HTML locally; Start runs the timed presentation.
- [Real French demo](demo/EcoMind_Demo_FR.mp4), [narration](demo/NARRATION_FR.md), [pitch script](presentation/PITCH_FR.md).
- [Evaluation](eval/results.md), [methodology](docs/ENVIRONMENTAL_METHODOLOGY.md), [verification](docs/VERIFICATION.md), [submission gates](SUBMISSION_CHECKLIST.md).

Development branch: `feature/ecomind-final`. [MIT license](LICENSE) covers code; dataset rights are separate. [Locked dependencies](requirements-lock.txt), [sources](EXTERNAL_SOURCES.md).
