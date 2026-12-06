# MindShift 3.0 — official eight preselection gates

Checked against the supplied English challenge brief, section 5, printed page 5 (PDF page 6). Team: **Yasmine Affes · Younes Hammami**. This is an evidence checklist, not a claim of acceptance or portal submission.

| # | Official criterion | Status | Evidence / remaining action |
|---|---|---|---|
| 1 | GitHub repository exists and jury can access it | VERIFIED | Public repository and feature/ecomind-final branch verified without authentication (HTTP 200); README, final HTML/PDF and MP4 also return anonymous 200 |
| 2 | README describes project and reproduction | READY | README.md: setup, accounts, data, final two-role workflow, architecture, checks and deliverables |
| 3 | Dependencies and licence included | READY | requirements.txt, dev list, clean-environment requirements-lock.txt, MIT LICENSE; separate organiser data rights disclosed |
| 4 | Prototype launches and works | VERIFIED | Fresh-environment 42 tests; real authenticated browser journey, policy-to-advice-to-impact, mobile layouts |
| 5 | Recorded demo provided | READY | demo/EcoMind_Demo_FR.mp4, real UI plus French synthetic narration, exactly 75.000 seconds; verification.json and reproducible recorder |
| 6 | Presentation materials provided | READY | presentation/EcoMind_Pitch_FR.html and .pdf, nine pages; French notes, 315+75+30=420-second automatic pitch verified |
| 7 | Fits environmental/quality/performance challenge | VERIFIED | GreenProof, WaterTrap, ReboundGuard; company-constrained lowest-impact Advisor, explicit quality trade-offs |
| 8 | Uses master_environmental_dataset.csv | VERIFIED | Actual official CSV preparation and comparisons/evaluation; hash/counts in docs/dataset_provenance.json. Raw and derived data excluded pending redistribution rights; organisers' copy needed to reproduce |

All eight criteria have implementation, material or access evidence. Jury-facing code and materials are on [feature/ecomind-final](https://github.com/Younes-Hammami/mindshift-llm-sustainability/tree/feature/ecomind-final). PR is a review surface, not a merge to main, official acceptance or a competition portal submission.

Final Employee workflow is recommendation-only: zero provider calls, no answer generation, no task execution, no answer cache or execution buttons. Six calculator/converter suggestions do not execute operations. Missing evidence/refusals never earn savings. Security and same-date/output scientific rules remain enforced.

See docs/VERIFICATION.md for actual checks, eval/results.md for the 30-prompt development evaluation, and DELIVERY_REPORT.md for remote status. No generated-answer quality, actual resource savings, commercial adoption or independent validation is claimed.
