#!/usr/bin/env bash
# every 3D shot in order of importance; finished frames are skipped, so it can be stopped and started again
cd "$(dirname "$0")/blender"; PY=../../.venv-bpy/bin/python; while pgrep -f "world.py -- w=720" > /dev/null; do sleep 2; done
r() { echo "== $(date -u +%T) $*"; $PY "$@" 2>&1 | grep --line-buffered -E "@@|Error|error"; }
B="w=720 h=1280 spp=9"; H="w=1080 h=1920"
r clock.py -- shot=front n=30 first=.2 tick=.4 $B
r numerals.py -- what=2026 shot=burst n=60 cells=92 $B
r clock.py -- shot=pull n=19 start=56 first=.52 $B
r counter.py -- shot=sec from=56 to=57 tick=.10 n=13 out=sec_57 $B
r counter.py -- shot=sec from=57 to=58 tick=.10 n=13 out=sec_58 $B
r counter.py -- shot=sec from=58 to=59 tick=.10 n=13 out=sec_59 $B
r counter.py -- shot=row from=23:59:56 to=23:59:57 n=13 tick=.10 $B
r city.py -- n=42 $B
r clock.py -- shot=close n=27 first=.45 start=59 $B
r numerals.py -- what=glass shot=burst n=25 $B
r numerals.py -- what=crown shot=burst n=25 $B
r counter.py -- shot=zero n=22 tick=.12 $B
r clock.py -- shot=wide n=31 step=2 $B
r clock.py -- shot=macro n=19 step=2 $B
r clock.py -- shot=gears n=19 step=2 $B
r numerals.py -- what=2027 shot=line n=2 f=0 spp=20 $H
for L in gold lava ice marble; do r clock.py -- shot=front look=$L n=30 first=.2 tick=.4 f=4 spp=16 $H; done
r world.py -- $H spp=12 sub=9 a=150 b=217 step=3 out=world_hold
r numerals.py -- what=2026 shot=wide n=15 step=2 $B
r numerals.py -- what=2026 shot=macro n=11 step=2 $B
echo "== $(date -u +%T) ALL DONE"
