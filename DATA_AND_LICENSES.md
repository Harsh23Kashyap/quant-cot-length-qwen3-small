# Data and licenses

| Item | Source | Version | License | How it is used |
|---|---|---|---|---|
| Our code (`src/`, `scripts/`, `tests/`, `validate/`, `website/` source) | this project | n/a | MIT (`LICENSE`) | the study |
| Qwen/Qwen3-0.6B | https://huggingface.co/Qwen/Qwen3-0.6B | revision c1899de289a04d12100db370d81485cdf75e47ca | Apache-2.0 | model under test; weights are not redistributed |
| openai/gsm8k, `main/test-00000-of-00001.parquet` | https://huggingface.co/datasets/openai/gsm8k | revision 740312add88f781978c0658806c59bc2815b9866 | MIT | test rows 0 to 9 (dev) and 10 to 77 (eval); the parquet is not redistributed |
| "Quantization Inflates Reasoning", arXiv 2606.25519v2 | https://arxiv.org/abs/2606.25519v2 | v2 | CC BY 4.0 | quoted figures (Table 2, Eq. 3); no text or figures copied |
| Model outputs in `results/runs/` and on the site | generated here | n/a | MIT, as our outputs; they derive from GSM8K (MIT) questions | evidence |
| mlx, mlx-lm, numpy, scipy, pyarrow and the rest of `environment/uv.lock` | PyPI | pinned in `environment/uv.lock` | each package's own license | runtime, not redistributed |
| Vite, TypeScript | npm | pinned in `website/package-lock.json` | MIT, Apache-2.0 | site build tools, not shipped in `website/dist/` |

The paper PDF and source bundle are kept outside the public release.
