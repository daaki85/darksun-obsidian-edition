# Wake's second log panel, the opening told again, and a false alarm (2026-12-26)

DOSBox, the 3.0.0 release's Loader and the branches `claude/wake-log-one-copy`, `claude/wake-opening-once` and
`claude/load-window-clear`. For four small notes of the last play-throughs.

**The combat log panel drawn twice** (Wake). Filmed at 15 frames a second through the Tyr ambush (`ffmpeg -f x11grab`, the game's window
at +192,184 of the 1024x768 screen), each frame searched for a second panel header. At a turn's start the view scrolls to whoever
acts, panel and all, and the copy stayed until the whole view was drawn again from the top.

| | Frames | With two panels |
|---|---|---|
| Before | 3,204 | 9, in 4 runs of 2 or 3 |
| After | 4,016 | 1 |

**F9 in the sitting of a new game played the opening again** (Wake). The original's own slip:
[the opening told once](../../obsidian-edition/DEVELOPMENT-SCREENS.md). The narration `INTR49.VOC` started 1.7 seconds after LOAD and the map came
up at 52 seconds. With the patches the map was there about 6 seconds after LOAD, the party, walls and furniture as saved. Not tried: the menu's
LOAD (the same code), a map script's own narration, Recompiled.

**F9 soon after F5** (Shattered Lands). F5, then F9 0.4 to 2.4 seconds later: 4 of 6 LOAD windows had map drawn over them before, none of 20
after. Wake: 6 of 6 clean without the change.

**The false alarm.** To end the ambush quickly, a script set the hit points of every "foe" in slots 0 to 254 to 1. Wake's table holds
64 creatures; what follows are the map's things. The writes to 196, 204 and 212 left a map, and saves, with no party and few walls, in 3.0.0 and
2.21.7 alike, and the release waited for it. With the slots kept under 64 all was whole. The guide had the
warning already ([RESEARCH-RAVAGER.md](../RESEARCH-RAVAGER.md)). `ravfoeset.py` now lists only the 64.

**Learned**: several Wake games side by side need a source tree each (the Loader's copies are made in its `dos` folder), a `PLAYTEST_WORK` each and a
`PT_DISPLAY` each with an Xvfb of its own, started by hand (`ravstart.sh` starts one on `:55` only). A mouse click reaches the game only after a
first click in the window; in EXIT: SAVE GAME? the keys S and Q work without. In the overlays only the segment words the game itself has
there are filled in as they load, so a patch can't write `mov ax,370h` of its own: take the segment from DS.
