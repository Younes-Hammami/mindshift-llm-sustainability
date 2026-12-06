# MindShift 3.0 submission checklist

Current interface: one AI Model Comparison page for Manager and one Smart AI Assistant page for Employee. Trade-off warnings, usage simulation, policy settings and data explanation are integrated. User-facing statuses are Recommended / Not Recommended / Not Enough Data; internal scientific statuses are preserved. Current verification: 46 tests and actual browser journey; see docs/SIMPLIFIED_UX.md.


Source of official requirements: supplied `Cahier_des_charges_MindShift3.0_GDSC_EN.pdf`, GDSC ENET'Com. Reviewed actual PDF sections 1-5 and Appendix A. Section 5 is PDF page 6 / printed page 5. The separate EcoMind product brief identifies itself as a team proposal, not the official challenge brief. Source hashes/disclosure are in EXTERNAL_SOURCES.md. Status reflects evidence, not an assumed jury decision.

## Official mandatory requirements

| Requirement and source | Status | Verified evidence | Remaining action |
|---|---|---|---|
| Concrete AI resource-consumption problem (section 2.1) | DONE | README; per-request governed business use case | None for prototype |
| Build on provided dataset (section 2.1, preselection 8) | DONE | `scripts/prepare_data.py`; `docs/dataset_provenance.json`; real CSV processed into 59,407 profiles | Jury obtains official CSV separately; no redistribution rights assumed |
| Better decisions or lower estimated impact against a defined baseline (section 2.1) | DONE | Comparison PASS/FAIL/INSUFFICIENT tests; `eval/results.json`: 92.06% estimated inference reduction on 28 paired served prompts vs GPT-5 high Long | State service coverage and simulation scope when pitching |
| Necessary quality and performance (sections 1.2, 2.1) | PARTIAL | Enforced benchmark floors/gaps and latency; 6/6 deterministic answer checks | Independent actual LLM answer-success evidence is missing; mean benchmark gap is -15.93 pts. Do not claim preserved answer quality |
| Justified target/success metric/baseline (section 2.3) | DONE | `docs/ENVIRONMENTAL_METHODOLOGY.md`; fixed-model A/B baselines and coverage | None |
| Working prototype (section 4, preselection 4) | DONE | Authenticated real-browser journey, test suite, screenshots/video | Dataset placement/setup required in new environments |
| GitHub exists and jury can access it (preselection 1) | PARTIAL | Repository exists; authenticated collaborator has WRITE access | Repository is private. Owner must grant jury access or choose public visibility; verify as jury before submitting |
| README with description and reproduction/run instructions (section 4, preselection 2) | DONE | `README.md`; clean-environment verification in `docs/VERIFICATION.md` | None |
| Dependencies and licence (section 4, preselection 3) | DONE | `requirements.txt`, development/lock files, MIT `LICENSE` | Dataset licence remains separate |
| Recorded demonstration provided (preselection 5) | DONE | `docs/demo/ecomind-walkthrough.webm`, actual silent browser recording; `DEMO_RECORDING.md` | Upload/link recording in competition submission if a separate portal is used |
| Presentation: problem, target users, approach, architecture, results (section 4, preselection 6) | DONE | `docs/presentation/EcoMind_Enterprise_Final_FR.pptx`, 16 editable slides reusing supplied deck; inspected and validated | Team must submit the file/link in the competition channel; no portal submission claimed |
| External data disclosure (section 4) | DONE | `EXTERNAL_SOURCES.md`; no extra environmental dataset; synthetic evaluation disclosed | None |
| Fits environmental impact / quality / performance theme (preselection 7) | DONE | Governed router, multicriteria comparison, trade-offs and volume simulation | None |

## Additional implementation requirements from the user

| Requirement | Status | Evidence | Remaining action |
|---|---|---|---|
| Development branch and meaningful commits | DONE | `feature/ecomind-final`; Git history | See DELIVERY_REPORT.md for final hashes |
| Push and pull request without merging main | DONE | Remote `feature/ecomind-final`; [PR #1](https://github.com/Younes-Hammami/mindshift-llm-sustainability/pull/1) is open against main | Owner reviews and merges when ready |
| Preserve teammate work | DONE | Remote initially contained one README; ZIP imported on feature branch. No default-branch write | None |
| Secure email/password auth, sessions/logout, no public Manager registration | DONE | `storage.py`, `web.py`; role/session/CSRF/password tests | Prototype deploy hardening described in README |
| Tenant isolation and protected Manager APIs/direct pages | DONE | `tests/test_security.py`: two companies, direct-page 403, spoofed IDs, personal history | None |
| Persistent policies and immediate Employee enforcement | DONE | SQLite company policy; simple policy → Employee routing browser journey; cache invalidation | None |
| LOCAL / private valid CACHE / eligible LLM or explicit simulation | DONE | Routing and full-journey tests, actual browser recording | Live provider execution is optional and unverified |
| No forbidden fallback or simulation cache | DONE | BLOCKED path, empty-approval and repeat-simulation tests | None |
| Actual live adapter only when configured and authorized | DONE | Manager gate + server permission + key + reviewed capabilities and runtime endpoint access checks; mocked live adapter test | No live provider call made; no live quality claim |
| No unsupported footprint attribution to live calls | DONE | Live estimate is null and labelled NOT ATTRIBUTABLE | Full infrastructure attribution requires additional evidence |
| Preserve unknowns, same-date/bucket comparisons, fallback <=7 days, no projection columns | DONE | Data/selection tests and provenance; five missing-footprint rows retained | None |
| Company/employee analytics from real records | DONE | SQLite usage, role-scoped APIs; real-browser records | None |
| Responsive, consistent enterprise UI and plain feature names | DONE | Actual desktop/mobile captures; UI forms and accessible labels; original internal module names retained | None |
| Tests, evaluation and methodology | DONE | Reproducible suite/results and docs | Quality validation limit tracked above |
| No committed credentials/private data/caches/virtualenv | DONE | `.gitignore`, generated ephemeral test/demo credentials, staged-file scan in verification | Keep local .env/database private |

Judging criteria in section 6 (35 idea/usefulness, 40 technical execution, 25 pitch/presence) are scoring criteria, not additional fabricated preselection gates. Human stage presence, independent product demand and jury scoring are not claimed as completed by automated implementation.

Current integration verification is in docs/LIVE_INTEGRATION.md: automatic snapshots, same-output/date Employee baseline, Manager live toggle, server-only key and runtime available-model validation. Actual provider smoke test skipped for missing key; 46 automated tests include explicitly mocked LIVE and API ERROR browser flows.
