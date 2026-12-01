# Third-party notices

- Unslop signs list (`skills/unslop/references/signs.md`), Damir Sokolovsky, CC BY 4.0, commit 620163e. Used as the checklist for the site's design review in `website/UNSLOP_REVIEW.md`; no text from it is copied into the site.
- Vite (MIT) and TypeScript (Apache-2.0): build tools for `website/`, installed from npm as dev dependencies, not shipped in `website/dist/`.
- Qwen/Qwen3-0.6B (Apache-2.0) and openai/gsm8k (MIT): model and data used by the run; trace excerpts and answers shown on the site are this model's outputs on GSM8K test rows.
- Source paper "Quantization Inflates Reasoning", arXiv 2606.25519v2, CC BY 4.0: quoted figures only.
- mlx and mlx-lm (MIT), numpy, scipy and pyarrow (BSD-style licenses), pytest (MIT), huggingface-hub (Apache-2.0): Python runtime pinned in `environment/uv.lock`, installed from PyPI, not redistributed.
- Our own code is under the MIT license in `LICENSE`.
