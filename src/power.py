"""Exact two-sided sign-test power, and the cohort size it implies: power.py <dev summary.json> <new out.json>."""
import json
import math
import sys

from scipy.stats import binom

ALPHA = 0.05
POWER = 0.80
P_ALT = 0.70  # minimum detectable effect: RTN-INT4 longer on 70% of non-tied pairs


def sign_test_power(m, p_alt, alpha=ALPHA):
    crit = max(k for k in range(m + 1) if 2 * binom.sf(k - 1, m, 0.5) > alpha) + 1 if m else 0
    return float(binom.sf(crit - 1, m, p_alt)) if crit <= m else 0.0


def pairs_needed(p_alt=P_ALT):
    """Smallest m whose power stays at or above the target for m .. m+5 (exact power is saw-toothed in m)."""
    return next(m for m in range(5, 2000) if all(sign_test_power(k, p_alt) >= POWER for k in range(m, m + 6)))


def main():
    dev = json.load(open(sys.argv[1]))
    tie_frac = dev["ties"] / dev["n"]
    m = pairs_needed()
    n = math.ceil(m / (1 - tie_frac)) if tie_frac < 1 else None
    res = {"alpha": ALPHA, "power": POWER, "p_alt": P_ALT, "non_tied_pairs_needed": m,
           "dev_tie_fraction": tie_frac, "cohort_needed": n,
           "dev_rtn_longer": dev["rtn_longer"], "dev_rtn_shorter": dev["rtn_shorter"], "dev_n": dev["n"]}
    with open(sys.argv[2], "x") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
