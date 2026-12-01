# Unslop review

Signs list: Unslop `references/signs.md` by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at: `qa/screenshots/desktop-home.png`, `qa/screenshots/tablet-text-200.png` from the final QA run, and `qa/screenshots/phone-text-250.png` from an earlier failing run (3 screenshots in all).

## Found and fixed

- Visuals: the scatter chart filled most of the desktop width, so its axis labels rendered far larger than the body text. Capped the chart at 26rem.
- Type: the rotated y-axis label inside the chart was flagged at 200% text as a squeezed column. Removed it and put the axis key in a plain sentence above the chart.
- Spacing: at 250% text the picker, its select and the problem list overflowed the phone width, and the h1 pushed past the viewport on the word "quantization". Gave the picker a `minmax(0, 1fr)` column, made the select fill it, reduced the h1 minimum size and changed side padding to `min(1.5rem, 4vw)`.
- Copy: trace excerpts kept leading spaces from the model output, so first lines looked indented. Switched to `pre-line`, which keeps the model's line breaks and drops the extra spaces.
- Copy: one contrast-framed sentence in the paper half ("not only how accurate they are") rewritten as a plain statement.

## Checked and absent

No gradients, glows, blobs, emoji, badges, pills, uppercase tracked labels, exclamation marks or hype words. Headings use weight 400 and labels 500. The clay accent has one meaning, RTN-INT4, plus the "Our run" tag and the selected problem; BF16 is a neutral slate. One chart with two dot colours and a dashed equal-length diagonal. No motion on load; the one playback is user-started, 12 steps, and stops.

## Left as is

- The load status line ("Saved results loaded") stays visible under the masthead. Hiding it visually made the QA runner flag it as squeezed text, so it stays as a small muted line.
- The GSM8K question text is not shown; problems are identified by test-set row number (time box).
