#!/usr/bin/env bash
# TJR Vault publishing system. ./vault.sh help
set -euo pipefail
cd "$(dirname "$0")"
[[ -x .venv/bin/python ]] || { echo "Run ./setup_mac.sh first."; exit 1; }
exec .venv/bin/python -m clipper.vault "$@"
