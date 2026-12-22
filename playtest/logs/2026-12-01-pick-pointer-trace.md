# 2026-12-01: the pointer's picture left on the map by the Pick Pockets button

**Under test:** branch `claude/pickpocket-eye-trace`. The user saw, on Dark Sun Recompiled with Shattered Lands, a
piece of the look (eye) pointer left on a roof after a thief picked a pocket. The fix: PP_ARM (both helpers) arms the
pick as `PP_FRESH` (2); the shared `pp_disarm`, run as the game draws its pointer (PROBE_POINTER), sees the first
drawing with the pointer for talking, takes `pp_armed` to 1 and sets `view_redraw`, so the map's next pass draws the
view again whole (SL's VIEW_REDRAW in PROBE_SCROLL, the sequel's REDRAW_TICK).

**Set-up:** SL from `pens-after-arena` (`thief.py 0 9`: Gerakis a 9th-level thief; memory only, nothing saved), the
sequel from `ravager-after-ambush` (Ar'Anda, its thief; `RAV_NO_SAVES=1 ravdice.py`). The DOSBox lock held.

## What makes the trace

- The purse on the USE screen (157,145, a slow press) closes the screen with the pointer on the purse. PP_ARM then
  writes the talk mode (2) straight into DS:11B8h (the sequel's 1440h). The pointer for talking stops the map (no
  figure moves, the view isn't drawn), and the picture of the pointer as it was at the press stays where the purse
  was: the walk arrow when the press came from the walk mode, the boxed eye when the look pointer was up before
  (the user's picture). It went only when the map ran again (the walk mode, a scroll).
- It is not the pick's answer (its dialogue window) and not Recompiled: it comes in DOSBox in both games, before any
  pocket is tried. **Stock**: the look pointer up, U, Escape with the pointer at the same place leaves nothing.
- Calling the game's own pointer setter (1587h:2927h, file 1D597h; the sequel's 18C9h:2535h, 203C5h, which also
  set DS:4C25h, the mode to go back to) instead of the direct write did **not** clear it.
- `view_redraw` set by hand with a trace up cleared it (and kept the pick armed). Set from PP_ARM itself (the first
  try) it cleared SL's, but in the sequel a trace over Gerakis's figure stayed once in two: the pass came before the
  pointer's first drawing. Asked for at that first drawing (PP_DISARM), it cleared every time.

## Results

| Build | SL (purse press, pointer moved off) | The sequel (the same, 4 tries) |
|---|---|---|
| obsidian-edition's | the walk arrow left at 157,145 ([picture](img/2026-12-01-pick-trace-sl-before.png)) | the arrow left over Gerakis's legs, 4 of 4 ([picture](img/2026-12-01-pick-trace-rav-before.png)) |
| this branch's | nothing left, 6 tries, from the walk and the look pointer ([picture](img/2026-12-01-pick-trace-sl-after.png)) | nothing left, 7 tries ([picture](img/2026-12-01-pick-trace-rav-after.png)) |

With the fix: SL's pick on Legcrusher (192,72) rolled and answered (a success, 33 coins; then a failure slipped away),
and a right click put the walk arrow back and disarmed (`pp_armed` 0). The sequel's pick on the Caravan Master
(293,193) lifted 20 ceramic pieces; a right click disarmed. `pp_armed` reads 1 after the first drawing.

**Room:** on top of #535 (which left SL at 0 past `test_dsclog_room`'s margin) the code was 1 byte over a paragraph:
`pp_disarm` asks for the redraw with `inc byte [cs:view_redraw]` (5 bytes, not a 6-byte MOV; the pass tests it for
not 0 and zeroes it), so DSCLOG's segment is unchanged and the PP_FRESH state rides on `pp_armed`. DSCLOG2 grew 16
bytes (672 past its margin). DEVELOPMENT-INTERNALS.md's figures updated.

## Learned for the guide

- A pick press on a person standing at y about 157 lands its release on the result window's Continue line: the
  answer is chosen before it is seen (the dice log's `> Continue` with no picture of the window).
- In the pens a press on a figure's legs (Legcrusher at 192,171) found nothing (the red ring): press the body.
- An armed pick that was put away (a click on the USE screen lost, a right click) makes the next press a plain Look.

## Water

No new area (the slave pens' and the sequel's street are in ROUTE.md).
