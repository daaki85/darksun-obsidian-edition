# 2026-12-01: pointers and panel copies left on the map with the combat log up

**Under test:** branch `claude/log-panel-traces` (on the memory pass, #537). The user's pictures, on Dark Sun
Recompiled with Shattered Lands: a row of pointers across the map after scrolling left at the screen's edge with
the log's panel up, the panel's left edge copied and white ticks after scrolling right, and pointers left after
scrolling the log with the mouse wheel.

**Set-up:** SL from `pens-after-arena` (`panel.sh show`), a fight from `fountain-user` (no memory edit, nothing
saved); the sequel from `ravager-after-ambush` (`L`). The DOSBox lock held.

## What makes the traces

- At the screen's edge the game scrolls the view through its centring routine; DSCLOG's VIEW_MOVED, at its end
  (CENTRE_XY), draws again where the scroll copied the panel to, by the game's rectangle routine
  (REDRAW_CLIPPED). That routine ends with the pointer put on again, there in the middle of the scroll: the next
  step copied the pointer 64 pixels over, and so on (a row of them; at the right edge only the pointer's left
  column shows, the white ticks).
- Ruled out one by one, each with the pointers still left: PANEL_TICK's view drawn again, PANEL_DRAW_POINTER's
  pointer, the panel's blit, the staging screen's copy, the drawing in parts round the panel, setting the game's
  pointer hidden (`[3C46h]`, which that routine doesn't read) around the call. With VIEW_MOVED off: none left
  (and PANEL_TICK's own catch of the moved view cleans the panel's copies a pass later).
- The fix: VIEW_MOVED keeps its quick redraw (the panel's copy goes at once) and asks for the whole view on the
  map's next pass (VIEW_REDRAW): no pointer is left. The sequel's VIEW_MOVED always drew the whole view (no
  quick path): nothing was left there.
- The wheel: writing DSCLOG's `panel_new` (what the Loader's wheel hook makes it do) with the pointer moving over
  the map and the panel left nothing in DOSBox, old build or new. PANEL_DRAW_POINTER now draws the pointer again
  only when the panel covered it (both helpers), so a log scrolled with the pointer on the map draws no pointer.

## Results

| Build | Edge scroll left (pens) | Right, then up | The log scrolled (`panel_new` x16) |
|---|---|---|---|
| before (#536's) | a row of pointers and red rings ([picture](img/2026-12-01-panel-edge-before.png)) | white ticks ([picture](img/2026-12-01-panel-edge-right-before.png)) | nothing left |
| this branch | nothing left | nothing left | nothing left ([all three](img/2026-12-01-panel-edge-after.png)) |

With the panel hidden: nothing left, before as after. A fight (`fountain-user`'s ambush, a round of turns with the
view centred on each): no copy of the panel, no pointer. The sequel's street, the panel up, left, right and up
edges: nothing left ([picture](img/2026-12-01-panel-edge-rav-after.png)).

**Room:** DSCLOG's segment grew 16 bytes (1,232 past the margin), DSCLOG2's 16 (2,144). DEVELOPMENT-INTERNALS.md's
figures updated.

## Learned for the guide

- `pens-after-arena`'s view can scroll both ways: load it again before each edge test (the earlier test's scroll
  leaves the view at the map's end).
- In a fight E opens the Effects screen; END TURN is on a member's END menu (a click on the member).

## Water

No new area.
