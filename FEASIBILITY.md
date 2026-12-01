# Feasibility

Checked 2026-12-01 on an Apple M4 Pro with 48 GB of memory and 48 GiB of free disk.

## Tools

- uv (Homebrew), CPython 3.13.14 chosen by uv.
- mlx 0.32.5, mlx-lm 0.32.2, numpy 2.5.5, scipy 1.18.1, pytest 9.2.0, huggingface-hub 2.5.0, pyarrow 26.0.1. Lockfile: `environment/uv.lock` (46 packages).
- Install command used: `uv lock && uv sync` in `environment/` with the shared uv cache.

## Inputs

Pinned revisions and sha256 values are in `environment/README.md`. Model files are about 1.5 GB in the shared cache; nothing large sits inside the package.

## Preflight

- `uv run python -c "import mlx.core, mlx_lm, huggingface_hub, pyarrow"` printed 0.32.5, 0.32.2, 2.5.0, 26.0.1.
- `pytest -q tests`: 6 of 6 passed (CoT span counting, answer parsing, cohort disjointness, seal refusal, overwrite refusal, paired analysis on synthetic rows).
- Throughput, from the BF16 development run: a 4,096-token capped span took 61 s and 74 s, about 55 to 67 tokens per second for one sequence.

## Fit

- Development baseline: 10 problems x 2 configurations, at most 20 x 4,096 tokens.
- The model and the quantizer run locally with no GPU server; the measured quantity is a token count, so the slower runtime changes cost only.
- Not feasible here: Qwen3-4B on all 1,319 problems (unrun), GPTQ, AWQ, HQQ and ParoQuant (not reimplemented).
