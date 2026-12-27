# short_env.sh: sourced for filming the shorts on Dark Sun Recompiled: the window with a 1920x1080 picture (Xvfb :55, 1960x1200), clicks in it, rec NAME SECONDS, loadsl SAVE.
export PT_DISPLAY=:55 DISPLAY=:55 PLAYTEST_WORK=/tmp/playtest PT_TARGET=recomp SDL_RENDER_DRIVER=software DSUN=/home/user/darksun-recompiled/build/cmake/dsun PT_WIDE_SHEETS=1
cd /home/user/darksun-obsidian-edition/playtest
win() { W=$(xdotool search --name Recompiled | head -1); }
big() { win; xdotool windowsize $W 1930 1113; xdotool windowmove $W 0 0; sleep 1; }
shot() { import -window root -crop 1920x1080+5+28 +repage "$1"; }
# clicks at the picture's coordinates
mv() { xdotool mousemove $(($1+5)) $(($2+28)); }
ck() { mv $1 $2; sleep 0.15; xdotool mousedown ${3:-1}; sleep 0.18; xdotool mouseup ${3:-1}; }
rec() { ffmpeg -loglevel error -y -t $2 -f x11grab -draw_mouse 0 -framerate 60 -video_size 1920x1080 -i :55+5,28 -c:v libx264rgb -qp 0 -preset ultrafast /tmp/trailer/raw/$1.mkv </dev/null & RP=$!; }
dice() { python3 session.py stop /tmp/playtest/dice.pid; (cd ../obsidian-edition; python3 $OLDPWD/session.py start /tmp/playtest/dice.pid python3 -u $OLDPWD/widedice.py /tmp/playtest/widesheet $(cat /tmp/playtest/dsun.pid) >/tmp/playtest/dice.txt 2>&1); sleep 4; }
# (its own start and clicks: loadsave.sh waits out its clicks at the title menu in a window this size)
inmenu() { timeout 10 python3 state.py | grep -q "65535, 65535"; }
loadclicks() { for i in 1 2 3 4; do ck 960 590; sleep 3; ck 1424 272; sleep 8; inmenu || break; done; }
loadsl() { cp saves/$1/SAVE01.SAV saves/$1/CHARSAVE.GFF saves/$1/DARKSAVE.GFF /tmp/playtest/inst/; timeout 60 sh start_recomp.sh >/dev/null 2>&1; sleep 4; big; mv 15 1000; xdotool click 1; sleep 1; xdotool click 1; sleep 14; loadclicks; dice; timeout 10 python3 state.py; }
