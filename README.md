# Quantization and chain-of-thought length at Qwen3-0.6B

[Study website](https://harsh23kashyap.github.io/quant-cot-length-qwen3-small/)

A small, sealed extension of one result from "Quantization Inflates Reasoning" (arXiv 2606.25519v2, CC BY 4.0). The paper's Table 2 reports that Qwen3-4B on GSM8K writes 1,139 chain-of-thought (CoT) tokens in BF16 and 1,548 under INT4 RTN, a 35.9% increase. This project asks a narrower question at a smaller scale.

## Question

Does weight-only RTN-INT4 (group size 128) lengthen Qwen3-0.6B's chain of thought on most GSM8K problems, or only on a few that run to the token cap?

## Finding

On 68 GSM8K test problems (rows 10 to 77, fixed before the run), RTN-INT4 wrote a longer chain of thought than BF16 on 55 of 61 non-tied problems (0.90) and a shorter one on 6; the exact two-sided sign test gives p = 5.4e-11. The sealed target (a share of at least 0.70, p below 0.05) is met. The 7 ties are all problems where both configurations hit the 4,096-token cap.

Control: BF16 Qwen3-0.6B with the same prompt, sampling settings, per-row seeds and cap. BF16 averaged 1,522.8 CoT tokens and RTN-INT4 2,670.0, a CTIR (ratio of means, the paper's Eq. 3) of +75.3% (bootstrap 95% interval 51.4% to 106.7%). On the 37 of 68 problems where both spans closed before the cap, CTIR is +69.5%, so by the pre-stated rule the increase is a broad shift, not a few runaway spans.

Main limit: RTN-INT4 also lowered accuracy from 54 of 68 to 34 of 68, so this study does not separate longer reasoning from a weaker model. It also uses the model card's sampling (temperature 0.6, top-p 0.95, top-k 20) instead of the paper's greedy decoding, because greedy decoding failed the sanity check at 0.6B.

## What was reproduced, extended and measured

- Reproduced in kind, not in size: the direction of the paper's Table 2 GSM8K INT4 RTN cell, at 0.6B instead of 4B. The paper's 4B figure is quoted, not rerun.
- Extended: a paired, per-problem sign test and a pre-stated mechanism check (CTIR on problems where both spans closed), sealed in `PROTOCOL.md` before the run.
- Measured: CoT token counts from stored token ids, span closure, cap hits, accuracy, McNemar and Wilcoxon tests. See `FINDINGS.md` and `CLAIMS.md`.
- The site in `website/` draws each problem's chain of thought as a tape against the 4,096-token cap, lets a reader compare problems and export a comparison file.

## Install and run

Apple silicon macOS with uv. No Docker, no credentials.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
```

The model (Qwen/Qwen3-0.6B, revision c1899de2) and the GSM8K test parquet (revision 740312ad) are downloaded once; exact commands and sha256 values are in `environment/README.md`.

- Sealed run (about 68 minutes): `sh scripts/run_extension.sh`
- Validator on saved outputs: `environment/.venv/bin/python validate/validate_extension.py`
- Clean rerun (about 68 minutes) and comparison: `sh scripts/rerun_clean.sh <new-dir>` then `python3 -B validate/compare_rerun.py <new-dir>`

The shell scripts and the validator name absolute paths from the machine they ran on (the package folder and the shared GSM8K download). Edit `P=` in the scripts and `GSM8K` in the validator before running elsewhere.

## Site

```
cd website
npm ci
npm run build      # writes website/dist/
npm run check      # data projection check
npm run preview    # serves on 127.0.0.1
```

Set `SITE_BASE` to the path the host serves the site under before building (default `./`).

## Evidence labels

- Primary result, control, mechanism check and secondary measures: actual local execution.
- Recomputation from stored token ids: separately implemented local validation (34 of 34 checks pass, 7 of 7 planted corruptions rejected).
- Second full run: clean rerun (same counts, 136 of 136 rows token-identical).
- Protocol: locally frozen.
- The paper's Qwen3-4B numbers: quoted, unrun here.
- Site: locally QA checked (37 of 37 checks). Hosting: awaiting deployment.

## Limits

- One model at 0.6B parameters. The +75.3% is not comparable in size to the paper's +35.9%: model size, decoding and the cap all differ.
- 68 of GSM8K's 1,319 test problems, one seed per problem.
- The cap truncates 30 of 68 RTN-INT4 spans, so mean lengths and CTIR are lower bounds.
- RTN-INT4 at group size 128 only, through mlx on one laptop. No calibrated quantizers, no other group sizes, no wall-clock cost.
- No novelty search was done.

## Licenses and credits

Our code is MIT (`LICENSE`). Model, data and tools keep their own licenses; see `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

This is independent work by Harsh Kashyap, done with AI assistance. It is not affiliated with or endorsed by the paper's authors or their institutions.
