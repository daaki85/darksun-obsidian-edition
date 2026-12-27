# Ptar's rock contest (Wake of the Ravager, 2026-12-27)

- Recompiled c335725 with the mod at 931c2ab3 and the mend; the original in DOSBox beside it, without the mod.
- **Before**: held after "It is your turn now, little one.", 6 of 6, and 1 of 1 in the original. F5 and F9 only.
- **Why**: GPL 45's idle handler (658h) ran on past its switch into 74Ah, a wait for a click with no box up. It runs whenever Ptar has no
  order, so on every pass of the game's loop.
- **After** (`ptar_waits`): lost (Strength 21), then won (22, the script asks for more than 21), with Magnolia chained and with her freed; a save made
  while held, loaded, lets the party push. "She's yours!", the key, and the party walks on.
- **From the script alone, not played**: `box_far_waits` (GPL 35) and Shattered Lands' GPL 202.

Learned:

- When every click is lost and nothing is on the screen, look for a script's `4F n, var 134:2` (wait for a click) that an idle handler reaches with
  nothing said.
- The contest: use the rock left of the cave's middle with the "use" word of its look menu.
- Wake keeps the view's limits by save slot in CHARSAVE.GFF: a copied save goes in the same slot number, or one whose save was in the same area.
