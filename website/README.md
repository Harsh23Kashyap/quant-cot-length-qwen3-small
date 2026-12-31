# Website

Use the problem bench to compare the saved BF16 and RTN-INT4 traces.

Build the interface from the checked-in public data:

```sh
npm ci
SITE_BASE=/quant-cot-length-qwen3-small/ npx --no-install vite build
npm run check
```

Omit `SITE_BASE` for a preview at the server root. The full data generator expects the original research inputs described in the repository README.

Check a downloaded packet with `python3 tools/check_export.py <file>`.
