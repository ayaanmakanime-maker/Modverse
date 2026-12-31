#!/usr/bin/env bash
# hero shot: every frame while things fall and lock; the slow hold at full size, every third frame (in-betweens are flowed later)
cd "$(dirname "$0")/blender"; PY=../../.venv-bpy/bin/python
$PY world.py -- w=720 h=1280 spp=12 sub=9 a=0 b=150 out=world 2>&1 | grep --line-buffered -E "@@|Error|error"
