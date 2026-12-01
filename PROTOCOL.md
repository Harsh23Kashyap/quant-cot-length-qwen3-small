# Protocol: CoT token inflation under RTN-INT4 at 0.6B

## Status at registration

UNRUN; locally frozen. Sealed 2026-12-01 with `python3 -m prt seal`; hashes in `results/freeze.json`. Only the development slice (GSM8K test rows 0 to 9) has been generated, under greedy decoding and under the sampling used here (`results/exposure-ledger.md`).

## Question

Does weight-only RTN-INT4 (group size 128) make Qwen3-0.6B write longer chains of thought on GSM8K than BF16, and if so, is the increase spread across most problems or carried by a few spans that run to the cap?

## Hypothesis

RTN-INT4 weight error makes the model re-check and restate intermediate work, so the extra tokens appear on most problems: on non-tied pairs, RTN-INT4 is longer more often than not, and CTIR stays above zero after removing rows where either configuration hit the cap. The rival is a runaway tail: CTIR above zero, but driven by rows that RTN-INT4 sends to the cap. This is not a claim about Qwen3-4B, about calibrated quantizers (GPTQ, AWQ, HQQ, ParoQuant) or about wall-clock cost.

## Data

- GSM8K test split, `openai/gsm8k` revision 740312ad, `main/test-00000-of-00001.parquet`, sha256 ee7b8da9...4e59 (full value in `environment/README.md`). MIT license.
- Model `Qwen/Qwen3-0.6B` revision c1899de2, `model.safetensors` sha256 f47f7117...874b. Apache-2.0.

## Evaluation cohort

GSM8K test rows 10 to 77 inclusive (68 rows), by file order, fixed by `cot_core.eval_indices(68)`. No exclusions. The development slice (rows 0 to 9) is disjoint and is never pooled with the cohort. 68 is the smallest cohort that clears the precision floor in the Analysis plan, given the development tie rate.

## Methods

- Runtime: mlx 0.32.5, mlx-lm 0.32.2, Python 3.13 (`environment/uv.lock`).
- Prompt: the question, a newline, then "Please reason step by step, and put your final answer within \boxed{}." in the Qwen3 chat template with thinking on.
- Decoding: temperature 0.6, top-p 0.95, top-k 20, min-p 0 (model card thinking-mode settings), `mx.random.seed(20261201 + row index)` before each row, max_new_tokens 4,096. The paper used greedy decoding; the development run showed greedy decoding loops on 5 of 10 BF16 rows at 0.6B (`BASELINE_FIDELITY.md`), so this is a stated departure.
- Quantization: `mlx.nn.quantize` on every Linear layer, 4 bits, group size 128, affine round-to-nearest, no calibration. Tied embedding and head stay BF16.
- Measured per row: CoT tokens (tokens before `</think>`, id 151668), whether the span closed, the last `\boxed{}` answer after `</think>`, exact match to the gold answer after `####`.
- Runner: `src/run_cot.py`, called through `src/receipt_run.py` by `scripts/run_extension.sh`; analysis `src/analyze.py`.

## Control

BF16 Qwen3-0.6B with identical prompt, decoding settings, seeds and cap. It is the paper's own reference and the strongest equally informed control: same weights before quantization, same inputs.

## Primary endpoint

Exact two-sided sign test on paired per-row differences (RTN-INT4 minus BF16 CoT tokens), over non-tied rows. Numerical target: the share of non-tied rows where RTN-INT4 is longer is at least 0.70, with sign-test p below 0.05.

## Analysis plan

- Independent unit: one GSM8K problem. No clustering (one row per problem, independent problems).
- Minimum detectable effect and sample size: P(RTN-INT4 longer | not tied) = 0.70 against 0.50, alpha 0.05 two-sided, power 0.80, exact binomial. The smallest number of non-tied pairs whose power stays at or above 0.80 for that count and the next 5 is 54 (`src/power.py`, `results/dev/power-sampled.json`). The sampled development slice had 2 ties in 10 rows, so 54 / 0.8 rounds up to 68 rows.
- Discordant-pair floor: fewer than 54 non-tied pairs on the cohort makes the primary result inconclusive.
- Equivalence margin for a tie: the paired median difference lies within plus or minus 5% of the BF16 mean CoT length and the bootstrap 95% interval of the median sits inside that band.
- Methods: sign test (scipy `binomtest`); bootstrap 95% intervals (10,000 resamples, seed 20261201) for the paired median and for CTIR; CTIR as the paper's ratio of means (Eq. 3).
- Mechanism check (one, pre-stated): CTIR over rows where both spans closed. Broad shift if the primary target is met and this CTIR is above 0%. Runaway tail if the overall CTIR is above 0% but either the primary target fails or this CTIR is at or below 0%.
- Inconclusive: below the discordant-pair floor, or BF16 closes fewer than 80% of spans (55 of 68), or BF16 gets fewer than half right (34 of 68). Below the floor the result is reported as inconclusive, never favourable.

## Secondary measures

Descriptive, no adjustment unless a test is named: CTIR over all rows with its interval; paired median difference with its interval; capped counts per configuration and the exact McNemar test on closure discordance, reported unadjusted as the only secondary test; accuracy per configuration; Wilcoxon signed-rank p. The greedy development run is reported descriptively only.

## Costs

From the sampled development run on this laptop: BF16 258 s and RTN-INT4 311 s for 10 rows. Scaled to 68 rows, about 29 min and 35 min, so about 65 min in total under `prt heavy`. No GPU, no paid service. Outputs under 50 MB.

## Rerun tolerance

mlx sampling with a fixed per-row seed should repeat on the same machine and versions. A clean rerun passes if the sign-test counts (longer, shorter, ties) match exactly; if they differ, CTIR within 2 percentage points and the primary verdict unchanged count as a pass, anything else is recorded as nondeterminism and the rerun is kept as a second run directory.

## Failure handling

A crash, timeout (7,200 s per configuration) or nonzero exit keeps the partial JSONL, the receipt and the log in `results/runs/extension/`. The runner refuses to overwrite outputs; a retry goes to a new directory with an `AMENDMENT-<n>.md` stating why. No row is dropped or regenerated selectively.

## Validation scope

A separate validator, written by a different agent without importing `src/`, recomputes CoT counts from the stored token ids, the answers, CTIR and the sign test from the raw JSONL and this protocol. It does not re-run generation.

## Unrun

- The evaluation run itself: `cd <workspace>/toolkit && python3 -m prt heavy -- sh ./scripts/run_extension.sh`
- Greedy decoding on the cohort, Qwen3-4B, all 1,319 rows, calibrated quantizers, other group sizes, and a novelty search (quick depth).
