import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

import analyze  # noqa: E402
import cot_core  # noqa: E402
import run_cot  # noqa: E402


def test_cot_length_stops_at_think_end():
    assert cot_core.cot_length([5, 6, cot_core.THINK_END_ID, 7]) == (2, True)
    assert cot_core.cot_length([5, 6, 7]) == (3, False)


def test_answers_normalize():
    assert cot_core.gold_answer("so 3 + 4\n#### 1,200") == "1200"
    assert cot_core.boxed_answer("x \\boxed{7} then \\boxed{$18.00}") == "18"
    assert cot_core.boxed_answer("no box") is None


def test_eval_cohort_disjoint_from_dev():
    assert not set(cot_core.eval_indices(200)) & set(cot_core.DEV_INDICES)


def test_eval_refuses_broken_seal(monkeypatch, tmp_path):
    monkeypatch.setattr(run_cot.integrity, "check_seal", lambda pkg: ["changed: src/run_cot.py"])
    with pytest.raises(SystemExit):
        run_cot.main(["--config", "bf16", "--split", "eval", "--n", "5", "--out", str(tmp_path / "o.jsonl")])


def test_runner_refuses_overwrite(tmp_path):
    existing = tmp_path / "o.jsonl"
    existing.write_text("old\n")
    with pytest.raises(FileExistsError):
        run_cot.main(["--config", "bf16", "--split", "dev", "--out", str(existing)])
    assert existing.read_text() == "old\n"


def test_analyze_paired(tmp_path):
    def rows(lengths, closed):
        return {i: {"idx": i, "cot_tokens": n, "closed": c, "correct": True} for i, (n, c) in enumerate(zip(lengths, closed))}
    bf = rows([100, 200, 300, 400], [True] * 4)
    q = rows([110, 220, 330, 4096], [True, True, True, False])
    s = analyze.summarize(bf, q)
    assert s["rtn_longer"] == 4 and s["capped_rtn4"] == 1 and s["n_both_closed"] == 3
    assert s["ctir_pct_both_closed"] == pytest.approx(10.0)
    assert s["ctir_pct"] == pytest.approx((4756 / 4 - 250) / 250 * 100)
