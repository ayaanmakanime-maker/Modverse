#!/bin/sh
# contact sheets for several scene groups at once: sh scripts/sheet.sh N SCALE "S01,S02" "S03" ...
n=$1; sc=$2; shift 2
for s in "$@"; do npx tsx src/render/render.ts contact --scenes "$s" --n "$n" --scale "$sc" 2>&1 | grep -v "^$" | tail -n 6 & done
wait
