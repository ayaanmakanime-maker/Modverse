#!/usr/bin/env bash
# Non-interactive setup for a Claude Code cloud session (Linux container): same free packages and
# assets as setup_mac.sh, for the scheduled daily run. Idempotent; skips whatever is already there.
set -euo pipefail
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
[[ -d .venv ]] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q -r requirements.txt
mkdir -p assets/music assets/sfx
[[ -f assets/Montserrat-Bold.ttf ]] || curl -fsSL -o assets/Montserrat-Bold.ttf \
  "https://fonts.gstatic.com/s/montserrat/v31/JTUHjIg1_i6t8kCHKm4532VJOt5-QNFgpCuM70w-.ttf"
[[ -f assets/face_detection_yunet_2023mar.onnx ]] || curl -fsSL -o assets/face_detection_yunet_2023mar.onnx \
  "https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx"
ls assets/music/*/ >/dev/null 2>&1 || .venv/bin/python assets/music/fetch_music.py
chmod +x clip.sh daily.sh
echo "Cloud setup complete."
