# Gap

## Demonstrated

arXiv 2606.25519v2 shows that weight-only INT4 and INT3 post-training quantization of reasoning models can keep final-answer accuracy close to BF16 while the chain of thought gets longer. The headline cell: Qwen3-4B-Thinking-2507 on all 1,319 GSM8K test problems, greedy decoding on vLLM, mean CoT grows from 1,139 tokens (BF16) to 1,548 tokens under RTN-INT4 with group size 128 (CTIR +35.9%), while accuracy falls from 94.0 to 91.0. The same direction holds for Qwen3-30B-A3B (865 to 1,098 tokens, +27.0%). Assumptions: greedy decoding, a fixed prompt, CTIR computed as a ratio of dataset means, and only 2 models in Table 2, the smallest at 4B parameters.

## Reproducible here

The RTN quantizer and the CTIR metric are fully specified in the text, so both can be reimplemented without the authors' code (none is released). A 0.6B Qwen3 model in thinking mode runs on this laptop through mlx. A token count does not depend on hardware, so the CPU or Apple GPU setting changes cost, not the measured quantity. The full 4B cell over 1,319 problems is out of reach in the time box; a smaller model on a GSM8K subset is in reach.

## Weakness

- CTIR is a ratio of means over the whole dataset. A few runaway traces (a span that loops until the cap) can drive it, and the paper reports no per-instance paired statistic, no interval and no count of capped spans on GSM8K.
- No model below 4B is tested, though the 4B model inflates more than the 30B one (+35.9% against +27.0% on GSM8K under RTN-INT4), so the size trend is open.
- The decoding cap is not stated, so a truncated trace and a long finished trace are not told apart.

## Prior work

Not searched (quick depth). Within the paper itself, Appendix E already splits instances by BF16 correctness and reports CTIR per subset, so a correctness-conditioned view is not new. The paper's Section 7 tests prompting and repetition penalty as mitigations. Nothing in the reading reports a paired median or a capped-span count for GSM8K.

## Outcomes

- Useful: on the sealed cohort, RTN-INT4 Qwen3-0.6B shows a paired per-problem CoT increase whose interval excludes zero, and we can say whether a handful of runaway spans or a broad shift carries it.
- Tie: the paired median difference sits inside the equivalence margin; the paper's ordering does not show at 0.6B under this setting.
- Failure: the pipeline fails its sanity checks (BF16 accuracy or span closure), so no statement about inflation can be made.
