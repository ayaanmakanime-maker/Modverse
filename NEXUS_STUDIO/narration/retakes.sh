#!/bin/bash
# second and third takes of the weaker lines, then the crowd (one after the other: the model needs about 12 GB of memory)
cd "$(dirname "$0")/.."; P=../flex-raja/.venv-vox/bin/python
FIRST=1 THREADS=4 nice -n 3 $P narration/act.py act 0 1 N29,N01,N22,N02,N27,N07,N04 2
THREADS=4 nice -n 3 $P narration/act.py crowd 0 1
echo ALLDONE
