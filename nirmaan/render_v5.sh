#!/bin/bash
# Renders the "1 day to go" reel (9:16) in four parts at once and adds the soundtrack.
cd "$(dirname "$0")"; mkdir -p out assets/v5; C=(${CUTS:-0 210 385 545 840}); O=out/Nirmaan27_1_day_to_go_reel.mp4
python3 music_v5.py ../tjr-clipper/assets/music/hype/progress.m4a assets/v5/audio.wav &
for i in 0 1 2 3; do node capture.js portrait out/v5_$i.mp4 --page teaser5.html --frames ${C[i]},${C[i+1]} & done; wait
for i in 0 1 2 3; do echo "file 'v5_$i.mp4'"; done > out/v5.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i out/v5.txt -i assets/v5/audio.wav -af "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.82:level=false" -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $O
rm -f out/v5_0.mp4 out/v5_1.mp4 out/v5_2.mp4 out/v5_3.mp4 out/v5.txt; ls -la $O
