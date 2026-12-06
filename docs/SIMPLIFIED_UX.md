# Simplified interface: implementation and verification

This document records UI revision `4f39b90`. Current live integration, automatic snapshots and compact Employee API are documented in [LIVE_INTEGRATION.md](LIVE_INTEGRATION.md); current validation is in VERIFICATION.md.


EcoMind keeps the existing FastAPI application, authentication, SQLite storage, dataset pipeline and Python decision engine. The obsolete Streamlit entry point remains retired because restoring its public role-switcher would remove authorization. This revision edits the working interface in place.

## Complexity removed

| Previous interface | Simplified behavior |
|---|---|
| Six Manager menu destinations, starting with a dashboard | One main AI Model Comparison page, starting directly with three choices and Compare |
| Separate comparison and environmental trade-off pages with repeated forms | Automatic trade-off warnings in the comparison result |
| Standalone simulator repeating model/date/length selectors | Expandable Simulate Higher Usage reuses the comparison above |
| Multiple approval/family lists, per-difficulty gaps and other technical policy inputs | Searchable configuration checkboxes, one quality tolerance and one response-time limit |
| Three Employee destinations duplicating reports/history | One Smart AI Assistant with the current result and compact Environmental Impact below |
| Four KPI cards, classification confidence, difficulty, candidate debug tables and large footprint tables | Actual answer or explicit decision label, then three resource values with reference values |
| PASS / FAIL / INSUFFICIENT DATA | Recommended / Not Recommended / Not Enough Data; internal statuses unchanged |
| Detailed date/length controls always visible | Comparison details expand on demand; actual date and output length remain visible in results |

## Scientific and authorization boundary

Only `web.py` changes at the Python application boundary: a protected `PUT /api/manager/policy/simple` accepts the three settings and Employee responses include the exact reference model/output budget used for that request. `data.py`, `greenproof.py`, `router.py`, `classifier.py`, `local_tools.py`, `llm.py`, `policy.py` and `storage.py` are unchanged in this revision.

The simple endpoint derives family approval from configurations explicitly checked by the authenticated Manager. Its single tolerance applies to comparison quality and every routing difficulty. Existing unequal limits stay intact until saved. Baseline, absolute task floors, historical fallback limits, optimization priority, trade-off blocking, cache TTL and live authorization are preserved. Session-derived tenant/role, CSRF, password hashing and authorization dependencies are retained. Policy saves still invalidate company caches. No company ID or live-mode change is accepted by the simple endpoint.

Recommendations are cleared when comparison inputs or company settings change. An older response cannot overwrite a newer comparison, and an old simulation cannot populate a different comparison. Unknown snapshot dates display Unavailable rather than implying the latest date. Missing values remain unknown. The data explanation shows the actual snapshot, output bucket, relevant task benchmarks and a five-stage visual flow; raw dataset columns are never dumped into the interface.

Only LOCAL, valid CACHE and genuine LIVE executions render a Your answer block. SIMULATION renders a Routing decision and never fabricates prose. Blocked/error requests show no saving claim. Environmental values retain the original modelled-inference scope; local/cache resource use is unknown and live infrastructure is unattributable. History/analytics and advanced policy APIs remain available, protected, outside the minimal demo UI.

## Checks actually run

- **36 Python tests passed**, including three new suites for simple-policy authorization/validation, preserving scientific/live safeguards across tenants, and Manager policy → Employee routing → reference/impact → cache invalidation.
- Actual Chromium walkthrough **PASS**, 29.8 seconds of recorded interaction and zero JavaScript page errors. Tests Manager recommendations, missing output data, automatic water warning, break-even simulation, dataset flow, policy saving, Employee LOCAL/CACHE/repeated SIMULATION, direct-page 403 and empty-approval refusal.
- Desktop Manager, Employee and data-flow screenshots visually inspected. Authenticated Manager/Employee mobile pages checked at 390 × 844 with no horizontal overflow; login also captured.
- Ruff lint and formatting **PASS**; JavaScript syntax **PASS**; Prettier 3.6.2 formatting **PASS**.
- Re-ran `eval/run_eval.py` against the actual processed official dataset: JSON totals match the previous Git revision exactly. No new dataset or changed scientific calculation. The evaluation remains 30 prompts, 28 served, 22 simulated model decisions, no actual provider calls, 92.06% estimated inference reduction and mean benchmark gap -15.93 points.

The recorded interaction is deliberately shorter than a narrated pitch. DEMO_RECORDING.md provides a 2:45 explanation sequence. Recording uses an isolated temporary company and synthetic credentials; it does not change real company policy. No real provider request or preserved LLM answer-quality claim is made.
