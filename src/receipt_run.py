"""Run one run_cot.py call and keep a gzip receipt next to its output: receipt_run.py <receipt.json.gz> -- <run_cot args>."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

import cot_core  # noqa: E402


def main():
    receipt, args = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
    cmd = [sys.executable, os.path.join(PKG, "src", "run_cot.py")] + args
    r = integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=7200,
                                   inputs=[cot_core.GSM8K_TEST, os.path.join(cot_core.MODEL_DIR, "model.safetensors")])
    print(f"returncode={r['returncode']} seconds={r['seconds']} timed_out={r['timed_out']}")
    sys.exit(0 if r["returncode"] == 0 else 1)


if __name__ == "__main__":
    main()
