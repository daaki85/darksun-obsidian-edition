# O no longer opens the overhead map (both games)

**Under test:** DSCLOG's and DSCLOG2's `MAP_KEY` dropping O and Shift+O on the map (made `KEY_NONE`, taken
by `OUR_KEY`), M still opening and closing the overhead map; in Shattered Lands `CHA_PRICE` moved to the
tail (TAIL_GO) for the room. Builds assembled with nasm before each start (`buildcheck.py`: OK).

## Shattered Lands (DOSBox 0.74, `loadsave.sh pens-after-arena`, window 320x240)

Five pictures, left to right: the map; after O (nothing); after M (the overhead map); after M again (shut);
after Shift+O (nothing).

![SL: map, O, M, M, Shift+O](img/2026-12-01-o-key-sl.png)

## Wake of the Ravager (`ravload.sh ravager-after-ambush`, `ravdice.py` attached)

The same five steps in the street after the ambush: O and Shift+O do nothing, M opens and shuts the map.

![Sequel: map, O, M, M, Shift+O](img/2026-12-01-o-key-sequel.png)

`CHA_PRICE` in the tail is held by `test_dsclog_drawing.ChaPriceTests` (emulated through TAIL_GO); no shop
was opened in play. Water: no new area.
