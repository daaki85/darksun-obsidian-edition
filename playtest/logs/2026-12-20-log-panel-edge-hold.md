# The combat log panel off while the map edge-scrolls (2026-12-20)

The user's report: the combat log panel's border doubles while the map scrolls. Their choice, of the ways
offered: hide the panel while the map scrolls at the screen's edge, in DOSBox; Dark Sun Recompiled draws the
panel itself (since recompiled #57) and keeps showing it.

## Why it doubled

The helper copies the panel into the screen. The game's edge scroll (SL: the pointer read at 1CAACh,
x 0 or 13Eh and more, y 0 or C7h and more, then 1B249h; Ravager: 20230h, the same limits) slides the
screen, panel included, then draws the strip that came into view. `VIEW_MOVED` / `PANEL_FOLLOW` (1B296h is a
`FOLLOW_SITE`) repair it, but a frame shown between the slide and the repair has the panel's left edge
twice (or more: the sequel showed up to four copies).

## The change

`SHARED_edge_hold` (shared_routines.inc), from each helper's `PROBE_SCROLL` with the pointer just read:
at the edge (and no drag, and `PORT_HOST_PANEL` 0D5Ah not reading 1) the panel goes off
(`panel_shown` 0, `VIEW_AGAIN` under it) and `PANEL_TICK` keeps it off while `edge_held` is `EH_HOLD`. It
comes back when the pointer leaves the edge, or once the camera has stood still for 4 BIOS ticks with the
pointer there (`EH_STOP`, the map's end). SL's decision part (`EDGE_TEST_FAR`) is in DSCLOG's tail
(through `TAIL_GO`): the segment had only 160 bytes free with it inside, under the 256 margin.

## The checks

- Recorded at 15 ms a frame while the pointer went right edge, middle, left edge, middle, top, middle.
  Frames with border columns left of the panel (x 112-135, y 145-235 at 320x240):
  - DOSBox 0.74, SL (`pens-after-arena`, walked south twice): before about 1 in 8 frames, after 0 of 170.
  - DOSBox 0.74, Ravager (`ravager-after-ambush`, dice log attached by hand): before several copies, after 0 of 170.
  - DOSBox-X 2025.12.01 (built from source), SL: before 21 of 170 frames (3 to 12 columns), after 0 of 170.
- The panel off during each scroll and back after; at the map's end it comes back with the pointer still at
  the edge.
- Dark Sun Recompiled with the new entry lists: SL fountain-user fight and a rest at the ring
  (rest-no-call-user), Ravager's Tyr thieves fight: no `no function` in dsun.log.

## Traps found

- `panel.sh show` read the panel as hidden on DOSBox-X's window at times when it was up: look at a grab.
- Ravager on the program: `ravgo.py` reads `rav.pid`; after `ravload_recomp.sh` copy `dsun.pid` to it.
- Rebase before rebuilding the helper: another branch changed DSCLOG in the meantime, which changes the
  helper's md5 and so the Recompiled entry lists' name.
