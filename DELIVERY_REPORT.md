# EcoMind Enterprise: simplified prototype delivery

The existing application now has one main page per authenticated role. It retains the original scientific modules, real dataset, SQLite records and server-side security. The current revision also adds automatic snapshot handling, a protected Manager live toggle and runtime endpoint validation. The current application uses FastAPI; the obsolete unauthenticated Streamlit entry point remains retired.

- Repository: https://github.com/Younes-Hammami/mindshift-llm-sustainability
- Development branch: `feature/ecomind-final`
- Existing pull request: https://github.com/Younes-Hammami/mindshift-llm-sustainability/pull/1
- Initial implementation/verification commits: `b8bf853`, `8ac2343`, `4d31232`. The UI simplification commit follows them; see the development branch Git log for its hash.
- Local application: http://127.0.0.1:8000. Credentials remain in ignored `.env`; no account or password was replaced during simplification.

| Requirement | Status | Evidence / remaining action |
|---|---|---|
| One Manager page | DONE | AI Model Comparison: three choices, Compare, five-row result and plain recommendation |
| Simple company policy | DONE | Approved configurations, one quality tolerance and response-time limit; authenticated endpoint preserves other constraints |
| Automatic trade-offs / optional higher usage | DONE | Warnings in result; expandable simulator reuses the comparison |
| One Employee page | DONE | Smart AI Assistant, genuine answer or labelled routing decision, compact Environmental Impact with reference values |
| Official dataset and scientific checks | DONE | Real 59,407-profile dataset, unknowns preserved, dates/output buckets aligned; scientific modules unchanged |
| Data explanation | DONE | Five-step visual flow in How our data works, actual date/length and relevant task benchmarks |
| Authentication and company isolation | DONE | Existing server checks retained; 46 passing tests include new policy authorization and isolation coverage |
| End-to-end demonstration | DONE | Actual Chromium Manager → policy → Employee → impact, no JavaScript page errors, under 180 seconds; recorded interaction 35.3 seconds |
| Documentation and demo instructions | DONE | README, DEMO_RECORDING.md, docs/SIMPLIFIED_UX.md, verification, actual desktop/mobile screenshots |
| Real LLM response quality | PARTIAL | Actual smoke check skipped because no server key is available; mocked LIVE/API ERROR browser paths pass; generated-answer quality remains unmeasured. SIMULATION is explicit |
| Jury access | PARTIAL | Repository remains private; owner must grant jury access or choose public visibility |
| Competition portal handoff | BLOCKED | Team supplies repository, presentation and video through the competition channel; no portal submission claimed |

## Run and verify

The workspace is already installed. Fresh setup, dataset placement and account creation commands are in README. The existing command remains:

```powershell
.\.venv\Scripts\python -m uvicorn src.ecomind.web:app --env-file .env --host 127.0.0.1 --port 8000
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python eval/run_eval.py
.\.venv\Scripts\python scripts/record_demo.py
```

Full suite: **46 passed**. Ruff, JavaScript syntax and Prettier checks pass. The browser recording covers recommendations, insufficient evidence, warnings, higher usage, policy updates, LOCAL/CACHE/SIMULATION, authorization refusal and empty-approval enforcement. Desktop and mobile screenshots are in docs/screenshots; the current recording is docs/demo/ecomind-walkthrough.webm. The existing 16-slide deck remains at docs/presentation/EcoMind_Enterprise_Final_FR.pptx; current UI/demo instructions take precedence over historical screenshots or narration.

## Scientific evaluation unchanged

Re-running the evaluation produces exactly the previous results JSON: 30 prompts, 5 LOCAL, 1 CACHE, 22 simulated LLM decisions, 2 BLOCKED, zero actual provider calls. On 28 paired served requests, estimated inference energy is 47.408 vs 596.719 Wh, carbon 16.119 vs 202.884 gCO2e and water 218.924 vs 2755.561 mL (92.06% reduction). Mean benchmark difference is -15.93 points; worst -27.00. Six deterministic answer checks pass. This does not establish preserved LLM answer quality.

Modelled footprints are not measurements. Local/cache processing remains unknown, blocked requests earn no savings, and live infrastructure cannot be attributed from an API model name. The synthetic development evaluation uses fixed default policy v1; saving the simplified policy changes the company settings, not the reproducible evaluation fixture.

Current live integration: see docs/LIVE_INTEGRATION.md. No manual endpoint mapping file is required. A server-only key, server permission and explicit Manager authorization enable live execution; account-visible dated model/effort compatibility is validated before any generation. Employees receive no scientific control fields, policy or catalog. Their environmental reference is matched by date and output length. Actual provider testing was SKIPPED (no key); mocked LIVE/API ERROR and all LOCAL/CACHE/SIMULATION cases are verified.
