"""Compare a clean rerun directory to results/runs/extension by the PROTOCOL.md Rerun tolerance rule.

Rule: the sign-test counts (longer, shorter, ties) must match exactly; if they differ, CTIR within
2 percentage points and an unchanged primary verdict still pass. Row-level fields are compared too
and reported. Writes results/rerun.json once and refuses to overwrite it.
Usage: python3 -B validate/compare_rerun.py <rerun-dir-name>
"""
import hashlib
import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
ROW_FIELDS = ["idx", "config", "ids", "cot_tokens", "closed", "gen_tokens", "pred", "gold", "correct"]
SUMMARY_EXCLUDED = []
TARGET = 0.70


def rows(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sign_counts(b, r):
    longer = sum(1 for x, y in zip(b, r) if y["cot_tokens"] > x["cot_tokens"])
    shorter = sum(1 for x, y in zip(b, r) if y["cot_tokens"] < x["cot_tokens"])
    return longer, shorter, len(b) - longer - shorter


def ctir(b, r):
    mb = sum(x["cot_tokens"] for x in b) / len(b)
    mr = sum(y["cot_tokens"] for y in r) / len(r)
    return 100.0 * (mr - mb) / mb


def verdict(longer, shorter):
    nt = longer + shorter
    return "target met" if nt >= 54 and longer / nt >= TARGET else "target not met"


def main(name):
    out = PKG / "results/rerun.json"
    if out.exists():
        sys.exit("results/rerun.json exists; the first rerun record is never edited")
    ref, new = PKG / "results/runs/extension", PKG / "results/runs" / name
    diffs = []
    data = {}
    for side, d in (("ref", ref), ("new", new)):
        data[side] = {c: rows(d / f"{c}.jsonl") for c in ("bf16", "rtn4")}
    for c in ("bf16", "rtn4"):
        a, b = data["ref"][c], data["new"][c]
        if len(a) != len(b):
            diffs.append(f"{c}: row count {len(a)} vs {len(b)}")
        for x, y in zip(a, b):
            for f in ROW_FIELDS:
                if x.get(f) != y.get(f):
                    diffs.append(f"{c} idx {x.get('idx')}: field {f} differs")
    counts = {s: sign_counts(data[s]["bf16"], data[s]["rtn4"]) for s in data}
    ctirs = {s: ctir(data[s]["bf16"], data[s]["rtn4"]) for s in data}
    verdicts = {s: verdict(*counts[s][:2]) for s in data}
    s_ref = json.loads((ref / "summary.json").read_text())
    s_new = json.loads((new / "summary.json").read_text())
    for k in sorted(set(s_ref) | set(s_new)):
        if s_ref.get(k) != s_new.get(k):
            diffs.append(f"summary.json field {k}: {s_ref.get(k)} vs {s_new.get(k)}")
    exact = counts["ref"] == counts["new"]
    tol_pass = abs(ctirs["ref"] - ctirs["new"]) <= 2.0 and verdicts["ref"] == verdicts["new"]
    matched = exact or tol_pass
    rec = {
        "label": "clean rerun",
        "environment": "same locked venv environment/.venv (uv.lock, no new build); python -B, "
                       "PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1, HF_HUB_OFFLINE=1, TRANSFORMERS_OFFLINE=1; new output directory",
        "commands": [
            f"cd ../../toolkit && python3 -m prt heavy -- sh "
            f"./scripts/rerun_clean.sh {name}",
            f"python3 -B validate/compare_rerun.py {name}",
        ],
        "rerun_dir": f"results/runs/{name}",
        "inputs": {str(p.relative_to(PKG)): sha(p) for d in (ref, new)
                   for p in (d / "bf16.jsonl", d / "rtn4.jsonl", d / "summary.json")},
        "compared": [f"rows.{f}" for f in ROW_FIELDS] + ["summary.json (all fields)", "sign-test counts", "ctir_pct", "primary verdict"],
        "excluded_fields": ["rows.seconds", "rows.text (implied by rows.ids)", "receipts"],
        "tolerances": {"rule": "PROTOCOL.md Rerun tolerance", "sign_counts": "exact",
                       "fallback": "ctir_pct within 2.0 percentage points and verdict unchanged"},
        "sign_counts": {s: dict(zip(("longer", "shorter", "ties"), counts[s])) for s in counts},
        "ctir_pct": ctirs,
        "verdict": verdicts,
        "sign_counts_exact": exact,
        "matched": matched,
        "differences": diffs,
    }
    out.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"matched": matched, "exact": exact, "n_differences": len(diffs), "counts": counts}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
