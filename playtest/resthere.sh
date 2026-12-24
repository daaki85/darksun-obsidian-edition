#!/bin/sh
# resthere.sh X Y: rest at the fire ring at screen X Y in Shattered Lands (ringrest.sh's steps for any ring: the eye,
# a slow press, the walk arrow back, about 8 s). In the save rest-no-call-user the ring is at 205 120 (the camera
# 1728,736), and rest after rest brings no call from Kurzak.
. "$(dirname "$0")/env.sh"
cd "$PT"
timeout 30 python3 pointer.py look >/dev/null
timeout 15 python3 click.py "$1" "$2" none >/dev/null; sleep 0.3
xdotool mousedown 1; sleep 0.15; xdotool mouseup 1; sleep 2
# (the ring's menu since 2026-12-24: 1 rest, 2 until dusk, 3 until dawn, 4 a few hours, 5 away: RING=2 for another)
xdotool key --window "$(timeout 5 xdotool search $WINQ | head -1)" "${RING:-1}"; sleep 6
timeout 30 python3 pointer.py walk
