# 2026-11-29: Wake of the Ravager's combat log panel hidden with L

**The report** (the owner, DOSBox-X, after #297): L "sort of" hides the log, but its picture stays on the
map until the view scrolls.

**Cause**: Shattered Lands' DSCLOG draws the whole view again when the panel goes (VIEW_AGAIN, the game's
centring routine on the view where it is), as a scroll does; DSCLOG2's port drew only the panel's rectangle
again (PANEL_ERASE through the game's rectangle routine, page 1 and a flip), which in DOSBox-X left the
panel on screen. Now DSCLOG2 does as SL: VIEW_AGAIN on hiding and on the panel growing smaller.

**Setup**: plain DOSBox 0.74 (DOSBox-X 2025+ isn't in this container), `RAV_LOADER=1 sh ravload.sh
ravager-after-ambush`, `ravdice.py 3000`.

- L shows the panel; L again: gone within 0.5 s, the map whole under it, nothing left after 2 s
  ([picture](img/2026-11-29-ravager-log-hide.png): shown, 0.5 s after L, 2.5 s after).
- The header's - (game 300,126): collapsed to one line, the map drawn again under where it was.

## Water

Nothing new (Tyr's street).
