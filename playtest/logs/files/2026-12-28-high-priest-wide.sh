#!/bin/sh
# 2026-12-28-high-priest-wide.sh STEP ...: Wake of the Ravager's new cleric spells on Dark Sun Recompiled at 1920x1080,
# filmed (2026-12-28-high-priest-spells.md). Test edits, never saved.
#   load                    a display :56 of its own, work folder /tmp/pr, the save ravager-after-ambush at its map
#   fight CLASS             Thy'rokh (member 2) a 30th-level cleric of CLASS (1 air, 2 earth, 3 fire, 4 water), everyone 250 HP,
#                           into the thieves' fight in the alley (400 HP each), to Thy'rokh's turn
#   cast TAG CLICKS SECONDS X Y [X2 Y2]
#                           LEVEL clicked CLICKS times (8 from level 1 to 9; the page is remembered), the first icon cast at
#                           X Y of the 1920x1080 picture (a wall: its two ends), filmed to $OUT/TAG.mp4
#   next                    the turns ended to Thy'rokh's next, the slots filled again
#   act TAG SECONDS         the same, filmed
# DSUN is the recompiled program; its log is /tmp/pr/dsun.log, the dice log /tmp/pr/dice.txt.
cd "$(dirname "$0")/../.." || exit 1
export PT_DISPLAY=:56 DISPLAY=:56 PLAYTEST_WORK=/tmp/pr PT_TARGET=recomp RECOMP_W=1930 RECOMP_H=1113 SDL_RENDER_DRIVER=software
: "${DSUN:?the recompiled program}"; export DSUN
OUT=${OUT:-/tmp/pr}
window() { xdotool search --name Recompiled | tail -1; }
click() { xdotool mousemove $(($1 + 5)) $(($2 + 28)); sleep 0.4; xdotool mousedown 1; sleep 0.15; xdotool mouseup 1; }
film() { timeout $(($2 + 5)) ffmpeg -loglevel error -y -f x11grab -framerate 15 -video_size 1920x1080 -i :56+5,28 -t "$2" \
  -c:v libx264 -preset ultrafast -crf 16 "$OUT/$1.mp4"; }
ready() { python3 ravmem.py hit=2:0 slots=2:9:3 slots=2:10:3 > /dev/null; }   # (hit: hurt this round, no spell)
step=$1; shift
case $step in
load)
  mkdir -p /tmp/pr; for d in inst rav; do [ -e /tmp/pr/$d ] || ln -s /tmp/playtest/$d /tmp/pr/$d; done
  pgrep -f "Xvfb :56" > /dev/null || { setsid nohup Xvfb :56 -screen 0 1940x1200x24 > /dev/null 2>&1 & sleep 2; }
  RAV_NO_MUSIC=1 RAV_MENU=1 sh ravload_recomp.sh ravager-after-ambush; cp /tmp/pr/dsun.pid /tmp/pr/rav.pid
  W=$(window); xdotool windowmove "$W" 0 0; xdotool windowsize "$W" 1930 1113; xdotool windowfocus "$W"; sleep 2
  click 957 590; sleep 4; click 660 270; sleep 1; click 1425 270; sleep 14 ;;
fight)
  : > /tmp/pr/dice.txt; [ -f /tmp/pr/dpid ] && kill "$(cat /tmp/pr/dpid)" 2>/dev/null
  setsid nohup env RAV_NO_SAVES=1 timeout 3000 python3 ravdice.py --numbers 3000 /tmp/pr/dice.txt > /tmp/pr/dice.out 2>&1 &
  echo $! > /tmp/pr/dpid; sleep 6
  python3 ravlevel.py set 2 5438400 8 "$1,0,0" 30,0,0
  for m in 0 1 2 3; do python3 ravkits.py hp $m 250; python3 ravkits.py ac $m -10; done > /dev/null 2>&1
  timeout 40 python3 ravgo.py y 1224; timeout 40 python3 ravgo.py y 1232 x 1839; sleep 2
  W=$(window); xdotool key --window "$W" 3; sleep 3   # (the thieves' talk: the answer that fights, then its last box closed)
  click 900 392; sleep 1; xdotool key --window "$W" Return; sleep 5
  timeout 70 python3 ravfight.py until 2; timeout 30 python3 ravlevel.py foes 400 | tail -1; ready ;;
cast)
  tag=$1 clicks=$2 seconds=$3; shift 3
  xdotool key --window "$(window)" u; sleep 1.5
  for i in $(seq "$clicks"); do click 1145 898; sleep 0.9; done
  import -window root -crop 1920x1080+5+28 +repage "$OUT/$tag-use.png"
  click 1040 340; sleep 1.2; xdotool mousemove $(($1 + 5)) $(($2 + 28)); sleep 0.5
  film "$tag" "$seconds" & sleep 0.7
  click "$1" "$2"; [ -n "$3" ] && { sleep 1; click "$3" "$4"; }
  sleep 0.6; xdotool mousemove 1300 300; wait; tail -12 /tmp/pr/dice.txt ;;
next) python3 ravfight.py end > /dev/null 2>&1; sleep 3; timeout 60 python3 ravfight.py until 2 | tail -1; ready ;;
act)
  film "$1" "$2" & sleep 1
  python3 ravfight.py end > /dev/null 2>&1; sleep 3; timeout "$2" python3 ravfight.py until 2 | tail -1; wait; ready ;;
*) sed -n '2,14s/^# \{0,1\}//p' "$0"; exit 1 ;;
esac
