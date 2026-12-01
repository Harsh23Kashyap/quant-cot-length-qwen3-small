"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import PKG, RUN, excerpts  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if set(claims) != {c["id"] for c in data["claims"]}:
        problems.append("claim set differs from claims.json")
    cases = {c["idx"]: c for c in data["cases"]}
    for config in ("bf16", "rtn4"):
        seen = 0
        for line in open(os.path.join(PKG, RUN, f"{config}.jsonl")):
            r = json.loads(line)
            seen += 1
            c = cases.get(r["idx"])
            if c is None:
                problems.append(f"row {r['idx']} missing")
                continue
            got = c[config]
            head, tail, _ = excerpts(r["text"])
            for key in ("cot_tokens", "closed", "pred", "correct"):
                if got[key] != r[key]:
                    problems.append(f"row {r['idx']} {config} {key} differs")
            if got["head"] != head or got["tail"] != tail:
                problems.append(f"row {r['idx']} {config} excerpt differs")
            if c["gold"] != r["gold"]:
                problems.append(f"row {r['idx']} gold differs")
        if seen != len(cases):
            problems.append(f"{config}: {seen} rows on disk, {len(cases)} projected")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
