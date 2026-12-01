"""Paired analysis of two run_cot.py outputs: analyze.py <bf16.jsonl> <rtn4.jsonl> <new summary.json>."""
import json
import sys

import numpy as np
from scipy import stats

SEED = 20261201
BOOT = 10000


def load(path):
    with open(path) as f:
        return {r["idx"]: r for r in map(json.loads, f)}


def ctir(base, quant):
    return (np.mean(quant) - np.mean(base)) / np.mean(base) * 100.0


def summarize(bf, q):
    idx = sorted(set(bf) & set(q))
    b = np.array([bf[i]["cot_tokens"] for i in idx], float)
    r = np.array([q[i]["cot_tokens"] for i in idx], float)
    d = r - b
    rng = np.random.default_rng(SEED)
    boots = rng.choice(d, size=(BOOT, len(d)), replace=True)
    med_lo, med_hi = np.percentile(np.median(boots, axis=1), [2.5, 97.5])
    pair_ctir = [ctir(b[k], r[k]) for k in (rng.integers(0, len(d), size=(BOOT, len(d))))]
    ctir_lo, ctir_hi = np.percentile(pair_ctir, [2.5, 97.5])
    open_ = [i for i in idx if not (bf[i]["closed"] and q[i]["closed"])]
    keep = [k for k, i in enumerate(idx) if i not in open_]
    wil = stats.wilcoxon(d[d != 0]) if np.count_nonzero(d) >= 1 else None
    longer, shorter = int((d > 0).sum()), int((d < 0).sum())
    sign_p = stats.binomtest(longer, longer + shorter, 0.5).pvalue if longer + shorter else None
    closure_b_only = sum(bf[i]["closed"] and not q[i]["closed"] for i in idx)
    closure_q_only = sum(q[i]["closed"] and not bf[i]["closed"] for i in idx)
    mcnemar_p = stats.binomtest(closure_b_only, closure_b_only + closure_q_only, 0.5).pvalue if closure_b_only + closure_q_only else None
    return {
        "n": len(idx),
        "mean_cot_bf16": float(b.mean()), "mean_cot_rtn4": float(r.mean()),
        "ctir_pct": float(ctir(b, r)), "ctir_pct_ci95": [float(ctir_lo), float(ctir_hi)],
        "median_paired_diff": float(np.median(d)), "median_paired_diff_ci95": [float(med_lo), float(med_hi)],
        "sd_paired_diff": float(d.std(ddof=1)) if len(d) > 1 else None,
        "rtn_longer": longer, "rtn_shorter": shorter, "ties": int((d == 0).sum()),
        "sign_test_p": float(sign_p) if sign_p is not None else None,
        "capped_only_rtn4": int(closure_b_only), "capped_only_bf16": int(closure_q_only),
        "mcnemar_exact_p": float(mcnemar_p) if mcnemar_p is not None else None,
        "wilcoxon_p": float(wil.pvalue) if wil is not None else None,
        "capped_bf16": int(sum(not bf[i]["closed"] for i in idx)), "capped_rtn4": int(sum(not q[i]["closed"] for i in idx)),
        "ctir_pct_both_closed": float(ctir(b[keep], r[keep])) if keep else None, "n_both_closed": len(keep),
        "acc_bf16": int(sum(bf[i]["correct"] for i in idx)), "acc_rtn4": int(sum(q[i]["correct"] for i in idx)),
        "seed": SEED, "bootstrap": BOOT,
    }


def main():
    bf, q, out = sys.argv[1:4]
    res = summarize(load(bf), load(q))
    with open(out, "x") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
