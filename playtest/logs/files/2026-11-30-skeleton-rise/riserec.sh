#!/bin/sh
# riserec.sh OUT.mkv HEX : the Crypt's bone piles rising, recorded (RAV_SKIP passes through)
set -x
export PLAYTEST_WORK=/tmp/playtest DISPLAY=:55
S=$(cd "$(dirname "$0")" && pwd)
cd "$S/../../.."
[ -f /tmp/playtest/rav.pid ] && kill $(cat /tmp/playtest/rav.pid) 2>/dev/null; sleep 2
timeout 200 sh ravload.sh ravager-roost | tail -1
python3 ravjump.py 0x43 95 46
python3 ravclick.py 150 128 right; sleep 0.5; python3 ravclick.py 150 128 right; sleep 0.5; python3 ravclick.py 150 128 left; sleep 5
W=$(xdotool search --pid "$(cat /tmp/playtest/rav.pid)" | tail -1)
xdotool key --window $W space; sleep 5; xdotool key --window $W space; sleep 2
for i in 1 2 3 4 5 6; do xdotool key --window $W Up; sleep 1.3; done; sleep 3
xdotool key --window $W space; sleep 2
xdotool key --window $W Down; sleep 1.3
python3 $S/cam.py 1400 504 >/dev/null; python3 ravclick.py 24 20 >/dev/null; sleep 2; xdotool key --window $W Escape; sleep 2
import -window $W /tmp/playtest/rr-before.png
python3 $S/membuf.py "$2"
(ffmpeg -loglevel error -y -t 16 -f x11grab -framerate 30 -video_size 640x480 -i :55+192,184 -c:v libx264 -qp 0 -preset ultrafast "$1" &)
sleep 2; xdotool key --window $W Up; sleep 16
import -window $W /tmp/playtest/rr-after.png
