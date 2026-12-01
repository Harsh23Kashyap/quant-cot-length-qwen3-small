# Ideas

## Candidates

1. Broad shift or runaway tail. Re-measure RTN-INT4 inflation at 0.6B with paired per-problem differences and a capped-span count, to tell whether CTIR comes from most problems writing a little more or a few problems looping to the cap. Cost: 2 configurations on one cohort, no new quantizer.
2. Group-size sweep. Hold INT4 RTN fixed and vary the group size (32, 64, 128) to see whether inflation tracks quantization error monotonically. Cost: 4 configurations, so about twice candidate 1.
3. Correctness-conditioned inflation at 0.6B. Repeat the paper's Appendix E split (BF16-right against BF16-wrong) at a smaller scale. The paper already does this at 30B, so it adds little.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, arXiv 2606.25519v2: it reports CTIR as a ratio of means (Eq. 3) and a correctness split (Appendix E), but in the PDF text it gives no paired per-problem statistic and no count of spans that hit the decoding cap on GSM8K. Candidate 3 is covered by that appendix. Candidates 1 and 2 are not covered by anything read so far, which is a weak claim at this depth.

## Chosen hypothesis

Candidate 1. Mechanism: RTN-INT4 adds weight error that makes the model less certain at intermediate steps, so it re-checks and restates work. If that is the mechanism, the extra tokens are spread over most problems, and the paired per-problem difference (RTN-INT4 minus BF16 CoT tokens) has a median above zero. The rival mechanism is degeneration: quantization pushes a few problems into repetition loops that run to the cap, while most problems are unchanged.

Outcomes that can be told apart on the sealed cohort:
- Broad shift: the paired median difference is above zero with a 95% interval that excludes zero, and CTIR stays above zero after dropping problems where either configuration hit the cap.
- Runaway tail: CTIR over all problems is above zero, but the paired median interval includes zero, and RTN-INT4 has more capped spans than BF16.
- No inflation: the paired median sits inside the equivalence margin and CTIR over all problems is at or below zero.
