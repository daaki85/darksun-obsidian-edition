# The combat log's line for a purchase (2026-12-30)

Under test: `claude/log-purchases`, on `claude/shop-shelf-order`. Money was given in memory in the DOSBox play of Shattered Lands. Nothing was saved.

| Where | Done | The log |
| --- | --- | --- |
| DOSBox, `selling-junk-celgor`, Celgor | the cloak bought, the Inixhide +1 sold, a scroll bought | `Gerakis buys Leather Cloak for 24 ceramic pieces`, `Gerakis sells Leather Inixhide +1 for 3600 ceramic pieces`, `Gerakis buys Scroll for 9000 ceramic pieces` |
| DOSBox, `ravager-after-ambush`, the ranged-weapon stall | a bow bought, the chatchka +1 sold | `Thy'rokh buys Wooden Bow for 31 ceramic pieces`, `Thy'rokh sells Obsidian Chatchka +1 for 972 ceramic pieces` |
| Recompiled at 1920x1080, Celgor | armor sold, the cloak bought and put in the pack | `Gerakis sells Leather Arm Armor for 12 ceramic pieces`, `Gerakis buys Leather Cloak for 24 ceramic pieces`; both in the panel on the map |
| Recompiled at 1920x1080, the stall | the chatchka +1 sold, the arrows +1 bought and put in the pack | `Thy'rokh sells Obsidian Chatchka +1 for 972 ceramic pieces`, `Thy'rokh buys Wooden Arrow +1 for 1512 ceramic pieces`; both in the panel |

The money on the screen fell by the price in the line each time, and the thing got no second line once it was put down. The DOSBox plays came before the test
for the shop's window (`sell.shop_in_front`); the Recompiled ones have it.

## Learned

- `covered.HELD` says only that something is on the pointer. Its number is the item of thing 523 (`covered.held_item`): read as a number it named a cloak "Wooden Shield".
- `sell.SHOP_FLAG` is 1 in a talk too, seen in Celgor's before his shop opened. For "the shop's screen is up" use `sell.shop_in_front`.
- A place in the 330x273 window of Recompiled, X, Y, is ((X-5)*6+5, (Y-58)*6+28) in the 1930x1113 one, so a route worked out in one serves the other.
