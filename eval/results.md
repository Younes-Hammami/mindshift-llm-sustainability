# Reproducible evaluation

Run `python eval/run_eval.py`. Policy is fixed to default v1 and live execution is disabled.

Development prompts are synthetic and supplied with the original prototype. Original route labels are retained, including labels invalidated by the security fixes (simulation cache and unsafe fallback). This is not a held-out quality study.

Total prompts: 30. Routes: {'LLM': 22, 'LOCAL': 5, 'BLOCKED': 2, 'CACHE': 1}. Actual API calls: 0. Simulated LLM decisions: 22.

Fixed baseline A: GPT-5 (high), Long for every request. Baseline B: same model at the routed output length, or the baseline budget for deterministic tasks. Dates: ['2026-11-18'].

| Metric | Paired served prompts | EcoMind | Baseline A | Saving vs A | Baseline B | Saving vs B |
|---|---:|---:|---:|---:|---:|---:|
| energy (Wh) | 28 | 47.408 | 596.719 | 92.06% | 595.537 | 92.04% |
| carbon (gCO2e) | 28 | 16.119 | 202.884 | 92.06% | 202.482 | 92.04% |
| water (mL) | 28 | 218.924 | 2755.561 | 92.06% | 2750.103 | 92.04% |

Benchmark proxy: mean gap -15.93 pts; worst -27.00 pts across 22 LLM decisions. This shows a quality trade-off, not preserved quality.
Actual deterministic answer success: 6/6 checked against explicit expected answers. No LLM answer task success was measured.
Agreement with original labels: routes 83.3%; task categories 100.0%. Labels and classifier share authorship; agreement is not independent validation.

All footprints are modelled LLM inference estimates. Blocked requests and missing or unattributable footprints earn no savings. Served-only comparisons do not establish equal service coverage: inspect the blocked count. Local/cache processing is excluded and unknown. Simulated decisions have no generated answer. Standard deviations are dispersion, not confidence intervals; aggregate uncertainty is not claimed.

|   id | route   | execution    | task            | config               | length   |   actual_llm_calls |   quality_gap_pts | local_task_success   |
|-----:|:--------|:-------------|:----------------|:---------------------|:---------|-------------------:|------------------:|:---------------------|
|    1 | LOCAL   | LOCAL        | arithmetic      | nan                  | nan      |                  0 |             nan   | True                 |
|    2 | LOCAL   | LOCAL        | arithmetic      | nan                  | nan      |                  0 |             nan   | True                 |
|    3 | LOCAL   | LOCAL        | arithmetic      | nan                  | nan      |                  0 |             nan   | True                 |
|    4 | LOCAL   | LOCAL        | unit_conversion | nan                  | nan      |                  0 |             nan   | True                 |
|    5 | LOCAL   | LOCAL        | unit_conversion | nan                  | nan      |                  0 |             nan   | True                 |
|    6 | LLM     | SIMULATION   | writing         | GPT-5 mini (minimal) | Short    |                  0 |             -27   |                      |
|    7 | LLM     | SIMULATION   | writing         | GPT-5 mini (minimal) | Medium   |                  0 |             -27   |                      |
|    8 | LLM     | SIMULATION   | writing         | GPT-5 mini (minimal) | Medium   |                  0 |             -27   |                      |
|    9 | LLM     | SIMULATION   | writing         | GPT-5 mini (minimal) | Short    |                  0 |             -27   |                      |
|   10 | LLM     | SIMULATION   | writing         | GPT-5 mini (minimal) | Medium   |                  0 |             -27   |                      |
|   11 | LLM     | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |                  0 |              -8.5 |                      |
|   12 | LLM     | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |                  0 |              -8.5 |                      |
|   13 | LLM     | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |                  0 |              -8.5 |                      |
|   14 | LLM     | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |                  0 |              -8.5 |                      |
|   15 | BLOCKED | NOT EXECUTED | coding          | nan                  | Medium   |                  0 |             nan   |                      |
|   16 | LLM     | SIMULATION   | coding          | GPT-5 mini (medium)  | Medium   |                  0 |              -9   |                      |
|   17 | LLM     | SIMULATION   | coding          | GPT-5 mini (medium)  | Medium   |                  0 |              -9   |                      |
|   18 | LLM     | SIMULATION   | coding          | GPT-5 mini (medium)  | Medium   |                  0 |              -9   |                      |
|   19 | LLM     | SIMULATION   | long_context    | GPT-5 mini (medium)  | Medium   |                  0 |             -10   |                      |
|   20 | LLM     | SIMULATION   | long_context    | GPT-5 mini (medium)  | Medium   |                  0 |             -10   |                      |
|   21 | LLM     | SIMULATION   | math            | GPT-5 mini (medium)  | Medium   |                  0 |              -9   |                      |
|   22 | LLM     | SIMULATION   | math            | GPT-5 mini (medium)  | Medium   |                  0 |              -9   |                      |
|   23 | LLM     | SIMULATION   | agentic         | GPT-5 mini (medium)  | Medium   |                  0 |              -9   |                      |
|   24 | LLM     | SIMULATION   | general         | GPT-5 mini (minimal) | Medium   |                  0 |             -24   |                      |
|   25 | LLM     | SIMULATION   | general         | GPT-5 mini (minimal) | Medium   |                  0 |             -24   |                      |
|   26 | LLM     | SIMULATION   | general         | GPT-5 mini (minimal) | Long     |                  0 |             -24   |                      |
|   27 | LLM     | SIMULATION   | writing         | GPT-5 mini (minimal) | Short    |                  0 |             -27   |                      |
|   28 | CACHE   | CACHE        | arithmetic      | nan                  | nan      |                  0 |             nan   | True                 |
|   29 | LLM     | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |                  0 |              -8.5 |                      |
|   30 | BLOCKED | NOT EXECUTED | general         | nan                  | Medium   |                  0 |             nan   |                      |
