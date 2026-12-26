#!/bin/sh
# loadsave.sh NAME: start the game (start.sh, or start_recomp.sh with PT_TARGET=recomp) with the save in saves/NAME copied into the game
# folder (as slot 1), and load it. The title screens are clicked past, LOAD SAVED GAME (170, 109), the
# first slot (100, 46), LOAD (253, 46). Prints the state once loaded. PT_ROSTER=FILE: that roster, not the save's.
set -e
. "$(dirname "$0")/env.sh"
[ -d "$PT/saves/$1" ] || { echo "no save $PT/saves/$1"; exit 1; }
# A set is SAVE01.SAV, CHARSAVE.GFF and DARKSAVE.GFF: LOAD copies DARKSAVE.GFF (the entities'
# timers, ETME, as saved) over DARKRUN.GFF, and a fresh install has no DARKSAVE.GFF, so the load
# failed there ("DARKSAVE.GFF to DARKRUN.GFF failed", DARKRUN.GFF left empty; 2026-11-01).
for file in SAVE01.SAV CHARSAVE.GFF DARKSAVE.GFF; do
    test -r "$PT/saves/$1/$file" || { echo "Missing $file in save $1" >&2; exit 1; }
done
cp "$PT/saves/$1"/SAVE01.SAV "$PT/saves/$1"/CHARSAVE.GFF "$PT/saves/$1"/DARKSAVE.GFF "$GAME/"
# PT_ROSTER=FILE: a roster of the test's own in place of the save's (the same party's, with other
# preferences: what the Loader's start makes of its volumes, sfxvolume; volbytes.py reads it)
if [ -n "$PT_ROSTER" ]; then cp "$PT_ROSTER" "$GAME/CHARSAVE.GFF"; fi
if [ "$TARGET" = recomp ]; then sh "$PT/start_recomp.sh"; sleep 6; else sh "$PT/start.sh"; sleep 12; fi
W=$(timeout 10 xdotool search --all --pid "$(cat "$WORK/dsun.pid")" $WINQ | head -1)
[ -n "$W" ] || { echo "Cannot find the game window" >&2; exit 1; }
# (the pointer off the title's menu: the program with DS_WIDE=0 has it up by the second click, 2026-12-22: START GAME)
timeout 5 xdotool windowmove "$W" 0 0; timeout 5 xdotool mousemove $([ "$TARGET" = recomp ] && echo 15 255 || echo 160 120); sleep 0.3
timeout 5 xdotool click 1; sleep 1; timeout 5 xdotool click 1; sleep 12
timeout 15 python3 "$PT/click.py" 170 109 >/dev/null; sleep 4
timeout 15 python3 "$PT/click.py" 100 46 >/dev/null; sleep 1
timeout 15 python3 "$PT/click.py" 253 46 >/dev/null; sleep 12
if [ "$TARGET" = recomp ]; then   # (the dice log attached before the load recorded nothing after it, 2026-11-01)
  python3 "$PT/session.py" stop "$WORK/dice.pid"
  cd "$REPO/obsidian-edition"
  start_dice
  sleep 3
fi
timeout 10 python3 "$PT/state.py"
