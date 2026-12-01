# Environment

Fresh-machine setup (Apple silicon macOS, uv installed, no Docker, no credentials needed):

```
cd environment
uv sync --frozen          # Python 3.13, pins in pyproject.toml, exact versions in uv.lock
```

Inputs, downloaded once into the shared cache with huggingface_hub at pinned revisions:

- Model: `Qwen/Qwen3-0.6B` revision `c1899de289a04d12100db370d81485cdf75e47ca`, safetensors only, Apache-2.0, to `cache/models/Qwen/Qwen3-0.6B`. `model.safetensors` sha256 `f47f71177f32bcd101b7573ec9171e6a57f4f4d31148d38e382306f42996874b`.
- Data: `openai/gsm8k` revision `740312add88f781978c0658806c59bc2815b9866`, file `main/test-00000-of-00001.parquet`, MIT, to `cache/datasets/openai-gsm8k`. sha256 `ee7b8da9e381df27b9e3f7758a159ab2bdaa4dbaa910546cbbc47e0cb44e4f59`.

Download commands used:

```
uv run python -c "from huggingface_hub import snapshot_download as s; s('Qwen/Qwen3-0.6B', revision='c1899de289a04d12100db370d81485cdf75e47ca', local_dir='<cache>/models/Qwen/Qwen3-0.6B')"
uv run python -c "from huggingface_hub import hf_hub_download as h; h('openai/gsm8k', 'main/test-00000-of-00001.parquet', repo_type='dataset', revision='740312add88f781978c0658806c59bc2815b9866', local_dir='<cache>/datasets/openai-gsm8k')"
```

Tests: `environment/.venv/bin/python -m pytest -q tests` from the package root.
