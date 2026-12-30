#!/bin/sh
# film.sh NAME SECONDS [COMMAND...]: film the game's screen at 30 frames a second while COMMAND runs (a click, say), then
# lay out every frame that differs from the one before, with its time, in $PLAYTEST_WORK/shots/NAME.jpg. Shows what one picture misses.
N=${1:?name} S=${2:?seconds}; shift 2; export DISPLAY=${PT_DISPLAY:-${DISPLAY:-:55}}
D=${PLAYTEST_WORK:-/tmp/playtest}/shots; mkdir -p "$D"; T=$(mktemp -d) || exit 1
ffmpeg -v error -y -f x11grab -framerate 30 -video_size 1920x1080 -i "$DISPLAY" -t "$S" -c:v libx264 -preset ultrafast -crf 12 "$D/$N.mp4" </dev/null & F=$!
sleep 0.7; [ $# -gt 0 ] && "$@"; wait $F || exit 1
ffmpeg -v error -i "$D/$N.mp4" -vf "select='eq(n,0)+gt(scene,0.004)',scale=960:-1,drawtext=text='%{pts} s':x=8:y=8:fontsize=26:fontcolor=white:box=1:boxcolor=black" -fps_mode vfr "$T/%03d.jpg" </dev/null
echo "$(ls "$T" | wc -l) different frames"; montage $(ls "$T"/*.jpg | head -24) -tile 3x -geometry +4+4 "$D/$N.jpg"; rm -r "$T"
echo "$D/$N.jpg, film in $D/$N.mp4"
