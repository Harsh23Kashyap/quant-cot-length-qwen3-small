# Substance

## What an expert learns

At Qwen3-0.6B under model-card sampling, weight-only RTN-INT4 (group size 128) lengthens the chain of thought on 55 of 61 non-tied GSM8K problems, and CTIR stays at +69.5% on the 37 of 68 problems where neither span hit the cap, so the inflation is spread across problems rather than carried by a few runaway spans.

## Strongest objection

RTN-INT4 also cuts accuracy from 54 to 34 of 68, so the longer chains may simply be what a weaker model does on problems it cannot solve, not a quantization effect on reasoning length as such; this study does not condition on correctness, and it uses sampling instead of the paper's greedy decoding and a 0.6B model instead of 4B, so it cannot say how much of the paper's +35.9% at 4B shares this cause.

## Auditor verdict

Accept. All 15 claims in claims.json trace to their evidence files; the 13 measured or frozen claims match results/runs/extension/summary.json, results/extension-validation.json (34 of 34 checks) and results/rerun.json (136 of 136 rows identical), and the 2 unrun claims (C11, C15) are labelled unrun on the site. The strongest objection above (accuracy drop 54 to 34 of 68 confounds length) is stated on the site under Limits.
