# Four messengers, four letters

**Under test**: `claude/messenger-letter`, Shattered Lands in DOSBox. Dark Sun Recompiled was not played: the change is in the
game's data alone, with no helper file touched.

Saves: a raised party that has won the war, from the Draj plays, and `pens-after-arena`. The state of the war was set
with `gameflags.py` (136, 137, 138, 278) and maps reached by a jump. Nothing was saved. Fights by Computer Control.

| What | Seen |
| --- | --- |
| Letter 1, the game's messenger, war not begun | He meets the party as before. Killed: flag 245 set, letter 1 intercepted, his scroll on the body. The pens' party lost this fight twice, so its hit points were held up by memory edits |
| He rides on at 7 squares | Twice he was past the party before the 3 squares at which he throws. Ours throw at 5 |
| Letter 2, one village settled | East from the same post. Killed at the first blow, scroll on the body, read from the pack, 1,000 XP |
| Letter 3, both settled | Left alone he rides the whole way to the south edge and is gone, not intercepted. Met: fight won in 5 rounds (385 dealt, 95 taken), scroll, read, 1,000 XP |
| Letter 3 read again on the Messenger Route, in letter 2's time | The same words, no second XP |
| Letter 4 by the drain | He comes, throws, "A scroll falls from the messenger's jerkin. You snatch it up!", fight |
| Letter 4, a western hole, he not met | He is brought there, the same meeting. Afterwards the hole asks its question and lets the party down |
| Letter 4, party put straight into the sewers | He is by the pool, the same meeting. Five slaad: won in 4 rounds (354 dealt, 249 taken) |
| Letters 1 and 4 read in the sewers after the war | Each its own words. Letter 1 then counts as intercepted |

Not played: packs so full that the fourth scroll lies on the ground, the northern hole (the same script as the western one),
and the slavers' meeting after messenger 2. The unit tests run those scripts.

First tries that failed: seven slaad left one of four standing. Uses registered in MAS 99 did nothing in an older save.
Objects 7019 to 7021 had no Use button.

**Water**: none noticed by the drain, at the western hole or on the messengers' road over White Sands.
