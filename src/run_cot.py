"""Generate thinking-mode answers (model-card sampling by default, greedy on request) for one configuration and record CoT length per GSM8K row.

Usage: run_cot.py --config {bf16,rtn4} --split {dev,eval} [--n N] [--decode {greedy,sample}] --out <new jsonl path>
The eval split refuses to start unless the protocol seal is intact. Output files are never overwritten.
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")

import cot_core  # noqa: E402
from prt import integrity  # noqa: E402


def load_model(config):
    import mlx.nn as nn
    from mlx_lm import load
    model, tok = load(cot_core.MODEL_DIR)
    if config == "rtn4":
        nn.quantize(model, group_size=cot_core.GROUP_SIZE, bits=cot_core.BITS, class_predicate=cot_core.is_quant_target)
    return model, tok


def generate_ids(model, tok, question, decode, idx):
    import mlx.core as mx
    from mlx_lm import stream_generate
    from mlx_lm.sample_utils import make_sampler
    if decode == "greedy":
        sampler = make_sampler(temp=0.0)
    else:
        mx.random.seed(cot_core.SEED + idx)
        sampler = make_sampler(**cot_core.SAMPLING)
    msgs = [{"role": "user", "content": f"{question}\n{cot_core.PROMPT_SUFFIX}"}]
    prompt = tok.apply_chat_template(msgs, add_generation_prompt=True, enable_thinking=True)
    ids = []
    for r in stream_generate(model, tok, prompt, max_tokens=cot_core.MAX_NEW_TOKENS, sampler=sampler):
        ids.append(r.token)
    return ids


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", choices=["bf16", "rtn4"], required=True)
    ap.add_argument("--split", choices=["dev", "eval"], required=True)
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--decode", choices=["greedy", "sample"], default="sample")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.split == "eval":
        broken = integrity.check_seal(PKG)
        if broken:
            sys.exit(f"seal check failed: {broken}")
        if a.n <= 0:
            sys.exit("--n is required for the eval split")
    indices = cot_core.DEV_INDICES if a.split == "dev" else cot_core.eval_indices(a.n)
    rows = cot_core.load_rows(indices)
    out = integrity.open_new(a.out, "x")
    model, tok = load_model(a.config)
    for row in rows:
        t0 = time.time()
        ids = generate_ids(model, tok, row["question"], a.decode, row["idx"])
        length, closed = cot_core.cot_length(ids)
        text = tok.decode(ids)
        pred = cot_core.boxed_answer(text.split("</think>")[-1]) if closed else None
        rec = {"idx": row["idx"], "config": a.config, "decode": a.decode, "cot_tokens": length, "closed": closed,
               "gen_tokens": len(ids), "pred": pred, "gold": row["gold"], "correct": pred == row["gold"],
               "seconds": round(time.time() - t0, 2), "text": text, "ids": ids}
        out.write(json.dumps(rec) + "\n")
        out.flush()
        print(json.dumps({k: rec[k] for k in ("idx", "config", "cot_tokens", "closed", "correct", "seconds")}), flush=True)
    out.close()


if __name__ == "__main__":
    main()
