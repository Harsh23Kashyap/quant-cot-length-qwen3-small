"""Independent validator for the study-023 extension run.

Reads only the raw JSONL, the GSM8K parquet, results/freeze.json and the rules in PROTOCOL.md.
Does not import anything from src/. Run with the locked environment:
  environment/.venv/bin/python validate/validate_extension.py
"""
import copy
import hashlib
import json
import math
import os
import random
import re
import statistics
import sys

import pyarrow.parquet as pq
from scipy.stats import wilcoxon

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(PKG, "results", "runs", "extension")
GSM8K = os.environ.get("GSM8K_PARQUET") or os.path.join(
    os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "openai-gsm8k", "main", "test-00000-of-00001.parquet"
)
THINK_END = 151668
CAP = 4096
COHORT = list(range(10, 78))
DEV = set(range(0, 10))
TARGET_SHARE = 0.70
FLOOR = 54


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def norm(s):
    if s is None:
        return None
    s = s.strip().replace(",", "").replace("$", "").replace(" ", "")
    s = re.sub(r"^\\text\{(.*)\}$", r"\1", s)
    try:
        x = float(s)
        return str(int(x)) if x == int(x) else str(x)
    except ValueError:
        return s


def last_boxed_after_think(text):
    tail = text.split("</think>", 1)[1] if "</think>" in text else None
    if tail is None:
        return None
    hits = re.findall(r"\\boxed\{([^{}]*)\}", tail)
    return hits[-1] if hits else None


def binom_two_sided(k, n):
    """Exact two-sided binomial p at 0.5, summing outcomes no more likely than k."""
    if n == 0:
        return 1.0
    pmf = [math.comb(n, i) / 2 ** n for i in range(n + 1)]
    pk = pmf[k]
    return min(1.0, sum(p for p in pmf if p <= pk * (1 + 1e-7)))


def ctir(b, r):
    mb, mr = statistics.mean(b), statistics.mean(r)
    return 100.0 * (mr - mb) / mb


def endpoints(bf, rt):
    b = [x["cot_tokens"] for x in bf]
    r = [x["cot_tokens"] for x in rt]
    d = [y - x for x, y in zip(b, r)]
    longer = sum(v > 0 for v in d)
    shorter = sum(v < 0 for v in d)
    ties = sum(v == 0 for v in d)
    both = [(x["cot_tokens"], y["cot_tokens"]) for x, y in zip(bf, rt) if x["closed"] and y["closed"]]
    only_r = sum((not y["closed"]) and x["closed"] for x, y in zip(bf, rt))
    only_b = sum((not x["closed"]) and y["closed"] for x, y in zip(bf, rt))
    return {
        "n": len(d),
        "rtn_longer": longer, "rtn_shorter": shorter, "ties": ties,
        "share_longer_non_tied": longer / (longer + shorter),
        "sign_test_p": binom_two_sided(longer, longer + shorter),
        "ctir_pct": ctir(b, r),
        "median_paired_diff": statistics.median(d),
        "mean_cot_bf16": statistics.mean(b), "mean_cot_rtn4": statistics.mean(r),
        "ctir_pct_both_closed": ctir([p[0] for p in both], [p[1] for p in both]),
        "n_both_closed": len(both),
        "capped_bf16": sum(not x["closed"] for x in bf), "capped_rtn4": sum(not x["closed"] for x in rt),
        "capped_only_rtn4": only_r, "capped_only_bf16": only_b,
        "mcnemar_exact_p": binom_two_sided(min(only_r, only_b), only_r + only_b),
        "acc_bf16": sum(x["correct"] for x in bf), "acc_rtn4": sum(x["correct"] for x in rt),
        "wilcoxon_p": float(wilcoxon(r, b).pvalue),
    }


def bootstrap_ci(bf, rt, seed=7, reps=2000):
    rng = random.Random(seed)
    b = [x["cot_tokens"] for x in bf]
    r = [x["cot_tokens"] for x in rt]
    n = len(b)
    cs, ms = [], []
    for _ in range(reps):
        ix = [rng.randrange(n) for _ in range(n)]
        cs.append(ctir([b[i] for i in ix], [r[i] for i in ix]))
        ms.append(statistics.median([r[i] - b[i] for i in ix]))
    cs.sort(); ms.sort()
    lo, hi = int(0.025 * reps), int(0.975 * reps) - 1
    return (cs[lo], cs[hi]), (ms[lo], ms[hi])


