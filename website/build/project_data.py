"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SHARED_CACHE = os.path.abspath(os.path.join(PKG, "..", "..", "cache"))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/runs/extension"
EXCERPT = 240


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    # Validation records name shared downloads as cache/...; they live in the shared cache beside the projects.
    if rel.startswith("cache/"):
        return os.path.join(SHARED_CACHE, rel[len("cache/"):])
    return os.path.join(PKG, rel)


def excerpts(text):
    body = text.split("<think>", 1)[-1]
    closed = "</think>" in body
    cot = body.split("</think>", 1)[0].strip()
    return cot[:EXCERPT], cot[-EXCERPT:], closed


def rows(config):
    out = {}
    for line in open(os.path.join(PKG, RUN, f"{config}.jsonl")):
        r = json.loads(line)
        head, tail, _ = excerpts(r["text"])
        out[r["idx"]] = {"cot_tokens": r["cot_tokens"], "closed": r["closed"], "pred": r["pred"], "correct": r["correct"], "head": head, "tail": tail}
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    bf, rt = rows("bf16"), rows("rtn4")
    gold = {json.loads(l)["idx"]: json.loads(l)["gold"] for l in open(os.path.join(PKG, RUN, "bf16.jsonl"))}
    assert sorted(bf) == sorted(rt)
    cases = [{"idx": i, "gold": gold[i], "bf16": bf[i], "rtn4": rt[i]} for i in sorted(bf)]
    data = {"schema": 1, "package_version": "1.0.0", "cap": 4096, "run": RUN,
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims], "cases": cases}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(cases), "cases")


if __name__ == "__main__":
    main()
