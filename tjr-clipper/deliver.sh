#!/usr/bin/env bash
# Hand out the day's Reels one at a time: ./deliver.sh next | mark REEL | status
set -euo pipefail
cd "$(dirname "$0")"
exec .venv/bin/python -m clipper.deliveries "$@"
