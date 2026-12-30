#!/bin/bash
# Renders the "2 days to go" reel (9:16) in four parts at once and adds the soundtrack.
cd "$(dirname "$0")"; mkdir -p out assets/v4; C=(0 145 300 460 777)
python3 music_v4.py ../tjr-clipper/assets/music/hype/cauliflower-day-27.m4a assets/v4/audio.wav &
for i in 0 1 2 3; do node capture.js portrait out/v4_$i.mp4 --page teaser4.html --frames ${C[i]},${C[i+1]} & done; wait
for i in 0 1 2 3; do echo "file 'v4_$i.mp4'"; done > out/v4.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i out/v4.txt -i assets/v4/audio.wav -af "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.82:level=false" -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/Nirmaan27_2_days_to_go_reel.mp4
rm -f out/v4_0.mp4 out/v4_1.mp4 out/v4_2.mp4 out/v4_3.mp4 out/v4.txt; ls -la out/Nirmaan27_2_days_to_go_reel.mp4
