"""Check an exported comparison file against the bundled data.json. Exit 0 when it is accepted."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("no data.json found")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    cases = {c["idx"]: c for c in data["cases"]}
    if not exp.get("problems"):
        problems.append("no problems in the export")
    for p in exp.get("problems", []):
        c = cases.get(p.get("idx"))
        if c is None:
            problems.append(f"problem {p.get('idx')} is not in the data")
            continue
        for config in ("bf16", "rtn4"):
            for key in ("cot_tokens", "closed", "pred", "correct"):
                if p.get(config, {}).get(key) != c[config][key]:
                    problems.append(f"problem {p['idx']} {config} {key} differs from the data")
        if p.get("gold") != c["gold"]:
            problems.append(f"problem {p['idx']} gold differs")
    for msg in problems:
        print("REJECT", msg)
    print("export check", "REJECT" if problems else "ACCEPT")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
