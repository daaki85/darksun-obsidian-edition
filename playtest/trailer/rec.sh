#!/bin/sh
# rec.sh OUT.mkv SECONDS [WxH]: record the DOSBox window (0,0 320x240, or WxH: Wake of the Ravager's 640x480) losslessly in the background
export DISPLAY=:55
W=$(xdotool search --class dosbox | head -1); xdotool windowmove $W 0 0
ffmpeg -loglevel error -y -t "$2" -f x11grab -draw_mouse 0 -framerate 30 -video_size "${3:-320x240}" -i :55+0,0 -c:v libx264 -qp 0 -preset ultrafast "$1" </dev/null >/dev/null 2>&1 &
