# Environmental methodology — final Advisor

The sole benchmark/environmental source is the organisers' CSV: 59,926 × 109 observations, 82 configurations, 2025-09-10 to 2026-11-18. Cleaning averages 519 duplicate date/configuration/output-bucket keys into 59,407 profiles. Five missing-footprint profiles remain unknown. Percent signs, thousands separators and Unicode minus are normalized; blanks, `--` and invalid values remain missing. Identity metadata uses first nonmissing values. Duplicate standard deviations are descriptive means, not pooled uncertainty. Hash/counts: dataset_provenance.json.

## Comparison rules

Use Mean/Std Combined Energy (Wh), Combined Carbon (gCO2e), Combined Water (Site & Source, mL), and first-answer-token latency. Projection/equivalent columns are excluded because supplied large-scale totals contain inconsistencies. Both configurations always use one snapshot and output bucket: Short 300, Medium 1000, Long 1500, Extra Long 2000 output tokens. These are assumptions, not generated lengths. Nearest common snapshot fallback is at most seven days, with no bucket substitution.

Normal target is the newest observation; historical comparison is Manager-only. Advisor chooses the nearest date with baseline and an approved configuration, then evaluates all candidates on that date. No older easier pass is sought after a failed constraint. Same-date benchmarks avoid comparing changing intelligence scales/infrastructure assumptions.

## Advisor selection

Local expression/keyword rules estimate task, complexity and output. Rules are primarily English with selected French short-writing patterns; ambiguous/multilingual/adversarial prompts are a limitation. Arithmetic or supported conversions recommend a tool without computing a result. No LLM, classifier model, provider endpoint, solver or answer cache runs.

Other tasks require an approved configuration AND family, every required task benchmark, known finite latency and all three finite nonnegative footprints. Quality is the mean of required task benchmarks, constrained by max(baseline score − difficulty gap, optional absolute floor); latency must satisfy company limit. Among eligible configurations choose minimum energy/carbon/water priority, tie-breaking on higher quality. Optional trade-off blocking rejects resource increases. Missing evidence yields NOT ENOUGH DATA; known constraints excluding all candidates yield NO ELIGIBLE MODEL. Neither earns reduction credit.

The simple policy saves approvals, one tolerance, latency and priority. Saving applies tolerance to comparison drop and all difficulty gaps; previous unequal gaps survive until save. Absolute floors, trade-off blocking and baseline are preserved. Old live/cache flags are discarded on read and rejected on write.

## Potential impact

Baseline is the company model at the SAME output bucket and EXACT date as the recommendation. Difference = baseline mean − candidate mean. Potential percent reduction = 100 × difference / baseline when the positive denominator is known. Negative difference means increase. Unknown stays unknown. Tool processing is unknown; no zero-total-impact or realized-savings claim is made.

Evaluation totals pair only valid model recommendations, excluding tools and refusals. Report coverage alongside all decisions. Standard deviations describe dispersion, not confidence intervals; aggregate uncertainty is not claimed. No task answers are evaluated.

WaterTrap flags opposing resource changes. ReboundGuard holds per-query means constant: original=N0×M0; future=N0×growth×M1; break-even growth=M0/M1. Context inputs, classifier/tool compute, utilization, infrastructure capacity and scale effects are excluded.

## Limits

Thirty synthetic development prompts share authorship with labels/rules. Agreement is regression evidence, not independent validation. Across 22 recommendations the mean benchmark gap is −15.93 points; worst −27, allowed by default difficulty tolerances. This is a quality trade-off, not preserved answer quality. Representative independent labels, multilingual evaluation and real workload measurements are future validation needs. The final application only recommends.
