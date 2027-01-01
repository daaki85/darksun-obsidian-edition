#!/bin/bash
# join.sh OUT.mp4 CRF: the whole film with the games' music, at an even quality, encoded in four parts at the same time.
# Check the size it prints (under 20 MB); raise CRF by 1 to make the film about a tenth smaller.
set -e
P=/tmp/film/piece; T=/tmp/film; OUT=$1; CRF=$2
g1="open title blank-card blank blankwalk newmap land-card land person-card person"
g2="talk-card talk raiders-card raiders chief-card chief"
g3="treasure-card treasure trigger-card trigger quest-card quest door-card door check-card check"
g4="play-card play more-card more stock wake end"
: > $P/all.txt; total=0; i=0; pids=""
for g in "$g1" "$g2" "$g3" "$g4"; do i=$((i+1)); : > $P/g$i.txt
  for n in $g; do echo "file $P/$n.mp4" >> $P/g$i.txt; total=$(echo "$total+$(ffprobe -v error -show_entries format=duration -of csv=p=0 $P/$n.mp4)" | bc); done
  echo "file $P/g$i.mp4" >> $P/all.txt
  ffmpeg -nostdin -v error -y -f concat -safe 0 -i $P/g$i.txt -an -c:v libx264 -preset medium -threads 2 -crf $CRF -g 600 -bf 8 -tune animation -pix_fmt yuv420p $P/g$i.mp4 & pids="$pids $!"
done
python3.12 $(dirname $0)/join_music.py $total & pids="$pids $!"
for p in $pids; do wait $p; done
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $P/all.txt -i $P/music.m4a -map 0:v -map 1:a -c copy -movflags +faststart $OUT
echo "$OUT $total s $(stat -c %s $OUT) bytes"
