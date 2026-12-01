# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are package-relative; `#/` paths are JSON fields.

## C1

On 68 GSM8K test problems, RTN-INT4 Qwen3-0.6B wrote a longer chain of thought than BF16 on 55 of 61 non-tied problems (0.90) and a shorter one on 6 (exact sign test p = 5.4e-11).

- Label: actual local execution
- Evidence: `results/runs/extension/summary.json#/rtn_longer`, `results/runs/extension/summary.json#/rtn_shorter`, `results/runs/extension/summary.json#/ties`, `results/runs/extension/summary.json#/sign_test_p`, `results/runs/extension/summary.json#/n`
- Display values: 68, 55, 61, 0.90, 6, 5.4e-11

## C2

The sealed target was a share of at least 0.70 with p below 0.05, and 61 non-tied pairs clears the pre-stated floor of 54.

- Label: locally frozen
- Evidence: `PROTOCOL.md`, `results/freeze.json`, `results/runs/extension/summary.json#/rtn_longer`
- Display values: 0.70, 0.05, 61, 54

## C3

BF16 averaged 1,522.8 CoT tokens per problem and RTN-INT4 averaged 2,670.0, a CTIR of +75.3% (bootstrap 95% interval 51.4% to 106.7%).

- Label: actual local execution
- Evidence: `results/runs/extension/summary.json#/mean_cot_bf16`, `results/runs/extension/summary.json#/mean_cot_rtn4`, `results/runs/extension/summary.json#/ctir_pct`, `results/runs/extension/summary.json#/ctir_pct_ci95`
- Display values: 1,522.8, 2,670.0, +75.3%, 95%, 51.4%, 106.7%

## C4

The paired median difference was 869.5 tokens (95% interval 388.5 to 1,352.0).

- Label: actual local execution
- Evidence: `results/runs/extension/summary.json#/median_paired_diff`, `results/runs/extension/summary.json#/median_paired_diff_ci95`
- Display values: 869.5, 95%, 388.5, 1,352.0

## C5

Over the 37 of 68 problems where both configurations closed their reasoning span, CTIR is +69.5%, which the protocol reads as a broad shift rather than a runaway tail.

- Label: actual local execution
- Evidence: `results/runs/extension/summary.json#/ctir_pct_both_closed`, `results/runs/extension/summary.json#/n_both_closed`
- Display values: 37, 68, +69.5%

## C6

BF16 hit the 4,096-token cap on 8 of 68 problems and RTN-INT4 on 30 of 68; 23 problems capped only under RTN-INT4 and 1 only under BF16 (exact McNemar p = 3.0e-6).

- Label: actual local execution
- Evidence: `results/runs/extension/summary.json#/capped_bf16`, `results/runs/extension/summary.json#/capped_rtn4`, `results/runs/extension/summary.json#/capped_only_rtn4`, `results/runs/extension/summary.json#/capped_only_bf16`, `results/runs/extension/summary.json#/mcnemar_exact_p`
- Display values: 4,096, 8, 68, 30, 23, 1, 3.0e-6

## C7

Accuracy was 54 of 68 for BF16 and 34 of 68 for RTN-INT4.

- Label: actual local execution
- Evidence: `results/runs/extension/summary.json#/acc_bf16`, `results/runs/extension/summary.json#/acc_rtn4`
- Display values: 54, 68, 34

## C8

Wilcoxon signed-rank p = 7.6e-10.

- Label: actual local execution
- Evidence: `results/runs/extension/summary.json#/wilcoxon_p`
- Display values: 7.6e-10

## C9

A separately written validator recomputed every count from the stored token ids and got the same result: 34 of 34 checks pass and 7 of 7 planted corruptions are rejected.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`
- Display values: 34, 7

## C10

A clean rerun reproduced the same counts (55 longer, 6 shorter, 7 ties) and 136 of 136 output rows token for token.

- Label: clean rerun
- Evidence: `results/rerun.json#/sign_counts`, `results/rerun.json#/matched`, `results/rerun.json#/differences`
- Display values: 55, 6, 7, 136

## C11

The source paper reports Qwen3-4B on GSM8K at 1,139 CoT tokens in BF16 and 1,548 under INT4 RTN, a 35.9% increase (Table 2); this study did not reproduce the 4B result.

- Label: unrun
- Evidence: `SOURCES.md`, `SELECTION.md`
- Display values: 4, 1,139, 1,548, 35.9%, 2

## C12

Greedy decoding failed the sanity check on the 10-row development slice: BF16 hit the cap on 5 of 10 rows and got 4 of 10 right, so the design switched to the model card's sampling settings (temperature 0.6, top-p 0.95, top-k 20) before the seal.

- Label: actual local execution
- Evidence: `results/dev/dev-summary.json`, `BASELINE_FIDELITY.md`, `PROTOCOL.md`
- Display values: 10, 5, 4, 0.6, 0.95, 20

## C13

All 7 ties are problems where both configurations hit the cap.

- Label: actual local execution
- Evidence: `results/runs/extension/bf16.jsonl`, `results/runs/extension/rtn4.jsonl`, `results/runs/extension/summary.json#/ties`
- Display values: 7

## C14

This study used one 0.6B model, 68 of GSM8K's 1,319 test problems, one seed per problem, RTN-INT4 at group size 128 only, and a 4,096-token cap.

- Label: locally frozen
- Evidence: `PROTOCOL.md`
- Display values: 0.6B, 68, 1,319, 128, 4,096

## C15

Greedy decoding on the cohort, Qwen3-4B, all 1,319 test problems, calibrated quantizers and other group sizes are unrun.

- Label: unrun
- Evidence: `PROTOCOL.md`
- Display values: 4, 1,319

