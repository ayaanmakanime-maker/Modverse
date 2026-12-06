#!/usr/bin/env bash
# One-time setup for the TJR Vault clipping pipeline on macOS.
# Inspects what's already installed, reuses it, and asks before installing anything.
# Re-run any time; it skips what's done. ./setup_mac.sh --update refreshes yt-dlp.
set -euo pipefail
cd "$(dirname "$0")"

ask() { local reply; read -r -p "$1 [y/N] " reply; [[ "$reply" =~ ^[Yy]$ ]]; }
have() { command -v "$1" >/dev/null 2>&1; }
ok() { printf "  \033[32m✓\033[0m %s\n" "$1"; }
miss() { printf "  \033[33m•\033[0m %s\n" "$1"; }

echo "Checking your Mac..."
echo "  macOS $(sw_vers -productVersion 2>/dev/null || echo '?') on $(uname -m)"
have brew && ok "Homebrew" || miss "Homebrew not found (https://brew.sh) - needed only to install missing tools"
have ffmpeg && ok "ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}')" || miss "ffmpeg missing"
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if have "$c" && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
[[ -n "$PY" ]] && ok "Python $($PY -c 'import platform; print(platform.python_version())') ($PY)" || miss "Python 3.9+ missing"
JS=""; for r in deno node bun; do have "$r" && JS="$r" && break; done
[[ -n "$JS" ]] && ok "JavaScript runtime for YouTube downloads: $JS" || miss "No deno/node (yt-dlp needs one for YouTube)"
have ollama && ok "Ollama (optional second-opinion ranking)" || miss "Ollama not installed (optional)"
[[ -d .venv ]] && ok "Pipeline virtualenv already exists (.venv)" || miss "Pipeline virtualenv not created yet"
echo

if ! have ffmpeg; then
  if have brew && ask "Install ffmpeg with Homebrew (free, ~100 MB)?"; then brew install ffmpeg; else echo "ffmpeg is required. Stopping."; exit 1; fi
fi
if [[ -z "$PY" ]]; then
  if have brew && ask "Install Python 3.12 with Homebrew?"; then brew install python@3.12; PY=python3.12; else echo "Python 3.9+ is required. Stopping."; exit 1; fi
fi
if [[ -z "$JS" ]]; then
  if have brew && ask "Install deno (small, lets yt-dlp read YouTube pages)?"; then brew install deno; else echo "  Skipped: YouTube downloads may fail; Kick/TikTok/Instagram and --source-file still work."; fi
fi

if [[ ! -d .venv ]]; then
  if ask "Create a private Python environment here and install the free packages (yt-dlp, faster-whisper, OpenCV; ~400 MB)?"; then
    "$PY" -m venv .venv
    .venv/bin/pip install -q --upgrade pip
    .venv/bin/pip install -q -r requirements.txt
    ok "Packages installed"
  else
    echo "Packages are required. Stopping."; exit 1
  fi
elif [[ "${1:-}" == "--update" ]]; then
  .venv/bin/pip install -q --upgrade yt-dlp && ok "yt-dlp updated"
else
  .venv/bin/pip install -q -r requirements.txt && ok "Packages up to date"
fi

mkdir -p assets assets/music assets/sfx
if [[ ! -f assets/Montserrat-Bold.ttf ]]; then
  curl -fsSL -o assets/Montserrat-Bold.ttf "https://fonts.gstatic.com/s/montserrat/v31/JTUHjIg1_i6t8kCHKm4532VJOt5-QNFgpCuM70w-.ttf" \
    && ok "Montserrat Bold font (Google Fonts, SIL Open Font License)" || miss "Font download failed; a system font will be used"
fi
if [[ ! -f assets/face_detection_yunet_2023mar.onnx ]]; then
  curl -fsSL -o assets/face_detection_yunet_2023mar.onnx "https://huggingface.co/opencv/face_detection_yunet/resolve/main/face_detection_yunet_2023mar.onnx" \
    && ok "YuNet face detector (OpenCV Zoo, 230 KB)" || miss "Face model download failed; OpenCV's built-in detector will be used"
fi

MODEL=$(.venv/bin/python -c 'import json; print(json.load(open("config.json"))["transcription"]["model"])')
if [[ ! -d "$HOME/.cache/huggingface/hub/models--Systran--faster-whisper-${MODEL}" ]]; then
  if ask "Download the Whisper '${MODEL}' speech model now (~480 MB, one time)? (Otherwise it downloads on the first run.)"; then
    .venv/bin/python -c "from faster_whisper import WhisperModel; WhisperModel('${MODEL}', device='cpu', compute_type='int8')" && ok "Whisper model ready"
  fi
else
  ok "Whisper '${MODEL}' model already downloaded"
fi

if have ollama; then
  LLM=$(.venv/bin/python -c 'import json; print(json.load(open("config.json"))["highlights"]["llm"]["model"])')
  if ! ollama list 2>/dev/null | grep -q "^${LLM%%:*}"; then
    if ask "Optional: pull local model '${LLM}' for second-opinion ranking (~4.7 GB)?"; then ollama pull "$LLM"; fi
  else
    ok "Ollama model $LLM available"
  fi
fi

if ! ls assets/music/*/ >/dev/null 2>&1; then
  if ask "Download the 15 CC0 background tracks listed in assets/music/tracks.json (~45 MB, no licence fee or credit needed)?"; then
    .venv/bin/python assets/music/fetch_music.py
  fi
else
  ok "Background music library present"
fi

chmod +x clip.sh daily.sh install_daily_mac.sh
echo
echo "Setup complete."
echo "  One video:        ./clip.sh \"https://kick.com/tjr/videos/VIDEO_ID\""
echo "  Today's 3 Reels:  ./daily.sh"
echo "  Every day:        ./install_daily_mac.sh   (runs daily.sh automatically each morning)"
