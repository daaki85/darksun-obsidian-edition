#!/bin/bash
# scene.sh NAME: one scene of the finished map played on Recompiled, filmed to /tmp/trailer/raw/NAME.mkv
. /tmp/film/game.sh; P="python3 /tmp/film/tools/play.py"
film() { ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 30 -video_size 1920x1080 -i :55+5,28 -c:v libx264rgb -qp 0 -preset ultrafast /tmp/trailer/raw/$1.mkv </dev/null & RP=$!; sleep .6; T0=$(date +%s.%N); }
stop() { sleep ${1:-1}; kill -INT $RP; wait $RP; }
mark() { echo "$1 $(echo "$(date +%s.%N)-$T0" | bc)" | tee -a /tmp/film/marks.txt; }
eye() { $P click $1 $2 3; sleep .4; $P click $1 $2 3; sleep .4; }
case $1 in
load) cp /tmp/film/dry-well.json ../obsidian-edition/areas/sl/; loadsl selling-junk-celgor; python3 healparty.py;;
start) timeout 60 python3 startat.py 0x62 84 82 | tail -1; timeout 20 python3 gameclock.py 12 | tail -1; xdotool key l; sleep .5; xdotool key h;;
arrive) $P click 62 92 3; sleep .5; python3 pointer.py|tail -1; $P walk 62 89; xdotool key h; sleep 2; film arrive; sleep 1.5; $P walk 54 88; stop 1;;
ask) eye 54 91; xdotool key h; sleep 1.5; mv 960 800; film ask; sleep .5; $P click 51 85.2; sleep 1.8; set -- $(python3 /tmp/film/tools/lips.py); $P pick $1 $2; sleep 4.5; $P pick 400 884; sleep 5; $P pick 400 884; sleep 4; stop 0; $P pick 900 560;;
camp) xdotool key h; sleep 1; film camp2; sleep .8; $P walk 31 85.5; stop 3.5;;
esac
