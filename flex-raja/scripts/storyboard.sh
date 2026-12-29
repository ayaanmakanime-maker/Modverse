#!/usr/bin/env bash
# Turnarounds, expression library, hands, sets, and the thumbnail sheet of every shot -> storyboard/
set -e; cd "$(dirname "$0")/.."; mkdir -p storyboard
for s in raghu aai bhau pintya pandit raghu_body cast hands sets wed; do echo $s; done | xargs -P 4 -I{} npx tsx src/render/sheets.ts {} 0.6
for f in renders/sheet_{raghu,aai,bhau,pintya,pandit,raghu_body,cast,hands,sets,wed}.png; do [ -f "$f" ] && ffmpeg -y -loglevel error -i "$f" -q:v 3 "storyboard/$(basename "${f%.png}" | sed s/sheet_//).jpg"; done
F=${1:-output/FLEX_RAJA_Ep01_1080x1920_24fps.mp4}; T=$(mktemp -d); i=0
while read -r id a b; do for k in 25 60 90; do n=$((a + (b - a) * k / 100)); printf "%s %s %s\n" "$id" "$n" "$(printf %03d $i)"; i=$((i+1)); done; done < <(python3 -c 'import json; [print(s["id"], s["from"], s["from"] + s["frames"]) for s in json.load(open("data/ep01.shots.json"))["shots"]]') > "$T/l"
xargs -P 4 -L 1 bash -c 'ffmpeg -y -loglevel error -ss $(python3 -c "print($1/24)") -i "'"$F"'" -frames:v 1 -vf "scale=216:-1,drawtext=text='"'"'$0  f$1'"'"':x=4:y=4:fontsize=17:fontcolor=white:box=1:boxcolor=black@0.65" "'"$T"'/$2.png"' < "$T/l"
ffmpeg -y -loglevel error -i "$T/%03d.png" -vf "tile=15x7:padding=4:color=0x15101c" -frames:v 1 -q:v 3 storyboard/thumbnails_ep01.jpg; rm -r "$T"; ls -la storyboard
