# Test log: Wake of the Ravager's item pictures matched to Shattered Lands' (2026-11-28)

Under test: the Loader's copy of OBJEX.GFF with step `item_icons` (`dsloader/ravicons.py`: 62 swaps from the
player's SEGOBJEX.GFF, 11 redraws). The Loader's way (`ravload.sh ravager-after-ambush /tmp/playtest/ravIC`, a
throwaway copy of the sequel, Shattered Lands at `$WORK/inst`). Nothing saved.

## Steps

1. **The party as saved** (I on the map, the portraits at game 22,71 and 22,165): Terrannus's leather arm, chest
   and leg armour and his Shield +1, Gerakis's brigandine chest and legs, all in Shattered Lands' pictures
   (`img/2026-11-28-ravager-item-icons-worn.png`).
2. **A test edit, never saved** (`ravshop.py entity ITEM OBJ`, new: an item record's object, so its picture):
   Life Stealer (682), the Stalker Cloak (30011), a hat (1607), sandals (1611), Boots (1603), Shield +3 (843),
   Bracer +3 (30008), the Quicksilver Glove (31211), Armor +3 (853), Chain Armor +3 legs (803), Scale Armor +1
   (852), the Rope (2252), a One-use Scroll (31300), the Necklace (31209). All drawn as the new pictures
   (`img/2026-11-28-ravager-item-icons-inventory.png`).
3. **The shine**: a burst on Gerakis's inventory (`ravburst.sh shine 4`): the worn column (window x 342-358,
   y 168-307: the chain legs +3 and scale armour +1, given a green shine) changed in 51 of 63 frames.

## Found

- **The inventory keeps an item's picture once drawn**: an item edited to another object after its member's
  inventory was shown still showed the old picture after the map and I again. Edit before the first look (reload
  the save, edit, then I).
- A burst's crop is in window pixels (640x480 for the sequel's window), not game pixels: the right worn column is
  at x 330-360 there.
