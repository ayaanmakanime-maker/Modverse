#!/bin/bash
# The real track in one step, without rendering any picture again:   src/song.sh assets/audio/your_song.mp3 [start_seconds]
set -e; cd "$(dirname "$0")/.."; P=${PY:-.venv/bin/python}; $P src/beats.py "$@"; $P src/remix.py "$1"; $P src/mix.py song; $P src/deliver.py output/DOOMSDAY_2027_SFX_ONLY.mp4 DOOMSDAY_2027_WITH_SONG song
