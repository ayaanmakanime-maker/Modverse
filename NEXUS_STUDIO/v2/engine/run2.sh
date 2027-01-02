#!/bin/bash
# From performances to finished pictures of NEXUS; can be stopped and started again, finished work is kept.
# usage: run2.sh cloth|keys|render|fill|plates <names...>
cd "$(dirname "$0")/../.."; B=.venv-bpy/bin/python; N=.venv-nx/bin/python; D=v2/renders; step=$1; shift; mkdir -p v2/renders/log
for n in "$@"; do
  case $step in
    cloth) [ -f $D/cloth/$n/sim.npz ] && [ $D/cloth/$n/sim.npz -nt $D/perf/$n.npz ] && continue; $B v2/engine/cloth2.py $D/perf/$n.npz $D/cloth/$n >> v2/renders/log/cloth.log 2>&1 && $N v2/engine/cloth2_post.py $D/cloth/$n >> v2/renders/log/cloth.log 2>&1;;
    keys) $N v2/engine/between2.py keys $n 2>&1 | grep -v Fontc;;
    render) $B -u engine/nexus_render.py $D/perf/$n.json >> v2/renders/log/render.log 2>&1;;
    fill) for w in 0 1 2 3; do $N v2/engine/between2.py fill $n $w 4 >> v2/renders/log/fill.log 2>&1 & done; wait;;
    plates) $B -u v2/engine/plates.py $D/sets/$n/job.json >> v2/renders/log/plates.log 2>&1;;
  esac; echo "done $step $n $(date +%H:%M:%S)"
done
