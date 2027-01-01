# The shadows of the arena's bone fence (2026-12-31)

**Asked** (Daaki): the arena's bone walls still showed the game's drawn shadows, and the ones we added were too solid for bones. Other fences and
open-work walls in both games to be checked for the same. Dark Sun Recompiled, wide map at 3x, headless, `startat.py` and `clockset.py`, nothing saved.

| Step | Seen |
| --- | --- |
| Arena (0x2A 30,18) at 9:00 and 15:00, as released in 3.0.6 | solid slabs along both sides and under the fence; shade to the right of every bone at 9:00 too; the old shade at the gallery's foot |
| The same with the fix, at 9:00, 12:00, 15:00 and 21:00 | a shadow for each bone, by the hour, with light between; no drawn shade; the gallery's shade moves |
| The bone gate, open | first the shut gate's shadow stayed in the gap: the shadows are now cast again when a gate's frame changes |
| The bone gate, shut (its frame held at 0 by a memory edit, party at 35,19), at 9:00, 12:00, 15:00 and 21:00 | its shadow by the hour, darker than the fence's under its solid lower bar; no drawn shade |
| Bone fences in 0x04 (72,27), 0x14 (36,38), 0x1A (96,86) and 0x26 (68,7); rocks in 0x1F (32,14), 9:00 | each bone's shadow to the left, none left to the right |
| Cacti in 0x07 (102,75), a crystal in 0x21 (108,87) | their old shadows are pictures of their own: gone too, the crystal casts one for the first time |
| The slave pens (0x29 12,50) | as before |
| Wake, Tyr's streets (0x32 40,40), 9:00 | as before. All outdoor things of areas 1, 32h, 3Bh, 41h and 42h looked at as pictures: no bone fence, no drawn shade |

Shade under the great skull of 0x14 and wagons' shade are left: nothing casts in their place.

**Learnt**: a square the map of ways shuts (192 and up) is the top of a wall to the program unless the Loader's file has a foot for it, an empty one too
(`sunshade._area`). Pictures 1441 to 1447 have other numbers in the Loader's copy (`sunshade.MOVED`): compare a thing's picture in the running game,
not only in the game's files. Look at a shadow at 9:00: at 15:00 a drawn one lies where the hour's does.
