#!/bin/bash
# usage: tools/make_videos.sh 1 140   (오디오는 tts.py로 먼저 만들어 둔다)
set -e
R=$(cd "$(dirname "$0")/.." && pwd); A=${AUDIO_DIR:-/tmp/sq-build/audio}; S=/tmp/sq-build/slides
for n in $(seq $1 $2); do
  N=$(printf "%03d" $n); f=$R/questions/q$N.json
  [ -f $f ] || continue; [ -d $A/q$N ] || { echo "no audio $N"; continue; }
  node $R/tools/render.js $f $S/q$N
  NI=$(python3 -c "import json;print([s['kind'] for s in json.load(open('$f'))['slides']].index('notes'))")
  $R/tools/assemble.sh $S/q$N $A/q$N $R/quiz/v/q$N.mp4 $NI
  echo "video $N $(du -h $R/quiz/v/q$N.mp4 | cut -f1)"
done
