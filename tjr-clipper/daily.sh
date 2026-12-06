#!/usr/bin/env bash
# Three story-driven Reels a day from TJR's Kick streams. No URL needed.
#   ./daily.sh              discover, pick, render; results in TJR_Clips/daily/<date>/
#   ./daily.sh --shortlist  rank only (writes shortlist.json)
#   ./daily.sh --picks F    render a reviewed list
set -euo pipefail
cd "$(dirname "$0")"
[ -d .venv ] || { echo "Run ./setup_mac.sh (or setup_cloud.sh) first."; exit 1; }
[ -n "$(ls assets/music/*/ 2>/dev/null)" ] || .venv/bin/python assets/music/fetch_music.py || true
exec .venv/bin/python -m clipper.daily "$@"
