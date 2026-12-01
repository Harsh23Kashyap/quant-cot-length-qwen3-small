# src

- `run_cot.py`: loads one configuration (bf16 or rtn4), generates over a split and writes one JSONL row per problem with the generated token ids. The eval split refuses to start if the seal is broken; outputs are never overwritten.
- `cot_core.py`: GSM8K loading, the cohort rule, the prompt, which layers RTN-INT4 quantizes, CoT span counting and the answer check.
- `analyze.py`: sign test, CTIR, bootstrap, McNemar, Wilcoxon; writes `summary.json`.
- `power.py`: the sign-test power calculation used to size the cohort.
- `receipt_run.py`: runs a command and stores a gzip receipt (command, environment, timings, exit code).

These files are sealed in `results/freeze.json`; check with `prt check-seal`.
