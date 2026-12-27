# Item prices (2026-12-27)

The report: cahulaks sell for 1 ceramic piece in Shattered Lands. The original game has them at 1 as well; no item's
price in Shattered Lands went down between the original files, 3.0.0 and `claude/second-patch`. The rulebook has 12.
All in DOSBox, both games. Not played in the recompiled program: the change is in the prepared files and the save's
items, which both share.

| Game | Save | Build | Price held | Offer | Purse |
| --- | --- | --- | --- | --- | --- |
| Shattered Lands | `selling-junk-celgor` (Gerakis's pair) | 3.0.0 | 1 | 1 | 85 to 86 |
| Shattered Lands | the same | `claude/item-prices` | 12 | 7 | 85 to 92 |
| Wake of the Ravager | `ravager-after-ambush` | `claude/item-prices` | 12 | 7 | 5,000 to 5,007 |

In Wake the pair was a test edit: Gerakis's item 12 made object 611 at the old price of 1. The dice log raised it to 12
as it attached. Nothing was saved after it.

**Clicks.** Shattered Lands' shop: the pair in the backpack at 193,44, SELL 265,63, TAKE IT 140,91. Wake's: Notaku
175,16 with the look pointer, his talk button 195,66, the keys 3, 1, 3, 2, Gerakis's portrait 27,165, the pack's first
place 196,27, SELL 292,64, TAKE IT 145,92.

**The other prices** (`dsloader/itemprices.py`), again from the old saves, whose items the Loader mended as it attached:

| Game | Save | Item | Price before and now | Offer | Purse |
| --- | --- | --- | --- | --- | --- |
| Shattered Lands | `selling-junk-celgor` | Gerakis's Bone Great Axe, 212,81 | 12, 30 | 18 | 85 to 103 |
| Wake of the Ravager | `ravager-after-ambush` | Thy'rokh's Chatkcha +1, 65,50 | 250, 1,800 | 1,080 | 5,000 to 6,080 |

In the same saves the bone axes, dagger and short swords (Shattered Lands) and a suit of scale armour (Wake) had
their new prices too. The rest was read from the prepared files of both games: only the prices listed changed.

**Learned.**
- The dice log won't attach while a test run holds the Loader's lock (`tests/test_areatest.py`): the items then keep
  their old prices. Play after the tests, not beside them. DOSBox is too slow beside four test runs for
  `loadsave.sh`'s clicks as well.
- With the leader at 295,937, a look click at the top edge scrolls the view first: Notaku was then at 159,31, his talk
  button at 178,66.
- Wake's object mends (`ravobjects.OBJECT_MENDS`) each worked on the original records, so a later mend of
  the same object undid an earlier one. They work on the mended records now.
