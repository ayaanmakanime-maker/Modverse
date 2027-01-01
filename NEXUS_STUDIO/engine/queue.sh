#!/bin/bash
# renders the key frames of all scenes one after the other; can be stopped and started again, finished frames are kept
cd "$(dirname "$0")/.."; mkdir -p renders/cy
for n in "$@"; do .venv-bpy/bin/python -u engine/nexus_render.py renders/perf/$n.json >> renders/cy/log.txt 2>&1; echo "DONE $n $(date +%H:%M)" >> renders/cy/done.txt; done
