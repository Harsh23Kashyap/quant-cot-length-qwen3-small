# Findings: CoT token inflation under RTN-INT4 at Qwen3-0.6B

Source paper: "Quantization Inflates Reasoning", arXiv 2606.25519v2 (CC BY 4.0). Its Table 2 reports Qwen3-4B on GSM8K at 1,139 CoT tokens in BF16 and 1,548 under INT4 RTN, a 35.9% increase. This study asks a narrower question at a smaller scale: does the same kind of quantization lengthen Qwen3-0.6B's chains of thought on most problems, or only on a few that run to the cap?

## Primary result

On 68 GSM8K test problems (rows 10 to 77, fixed before the run), RTN-INT4 wrote a longer chain of thought than BF16 on 55 of 61 non-tied problems (0.90), and a shorter one on 6. The exact two-sided sign test gives p = 5.4e-11. The sealed target was a share of at least 0.70 with p below 0.05, so the target is met. 61 non-tied pairs clears the pre-stated floor of 54.

Label: actual local execution. A separately written validator recomputed every count from the stored token ids and got the same result (34 of 34 checks pass; 7 of 7 planted corruptions rejected). A clean rerun reproduced the same counts (55 longer, 6 shorter, 7 ties) and 136 of 136 output rows token for token.

## Control

The control is BF16 Qwen3-0.6B with the same prompt, sampling settings, per-row seeds and 4,096-token cap. BF16 averaged 1,522.8 CoT tokens per problem and RTN-INT4 averaged 2,670.0, a CTIR (ratio of means, the paper's Eq. 3) of +75.3% (bootstrap 95% interval 51.4% to 106.7%). The paired median difference was 869.5 tokens (95% interval 388.5 to 1,352.0).

## Mechanism check

The pre-stated check was CTIR over problems where both configurations closed their reasoning span before the cap. That covers 37 of 68 problems, and CTIR there is +69.5%, above 0%. By the protocol's pre-stated rule this reads as a broad shift: the extra tokens show up on problems that finished, so capped spans alone do not explain them.

## Secondary measures

- Hitting the 4,096 cap: BF16 8 of 68, RTN-INT4 30 of 68. On closure, 23 problems capped only under RTN-INT4 and 1 only under BF16 (exact McNemar p = 3.0e-6, the one secondary test, unadjusted).
- Accuracy (exact match to the GSM8K answer): BF16 54 of 68, RTN-INT4 34 of 68.
- Wilcoxon signed-rank p = 7.6e-10.

## What failed

- Greedy decoding, as used in the paper, failed the sanity check on the 10-row development slice: BF16 hit the cap on 5 of 10 rows and got 4 of 10 right, and the model card warns against greedy decoding. The design switched to the model card's sampling settings (temperature 0.6, top-p 0.95, top-k 20) before the protocol was sealed. This is a stated departure from the paper's setup.
- All 7 ties are problems where both configurations hit the cap, so the sign test cannot see them.

## Limits

- One model at 0.6B parameters, not the paper's Qwen3-4B. The +75.3% here is not comparable in size to the paper's +35.9%: model size, decoding and the 4,096 cap all differ.
- 68 problems out of GSM8K's 1,319 test problems, one seed per problem.
- The 4,096-token cap truncates 30 of 68 RTN-INT4 spans, so mean lengths and CTIR are lower bounds on the uncapped values.
- RTN-INT4 at group size 128 only, applied with mlx on one laptop. No calibrated quantizers (GPTQ, AWQ, HQQ, ParoQuant), no other group sizes, no wall-clock cost.
- RTN-INT4 also loses accuracy (34 vs 54 of 68), so longer chains and wrong answers occur together here; this study does not separate the two.
- No novelty search was done (quick depth).

## Unrun

- Greedy decoding on the 68-row cohort, Qwen3-4B, all 1,319 test problems, calibrated quantizers and other group sizes. None of these were run.
