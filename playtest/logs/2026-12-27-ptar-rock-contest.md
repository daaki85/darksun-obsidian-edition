# Ptar's rock contest (Wake of the Ravager, 2026-12-27)

- Recompiled c335725 with the mod at 931c2ab3 and the mend; the original in DOSBox beside it, without the mod.
- **Before**: held after "It is your turn now, little one.", 6 of 6, and 1 of 1 in the original. F5 and F9 only.
- **Why**: GPL 45's idle handler (658h) ran on past its switch into 74Ah, a wait for a click with no box up. It runs whenever Ptar has no
  order, so on every pass of the game's loop.
- **After** (`ptar_waits`): lost (Strength 21), then won (22, the script asks for more than 21), with Magnolia chained and with her freed; a save made
  while held, loaded, lets the party push. "She's yours!", the key, and the party walks on.
- **Firegazer's box** (`box_far_waits`), Recompiled: the party, the box and Firegazer put by the hole with `startat.py --run`, his step set to 15.
  Before, with the box in Meggyn's pack: 0 of 8 walking clicks, 0 of 6 presses of I. After: 8 of 8 and 3 of 3, "Move the box to the east 2 paces.",
  "That's perfect, now let's get going.", and the question about the ambush.
- **Shattered Lands, no fault**: the friendly dark spider's handler (GPL 202 at 11h) can reach the same silent wait on paper. In DOSBox, without a mend, he gave his
  thanks and the party walked 8 of 8; with the thanks already given and no order, 8 of 8 too. Left as it is.

Learned:

- `startat.py --no-step --run` leaves its triggers round the leader: step off them all once and the commands run again (three boxes, six spiders). Take them
  off with its `take_boxes` after the step.
- When every click is lost and nothing is on the screen, look for a script's `4F n, var 134:2` (wait for a click) that an idle handler reaches with
  nothing said.
- The contest: use the rock left of the cave's middle with the "use" word of its look menu.
- Wake keeps the view's limits by save slot in CHARSAVE.GFF: a copied save goes in the same slot number, or one whose save was in the same area.
