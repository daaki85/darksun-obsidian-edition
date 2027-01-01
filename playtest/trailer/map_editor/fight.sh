. /tmp/film/game.sh; P="python3 /tmp/film/tools/play.py"
ffmpeg -loglevel error -y -t 125 -f x11grab -draw_mouse 0 -framerate 30 -video_size 1920x1080 -i :55+5,28 -c:v libx264rgb -qp 0 -preset ultrafast /tmp/trailer/raw/fight.mkv </dev/null & R=$!
sleep 1; $P pick 900 200; sleep 1.5; xdotool key h; sleep 1; N=$(wc -l < /tmp/playtest/dice.txt); KEEP_HP=1 timeout 100 sh fightout.sh 30 2>/dev/null | tail -1; kill -INT $R; wait $R
tail -n +$N /tmp/playtest/dice.txt | grep -v "^    " | grep "now\|killed\|takes\|cast\|Narr\|Round\|turn$" | cut -c1-130
