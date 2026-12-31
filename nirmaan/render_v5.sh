#!/bin/bash
# Renders the "1 day to go" reel (9:16) in short chunks, four at a time, and adds the soundtrack. About 5 minutes.
# After changing one scene, pass just the chunks it covers (start frames, multiples of 60): ./render_v5.sh 420 480
cd "$(dirname "$0")"; mkdir -p out/v5 assets/v5; N=840; STEP=60; O=out/Nirmaan27_1_day_to_go_reel.mp4
python3 music_v5.py ../tjr-clipper/assets/music/hype/progress.m4a assets/v5/audio.wav &
for a in ${@:-$(seq 0 $STEP $((N-1)))}; do echo "$(printf %04d $a) $a,$((a+STEP))"; done | xargs -P 4 -L 1 sh -c 'node capture.js portrait out/v5/$0.mp4 --page teaser5.html --frames $1' > /dev/null; wait
for ((a=0;a<N;a+=STEP)); do echo "file 'v5/$(printf %04d $a).mp4'"; done > out/v5.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i out/v5.txt -i assets/v5/audio.wav -af "loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,alimiter=limit=0.82:level=false" -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart $O
rm -f out/v5.txt; ls -la $O
