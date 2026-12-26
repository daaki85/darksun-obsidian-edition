#!/bin/sh
# panel.sh hide|show: the combat log panel (bottom right) hidden or shown, by its frame's pixel at
# 137,150 in the 320x240 window grab (137,125 in the 320x200 capture; 166,166,190 while it's up) and the L key, which toggles it. L blindly can leave it the
# wrong way round (topartyfight's step forward clicked the panel that way).
. "$(dirname "$0")/env.sh"
W=$(timeout 5 xdotool search $WINQ | head -1)
# (the frame's light left edge is at x 137 since the log's colours changed: 166,166,190 there, 2026-12-21;
# 140,150 is the frame's darker inside, 113,113,138, now)
up() { timeout 20 python3 "$PT/pixmatch.py" 137 150 166 166 190 || timeout 20 python3 "$PT/pixmatch.py" 140 150 215 215 227; }
case "$1" in
  hide) up && { timeout 5 xdotool key --window $W l; sleep 1; } ;;
  show) up || { timeout 5 xdotool key --window $W l; sleep 1; } ;;
esac
up && echo "panel up" || echo "panel hidden"