def row_checks(rows, config, gold):
    bad = []
    for pos, x in enumerate(rows):
        ids = x.get("ids") or []
        if x["config"] != config:
            bad.append(f"{config} pos {pos}: config {x['config']}")
        if x["decode"] != "sample":
            bad.append(f"{config} idx {x['idx']}: decode {x['decode']}")
        if x["gen_tokens"] != len(ids) or len(ids) > CAP:
            bad.append(f"{config} idx {x['idx']}: gen_tokens {x['gen_tokens']} vs {len(ids)} ids")
        closed = THINK_END in ids
        cot = ids.index(THINK_END) if closed else len(ids)
        if cot != x["cot_tokens"]:
            bad.append(f"{config} idx {x['idx']}: cot_tokens {x['cot_tokens']} vs recomputed {cot}")
        if closed != x["closed"]:
            bad.append(f"{config} idx {x['idx']}: closed {x['closed']} vs recomputed {closed}")
        if not closed and len(ids) != CAP:
            bad.append(f"{config} idx {x['idx']}: open span but only {len(ids)} tokens")
        g = gold.get(x["idx"])
        if norm(x["gold"]) != g:
            bad.append(f"{config} idx {x['idx']}: gold {x['gold']} vs parquet {g}")
        pred = last_boxed_after_think(x["text"])
        if norm(pred) != norm(x["pred"]):
            bad.append(f"{config} idx {x['idx']}: pred {x['pred']} vs recomputed {pred}")
        correct = pred is not None and norm(pred) == g
        if correct != x["correct"]:
            bad.append(f"{config} idx {x['idx']}: correct {x['correct']} vs recomputed {correct}")
    return bad


def validate(bf, rt, gold, reported):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    for name, rows in (("bf16", bf), ("rtn4", rt)):
        idx = [x["idx"] for x in rows]
        add(f"{name} rows are cohort 10 to 77 in file order", idx == COHORT, f"{len(idx)} rows, first {idx[:3]}")
        add(f"{name} disjoint from dev rows 0 to 9", not (set(idx) & DEV))
        add(f"{name} no duplicate rows", len(set(idx)) == len(idx))
    add("configs pair on the same rows", [x["idx"] for x in bf] == [x["idx"] for x in rt])
    bad = row_checks(bf, "bf16", gold) + row_checks(rt, "rtn4", gold)
    add("per-row counts, closure, answers recomputed from ids and text", not bad, "; ".join(bad[:5]) or "136 of 136 rows agree")
    if any(not c["ok"] for c in checks):
        return checks, None
    rec = endpoints(bf, rt)
    for k, v in rec.items():
        rv = reported.get(k)
        if rv is None:
            continue
        ok = math.isclose(v, rv, rel_tol=1e-6, abs_tol=1e-9) if isinstance(v, float) else v == rv
        add(f"summary {k} matches recomputation", ok, f"recomputed {v}, reported {rv}")
    add("identity longer + shorter + ties = n", rec["rtn_longer"] + rec["rtn_shorter"] + rec["ties"] == rec["n"] == 68)
    add("identity capped_only difference = capped difference",
        rec["capped_only_rtn4"] - rec["capped_only_bf16"] == rec["capped_rtn4"] - rec["capped_bf16"])
    add("non-tied pairs clear the 54 floor", rec["rtn_longer"] + rec["rtn_shorter"] >= FLOOR,
        f"{rec['rtn_longer'] + rec['rtn_shorter']} non-tied")
    (clo, chi), (mlo, mhi) = bootstrap_ci(bf, rt)
    rc, rm = reported.get("ctir_pct_ci95"), reported.get("median_paired_diff_ci95")
    add("reported CTIR interval within 3 points of an independent bootstrap",
        rc is not None and abs(rc[0] - clo) < 3 and abs(rc[1] - chi) < 3, f"independent {clo:.1f} to {chi:.1f}, reported {rc}")
    add("reported median-difference interval within 100 tokens of an independent bootstrap",
        rm is not None and abs(rm[0] - mlo) < 100 and abs(rm[1] - mhi) < 100, f"independent {mlo} to {mhi}, reported {rm}")
    return checks, rec


