# Environmental methodology

EcoMind addresses unnecessary and poorly governed LLM inference in business teams. Its target is the configuration decision, subject to task benchmark quality and first-answer-token latency constraints. The success metric is modelled inference resource use relative to an explicit fixed-model baseline, with service coverage, benchmark differences and answer-success coverage reported alongside savings.

## Dataset and preparation

The sole environmental/benchmark source is the organisers' `master_environmental_dataset.csv`. The validated input has 59,926 rows and 109 columns, 82 named configurations, and snapshots from 2025-09-10 through 2026-11-18. `scripts/prepare_data.py` writes 59,407 profiles after averaging 519 duplicate date/configuration/output-length records. Unlike the imported prototype, the final code retains the five rows with missing footprints as unknown. See `dataset_provenance.json` for the raw SHA256 and missing-value counts.

Benchmarks parse percent signs, comma separators and Unicode minus. `--`, empty and unparseable values remain missing. No imputation with zero. Numeric duplicate values are averaged; identity metadata uses the first nonmissing entry. Hardware, size and host describe the dataset's inferred deployment, not proof about an actual provider request. Duplicate dispersion values are averaged as descriptive input fields, without inventing a pooled uncertainty distribution.

Only Mean/Std Combined Energy (Wh), Combined Carbon (gCO2e), and Combined Water (Site & Source, mL) supply headline resource estimates. Time to first answer token provides the latency SLA. Median tokens/second is retained in preprocessing. Projection/equivalent columns are excluded. All scale simulations recompute totals from the per-query mean because supplied large-scale projection columns contain known inconsistencies.

## Comparability

Model comparisons always use the same output bucket and a common snapshot. Output tokens are Short=300, Medium=1000, Long=1500, Extra Long=2000, unrelated to prompt length. A requested snapshot can fall back to the nearest common date by at most seven days. The actual date and fallback gap appear in the comparison. No bucket substitution. Missing a common snapshot returns INSUFFICIENT DATA.

Routing chooses one nearest date with both the baseline and an approved configuration at the requested bucket. It evaluates every candidate at that date. A failed known constraint never causes a search for a more favorable older snapshot. Missing footprint or latency evidence makes a candidate ineligible. Quality is the mean of the task's listed benchmarks and is unknown if any required score is absent. Benchmarks are compared on the same date because benchmark scales and infrastructure assumptions can change with time.

The Manager sets approved families AND configurations, an absolute task score floor (optional), relative gaps by estimated difficulty, SLA and resource priority. The lowest-impact eligible configuration wins, with higher quality breaking ties. Reasoning effort and deployment variants are encoded in dataset configuration names. No eligible configuration means BLOCKED, no call, no attributed savings. Deterministic arithmetic/unit conversion runs without an LLM. Cache matches preserve case and internal whitespace, are private to the user and company, expire after 24 hours by default, and are invalidated by any policy save. Simulation placeholders and errors never enter the cache.

The simplified Manager form edits only approved configurations, quality tolerance and first-answer-token latency. A saved tolerance applies to `max_quality_drop` and all difficulty-specific routing gaps. Existing unequal gaps remain unchanged until the Manager saves. Model families are derived from explicitly approved configurations. All other policy fields, including absolute task quality floors and live authorization, are preserved. Presentation labels change to Recommended / Not Recommended / Not Enough Data; the original scientific result statuses and calculations are unchanged.

## Baselines and totals

Baseline A always uses GPT-5 (high), Long, without local execution/cache. Baseline B uses that same model at the selected output bucket, or the fixed Long budget for local/cache tasks. A company's saved policy may select another baseline; reproducible evaluation deliberately uses fixed default Policy v1 and live mode off.

For metric M, per-request difference = baseline mean - candidate mean; relative saving = difference / baseline mean. Totals sum only paired served requests with known values. Unknown is never converted to zero. LOCAL/CACHE add zero *new LLM inference* in this scope, while local/cache processing energy remains unknown and excluded. Blocked requests and live calls without attribution are excluded from paired savings. Report the coverage count to avoid implying equal service when two of 30 requests are refused. Simulation values describe hypothetical decisions, not consumed electricity, water or actual avoided provider calls.

The usage simulator holds per-query impact constant: baseline total=N0*M0, new total=N0*growth*M1, break-even volume=N0*M0/M1. It omits utilization, deployment capacity, workload mix and infrastructure scale effects. Environmental Trade-offs flags opposing changes in the known resource means, including lower carbon with higher water. Optional policy blocking prohibits any resource increase.

## Live execution and attribution

The company Manager authorizes live answers in the protected policy form. The server requires a local `OPENAI_API_KEY` and respects `ECOMIND_ENABLE_LIVE=false` as a global stop switch. No browser response contains the credential. Employee policy/catalog access is rejected; their result/history payloads contain only the selected result, compact impact values, actual observation date and inference-attempt count.

Exact dated GPT-5-family IDs and supported reasoning efforts are checked against the reviewed capability registry in `llm.py`, then account access is checked with the provider models endpoint before generation. Missing/retired endpoints can only fall through to another scientifically eligible approved configuration. No unrelated alias or newer model is substituted. If no compatible approved endpoint exists, execution remains SIMULATION. Validation/authentication/network/generation failures are sanitized API ERROR states; no fabricated answer or error cache is produced. Metadata access is not an LLM generation call and is not counted as one. The selected endpoint is rechecked immediately before generation.

See the [OpenAI GPT-5 family guide](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-5) for supported efforts and the [retrieve-model reference](https://developers.openai.com/api/reference/resources/models/methods/retrieve) for account-visible model validation. A model ID does not verify provider host, hardware, utilization or realized output length. LIVE footprints remain NOT ATTRIBUTABLE and savings are null. The adapter disables retries, uses a 30-second timeout and caps output plus reasoning tokens. No real provider key was available for delivery verification, so the optional actual-generation smoke check was skipped. LIVE and API ERROR paths were tested with explicit SDK mocks, including in the actual local browser/HTTP application.

## Automatic snapshots and Employee reference

Normal Manager comparisons and all Employee requests automatically use a defensible common snapshot within seven days of the newest dataset observation. An explicit historical date is only accepted by the Manager comparison endpoint; Employee requests cannot carry date, output-length or model controls. Company historical reference settings are not used to move ordinary Employee routing into the past. Existing data/quality/latency constraints and missing-value behavior remain unchanged.

The compact Employee report matches the baseline to the selected output bucket and exact observation date. LOCAL/CACHE references use the applicable inferred answer bucket or company default when no output bucket exists. Missing baseline data remains unknown; the app never falls back to another bucket/date for its savings calculation. Old history entries lacking reference-budget provenance do not receive a new matched-reference claim. Observation dates appear in small text, without exposing token budgets or profile/debug dumps. The separate fixed-policy evaluation retains Baseline A/B exactly as specified above; its totals are unchanged.

## Quality and uncertainty limits

Standard deviations describe dataset model dispersion, not confidence intervals. Correlation across configurations/requests is unknown; totals have no claimed aggregate confidence interval. Manager thresholds constrain benchmark proxies, which cannot establish individual task success. The synthetic development prompts and original labels share authorship with the rules. They are not an independent held-out benchmark.

The reproduced run checks six deterministic answers against explicit expected values (6/6). No generated LLM answers are evaluated. Mean benchmark gap is -15.93 points and worst gap -27 points on 22 simulated LLM decisions. This demonstrates a policy-permitted trade-off and cannot support a claim that real answer quality is preserved. A representative independent task set, actual authorized provider responses and a blinded task rubric remain necessary for that claim.
