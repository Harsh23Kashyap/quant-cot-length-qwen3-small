"""Shared pieces: GSM8K loading, cohort rule, prompt, RTN quantizer choice, CoT span counting, answer check."""
import re

import pyarrow.parquet as pq

CACHE = "../../cache"
MODEL_DIR = f"{CACHE}/models/Qwen/Qwen3-0.6B"
GSM8K_TEST = f"{CACHE}/datasets/openai-gsm8k/main/test-00000-of-00001.parquet"
PROMPT_SUFFIX = "Please reason step by step, and put your final answer within \\boxed{}."
THINK_END_ID = 151668  # "</think>" in the Qwen3 tokenizer
DEV_INDICES = list(range(0, 10))
MAX_NEW_TOKENS = 4096
SEED = 20261201
SAMPLING = {"temp": 0.6, "top_p": 0.95, "top_k": 20, "min_p": 0.0}  # Qwen3-0.6B model card, thinking mode
GROUP_SIZE = 128
BITS = 4


def eval_indices(n):
    """Evaluation cohort: GSM8K test rows 10 .. 10+n-1, disjoint from the development slice."""
    return list(range(10, 10 + n))


def load_rows(indices):
    table = pq.read_table(GSM8K_TEST).to_pylist()
    return [{"idx": i, "question": table[i]["question"], "gold": gold_answer(table[i]["answer"])} for i in indices]


def gold_answer(answer_field):
    return normalize(answer_field.split("####")[-1])


def normalize(s):
    s = s.strip().replace(",", "").replace("$", "").rstrip(".")
    try:
        v = float(s)
        return str(int(v)) if v == int(v) else str(v)
    except ValueError:
        return s


def boxed_answer(text):
    hits = re.findall(r"\\boxed\{([^{}]*)\}", text)
    return normalize(hits[-1]) if hits else None


def cot_length(token_ids):
    """Tokens before </think>. Returns (length, closed). An unclosed span counts every generated token."""
    if THINK_END_ID in token_ids:
        return token_ids.index(THINK_END_ID), True
    return len(token_ids), False


def is_quant_target(path, module):
    """Weight-only: quantize Linear layers; keep the tied embedding / output head in BF16."""
    import mlx.nn as nn
    return isinstance(module, nn.Linear)
