# S in a shop keeps the Chitinward (2026-12-30)

Daaki: "S at a vendor sells the chitenward", and metal shouldn't be sold either. Branch `claude/s-keeps-named-gear`. Nothing was saved.

**Every item of both games** in the Loader's copies was put through `sell.plain_gear`. No item whose type is of metal is offered, before or after.
Offered before, kept now: the Chitinward's three pieces, the Eternal Light Coin, the Lanterns of Continual Light and Darkness, the Fine Bow, and
Shattered Lands' Koeatl's Cloak, Serpent Ring, Seeker and Dapartea's Helm. Plain rings and necklaces are of no material in either game: S still offers them.

**Shattered Lands, DOSBox** (`selling-junk-celgor`, `openshop.sh`): Gerakis's pack given by `setitem.py` the Chitinward, its arms and legs, the
Eternal Light Coin and a metal long sword, beside an obsidian long sword, a bow and two leather pieces. The old rule came to 4,881 (asked of the
running game with the new test left out). S offers 81. TAKE IT: "Gerakis sells 4 things for 81 ceramic pieces", and the rest stays in the pack.

**Wake of the Ravager, DOSBox** (`ravager-after-ambush`): Gerakis's pack given the Chitinward and its arms (plus and power 0, as brought from Shattered
Lands), the Eternal Light Coin and an obsidian long sword. The old rule: 3,045. S offers 45, and TAKE IT sells the long sword alone.

**Dark Sun Recompiled**, 1920x1080, the same two packs: 81 at Celgor's and 45 at the woman's stall, and the same things sold and kept. No missing
function in either run's log.

Learned: a shop in Wake in under two minutes: `ravgo.py y 1130 x 420 y 1000 x 300 y 940`, two right-clicks for the eye, a click on the woman
in purple at 30,128 and Y. `ravsetitem.py` with 19907 and 19908 gives the greater Chitinward (+1): put the plus and the power to 0 for the lesser. On Recompiled at
1920x1080 from the same save: the party's walk is clicks at 740,90, then 60,560 twice, 60,500 and 760,400, the eye, and the woman at 552,246.