def verdict(rec):
    met = rec["share_longer_non_tied"] >= TARGET_SHARE and rec["sign_test_p"] < 0.05
    if rec["rtn_longer"] + rec["rtn_shorter"] < FLOOR or rec["capped_bf16"] > 68 - 55 or rec["acc_bf16"] < 34:
        return "inconclusive"
    if met and rec["ctir_pct_both_closed"] > 0:
        return "target met, broad shift"
    return "runaway tail" if rec["ctir_pct"] > 0 else "target not met"


def corruptions(bf, rt):
    out = []
    c = copy.deepcopy(rt); c[3], c[40] = c[40], c[3]
    out.append(("reorder: swap two rtn4 rows", bf, c))
    c = copy.deepcopy(rt); c[5]["cot_tokens"] += 300
    out.append(("score change: rtn4 row cot_tokens + 300", bf, c))
    c = copy.deepcopy(bf); c[12]["idx"] = 3
    out.append(("membership change: bf16 row relabelled to dev row 3", c, rt))
    c = copy.deepcopy(bf); c.pop(20)
    out.append(("membership change: drop one bf16 row", c, rt))
    c = copy.deepcopy(rt); c[8]["correct"] = not c[8]["correct"]
    out.append(("label flip: rtn4 correct", bf, c))
    c = copy.deepcopy(bf); c[0]["closed"] = not c[0]["closed"]
    out.append(("label flip: bf16 closed", c, rt))
    c = copy.deepcopy(rt); c[2]["config"] = "bf16"
    out.append(("label flip: config name", bf, c))
    return out


def main():
    paths = {k: os.path.join(RUN, k) for k in ("bf16.jsonl", "rtn4.jsonl", "summary.json")}
    bf, rt = load(paths["bf16.jsonl"]), load(paths["rtn4.jsonl"])
    with open(paths["summary.json"]) as f:
        reported = json.load(f)
    gsha = sha256(GSM8K)
    with open(os.path.join(PKG, "environment", "README.md")) as f:
        readme_sha = re.search(r"test-00000-of-00001\.parquet`.*?sha256 `([0-9a-f]{64})`", f.read()).group(1)
    table = pq.read_table(GSM8K).to_pydict()
    gold = {i: norm(a.split("####")[-1]) for i, a in enumerate(table["answer"])}

    checks, rec = validate(bf, rt, gold, reported)
    checks.insert(0, {"name": "GSM8K parquet sha256 matches environment/README.md",
                      "ok": gsha == readme_sha, "detail": gsha})
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        frozen = json.load(f)["files"]
    drift = [p for p, h in frozen.items() if sha256(os.path.join(PKG, p)) != h]
    checks.insert(1, {"name": "sealed files unchanged since the seal", "ok": not drift,
                      "detail": f"{len(frozen) - len(drift)} of {len(frozen)} match"})

    ctests = []
    for name, b, r in corruptions(bf, rt):
        cc, _ = validate(b, r, gold, reported)
        failed = [x["name"] for x in cc if not x["ok"]]
        ctests.append({"name": name, "rejected": bool(failed), "caught_by": failed[:3]})

    passed = all(x["ok"] for x in checks)
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {os.path.relpath(p, PKG): sha256(p) for p in paths.values()} | {"cache/datasets/openai-gsm8k/main/test-00000-of-00001.parquet": gsha},
        "passed": passed,
        "checks": checks,
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": rec and {k: rec[k] for k in ("rtn_longer", "rtn_shorter", "ties", "share_longer_non_tied", "sign_test_p")},
                       "verdict": rec and verdict(rec), "all": rec},
    }
    out = os.path.join(PKG, "results", "extension-validation.json")
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    print(f"passed={passed}; checks {sum(x['ok'] for x in checks)} of {len(checks)} ok; "
          f"corruptions rejected {sum(t['rejected'] for t in ctests)} of {len(ctests)}")
    for x in checks:
        if not x["ok"]:
            print("FAIL", x["name"], x["detail"])
    return 0 if passed and all(t["rejected"] for t in ctests) else 1


if __name__ == "__main__":
    sys.exit(main())
