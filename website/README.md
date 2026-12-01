# website

The study page: each chain of thought drawn as a tape against the 4,096-token cap, BF16 above RTN-INT4, for the 68 cohort problems, with a filter, a compare picker, playback and an export.

- `npm ci`, then `npm run build` (runs `build/project_data.py`, which checks result hashes before projecting the data, then Vite) and `npm run check` (`build/check_projection.py`).
- `SITE_BASE` sets the base path (default `./`).
- `tools/check_export.py <file>` accepts or rejects an exported comparison file.
- Design notes: `UI-SPEC.md`, `UNSLOP_REVIEW.md`.

`build/project_data.py` reads the GSM8K parquet from `../../cache/`, the shared download folder beside the package.
