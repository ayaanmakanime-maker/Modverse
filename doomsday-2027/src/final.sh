#!/bin/bash
# Everything after the 3D shots, in order. Finished chunks are kept, so it can be stopped and started again.   src/final.sh
cd "$(dirname "$0")/.."; unset ALIAS; P=${PY:-.venv/bin/python}; export S=1 CRF=10 NOJOIN=1; say() { echo "== $(date -u +%T) $*"; }
say reflection plates; TYPE=1 $P src/comp.py plate; TYPE=0 $P src/comp.py plate
say film; TYPE=1 $P src/comp.py film renders/final.mkv
say cover; $P src/cover.py
say master encode; $P src/encode.py renders/final.mkv.parts renders/final_h264.mp4 20.4
$P src/deliver.py renders/final_h264.mp4 DOOMSDAY_2027_SFX_ONLY sfx; $P src/deliver.py renders/final_h264.mp4 DOOMSDAY_2027_GUIDE_BEAT beat; say WITH WORDS DONE
say film without words; TYPE=0 REUSE=renders/final.mkv.parts $P src/comp.py film renders/clean.mkv
say clean encode; $P src/encode.py renders/clean.mkv.parts renders/clean_h264.mp4 20.4; $P src/deliver.py renders/clean_h264.mp4 DOOMSDAY_2027_CLEAN sfx
say FINAL DONE
