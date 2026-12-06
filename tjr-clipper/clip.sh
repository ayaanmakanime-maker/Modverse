#!/usr/bin/env bash
# Usage: ./clip.sh "SOURCE_URL" [--max-clips N] [--source-file FILE] [--clips picks.csv] [--redo]
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -x .venv/bin/python ]]; then echo "Run ./setup_mac.sh first."; exit 1; fi
.venv/bin/python -m clipper "$@"
OUT=$(.venv/bin/python -c 'import json,os; print(os.path.expanduser(json.load(open("config.json"))["output_dir"]))')
if [[ -f "$OUT/dashboard.html" ]] && command -v open >/dev/null 2>&1; then open "$OUT/dashboard.html"; fi
