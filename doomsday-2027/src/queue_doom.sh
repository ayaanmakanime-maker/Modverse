#!/usr/bin/env bash
# the 3D shots the Doom cut uses besides the world, the 2026 burst, the clock and 23:59:57 to 59
cd "$(dirname "$0")/blender"; PY=../../.venv-bpy/bin/python; while pgrep -f "bpy/bin/python (world|numerals|clock|city|counter).py" > /dev/null; do sleep 1; done
r() { echo "== $(date -u +%T) $*"; $PY "$@" 2>&1 | grep --line-buffered -E "@@|Error|error"; }
B="w=720 h=1280 spp=9"
r counter.py -- shot=zero n=36 kn=22 b=33 tick=.12 $B
r numerals.py -- what=2026 shot=macro n=11 b=5 step=2 $B
r counter.py -- shot=row from=23:59:56 to=23:59:57 n=13 b=10 tick=.10 $B
r numerals.py -- what=glass shot=burst n=25 b=22 $B
echo "== $(date -u +%T) ALL DONE"
