# Count Kalkin, Kurzak and the unsent letter in Draj

2026-12-23, Shattered Lands in DOSBox, branch `claude/draj-kalkin`. Three parties that have won the last battle (the ones of
[the side by side play](2026-12-23-draj-side-by-side.md)), each in a game of its own. Nothing was saved after a memory edit but the
party's flags and purse. [DRAJ.md](../../obsidian-edition/areas/sl/DRAJ.md#count-kalkin-and-his-letter) has what the count does.

| What was done | What was seen |
| --- | --- |
| The count's bedroom, with letter 1 delivered | He knows the party at sight ("Pehtucl wrote that you were heading my way."). Who he is, why he came, his men in the war, the way home and his necklace all answer as written |
| Three picks by the party's thief (roll forced to 1) | Kalkin's Necklace, the Unsent Letter, then his purse. He misses both things when he is next talked to |
| "It wasn't us." | He blames the servants, and there is no fight |
| Izel, by day, with the letter | She takes it, the party gets 5,000 experience points and a level-up's windows, and she has the pens. The key to the captives' chains comes for nothing |
| The pens after it | Pehtucl and Kalkin in one cell, with their own lines. Kurzak in chains beside them, on the first visit too |
| "Kurzak didn't let anybody out." to Izel | She gives him his keys back. He stands in Pehtucl's room, and Kalkin complains that he spits in their water |
| The letter to Pehtucl, with the captives' key already given | 1,000 ceramic back, then "The count and I had a long talk." Kalkin has lost his ink |
| Pehtucl, killed in the escape, threatened (a CHA check) | He gives the key |
| Letters 3 and 2 given back to Kalkin | Two gems, then one. The bed next door asks, and the party rests 8 hours: hit points back |
| Pehtucl's guards fought | Won, 8 hit points lost |
| The chapter's ending in Teaquetzl | It tells what became of Pehtucl and the count |

## Faults found

- **Things of the borrowed body.** A layout's person without `gear` keeps what the body in the game's files carries, beside the
  layout's `loot`: Kalkin had Dagolar's dagger and Living Cloak, and the last patrol wore scale under leather. They have
  `gear` now, and `test_nobody_wears_two_of_a_piece` counts every map of the chapter.
- **On the first visit to the pens after the war three of the four captives stand there**, not four: the map's own people leave the
  table of 42 creatures too little room. It was so before the count, and the fourth stands there from the next visit.
- **"BAD GPL EXIT" at every step near Teaquetzl's serf** was the test save's fault. It was made inside Teaquetzl with an older build, whose
  serf had another object number, and that serf stayed beside the new one with a sight script that is gone. `whereis.py serf`
  shows both. With the old one removed by script the whole ending played without one such line. Players' saves have no such serf.

## Learned

- **A save made on a chapter's own map keeps the people of the build that made it.** `whereis.py` prints object numbers now: one name
  twice, with a number that is not in `areas/sl-numbers.json`, is a leftover.
- **The first visit to the pens** opens a narration box: click it away before looking for anybody, for the people are made after it.
- **`startat.py --run`** runs a script where the party stands and prints NOT MOVED, as it should. It holds two objects at a time: more is
  "longer than the script". Go to the square with a second call.
- **`pocket.sh`'s portrait** of the fourth member is at (120, 118) on the USE screen.
- **Izel stands in her post by day only**: set the clock (`gameclock.py 10`) before arriving, not after.
