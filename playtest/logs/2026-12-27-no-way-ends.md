# Somebody sent off the edge of the map

A playtest of Wake of the Ravager's second half: the game stood still twice in the Upper Mines (38h), in the room west of the cave-in. No key or
click worked. Under test: branch `claude/second-patch` on Dark Sun Recompiled with `no_way_ends`.

| Game | Without the mend | With it |
|---|---|---|
| Wake, the playtest's save in the room | Stood still 2 times (the playtest), miner 36 sent to column -1 | Miners 33, 36 and 37 sent to -1,70 by hand 12 times each: they give up, wander on, and the party walks |
| Shattered Lands, `pens-after-arena` | Not played; its routine alone in an emulator never ends either | Things 43, 44, 46 and 47 sent to -1,30 by hand 12 times each: the game goes on, the party walks |

**The cause** is the game's own, in both (Shattered Lands 205ACh, the sequel 23E5Ch). After a search that finds no way, the walk routine writes -1,
its "none", as the column it looks for, and goes round once more to leave. A person wanted at column -1 matched it, so the routine searched
again, for ever. People who wander by a script near the map's left edge draw that column now and then. `tests/test_no_way_ends.py` runs both games'
routines, with and without the mend.

**The way.** A thing's walk is three words, column, row and order (15: go there), at (load + 3F49h):08A3h + 13h x thing in the sequel and
(load + 3972h):08A6h + 13h x thing in Shattered Lands. Memory only: never save after it.

No water seen.
