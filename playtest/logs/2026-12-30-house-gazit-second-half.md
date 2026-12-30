# House Gazit's second half (Wake of the Ravager), 2026-12-30

Under test: `housegazit.py` on DOSBox, the sequel's Loader copy. Party of four, levels 12 and 13, Balanced. Quest steps were
set by script (`startat.py --run`) where a play had shown them already. The first half: [2026-12-29](2026-12-29-house-gazit.md).

| Step | Seen |
|---|---|
| Behind Acar's tapestry, the psurlons in his house dead, the puzzle solved | Garzak stands at the edge, the line about him comes at 12 squares, he talks as SSI wrote him |
| The deal, "I've changed my mind.", an attack | Taken, his guards come, he fights |
| The tapestry in the north wall, Garzak met | A menu: House Gazit, the dark, stay here. Both ways lead where they say, and the starry one back |
| The dark place | Psurlons stand quietly and turn on the party one by one. Save and load there: the same |
| Garzak dead, Oredon | His two answers, the threads of light, the way shut (flag 330) |
| Oredon asked to take the jann | "Not yet" with the camp's business open; settled, he agrees, says farewell, 200,000 points each, the cage is empty |
| The jann camp after that | A line, then the tents and people gone in 5 seconds |
| The tapestry given | The warning while Magnolia is held, all three replies, he leaves with it. Oredon asks where he went |
| Back in House Gazit | He leads two psurlons in. Slain, he has the tapestry on him |
| Acar | The hint with his chest; after flag 330 the chatkcha and coins, once, and no more in the same talk or a later one |

**Fair fights**, weapons alone, no spells: one psurlon beaten in 2 rounds for 26 damage. The betrayal (Garzak and two) won in 7
rounds, 182 dealt and 193 taken, one member standing. With three psurlons it was a rout, hence one fewer.

## Faults found and mended

- Acar paid every time he was asked. SSI's test reads a mark in "this person's" record (802Ch), which at that point of the
  talk isn't Acar's. A saved flag of ours keeps it now.
- All eight psurlons and Garzak came at once, and fought Oredon and each other (sides 3 and 4 against 7).
- The jann camp's emptying ran behind a black screen for 14 seconds, as if the game hung. In view it takes 5.
- In Recompiled's wide view that line stood on a black map till it was clicked away: the wide view draws a map from the game's
  first redraw of it. The court now goes before the line, which makes the game redraw. A line said straight after an arrival's
  fade needs a redraw before it.
- Recompiled left the tents' shade on the sand (its own pull request).
- "Mosaic pbpsur", an artist's note, lay on the ground at (81, 23): object 6441, not floor.
- The view stayed on the old room after a step between rooms, and the arrival square was off the rock.

## After the review: the steps in six flags

Garzak's step is in flags 791 to 796 now, one for each step, and no longer in a number that a player's own map could have
counted in. Seen again in Recompiled's wide view, from saves of the first play with the flags set to match:

- A save with 4 in the old number walks into Tyr: no Garzak, no fight, and the quest starts as it should.
- Garzak at the rock's edge, his talk, and the north wall's tapestry into the dark (791, 792, 793).
- With the tapestry given, the way home to Tyr finds him and two psurlons in the west wing; his death sets 796. (Hit points
  were changed for this fight, so it tells nothing about balance.)
- Oredon knows that he is dead.

## Not played

Acar's hint for a party that had his first thanks before this build. Hard and Hideous. Shattered Lands isn't touched.

## Water

None seen among the psurlons' stars, in Ikibod's room (its table holds flasks and lamps) or where the jann camp stood.
