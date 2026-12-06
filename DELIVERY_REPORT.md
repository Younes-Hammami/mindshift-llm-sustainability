# EcoMind Enterprise — final Advisor delivery

The existing authenticated FastAPI application now has AI Model Comparison for Manager and **AI Model Advisor** for Employee. The final correction supersedes all earlier chatbot/live-execution requests. Provider adapter/SDK, answer cache and deterministic task solver have been removed. No original prompt answer is produced. Existing accounts, policies and private historical tables are preserved; new advice history never reads the old execution records.

Manager retains scientific comparison, automatic WaterTrap warnings, expandable ReboundGuard/data explanation and simplified company policy. Employee locally classifies task/complexity/output, recommends a non-LLM resource or lowest-priority-impact approved eligible configuration, explains constraints and displays potential impact versus a matched baseline. Explicit unknown/no-eligible states never force recommendations.

## Verified evidence

- **42 automated tests pass** in a newly installed Python environment without a provider SDK; one upstream test-client deprecation warning. Dependency consistency, lint/format and JS syntax checks pass.
- Genuine authenticated browser journey, policy enforcement, Manager denial for Employee, missing evidence and mobile layout pass with no JavaScript errors.
- Official dataset: 59,926 rows ×109 columns →59,407 scientific profiles; unknowns retained. Same date/output and seven-day rules preserved.
- Development evaluation: 30 prompts, 22 model recommendations, six tool suggestions, two no-eligible cases; zero LLM calls. 22/22 recommendations approved/eligible/minimum priority impact. Synthetic shared-author labels, not independent validation.
- Potential energy scenario 47.408 vs 467.668 Wh on 22 paired recommendations (89.86% lower); mean benchmark proxy gap −15.93 points, worst −27. Neither realized savings nor preserved answer quality is claimed.
- Real French demo: demo/EcoMind_Demo_FR.mp4, **75.000 seconds**, actual app recording plus disclosed synthetic narration; no fabricated results.
- Final presentation: presentation/EcoMind_Pitch_FR.html and PDF backup, nine rendered/inspected pages; 5:15+1:15+0:30=7:00 automatic clock verified. Exact team: Yasmine Affes, Younes Hammami.
- Active documentation, architecture, evaluation, demo narration and pitch notes all describe advice only. Earlier silent walkthrough/deck are superseded; original user files remain untouched.

## GitHub and blockers

Authorized development branch: feature/ecomind-final. Review: https://github.com/Younes-Hammami/mindshift-llm-sustainability/pull/1 . Final commit/remote synchronization are reported after push in the delivery response; no main merge is performed.

Tracked files and reachable history passed heuristic secret/private-runtime-data checks, including comparison against current local credential values. Local .env, databases, raw/processed data, temporary files and older open PPTX remain excluded. This audit is not a guarantee of absence.

**Repository is PUBLIC, verified without authentication.** Repository and development-branch API requests return HTTP 200; raw README, final HTML/PDF and narrated MP4 also return anonymous 200. Use [feature/ecomind-final](https://github.com/Younes-Hammami/mindshift-llm-sustainability/tree/feature/ecomind-final) for the final code and materials. All eight official gates have evidence. No competition portal submission or jury acceptance is claimed. Reproduction requires the organiser-authorised CSV because redistribution rights were not supplied.

Further validation needs: independent/multilingual task set, sensitivity to policy tolerances and actual workload measurement. The prototype is a configuration advisor, not a deployed chat system.
