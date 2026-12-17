#!/bin/bash
# usage: assemble.sh slidesdir audiodir out.mp4 [notesIndex]
set -e
S=$1; A=$2; OUT=$3; NI=${4:--1}
T=$(mktemp -d); n=$(ls $A/*.mp3 | wc -l)
: > $T/list.txt
for ((i=0;i<n;i++)); do
  pad=0.7; [ "$i" = "$NI" ] && pad=4
  ffmpeg -v error -y -loop 1 -framerate 12 -i $S/s$i.png -i $A/$i.mp3 -af "apad=pad_dur=$pad" \
    -c:v libx264 -tune stillimage -preset veryfast -crf 28 -pix_fmt yuv420p -r 12 \
    -c:a aac -b:a 96k -ar 44100 -ac 1 -shortest $T/p$i.mp4
  echo "file '$T/p$i.mp4'" >> $T/list.txt
done
ffmpeg -v error -y -f concat -safe 0 -i $T/list.txt -c copy -movflags +faststart $OUT
rm -rf $T
