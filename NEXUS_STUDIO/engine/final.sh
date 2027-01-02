#!/bin/bash
# full-size scenes of the film, one after the other, at low priority: final.sh <log> <scene names separated by commas>
cd "$(dirname "$0")/.." && KEEP=1 NXSTRICT=1 CRF=${CRF:-11} nice -n ${NICE:-10} .venv-nx/bin/python engine/make.py shots "$2" 1.0 > "$1" 2>&1
