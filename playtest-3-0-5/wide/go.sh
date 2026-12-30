#!/bin/sh
# go.sh sl|wake FOLDER: stop the game this script started before, start FOLDER's game as the Loader does, window 1920x1080 wide.
# Needs MOD (the mod's checkout), DSUN (Recompiled's program) and PLAYTEST_WORK. FOLDER is a copy of the game's folder.
: "${MOD:?}" "${DSUN:?}"; export PLAYTEST_WORK=${PLAYTEST_WORK:-/tmp/playtest} DISPLAY=${PT_DISPLAY:-:55} SDL_RENDER_DRIVER=software SDL_AUDIODRIVER=${SDL_AUDIODRIVER:-dummy}
B=$(dirname "$DSUN"); [ -e "$B/build" ] || ln -s ../../build "$B/build"   # (the program looks for its builds beside itself)
HERE=$(cd "$(dirname "$0")" && pwd); WHICH=$1; FOLDER=$(cd "$2" && pwd) || exit 1; cd "$PLAYTEST_WORK" || exit 1
for f in "$FOLDER"/__support/save/*; do [ -f "$f" ] && [ ! -f "$FOLDER/$(basename "$f")" ] && cp "$f" "$FOLDER/"; done   # (the starting saves: Wake quits without DARKSAVE.GFF)
for f in dsun.pid play.pid; do P=$(cat $f 2>/dev/null); [ -e "/proc/${P:-none}/cmdline" ] && tr '\0' ' ' <"/proc/$P/cmdline" | grep -qE "$DSUN|$HERE/play.py" && kill $P; done; sleep 2
rm -f dsun.pid rav.pid play.pid dicepos log.at; : >dice.txt; : >log.txt
xdotool getdisplaygeometry >/dev/null 2>&1 || { setsid nohup Xvfb "$DISPLAY" -screen 0 1940x1140x24 >/dev/null 2>&1 </dev/null & sleep 2; }
setsid nohup ${PYTHON:-python3} "$HERE/play.py" "$WHICH" "$FOLDER" >play.out 2>&1 </dev/null & echo $! >play.pid
for i in $(seq 120); do [ -s dsun.pid ] && break; sleep 1; done
P=$(cat dsun.pid 2>/dev/null); [ -n "$P" ] || { echo "not started: see $PLAYTEST_WORK/play.out"; tail -5 play.out; exit 1; }
for i in $(seq 40); do W=$(xdotool search --all --pid "$P" --name Recompiled 2>/dev/null | head -1); [ -n "$W" ] && break; sleep 1; done
[ -n "$W" ] || { echo "no window: see play.out"; exit 1; }
xdotool windowmove "$W" 0 0 windowsize "$W" 1930 1113 windowfocus "$W"; echo "pid $P window $W"; xdotool getwindowgeometry "$W"
