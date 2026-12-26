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
| A failed pick on Kalkin (roll forced to 100) | "That is my good cloak! You will tear it! Guards, kill them!", then round 1 with him and both his guards |
| A failed pick on Izel, and on the dyer | Their own line, then a fight that ends at once: see below |
| The same two again, with the helper mended (#1437) | Both are in round 1. The dyer walks up and strikes at Balthbeorn |

Two fresh readers then went through the talk (the writing guide's 21 checks), and these of their changes were played:

| What was done | What was seen |
| --- | --- |
| Izel spoken to again as soon as she has the letter | "Be quiet. I'm writing to Tectuktitlay, and I want every word right." |
| Out by the alley to the villa, and back to her | She talks of the men in the cells (`Izel settled` is set on the way out) |
| Kalkin with letter 1 stopped, scrolls 1 and 3 in the pack | A stranger's greeting, with nothing to say about letters. Once he has given his name both letters come up |
| Letter 3 given, then his part in the war asked about again | "We stopped your messenger." and "What are you writing?" are gone |

## Everybody drawn with what they carry

Kurzak sat in his cell with both his swords, so everybody on Draj's maps was compared: the figure, the pack, the sheet and the talk
(the list is in [the pull request](https://github.com/daaki85/darksun-obsidian-edition/pull/1440)). Then these were looked at in the game:

| What was done | What was seen |
| --- | --- |
| The cells, once Izel has the letter | Kurzak, Pehtucl and Count Kalkin, all with empty hands |
| "Kurzak didn't let anybody out." to Izel, and the pens again | Kurzak in Pehtucl's room with one sword, the one he carries |
| The count's room | Kalkin in his own figure, his two guards with sword and shield |
| The villa's door | House Guards in leather with one sword |
| The pyramid's hall at night | Two Jaguar Warriors in their own figure, one sword each |
| Maxtlixoco at full strength, by a party of levels 8 to 11 | Won in 5 rounds. 192 of 312 hit points lost (62%), nobody fell |
| The golem and two Elite Guards | Won, 76 of 380 lost (20%) |
| The last patrol from one quick save, 380 hit points: three plays with the new gear, two with the old | New: 91, 113 and 184 lost (24%, 30%, 48%), one member down twice. Old: 51 and 109 (13%, 29%) |

## Faults found

- **Things of the borrowed body.** A layout's person without `gear` keeps what the body in the game's files carries, beside the
  layout's `loot`: Kalkin had Dagolar's dagger and Living Cloak, and the last patrol wore scale under leather. They have
  `gear` now, and `test_nobody_wears_two_of_a_piece` counts every map of the chapter.
- **A caught thief's victim who has no friends to call doesn't fight.** DSCLOG's `CAUGHT_FAR` looked for the victim in the wrong segment
  (360h, the overlay manager's number for it, where the things table is at 3972h), so their side stayed as it was: read every 5 ms, it
  never became the foes'. Kalkin's own script turns him and his guards itself. Mended by the caught-thief work (#1437).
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
- **A fight that ends as it starts** leaves the Loader thinking one is on: the purse is missing on the USE screen until the save is loaded again.
- **Izel stands in her post by day only**: set the clock (`gameclock.py 10`) before arriving, not after.
