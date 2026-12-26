# The Wyrm Silk Robe on the chest, Ular's Collar at DEX +3

Under test: branch `claude/silk-robe-chest` (DSCLOG `dbdfcfae`, DSCLOG2 `8c87a421`). Shattered Lands on Dark Sun Recompiled at 1920x1080, save
`war-won-A` (project files), the items given in memory, nothing saved after it.

| What | What was seen |
|---|---|
| The robe on a level 8 druid's chest | AC 4 to 2, every save 1 better, Prot Fire among his effects; the item's box says WYRM SILK ROBE +2, value 25000, AC bonus 2 |
| His Shapeshift in the fight in Citlali's store | SHAPESHIFT (4 LEFT) on the button, and he became a wyvern. The dice log then said "2 left today": a beast's gear is put aside, and the robe's change was counted without it. Mended (`shapeshift.py`), and tested in `test_shapeshift.py`, not played again |
| The collar on a member with DEX 21, three times on and off | 24 each time, 21 with it off |
| The collar before the change, five times on | +1, +3, +2, +6 and +1: Cat's Grace rolled anew at each wearing |
| Alagorn, shown the robe | Its story, now beside the Cloak of Protection and the Ashen Robe |

Not played: the robe in Wake of the Ravager (its tests, and the lists for the program made with no miss).

**Learned.**
- `kitset.py` changes the classes but not the class flags: a robe is then refused on the chest. For a druid add `sheetedit.py N "flags=0x10"`.
- Close an item's box with a click away from its slot: a left click on the slot picks the item up, and Escape can then leave it on nobody.
- For a fight at hand in Draj: `gameclock.py 22`, `gameflags.py n228=15`, `startat.py 46 64 80`; end the talk and the store is attacked.

**Water.** None looked for.
