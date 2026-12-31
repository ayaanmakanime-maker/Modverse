#!/bin/bash
# Everything after the 3D shots, in order. Finished chunks are kept, so it can be stopped and started again.   src/final.sh
cd "$(dirname "$0")/.."; unset ALIAS; P=${PY:-.venv/bin/python}; export S=1; say() { echo "== $(date -u +%T) $*"; }
say reflection plates; TYPE=1 $P src/comp.py plate; TYPE=0 $P src/comp.py plate
say film; TYPE=1 $P src/comp.py film renders/final.mkv
say cover; $P src/cover.py
say film without words; TYPE=0 REUSE=renders/final.mkv.parts $P src/comp.py film renders/clean.mkv
say FINAL DONE
