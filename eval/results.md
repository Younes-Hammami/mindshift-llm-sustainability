# AI Model Advisor evaluation

Reproduce: `python eval/run_eval.py`.

Thirty synthetic development prompts; labels and classifier share authorship. This is a regression demonstration, not independent validation or a generated-answer quality study. Repeated prompts are analyzed again; there is no answer cache.

Task classification: 100%; LLM-necessity classification: 100%.
Statuses: {'RECOMMENDED': 22, 'NO_LLM_NEEDED': 6, 'NO_ELIGIBLE_MODEL': 2}. Approved, eligible, lowest-impact recommendations: 22/22. LLM API calls: 0.

Validity checks reuse the scientific engine; independent invariant and authorization tests complement these checks. Fixed default policy v1: difficulty gaps 30/15/5 points, first-token latency at most 30 seconds, energy priority.

Potential modeled inference impact, only across valid recommendations paired with GPT-5 (high) at the SAME output length and snapshot. Tool suggestions and refusals earn no reduction credit.

| Metric | Paired recommendations | Recommended scenario | Baseline scenario | Potential reduction |
|---|---:|---:|---:|---:|---:|
| energy (Wh) | 22 | 47.408 | 467.668 | 89.86% |
| carbon (gCO2e) | 22 | 16.119 | 159.007 | 89.86% |
| water (mL) | 22 | 218.924 | 2159.625 | 89.86% |

Task-benchmark proxy gap: mean -15.93 points; worst -27.00. A tolerated drop is a trade-off, not a guarantee of response quality.

No answer or deterministic operation is executed. These are potential modeled differences, not measured consumption, realized savings, financial savings or task success. Classifier compute, suggested-tool processing, input context and infrastructure scaling are excluded. Dataset standard deviations describe dispersion; aggregate uncertainty is not claimed.

|   id | task            | status            | configuration        | length   |   quality_gap_pts |
|-----:|:----------------|:------------------|:---------------------|:---------|------------------:|
|    1 | arithmetic      | NO_LLM_NEEDED     | nan                  | nan      |             nan   |
|    2 | arithmetic      | NO_LLM_NEEDED     | nan                  | nan      |             nan   |
|    3 | arithmetic      | NO_LLM_NEEDED     | nan                  | nan      |             nan   |
|    4 | unit_conversion | NO_LLM_NEEDED     | nan                  | nan      |             nan   |
|    5 | unit_conversion | NO_LLM_NEEDED     | nan                  | nan      |             nan   |
|    6 | writing         | RECOMMENDED       | GPT-5 mini (minimal) | Short    |             -27   |
|    7 | writing         | RECOMMENDED       | GPT-5 mini (minimal) | Medium   |             -27   |
|    8 | writing         | RECOMMENDED       | GPT-5 mini (minimal) | Medium   |             -27   |
|    9 | writing         | RECOMMENDED       | GPT-5 mini (minimal) | Short    |             -27   |
|   10 | writing         | RECOMMENDED       | GPT-5 mini (minimal) | Medium   |             -27   |
|   11 | reasoning       | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -8.5 |
|   12 | reasoning       | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -8.5 |
|   13 | reasoning       | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -8.5 |
|   14 | reasoning       | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -8.5 |
|   15 | coding          | NO_ELIGIBLE_MODEL | nan                  | Medium   |             nan   |
|   16 | coding          | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -9   |
|   17 | coding          | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -9   |
|   18 | coding          | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -9   |
|   19 | long_context    | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |             -10   |
|   20 | long_context    | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |             -10   |
|   21 | math            | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -9   |
|   22 | math            | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -9   |
|   23 | agentic         | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -9   |
|   24 | general         | RECOMMENDED       | GPT-5 mini (minimal) | Medium   |             -24   |
|   25 | general         | RECOMMENDED       | GPT-5 mini (minimal) | Medium   |             -24   |
|   26 | general         | RECOMMENDED       | GPT-5 mini (minimal) | Long     |             -24   |
|   27 | writing         | RECOMMENDED       | GPT-5 mini (minimal) | Short    |             -27   |
|   28 | arithmetic      | NO_LLM_NEEDED     | nan                  | nan      |             nan   |
|   29 | reasoning       | RECOMMENDED       | GPT-5 mini (medium)  | Medium   |              -8.5 |
|   30 | general         | NO_ELIGIBLE_MODEL | nan                  | Medium   |             nan   |
