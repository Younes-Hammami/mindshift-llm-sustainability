# Live integration and automatic snapshots

The existing application is extended in place. Dataset preparation, missing values, task benchmarks, comparison formulas and seven-day common-date rules are retained.

## Current behavior

| Route/state | Behavior | Verified evidence |
|---|---|---|
| LOCAL | Genuine deterministic answer, no provider access or key needed | Calculation tests and real recorded browser journey |
| CACHE | Only a genuine valid LOCAL/LIVE answer; policy changes invalidate it; works without key | Router/API/browser tests |
| SIMULATION | Explicit routing decision, no fabricated answer and zero generation attempts | No-key and unavailable-approved-model tests; recorded UI |
| LIVE | Exact approved dated model/effort, runtime account-access validation, genuine response text | Explicit SDK mocks through router/API and real local browser/HTTP app; not a paid provider test |
| API ERROR | Sanitized failure, no answer fabricated, no cache or footprint, accurate attempted-generation count | Metadata failures, generation failures and rejected unsafe responses; browser UI label checked |

## Server administrator setup

In the existing local `.env`, set `OPENAI_API_KEY` to your credential and `ECOMIND_ENABLE_LIVE=true`, preserving all account/database settings. Restart the app. The Manager then opens Company AI policy, checks **Allow live AI answers**, and saves. Only the Manager can change this permission. The same policy form still controls approved configurations, quality tolerance and response-time limit. Server readiness is exposed only as a non-secret message to the Manager. No Employee API-key field exists.

The optional operator switch defaults to permitted when absent; an explicit false/invalid value disables provider execution. A key alone never authorizes company calls. Existing local `.env` has not been changed by this delivery. A manual verified mapping file is no longer required.

The capability registry contains only reviewed GPT-5 dated IDs and minimal/low/medium/high efforts. The [GPT-5 guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5) documents those settings. Before generation the adapter uses [GET model](https://developers.openai.com/api/reference/resources/models/methods/retrieve) to verify the exact ID is accessible and not retired. The returned response must match that ID. Unknown aliases, unrelated models and unsupported efforts are rejected. These legacy dataset models may no longer be available to a particular account; the [model documentation](https://developers.openai.com/api/docs/models/gpt-5-mini) labels GPT-5 mini deprecated. Availability is therefore checked at runtime rather than assumed.

A successful call makes one generation attempt; retries are disabled, with a timeout and completion-token limit. Failed metadata checks count zero generation attempts. A failed actual generation counts one. Metadata reads do not run the classifier or generate tokens. Raw SDK exceptions and credentials never appear in user responses. An unsafe response echoing the server key is rejected before storage/display.

## Environmental validity

A matching API ID does not prove matching host/hardware/utilization or realized output length, so LIVE estimates and savings remain null. No unrelated model inherits dataset environmental values. SIMULATION uses a labelled hypothetical dataset estimate. LOCAL/CACHE has zero new LLM inference but unknown local processing.

The Employee report now uses the baseline at exactly the selected answer length and common snapshot. It shows three environmental values, reference values and estimated energy difference. A small observation-date note is shown under the estimates; no token-budget/date/configuration controls or candidate dumps are exposed. The policy and catalog APIs are Manager-only. Employees cannot override the automatic snapshot through request fields.

Manager comparison defaults to automatic snapshot selection; only its expandable Advanced comparison options accept a historical observation date. Both models must share date/output bucket and the fallback is at most seven days. Missing evidence still gives Not Enough Data. The separate A/B evaluation's fixed policy and results remain unchanged.

## Actual verification

- **46 tests passed**, including LOCAL, valid CACHE, no-key SIMULATION, unavailable endpoints, mocked LIVE, API ERROR, Manager live authorization, company isolation and matched-output/snapshot reporting.
- A real local HTTP/browser test with an explicitly fake provider verifies Manager enable → Employee LIVE answer → API ERROR, no Employee scientific controls, no exposed credential and no unrelated live footprint. This is not represented as a real provider call or included in the real demonstration recording.
- The genuine demo recording covers LOCAL/CACHE/SIMULATION and policy enforcement, with zero JavaScript errors; updated recorded interaction 35.3 seconds.
- `python scripts/check_live.py` returned **SKIPPED** because no API key exists in the local environment or `.env`. **Zero real generation attempts** were made. Run it only when you intend an authorized real test; with valid settings it can issue one genuine generation request.
- Lint, formatting, syntax and tracked-file checks are recorded in VERIFICATION.md. Core scientific evaluation JSON was regenerated and equals the previous revision.
