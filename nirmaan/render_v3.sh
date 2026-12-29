#!/bin/bash
# Renders the v3 teaser in both formats (two halves each, in parallel) and adds the soundtrack.
cd "$(dirname "$0")"; mkdir -p out; N=669; M=330
for f in landscape portrait; do node capture.js $f out/v3_${f}_a.mp4 --page teaser3.html --frames 0,$M & node capture.js $f out/v3_${f}_b.mp4 --page teaser3.html --frames $M,$N & done; wait
for f in landscape portrait; do printf "file 'v3_${f}_a.mp4'\nfile 'v3_${f}_b.mp4'\n" > out/v3_$f.txt
  ffmpeg -loglevel error -y -f concat -safe 0 -i out/v3_$f.txt -i assets/v3/audio.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v libx264 -preset medium -crf 21 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out/Nirmaan27_teaser_v3_$f.mp4 & done; wait; ls -la out
