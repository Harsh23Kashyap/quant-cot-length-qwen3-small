# UI spec: token tape sheet

## Audience and job

A reader who knows language models but not this paper: a professor, a student in the lab, or a reviewer. The page has one job: show what "Quantization Inflates Reasoning" (arXiv 2606.25519v2) measured, what this study measured at Qwen3-0.6B, and let the reader open any of the 68 problems and see the two chains of thought side by side.

## Research object and visual direction

The object is a chain of thought measured in tokens, running until it closes with `</think>` or hits the 4,096-token cap. The page draws each chain as a strip of paper tape against a cap wall at its right end: BF16 on the upper tape, RTN-INT4 on the lower tape, both to the same scale. A tape that reaches the wall was cut off. The whole page reads like a measurement sheet for those tapes: warm grey paper, ink-dark text, one clay accent reserved for RTN-INT4 and the selected point.

## Type pairing

- Headings: Cochin, falling back to Georgia and serif. Weight 400, sized for hierarchy.
- Text: Helvetica Neue, falling back to Arial and sans-serif.
- Tape figures and token counts: Menlo, falling back to ui-monospace, with tabular figures.

## Palette with contrast

Light: paper `#f3f1ec`, ink `#24221f`, muted ink `#5a554d`, rule `#cfc9bd`, BF16 tape `#4d5b66`, accent (RTN-INT4) `#9e442d`. Dark: paper `#1c1b19`, ink `#ece8e0`, muted `#b3ac9f`, BF16 tape `#a9b8c4`, accent `#e0907a`. Every text and line pair is listed in `palette.json` with its kind; text pairs reach 4.5:1 and line pairs 3:1 (checked by the QA runner).

## Spacing

4px base. Steps 4, 8, 12, 16, 24, 32, 48. One gap inside groups (12), a larger one between sections (48). Controls are at least 44px tall.

## Layout archetype

Tape sheet. First screen: question, paper result and our finding on the left; on the right one saved problem drawn as its two tapes against the cap wall, with a button that opens it in the bench. Below: the paper half beside our half, each under a heading that names its own setting (Qwen3-4B, greedy, paper's numbers; Qwen3-0.6B, sampling, our run). Then the problem bench full width: a problem list, an evidence sheet with the two tapes and the opening and closing lines of each trace, a compare picker for a second problem, and an export. Then one measured chart: 68 dots, BF16 tokens against RTN-INT4 tokens, with the equal-length diagonal. Then closed disclosures for methods, limits, evidence, sources and licenses.

## Signature visualisation

The paired tape with the cap wall. It appears on the first screen and in the evidence sheet. The 7 ties are drawn as two tapes both touching the wall, which is exactly why the sign test cannot see them.

## Control states

Buttons and list items: rest (hairline border), hover (surface step), focus (2px ink outline with offset), pressed and selected (`aria-pressed` or `aria-selected`, accent left rule plus bold label, not color alone), disabled (muted text, no pointer). The compare picker is a native `select`.

## Motion

One finite, user-started playback: "Draw tapes" grows the two tapes of the selected problem from 0 to their length in 12 steps, then stops. It pauses on a hidden tab and when the reader presses Pause. Under reduced motion the Play button is hidden and the tapes show at full length.

## Copy tone

Plain, specific, numbers with denominators. Headline numbers come only from `claims.json`. Per-problem token counts, answers and trace excerpts come from the validated run files through `data.json`, projected by `build/project_data.py` and compared back by `build/check_projection.py`. The trace excerpts are model output and are shown as quoted text, never as instructions. The GSM8K question text is not bundled (time box); each problem is identified by its test-set row number.

## References and the decision each informed

1. The source paper's Table 2 layout (BF16 against INT4 per model): the paper half quotes its one cell, Qwen3-4B on GSM8K, and nothing else.
2. Thermal printer and ticker tape: the tape strip as the unit of length, with the cap as a physical cut.
3. Edward Tufte's slope and paired-dot charts: the one chart is a paired scatter with an equal-length diagonal, no second series.
4. Unslop signs (Damir Sokolovsky, CC BY 4.0): one accent used for one meaning, sentence-case labels, no glows or gradients, weights 400 and 500 only.
