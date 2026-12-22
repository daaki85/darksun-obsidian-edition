# Play check: the Sorrows' bags (2026-11-29)
Under test: ravobjects.sorrows_bags (RGN0452.GFF copy, DSCLOG2 copies table entry RGN045, bit 512).
Build: branch claude/script-bugs-round-two, DSCLOG2 rebuilt. Save: ravager-roost, then ravjump to region 0x45.

1. Loaded ravager-roost, ravjump to UnderTyr (region 0x45) at square (5,13). Arrived, no crash.
2. `copied.py`: DSCLOG2's copied bits 0b1000000111, bit 512 set: the game opened RGN0452.GFF (the mended copy), not the stock RGN045.GFF.
3. Every thing on the map read with `ravloot.py thing T` (T 0 to 330): the coin items (type 9, name 8 "Coins", 30 coins each, one of 2,000) and no item named "Bag" (name 103). Before the mend the three maze bags were object 3229, the "Bag" that is neither a bag nor money.
4. Not done: picking a bag up (the coins' count is the record's price, the same record every other coin bag in the region uses).

Tool made from this play: `ravcopied.py` (was a scratch script) reads the COPIED word with every bit named.

Water: none seen at the jump square in UnderTyr (only read the map's things; no jug, waterskin or fountain among them).

Result: the fix works in play: the region's copy is the one opened and the bags are coin bags.

## A Sorrows chest (tried, not reached)

Under test: `chest_disarm` (GPL 325's disarm rolls find/remove traps) and its text fix at 6C3h (the lid's
"firmly shut" now says it takes someone stronger). A second play: ravager-roost, `ravjump.py 0x45 61 13` (beside
the chest at map pixel 1015,200; GMAP open there), Reyhan's talk, Space. `ravcopied.py RGN045.GFF`: opened.
The leader came to (994, 212), but the view stayed elsewhere: the camera (DS:1408h) written as the jump's notes
say (leader less 152, 88: 842, 124), then USE (24,20) and Escape, drew a broken half map, and the camera read
back x 1674 a moment later (the game moved it again). `pointer.py walk` timed out (it is Shattered Lands'). Left
there: the chest fix is checked by the tests only (`test_chest_disarm`, `test_text_mended`).

Learned: after a jump to a region with no fight, the camera write alone isn't enough here; walking the leader a
step (ravgo.py) to make the game set its own camera is the next thing to try.
