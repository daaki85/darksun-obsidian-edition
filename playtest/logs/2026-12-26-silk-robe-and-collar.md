# The Wyrm Silk Robe on the chest, Ular's Collar at DEX +3

Under test: branch `claude/silk-robe-chest` (DSCLOG `dbdfcfae`, DSCLOG2 `8c87a421`). Shattered Lands on Dark Sun Recompiled at 1920x1080, save
`war-won-A` (project files), the items given in memory, nothing saved after it.

| What | What was seen |
|---|---|
| The robe on a level 8 druid's chest | AC 4 to 2, every save 1 better, Prot Fire among his effects; the item's box says WYRM SILK ROBE +2, value 25000, AC bonus 2 |
| His Shapeshift in the fight in Citlali's store | SHAPESHIFT (4 LEFT) on the button, and he became a wyvern. The dice log then said "2 left today": a beast's gear is put aside, and the robe's change was counted without it. Mended (`shapeshift.py`), and seen right in the sequel, below |
| The collar on a member with DEX 21, three times on and off | 24 each time, 21 with it off |
| The collar before the change, five times on | +1, +3, +2, +6 and +1: Cat's Grace rolled anew at each wearing |
| Alagorn, shown the robe | Its story, now beside the Cloak of Protection and the Ashen Robe |

## The same party in Wake of the Ravager

The two worn as the party was saved, taken across by the Loader's transfer (`ravtransfer.py`), added on ADD and played from START GAME, on Dark Sun
Recompiled at 1920x1080.

| What | What was seen |
|---|---|
| The robe on and off the druid's chest | AC 2 and 4; every save 1 better with it; Protected vs Fire on and off with it |
| The robe over a bone helm, arm and leg pieces | No AC from it: a robe's counts only without armour, as in Shattered Lands. The saves still count |
| His Shapeshift in the first fight | SHAPESHIFT (4 LEFT), then "becomes a wyvern (3 left today)" in the dice log |
| The collar as the party joins | DEX 21 to 24 |
| The collar taken off and put on, three times | 25 each time: a fault. The game (7B99Ah) wrote the collar's power number, 141h, over its charges, the 3 |
| The same with a patch that kept the charges (since taken out) | 21 without it and 24 with it, but the box showed it worth 4,815,000: the game took it for 321 collars |
| The same with neck items that don't stack (`ravager.single`), the patch out and the program built again | 21 without it and 24 with it, three times; worth 15,000 before and after, its icon right |
| A collar worn before that change, as a saved game keeps it: its charges written over with 321 in memory, put on, then the dice log started (#1802) | DEX 25. The log gave it back its 3 at once (`ravgear.lost_charges`). The score on the sheet stayed 25 until the collar came off: 21, then 24 with it on |

**Learned.**
- After a worn item's mend, open its box too: the price showed what the character's scores didn't.
- A worn item in the sequel must be taken off and put on again too: the party's joining readies it by another way, and showed no fault.
- `ravload_recomp.sh` with a folder in `saves/` whose CHARSAVE.GFF is the transfer's, `RAV_MENU=1`, gives the ADD list. In the wide window its
  ADD button takes a click at 60,157 of the game's pixels, not `ravclick.py`'s 252,47; use `ravclick_recomp.py`.
- To give a made druid room in a full pack, pick the item up, click another member's portrait and one of their empty cells.
- `kitset.py` changes the classes but not the class flags: a robe is then refused on the chest. For a druid add `sheetedit.py N "flags=0x10"`.
- Close an item's box with a click away from its slot: a left click on the slot picks the item up, and Escape can then leave it on nobody.
- For a fight at hand in Draj: `gameclock.py 22`, `gameflags.py n228=15`, `startat.py 46 64 80`; end the talk and the store is attacked.

**Water.** None looked for.
