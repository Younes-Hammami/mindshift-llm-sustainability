# Current verification record

Verified December 6, 2026 on Windows / Python 3.11. This record covers the simplified two-page interface. Details of the changes and removed complexity are in SIMPLIFIED_UX.md.

| Check | Actual result |
|---|---|
| Full Python suite | **36 passed** in 15.41 seconds on this revision |
| Manager / policy / Employee / impact | Real browser journey passed; saved approvals and thresholds govern the next Employee request |
| Security | Manager/Employee authentication, tenant isolation, CSRF, protected APIs/pages, logout and session-expiry tests pass; Employee direct Manager access returns 403 |
| Simplified policy | Three visible settings; tests confirm hidden scientific constraints and live authorization are preserved, unknown configs and injected company/live fields are rejected, and other tenants are unchanged |
| Scientific decisions | Recommended, Not Recommended and Not Enough Data verified in the actual UI; internal statuses retained |
| Trade-offs / higher usage | Water increase appears automatically; expandable simulator reproduces the approximately 3.34× break-even |
| Employee answer integrity | LOCAL answer 1000, repeat CACHE, repeated LLM SIMULATION stays uncached and produces a decision instead of a fabricated answer; empty approvals block model calls |
| Browser / recording | PASS, 29.8-second walkthrough, zero JavaScript page errors, no real provider calls; saved WebM and actual screenshots |
| Responsive layout | Actual authenticated Manager and Employee pages at 390 × 844 have no horizontal overflow; screenshots inspected alongside desktop pages |
| Formatting / syntax | Ruff lint and format checks pass; JavaScript syntax checks and Prettier 3.6.2 formatting checks pass |
| Evaluation | Recomputed JSON equals the previous revision exactly; no changes to core scientific modules or source data |

The genuine CSV has 59,926 rows and 109 columns; preparation produces 59,407 profiles after collapsing 519 duplicate keys and retains five missing-footprint rows as unknown. Provenance is in dataset_provenance.json. Earlier clean-environment verification regenerated these profiles, initialized accounts, launched the application and passed the then-existing 33 tests. This revision adds no dependency; the current full suite has 36 tests.

Evaluation remains 30 prompts: 5 LOCAL, 1 CACHE, 22 LLM/SIMULATION, 2 BLOCKED and zero actual provider calls. On 28 served paired requests, energy is 47.408 vs 596.719 Wh, carbon 16.119 vs 202.884 gCO2e and water 218.924 vs 2755.561 mL (92.06% lower estimated inference impact). Six deterministic expected answers pass. Mean benchmark gap is -15.93 points, worst -27.00; actual LLM task success is unmeasured.

Only modelled inference is compared; local/cache processing remains unknown, blocked requests earn no savings and live infrastructure is unattributable. The 16-slide presentation from the initial delivery remains available; the current demo sequence and actual interface are documented in DEMO_RECORDING.md and the updated video.

Software dependency consistency was checked in the initial fresh environment and remains pinned in requirements-lock.txt. Git exclusions cover local credentials, databases, raw/processed data, caches, virtual environments and Office temporary lock files. The user's open-presentation lock file is left untouched and excluded from delivery. See DELIVERY_REPORT.md for remote delivery and jury-access limitations.
