#!/bin/sh
# start_recomp.sh: the game on Dark Sun Recompiled ($DSUN, its build of the mod) instead of DOSBox,
# with the Loader's patched game prepared as start.sh does and the dice log attached. The window
# is made RECOMP_W x RECOMP_H (env.sh) at 0,0: the program's title bar and grip round a 320x240 picture,
# the size of DOSBox's window, so the kit's grabs (grab320, shot.sh, pixmatch.py) read the same places. Use with PT_TARGET=recomp exported for every tool afterwards. Restarts this run's processes.
# PT_AUDIO=FILE records its sound (raw 16-bit stereo at 49,716 Hz).
set -e
. "$(dirname "$0")/env.sh"
[ -x "$DSUN" ] || { echo "no program at $DSUN (DSUN=... names it)"; exit 1; }
start_display
if [ -z "$PT_KEEP_OTHERS" ]; then stop_game; fi
cd "$REPO/obsidian-edition"
python3 -c "
import os
from dsloader import launch
s = launch.load_settings(); s['game_dir'] = os.environ['GAME']; launch.save_settings(s)
launch.RECOMPILED_NOW = os.environ['DSUN']   # (the figures that move while they stand are its alone: idle.held)
problem = launch.prepare_patched_game(os.environ['GAME'])
if problem: raise SystemExit(problem)"
python3 "$PT/startat.py" --prepare   # (its jump scripts in the copy, as start.sh)
B=${DSUN_BUILD:-$(cd "$(dirname "$DSUN")/.." && pwd)/ds1o}   # (the program's build/ds1o, beside build/cmake: named, as the program finds it only from its own folder)
cd "$GAME"
# (PT_WIDE_SHEETS=1: the Loader's wide sheet files for the program, as its launch gives them; start_dice
#  then publishes them through widedice.py)
[ -n "$PT_WIDE_SHEETS" ] && { mkdir -p "$WORK/widesheet"; export DS_WIDE_SHEETS="$WORK/widesheet/party" DS_WIDE_ITEMS="$WORK/widesheet/items"; }
# (PT_AUDIO=FILE: the program's sound into FILE, as start.sh's for DOSBox, through SDL's disk driver: raw
#  16-bit stereo at the program's own 49,716 Hz, not DOSBox's 44,100. Without it a dummy device.)
if [ -n "$PT_AUDIO" ]; then export SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE="$PT_AUDIO"; else export SDL_AUDIODRIVER=dummy; fi
python3 "$PT/session.py" start "$WORK/dsun.pid" "$DSUN" --game "$GAME" --build "$B" --cd "$REPO/obsidian-edition/dos" >"$WORK/dsun.log" 2>&1
# (the pid is the test's own program: other dsun processes may run, headless tests of the
#  recompiled program, and the dice log and the tools must not pick those)
for i in $(seq 1 30); do W=$(timeout 5 xdotool search --all --pid "$(cat "$WORK/dsun.pid")" --name Recompiled | head -1); [ -n "$W" ] && break; sleep 1; done
[ -z "$W" ] && { echo "no window (see $WORK/dsun.log)"; exit 1; }
timeout 5 xdotool windowmove $W 0 0; timeout 5 xdotool windowsize $W $RECOMP_W $RECOMP_H; sleep 1
# (the dice log attached before the helper is resident recorded nothing afterwards, 2026-11-01:
#  wait for the program's "helper from" line first)
for i in $(seq 1 30); do grep -q "helper from" "$WORK/dsun.log" && break; sleep 1; done; sleep 2
python3 "$PT/notegame.py" "$WORK/dsun.pid" "$GAME" recompiled
cd "$REPO/obsidian-edition"
start_dice
sleep 3
echo started
