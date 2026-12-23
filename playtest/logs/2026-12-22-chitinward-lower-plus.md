# 2026-12-22: the Chitinward without a plus (Shattered Lands) and +1 (Wake of the Ravager)

**Under test**: branch `claude/chitinward-lower-plus`. Every piece's type AC 1, as leather's; no plus in Shattered
Lands, +1 in the sequel; a saved game's pieces changed as it plays (`worldgear.mend_items`, `ravgear.mended_shell`).
Autosave and quick save off, nothing saved.

## Shattered Lands (DOSBox 0.74, `loadsave.sh pens-after-arena`)

1. Gerakis's three worn leather pieces (items 23, 25, 24) written over with `worldgear.CHITINWARD`'s records at +1, as an
   old save holds them, and his worn list's head given to K'ratchek (creature record +8).
2. K'ratchek's AC 0 with none, -6 as an old save's pieces read with the new types; within the dice log's next pass
   the three had no plus and his AC was -3.
3. Inventory: AC -3; each piece's box "AC BONUS:1" and no plus in its name. The chest picked up: AC -2.

## Wake of the Ravager (`ravload.sh ravager-after-ambush`, then `ravdice.py`)

1. `ravsetitem.py` on Terrannus's worn pieces: 19907 (chest), 19908 (arms) and 19909 (legs) at +2, the arms then given the
   number saves before #496 have (22742); Gerakis's chest made a transferred lesser one (22740) at +1.
2. With the dice log attached: chest, arms and legs +1, the arms back on 19908; the lesser chest no plus.
3. Terrannus's worn list's head given to Thy'rokh: AC -2 to -10, 6 of it the set's and 2 the Leather Shield +1's that came
   with the list. Boxes: "Chitinward+1", "Chitinward Arms+1", "Chitinward Legs+1", "AC BONUS:2" each, the chest with its
   power's mark. The chest picked up: AC -8.

## The prices, both games (played again)

The old prices written on the old pieces first. After the dice log's pass: Shattered Lands' chest 1,500, arms and legs 3,000
(their boxes show it); the sequel's chest 8,000, arms and legs 6,000, a transferred lesser chest 1,500.

**Learned**: `ravload.sh`'s DOSBox can outlive `session.py stop` on rav.pid; a second game then gets no capture (`shot.sh`
finds no file). Check `pgrep -a dosbox` between the two games.

**Learned**: a whole worn list moves to another member by swapping the two creature records' words at +8 (both games):
quicker than dragging pieces, and it takes what else is worn with it.
Not seen in play: Yiss and the three thri-kreen dropping their pieces (their records are checked by the tests).
Water: no new area.
