# Final verification — AI Model Advisor

Verified December 6, 2026, Windows / Python 3.11. This replaces prior execution-mode verification.

| Check | Actual result |
|---|---|
| Fresh Python environment | requirements-dev installed in a new venv without a provider SDK; pip check passes; freeze supplies requirements-lock.txt |
| Full automated suite | **42 passed**, one upstream Starlette/httpx deprecation warning; no failures |
| Code checks | Ruff lint and format pass; Node syntax checks pass for app.js/login.js |
| Zero execution | Network-blocked Advisor tests; repeats, arithmetic, conversion, text requests, legacy enable flags; no answers, execution state or cached answer |
| Policy and security | Approved configurations/families, environmental priority, quality/latency/unknown evidence, two-company isolation, direct-role denial, CSRF/origin/logout/session expiry, scrypt/hashes |
| Credential boundary | Canary provider key absent from HTML/static assets, advice, history, policy and analytics; no SDK/key UI/provider route |
| Scientific rules | Same-date/bucket, maximum seven-day fallback, automatic Employee date, unknown footprints/benchmarks, absolute quality floor, WaterTrap and rebound checks |
| Real browser journey | PASS: comparison Recommended/Not Recommended/Not Enough Data, WaterTrap, rebound, policy save, approved recommendation, calculator advice, missing data, direct-role denial; zero page errors |
| Responsive UI | Authenticated Manager/Employee 390×844, no horizontal overflow |
| French demo | Real browser pixels at 1440×1000; synthetic Hortense French narration. H.264/AAC MP4 **75.000 s**, audible nonzero audio (mean −21.2 dB, peak −2.1 dB); four scene frames visually inspected |
| Presentation | HTML has 9 slides; PDF has 9 pages at 960×540 pt. Every page rendered and visually inspected. Browser verifies 315+75+30=420 s and automatic transitions to demo/conclusion/end |
| Dataset | Official 59,926×109 CSV used; 59,407 cleaned profiles, 519 duplicate keys combined, five unknown-footprint profiles retained; provenance recorded |
| Repository audit | Tracked files and all reachable historical blobs scanned for excluded runtime files, known token formats and current local credential values; no matches. Heuristic audit, not a guarantee |
| GitHub visibility | **PUBLIC, verified anonymously**: unauthenticated repository and development-branch API requests return 200; raw README, HTML pitch, PDF and MP4 each return 200 |

Reproduce automated checks with README commands. The actual narrated recording and evidence are in demo/EcoMind_Demo_FR.mp4 and demo/verification.json. Recording uses isolated temporary accounts, not production credentials. No API generation check is relevant or attempted: the final product prohibits it.

## Advisor evaluation

Thirty synthetic development prompts: 22 recommendations, six non-LLM resource suggestions, two no-eligible-model decisions. Classification agreement 30/30 task and necessity labels; these are not independent held-out labels. All 22 recommendations satisfy the approved/eligible/minimum-priority-impact checks. Zero LLM API calls.

Paired model scenarios only (22, same output/date): energy 47.408 vs 467.668 Wh; carbon 16.119 vs 159.007 gCO2e; water 218.924 vs 2159.625 mL, each about 89.86% lower. These are potential modeled differences, not consumed/avoided resources. Tool/refusal decisions earn no reduction credit. Mean benchmark gap −15.93 points, worst −27: permitted trade-off, not preserved answer quality. No answer-success evaluation is performed.

## Remaining limits

Jury access is verified on the public `feature/ecomind-final` branch. Organiser-authorised CSV is required for reproduction and is not redistributed. No platform submission or main-branch merge is claimed. Classifier generalization, real workload impact and actual answer quality are unvalidated. Earlier PPTX remains local and is excluded; current HTML/PDF and narrated MP4 are the submission versions.
