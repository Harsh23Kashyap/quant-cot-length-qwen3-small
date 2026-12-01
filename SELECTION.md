# Paper selection

Checked 2026-12-01. Harsh asked for speed (1 Dec): at most 2 candidates, take the first that passes the feasibility gate. No pre-screen file exists at tracker/eligibility/minjia-zhang-uiuc.json (checked 2026-12-01), so nothing was inherited. Candidates came from the arXiv author listing (export.arxiv.org, sorted by date), read in order, filtered for a result that can show at small scale on a CPU.

## Candidate 1: Quantization Inflates Reasoning: Token Inflation as a Hidden Cost of Low-Bit Reasoning Models

- Venue and year: arXiv preprint 2606.25519v2, 2026 (ACL-style template; no venue stated)
- Authors: Xinyu Lian (UIUC), Walid Krichene (Microsoft), Beichen Huang (UIUC), Masahiro Tanaka (Anyscale), Olatunji Ruwase (Snowflake), Li Zhang (Microsoft), Minjia Zhang (UIUC), from the author block in the arXiv source main.tex. Minjia Zhang is last author; Xinyu Lian is his PhD student per the school news note.
- Open access: https://arxiv.org/abs/2606.25519v2, license CC BY 4.0 (arXiv abs page)
- Code: none released. The PDF and source contain no repository link. The study uses public tools (vLLM, RTN, GPTQ, AWQ, HQQ, ParoQuant).
- Data: GSM8K (openai/gsm8k on Hugging Face, MIT), plus AIME25, GPQA-Diamond, BBH, LiveCodeBench, MBPP. Only GSM8K is needed for the reproduced cell.
- Feasibility gate:
  - Authorship: pass (UIUC affiliation, last author)
  - Access: pass (arXiv PDF and LaTeX source, CC BY 4.0)
  - Artifact: partial. No authors' code; the RTN baseline (group size 128, weight-only, no calibration) and the CTIR metric (Eq. 3) are short and fully specified, so they can be reimplemented with pip packages (torch, transformers, datasets).
  - Data: pass (GSM8K, MIT, public)
  - Compute fit: pass at reduced scale. The paper used Qwen3-4B-Thinking-2507 on vLLM GPUs. A CPU run with Qwen3-0.6B (Apache-2.0) in thinking mode, BF16 vs RTN-INT4 g128 fake quantization, greedy decoding, on a fixed GSM8K test subset is a token count study, not a timing study. Estimated cost is unrun: 2 configurations x 20 to 30 problems x about 1,000 CoT tokens each.
  - Scale: open. The paper's smallest model (Qwen3-4B) shows the largest INT4 RTN inflation on GSM8K (1,139 to 1,548 CoT tokens, +35.9%); whether a 0.6B model shows it is the point of the run.
  - Result: PASS
- Substance scores: scientific value 22/30, centrality 20/25 (efficiency algorithms and reasoning models are listed interests; his student is first author), headroom 15/20 (only 3 models; no small-model or per-instance paired analysis on GSM8K), scale invariance 10/15 (inflation is measured in tokens, so it does not depend on hardware), application and fit 8/10. Total 75/100.

## Candidate 2: Hidden States as Early Signals: Step-level Trace Evaluation and Pruning for Efficient Test-Time Scaling (STEP)

- Venue and year: arXiv preprint 2601.09093v2, 2026
- Authors: Zhixiang Liang, Beichen Huang, Zheng Wang, Minjia Zhang (arXiv listing; affiliations not checked because the paper failed the gate first)
- Open access: https://arxiv.org/abs/2601.09093v2, arXiv non-exclusive distribution license
- Code: https://github.com/Supercomputing-System-AI-Lab/STEP, Apache-2.0 (LICENSE file read via raw.githubusercontent.com)
- Data: reasoning benchmarks (not checked further)
- Feasibility gate:
  - Authorship: pass (listed author)
  - Access and artifact: pass
  - Compute fit: fail. The headline claim is a 45% to 70% end-to-end latency reduction, with pruning triggered when GPU memory fills with KV cache. That is a wall-clock, GPU-memory claim, which the card excludes.
  - Result: FAIL
- Substance scores: not scored after the gate failure.

## Chosen paper

Chosen: Candidate 1, "Quantization Inflates Reasoning" (arXiv 2606.25519v2). It is the first candidate that passed the gate. The reproduced result is the INT4 RTN GSM8K cell of Table 2 (CoT tokens and CTIR versus BF16), re-measured at small scale on a CPU with Qwen3-0.6B. Caveat: no authors' code exists, so the quantizer and the metric are reimplemented from the paper text, and the scale change (4B to 0.6B, full GSM8K to a subset) is a stated difference, not a faithful copy.
