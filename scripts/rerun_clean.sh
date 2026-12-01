#!/bin/sh
# Usage from the toolkit: python3 -m prt heavy -- sh <pkg>/scripts/rerun_clean.sh <out-dir-name> [n-rows]
set -e
P=.
E=$P/environment/.venv/bin/python
NAME=${1:?run directory name}
N=${2:-68}
OUT=$P/results/runs/$NAME
[ -e "$OUT" ] && { echo "refusing to reuse $OUT"; exit 2; }
mkdir -p "$OUT"
export PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
for c in bf16 rtn4; do
  $E -B $P/src/receipt_run.py $OUT/$c.receipt.json.gz -- --config $c --split eval --n $N --decode sample --out $OUT/$c.jsonl
done
$E -B $P/src/analyze.py $OUT/bf16.jsonl $OUT/rtn4.jsonl $OUT/summary.json
