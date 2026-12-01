#!/bin/sh
# Sealed evaluation run. Launch from the toolkit: python3 -m prt heavy -- sh <pkg>/scripts/run_extension.sh
set -e
P=.
E=$P/environment/.venv/bin/python
N=68
OUT=$P/results/runs/extension
mkdir -p $OUT
for c in bf16 rtn4; do
  $E $P/src/receipt_run.py $OUT/$c.receipt.json.gz -- --config $c --split eval --n $N --decode sample --out $OUT/$c.jsonl
done
$E $P/src/analyze.py $OUT/bf16.jsonl $OUT/rtn4.jsonl $OUT/summary.json
