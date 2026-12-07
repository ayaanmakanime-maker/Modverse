#!/usr/bin/env bash
# Multi-platform hub: discover -> authorised media -> clips -> review queue. ./hub.sh --help
set -euo pipefail
cd "$(dirname "$0")"
[[ -x .venv/bin/python ]] || { echo "Run ./setup_mac.sh first."; exit 1; }
exec .venv/bin/python -m clipper.hub "$@"
