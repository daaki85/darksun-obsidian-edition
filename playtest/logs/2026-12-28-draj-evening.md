# Test log: Draj's endings, side stories and old pens, 2026-12-28 (evening)

Build: 3.0.2 / Recompiled 0.3.2 (05ab9afcb, 91f9b52), wide 1920x1080; the mends on `claude/draj-evening-mends`, made from 2cbacae80.
Party: mul, elf, half-giant, thri-kreen, levels 8 to 11. Fights on Computer Control, hit points healed by a memory edit before some.

## Played on the release

1. The high templar's death (24 hit points after the bowl), the golem and its guards (one party wipe, then won in 7 rounds), the captives,
   both rings of the pyramid and the count's guest bed, the three endings at the grate, the serf's ending.
2. The old pens: lock, key, Pehtucl, Kurzak, Count Kalkin and Pehtucl locked up; the white jaguar's hunt.
3. The Green Test (5 rounds), Ohtli spared, Chimali's ring and her real spell; the silk's night fight (10 rounds), Citlali's robe, the bodies.
4. Count Kalkin's letter taken by force (5 rounds, nobody down) and given to Izel; pockets picked by day (Izel, the fruit seller, a guard), with
   the dice of `pickdice.py`.
5. The high templar at full strength, the bowl left alone (6 rounds, two down), then the bowl broken, and in another play carried off to Teaquetzl.
6. The silk's other endings (Ydris's side, both pay, the templars), the Green Test with Ohtli killed (8 rounds), Chimali's two scrolls, Tlotipec,
   the gem in the market's obelisk and the Rod's trip there.

## The mends, before and after

| | Released | Mended |
| --- | --- | --- |
| Last patrol | a guard at (21, 60), the priest at (24, 61), in the house; 9 rounds, one down | by the well (33, 58) and (33, 60); 9 rounds, one down |
| Ydris's men | a guard at (22, 60), in the house; 10 rounds, nobody down | (33, 59), and a giant at (31, 58); 6 rounds, one down |
| Moon Priest's shout at the Green Test | "Portrait 223" | "Moon Priest" |
| The shout in Citlali's store | "The visionary" | "Hired Knife" |
| Ular's collar, the speaker's pack full | "Your packs are full." | "Your pack is full." |
| A thief caught by a guard, a priest or a jaguar warrior with no talk of their own | the line under the blank stone | their kind's face |

With the two at (29, 59) and (28, 60) all eight were on the party at once: 10 rounds and three down. So they stand farther off.

Mended afterwards (2026-12-29), with "Alliance gone", "Pens passed" and "Old pens freed" set by hand in a jump's game:

| Case | Before | Now |
| --- | --- | --- |
| A sick wizard, one of the Alliance dead | "I had a spell for this. I can't remember how it starts." | "You killed our friends! I had a spell for people like you. I can't remember how it starts." |
| The other one catches a thief | "Cocoton! They're robbing the sick!", with Cocoton dead or not | "Help! They're robbing the sick!" |
| The old pens' guard, past him once and the cell emptied | "Still here? The templar's in the guard room." | "The cell's empty! Somebody has to tell the templar, and it won't be me." |

## Learned

- The bracket in the log's "now 0/95 HP (-15)" is what the blow took off, not how far below 0: work out the rest from the line before.
- A dead companion who fell in a fight isn't drawn, but the finder still answers with them, so a person behind can't be clicked (Citlali in her
  doorway). After a change of area they stand upright, drawn, and stay where they are. The untouched original does both.
- A second game started with `start.sh` from the same checkout writes `settings.json`'s `game_dir` and the `dos` folder's files: the first
  game's `startat.py` then moves nobody. Give it a checkout of its own.
- A layout's "speakers" takes a game's face by number ("63") as well as ours by name.
- A person moved in a shipped layout needs `python -m dsloader.areanumbers GAMEFOLDER --other OTHERFOLDER`, or `test_areanumbers` fails.
- An older save keeps the names of scenery its party has already been near: the silk crates still say "Chest" there.
- Clearing the visit marks by the word "roll" in their names also clears "First scroll" and "Two scrolls". Match "roll" as a word of its own.
