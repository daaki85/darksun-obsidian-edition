#!/bin/sh
# ravload_recomp.sh NAME [FOLDER]: ravload.sh's run on Dark Sun Recompiled ($DSUN, its build/ds2o: Wake of
# the Ravager with the mod) instead of DOSBox, for comparing the two. FOLDER (default $WORK/ravr) is a copy of
# $WORK/rav (the big files linked) with the save in saves/NAME as slot 1, its sheets widened as the Loader
# does; the program runs as the Loader starts it (--game FOLDER --cd the mod's dos folder: its patched copy,
# DSCLOG2 and the CD on F:), its window 330x273 (the 320x240 picture and its frame) at 0,0, its pid in $WORK/dsun.pid, its log $WORK/dsun.log.
# Shift skips the intro, then LOAD SAVED GAME (game 159,110), the first slot (127,46), LOAD (252,47) through
# ravclick.py (it reads the pointer in the program's memory as in DOSBox's). Kills only its own earlier
# program ($WORK/dsun.pid). About 60 s. PT_AUDIO=FILE records its sound (raw 16-bit stereo at 49,716 Hz).
# RAV_FULL_VOLUME=1 writes the roster's sound effect volume full first; RAV_NO_MUSIC=1 leaves the CD's music out.
# RAV_DOS=FOLDER runs the copies in FOLDER instead (a control: the sequel with its own figures, say). RAV_MENU=1 stops at the title menu (no load). Stop it with `kill $(cat $WORK/dsun.pid)`: session.py's stop
# leaves it (it was not started through session.py).
. "$(dirname "$0")/env.sh"
F=${2:-$WORK/ravr}
[ -x "$DSUN" ] || { echo "no program at $DSUN (DSUN=... names it)"; exit 1; }
B=${DSUN_BUILD:-$(cd "$(dirname "$DSUN")/.." && pwd)/ds2o}   # (the program's build/ds2o: its repository's, beside build/cmake)
[ -f "$B/image.bin" ] || { echo "no $B/image.bin (tools/build_mod.sh <mod> ravager in the program's repository; DSUN_BUILD names another)"; exit 1; }
[ -d "$PT/saves/$1" ] || { echo "no save $PT/saves/$1"; exit 1; }
[ -f "$WORK/rav/DSUN.EXE" ] || { echo "no $WORK/rav (setup_ravager.sh)"; exit 1; }
# (the Loader's copies of the sequel in the mod's dos folder, DSUNLOG2.EXE and the rest: ravstart.sh makes them
#  with RAV_LOADER=1, and a checkout that never ran it has none. The program then runs the plain game under the
#  mod's build and misses a function at once ("not the mod's build" below, 2026-12-13). Made here when missing,
#  as ravstart.sh makes them; copies that are there are left as they are: a control's, say. But for a map of the area
#  editor's saved after them, which they can't hold: the jump to it ended the game at the DOS prompt, 2026-12-23. And
#  but for a Loader changed since: old copies under new code showed a dark hood bright pink, 2026-12-29. KEEP_COPIES=1
#  keeps them all the same.)
MADE="$REPO/obsidian-edition/dos"   # (the scripts' copy tells the time: every run writes it, the program's only when it changes)
if [ -z "$KEEP_COPIES" ] && [ -n "$(find "$REPO/obsidian-edition/dsloader" -name '*.py' -newer "$MADE/GPLDAT2.GFF" 2>/dev/null | head -1)" ]; then
  rm -f "$MADE/DSUNLOG2.EXE"; fi
{ [ -f "$MADE/DSUNLOG2.EXE" ] && [ -z "$(find "$REPO/obsidian-edition/areas/wotr" -name '*.json' -newer "$MADE/GPLDAT2.GFF" 2>/dev/null)" ]; } || (cd "$REPO/obsidian-edition" && python3 -c "
import os, sys; from dsloader import areas, launch, ravager
launch.RECOMPILED_NOW = os.environ['DSUN']   # (the figures that move while they stand: idle.held)
sl = sys.argv[3] if os.path.isfile(os.path.join(sys.argv[3], 'SEGOBJEX.GFF')) else None
problem = ravager.prepare(sys.argv[1], sys.argv[2], {}, sl)
print('the Loader\'s copies made:', problem or 'ok', *('\nleft out: ' + what for what in areas.LEFT_OUT)); sys.exit(1 if problem else 0)" "$WORK/rav" "$MADE" "$GAME") || exit 1
python3 "$PT/startat.py" --prepare --rav   # (startat.py's jump scripts in the copy, as ravstart.sh)
[ -f "$WORK/dsun.pid" ] && kill -9 "$(cat "$WORK/dsun.pid")" 2>/dev/null; sleep 1
if [ ! -d "$F" ]; then     # (the big files linked, the rest copied: the game writes its saves and roster)
  mkdir -p "$F"; for f in "$WORK/rav"/*; do
    case "$(basename "$f")" in game.gog|MUSIC|cd|*.FLI|*.fli|__support) ln -s "$f" "$F/";; *) cp -r "$f" "$F/";; esac; done
fi
cp "$PT/saves/$1"/SAVE01.SAV "$PT/saves/$1"/CHARSAVE.GFF "$PT/saves/$1"/DARKSAVE.GFF "$F/"
# (RAV_FULL_VOLUME=1: the roster's SOUND EFFECT VOLUME full, as ravload.sh's and the Loader's launch.
#  RAV_NO_MUSIC=1: the folder without its MUSIC link, so no CD music plays under the sounds (as DOSBox with the
#  kit's data-only cue); without it the link is put back.)
[ -n "$RAV_FULL_VOLUME" ] && (cd "$REPO/obsidian-edition" && python3 -c "
import sys; from dsloader import sfxvolume; print('roster volume full:', sfxvolume.set_roster(sys.argv[1], *sfxvolume.ravager_level()))" "$F")
if [ -n "$RAV_NO_MUSIC" ]; then rm -f "$F/MUSIC"; elif [ ! -e "$F/MUSIC" ]; then ln -s "$WORK/rav/MUSIC" "$F/MUSIC"; fi
rm -f "$F"/*.42H
(cd "$REPO/obsidian-edition" && python3 -c "
import sys; from dsloader import ravager; ravager.widen_files(sys.argv[1])" "$F") || exit 1
pgrep -x Xvfb >/dev/null || { setsid nohup Xvfb :55 -screen 0 1024x768x24 >/dev/null 2>&1 & sleep 2; }
# (PT_WIDE_SHEETS=1: the Loader's wide sheet files, as start_recomp.sh; attach widedice.py after the load)
[ -n "$PT_WIDE_SHEETS" ] && { mkdir -p "$WORK/widesheet"; export DS_WIDE_SHEETS="$WORK/widesheet/party" DS_WIDE_ITEMS="$WORK/widesheet/items"; }
# (PT_AUDIO=FILE: the program's sound into FILE, as start_recomp.sh's: raw 16-bit stereo at 49,716 Hz)
if [ -n "$PT_AUDIO" ]; then export SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE="$PT_AUDIO"; else export SDL_AUDIODRIVER=dummy; fi
cd "$F" && (setsid "$DSUN" --game "$F" --build "$B" --cd "${RAV_DOS:-$REPO/obsidian-edition/dos}" > "$WORK/dsun.log" 2>&1 < /dev/null & echo $! > "$WORK/dsun.pid")
for i in $(seq 1 30); do W=$(timeout 5 xdotool search --name Recompiled | head -1); [ -n "$W" ] && break; sleep 1; done
[ -z "$W" ] && { echo "no window (see $WORK/dsun.log)"; exit 1; }
python3 "$PT/notegame.py" "$WORK/dsun.pid" "$F" recompiled
grep -q "Obsidian Edition" "$WORK/dsun.log" || { echo "not the mod's build: $(grep -m1 'Dark Sun' "$WORK/dsun.log")"; exit 1; }
timeout 5 xdotool windowmove $W 0 0; timeout 5 xdotool windowsize $W $RECOMP_W $RECOMP_H; sleep 2   # (a 320x240 picture under the bar)
for t in 1 2 3; do xdotool keydown --window "$W" Shift_L; sleep 1; xdotool keyup --window "$W" Shift_L; sleep 3; done
grab320 "$W" "$WORK/ravr-menu.png"
# (RAV_MENU=1: stop at the title menu, as ravstart.sh's: its CD music plays there)
[ -n "$RAV_MENU" ] && { echo "pid $(cat "$WORK/dsun.pid"), window $W: at the title menu ($WORK/ravr-menu.png)"; exit 0; }
cd "$PT"
# (the program takes clicks only focused, and its pointer follows the X pointer only over its window:
#  without these the clicks went nowhere and the menu stayed up, 2026-11-30)
xdotool windowfocus "$W"; xdotool mousemove 160 120; sleep 1
python3 ravclick.py 159 110 left "$(cat "$WORK/dsun.pid")" >/dev/null; sleep 4
python3 ravclick.py 127 46 left "$(cat "$WORK/dsun.pid")" >/dev/null; sleep 1
python3 ravclick.py 252 47 left "$(cat "$WORK/dsun.pid")" >/dev/null; sleep 15
grab320 "$W" "$WORK/ravr-loaded.png"; echo "pid $(cat "$WORK/dsun.pid"), window $W: loaded $1: $WORK/ravr-loaded.png"
