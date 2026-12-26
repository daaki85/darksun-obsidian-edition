#!/bin/sh
# start.sh: Xvfb :55, the Loader's patched game in DOSBox as the Loader starts it (the repository's
# current code: rebuild = restart), and the Loader's dice log ($WORK/dice.txt). Restarts this run's processes.
# Then: topartyfight.sh for a new game. Check the build is in place before trusting what you see.
set -e
. "$(dirname "$0")/env.sh"
start_display
if [ -z "$PT_KEEP_OTHERS" ]; then stop_game; fi
cd "$REPO/obsidian-edition"
python3 -c "
import os
from dsloader import launch
s = launch.load_settings(); s['game_dir'] = os.environ['GAME']; s['window_scale'] = 1; launch.save_settings(s)
problem = launch.prepare_patched_game(os.environ['GAME'])
if problem: raise SystemExit(problem)
print(launch.write_conf(os.environ['GAME']))"
# startat.py's own scripts (GPL 4000, 4001) in the copy, for a jump to any area (the game reads the copy's
# index at its start: they can't be added later)
python3 "$PT/startat.py" --prepare
# PT_AFTER_PREPARE: a command run in playtest/ once the Loader's copies are written and before
# DOSBox opens them (outfitgame.py: test pictures put into the copy of SEGOBJEX.GFF)
[ -n "$PT_AFTER_PREPARE" ] && (cd "$PT" && sh -c "$PT_AFTER_PREPARE")
# PT_CYCLES: a test's own DOSBox speed (any number; the Options tab offers 20000 and 35000)
[ -n "$PT_CYCLES" ] && sed -i "s/^cycles=fixed .*/cycles=fixed $PT_CYCLES/" "$REPO/obsidian-edition/dosbox_dicelog.conf" && grep -n "^cycles" "$REPO/obsidian-edition/dosbox_dicelog.conf"
cd "$GAME/DOSBOX"
SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE="${PT_AUDIO:-/dev/null}" python3 "$PT/session.py" start "$WORK/dsun.pid" dosbox -conf ../__support/app/dosbox_darksun.conf -conf "$REPO/obsidian-edition/dosbox_dicelog.conf" >"$WORK/dosbox.log" 2>&1
# PT_NO_LOADER: the game without the Loader attached (no dice log, and nothing re-dressing the
# party's figures: for pictures put into the copy by PT_AFTER_PREPARE)
sleep 4
kill -0 "$(cat "$WORK/dsun.pid")"
python3 "$PT/notegame.py" "$WORK/dsun.pid" "$GAME"
[ -n "$PT_NO_LOADER" ] && { echo "started (no Loader attached)"; exit 0; }
cd "$REPO/obsidian-edition"
start_dice
echo started
