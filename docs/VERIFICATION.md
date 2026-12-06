# Current verification record: live integration and snapshots

Verified December 6, 2026 on Windows / Python 3.11. This record covers the simplified two-page interface. Current integration details are in LIVE_INTEGRATION.md; SIMPLIFIED_UX.md records the earlier UI simplification.

| Check | Actual result |
|---|---|
| Full Python suite | **46 passed**, including actual local HTTP/browser testing with a mocked provider |
| LOCAL / CACHE / SIMULATION | Tested separately without a provider key; genuine local result, compatible cache, repeated simulation not cached |
| LIVE / API ERROR | Explicit SDK mocks through adapter, routing, API and browser; endpoint validation precedes generation; errors are sanitized, uncacheable and have no attributed footprint |
| Real provider smoke check | **SKIPPED: no API key available**, zero genuine generation attempts; `scripts/check_live.py` |
| Manager control / role isolation | Protected Allow live AI answers setting; Employee policy/catalog/live-readiness access returns 403; company, CSRF, logout and session checks pass |
| Credential boundary | Canary key absent from browser HTML, static assets, API responses/history and raw provider errors; local .env remains excluded |
| Automatic snapshot | Default common observation within seven days; historical date accepted only by Manager comparison; Employee cannot submit or receive scientific control fields |
| Matched Employee reference | Selected output length and exact date match the baseline; actual savings recomputed without bucket/date substitution; live values remain unattributable |
| Recorded browser journey | PASS, 35.3 seconds, zero JavaScript page errors, LOCAL/CACHE/SIMULATION and policy enforcement; no paid LIVE response fabricated in video |
| Responsive layout | Actual authenticated Manager/Employee pages at 390 × 844 checked without horizontal overflow |
| Formatting / syntax | Ruff lint/format, JavaScript syntax and Prettier checks pass |
| Scientific evaluation | Regenerated results JSON matches the prior revision; A/B fixed-policy benchmark remains unchanged |

The genuine CSV has 59,926 rows and 109 columns; preparation produces 59,407 profiles after collapsing 519 duplicate keys and retains five missing-footprint rows as unknown. Provenance is in dataset_provenance.json. Earlier clean-environment verification regenerated these profiles, initialized accounts, launched the application and passed the then-existing 33 tests. This revision adds no dependency; the current full suite has 46 tests.

Evaluation remains 30 prompts: 5 LOCAL, 1 CACHE, 22 LLM/SIMULATION, 2 BLOCKED and zero actual provider calls. On 28 served paired requests, energy is 47.408 vs 596.719 Wh, carbon 16.119 vs 202.884 gCO2e and water 218.924 vs 2755.561 mL (92.06% lower estimated inference impact). Six deterministic expected answers pass. Mean benchmark gap is -15.93 points, worst -27.00; actual LLM task success is unmeasured.

Only modelled inference is compared; local/cache processing remains unknown, blocked requests earn no savings and live infrastructure is unattributable. The 16-slide presentation from the initial delivery remains available; the current demo sequence and actual interface are documented in DEMO_RECORDING.md and the updated video.

Software dependency consistency was checked in the initial fresh environment and remains pinned in requirements-lock.txt. Git exclusions cover local credentials, databases, raw/processed data, caches, virtual environments and Office temporary lock files. The user's open-presentation lock file is left untouched and excluded from delivery. See DELIVERY_REPORT.md for remote delivery and jury-access limitations.
