# validate

Written separately from `src/` and imports nothing from it.

- `validate_extension.py`: recomputes CoT counts, closure, answers, every `summary.json` field and the tests from the stored token ids and the GSM8K parquet, and checks that planted corruptions are rejected. Writes `results/extension-validation.json` (it overwrites, so run it in a copy). The `GSM8K` path at the top is absolute; set it to your download.
- `compare_rerun.py <rerun-dir>`: compares a rerun to `results/runs/extension` by the protocol's rerun rule and writes `results/rerun.json` once.
