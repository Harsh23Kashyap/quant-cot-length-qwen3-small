# Baseline fidelity

Written 2026-12-01 before any generation ran. The Verdict section is appended after the development run.

## Reported

arXiv 2606.25519v2, Table 2 (page 5), Qwen3-4B-Thinking-2507 on all 1,319 GSM8K test problems, vLLM, greedy: mean CoT tokens BF16 1,139, INT4 RTN (weight-only, group size 128) 1,548, CTIR +35.9%. Table 1, same cell: accuracy BF16 94.0, RTN-INT4 91.0. CTIR is the ratio of dataset means (Eq. 3). The authors released no code, outputs, logs or checkpoints, so this baseline cannot be a replay of released outputs; it is the smallest run that can show the reported ordering.

## Ours

- Model: Qwen/Qwen3-0.6B (revision c1899de2, Apache-2.0), not Qwen3-4B. The paper has no model under 4B.
- Runtime: mlx 0.32.5 and mlx-lm 0.32.2 on an Apple M4 Pro, not vLLM on GPUs.
- Quantizer: mlx `nn.quantize` on every Linear layer, 4 bits, group size 128. This is per-group affine (min and max) round-to-nearest with no calibration. The paper does not say whether its RTN is symmetric or affine; affine is our choice. The tied embedding and output head stay BF16.
- Data: development slice only, GSM8K test rows 0 to 9 (10 problems), openai/gsm8k revision 740312ad.
- Decoding: greedy (temperature 0), thinking mode on, the paper's prompt suffix, max_new_tokens 4,096 (the paper does not state its cap). A span with no `</think>` within the cap counts all 4,096 tokens and is flagged.
- CoT length: tokens before the `</think>` token id 151668.

## Tolerance

Stated before running. Because the model is 7 times smaller and the slice is 10 of 1,319 problems, the magnitude +35.9% is not a target.
- Ordering reproduced: dev-slice CTIR for RTN-INT4 versus BF16 is above 0%.
- Pipeline sanity: BF16 gets at least 5 of 10 dev problems right and at least 8 of 10 BF16 spans close before the cap. Failing sanity means the pipeline, not the paper, is the problem.
- Ordering not reproduced: CTIR at or below 0% with sanity met. That is recorded as a discrepancy, and the protocol then tests whether the ordering holds on the larger sealed cohort rather than assuming it.

## Verdict

Filled 2026-12-01 after the development run (evidence label: actual local execution). Outputs, logs and gzip receipts: `results/runs/baseline-dev/` (BF16 368 s, RTN-INT4 349 s, both exit 0). Paired summary: `results/dev/dev-summary.json`.

| Measure, 10 dev rows | BF16 | RTN-INT4 g128 |
|---|---|---|
| Mean CoT tokens | 2,317.9 | 3,701.5 |
| Spans capped at 4,096 | 5 of 10 | 8 of 10 |
| Correct | 4 of 10 | 0 of 10 |

CTIR +59.7% (bootstrap 95% interval +4.0% to +205.7%). Paired: RTN-INT4 longer on 5 rows, shorter on 1, tied on 4 (all 4 ties are rows capped in both).

Verdict: ordering seen, pipeline sanity failed, so this does not count as a reproduction. CTIR is above 0% as the paper reports, but BF16 got 4 of 10 right (floor 5) and closed 5 of 10 spans (floor 8). In the capped BF16 tails read in `bf16.jsonl`, row 2 repeats one sentence verbatim and rows 4, 5 and 7 cycle back through the same calculation. The Qwen3-0.6B model card says of thinking mode "DO NOT use greedy decoding, as it can lead to performance degradation and endless repetitions", so the failure comes from greedy decoding at this model size, not from the counting code. Under greedy decoding the CoT length is mostly the cap, so the paper's ordering here is a statement about loops, and RTN-INT4 at 0.6B also loses all accuracy, which is outside the paper's accuracy-kept regime (91.0 against 94.0 at 4B). Decision: the sealed design uses the model card's sampling settings (temperature 0.6, top-p 0.95, top-k 20, seed fixed per row) and reports the greedy development run descriptively without repeating it on the cohort (cost).

Sampled development check, same 10 rows, same cap, model-card sampling (actual local execution; `results/runs/dev-sampled/`, BF16 258 s, RTN-INT4 311 s, both exit 0; summary `results/dev/dev-sampled-summary.json`):

| Measure, 10 dev rows | BF16 | RTN-INT4 g128 |
|---|---|---|
| Mean CoT tokens | 1,479.8 | 2,775.8 |
| Spans capped at 4,096 | 2 of 10 | 4 of 10 |
| Correct | 6 of 10 | 2 of 10 |

CTIR +87.6% (bootstrap 95% interval +27.3% to +239.5%); RTN-INT4 longer on 8 of 8 non-tied rows (2 ties, both rows capped in both). Sanity is met (6 of 10 correct, 8 of 10 closed), and the paper's ordering shows. The accuracy drop (6 to 2 of 10) is far larger than the paper's 94.0 to 91.0, so at 0.6B the inflation comes with lost accuracy; that limit stays next to any later claim.
