# An item swapped for one on the ground

A playtest of Wake's second half: a stone pick on the pointer was gone when a herb was picked up, and lay far away on the map. Under
test: branch `claude/second-patch` on Dark Sun Recompiled, before and with `swap_drop_x`.

| Game | Before | With the mend |
|---|---|---|
| Shattered Lands, `pens-after-arena`: the long sword put on the ground, an arm guard taken in hand, the sword picked up | The sword lay at 1772,380 and the arm guard went to 380,380, 1 of 1 | Both at 1772,364, 1 of 1 |
| Wake, `ravager-arslan`: the gythka on the ground, the Dragonsbane sword in hand, the gythka picked up | 3 of 3 far off (the playtest: 365,209 became 209,209) | Both at 1446,1128, 1 of 1 |

**The cause** is the game's own: it passes the new thing's Y as the X too (Shattered Lands 5EECFh, the sequel 63396h).

**Later the same day** the mend became `swap_place`: `swap_drop_x` gave the top left corner of the new thing's picture, so the held one
lay one square further up (380 became 364 above), which can be inside a wall. It is the feet's place now, as the Look box's own Take gives it.
Played in both games on DOSBox: the two things lie on one spot.

**The way.** Take the item in the inventory, Escape. A right-click goes round the pointers: the item (3), the walk arrow (1), the sword (4),
the eye (2). With the item up, a click on the ground puts it down; with the eye, a click on a thing takes it. The leader must be near, and
choosing another member in the inventory makes that one the leader. A click by `xdotool` lands 4 or 5 pixels right and below its window point.

No new area was seen; no water to note.
