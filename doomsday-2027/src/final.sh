#!/bin/bash
# Everything after the pictures are prepared, in order. Finished chunks are kept, so it can be stopped and started again.   src/final.sh
cd "$(dirname "$0")/.."; unset ALIAS CUT; P=${PY:-.venv/bin/python}; export S=1 CRF=${CRF:-11} NOJOIN=1; say() { echo "== $(date -u +%T) $*"; }; F=renders/doom.mkv; C=renders/doomclean.mkv
say reflection plates; TYPE=1 $P src/comp.py plate; TYPE=0 $P src/comp.py plate
say film; TYPE=1 $P src/comp.py film $F
say cover; $P src/cover.py
say encode; $P src/encode.py $F.parts renders/doom_h264.mp4 20.4
$P src/deliver.py renders/doom_h264.mp4 DOOMSDAY_2027_FINAL song; $P src/deliver.py renders/doom_h264.mp4 DOOMSDAY_2027_SFX_ONLY sfx; say WITH WORDS DONE
say film without words; TYPE=0 REUSE=$F.parts $P src/comp.py film $C
say clean encode; $P src/encode.py $C.parts renders/doomclean_h264.mp4 20.4; $P src/deliver.py renders/doomclean_h264.mp4 DOOMSDAY_2027_CLEAN song
say FINAL DONE
