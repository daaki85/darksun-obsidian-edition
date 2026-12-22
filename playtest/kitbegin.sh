#!/bin/sh
# kitbegin.sh: Shattered Lands started afresh for kitsweep.py: the game's own roster (CHARSAVE.GFF from
# __support/save: the roster holds 24 characters, and a 25th made stops the game with "CHARSAVE.GFF file not
# found"), start.sh, the title clicked past, CREATE CHARACTERS, a human fighter made in slot 1 (NEW, DONE, the long
# sword, its powers) to keep: then VIEW CHARACTER with slot 2 empty.
. "$(dirname "$0")/env.sh"
cp "$GAME/__support/save/CHARSAVE.GFF" "$GAME/"
sh "$PT/start.sh" | tail -1; sleep 6
W=$(timeout 10 xdotool search $WINQ | head -1)
timeout 5 xdotool windowmove $W 0 0; timeout 5 xdotool mousemove 160 120; sleep 0.3
timeout 5 xdotool click 1; sleep 1; timeout 5 xdotool click 1; sleep 28
cd "$PT" && timeout 300 python3 - <<'PY'
from kitdrive import *
click(165, 92, wait=4); click(64, 52, 'right'); click(110, 57, wait=4)
click(250, 29); click(232, 138); click(240, 106); click(240, 138, wait=2); click(250, 106)  # (nothing is
# chosen at NEW: fighter, KITS, NO KIT, VIEW PSIONICS, P-KINESIS)
click(278, 182, wait=3); click(72, 35, wait=3)
for _ in range(5):
    click(123, 62, wait=2)
print(creation())
PY
