# scripts

- `run_extension.sh`: the sealed evaluation run, 68 rows per configuration, about 68 minutes.
- `rerun_clean.sh <new-dir> [n-rows]`: the clean rerun into a new directory; refuses to reuse one.

Both set `P=` to the package folder on the machine they ran on. Change it before running elsewhere.
