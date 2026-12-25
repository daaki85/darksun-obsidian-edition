# 25 December 2026 · Three more random foes on the Grey Isles

**Under test**: `claude/isles-encounters` (PR 1599), Shattered Lands in DOSBox, three games at once, one for each
creature. Computer Control played every fight. Parties of levels 5, 7 and 9 were made from `temple-saved` with experience added
in memory: four strong characters (STR up to 20, magic weapons). The new groups' chance was set to 100% in a test copy.

| Foes | Party | Rounds | Damage taken | Notes |
|---|---|---|---|---|
| 8 sand howlers, Far Sands, 22:00 | level 5 | 3 | 30 | all eight in one fight |
| | level 7 | 3 | 29 | two gazes, both saved |
| | level 9 | 3 | 9 | |
| 2 dune reapers, Far Sands, 12:00 | level 5 | 2 | 70 | one member left with 1 hit point |
| | level 9 | 1 | 0 | |
| 3 dune reapers together, after the fix | level 5 | 4 | 116 | won, two members at 1 and 11 |
| 2 wyverns together, Curse Ruins, 18:00, in a trial of the fix | level 5 | 2 | 24 | poison saved |
| | level 7 | 1 | 0 | |
| | level 9 | 1 | 12 | |
| The same, the fix as committed | level 9 | 2 | 0 | |

- **Hours**: none of the three stood there at the wrong hours. The runners never came with the reapers, and still came without them.
- **Out by the real exits and back**: the roll was made again, nobody was doubled, and the dead were not lying about. Not tried:
  coming back with only some of a group dead.
- **Arrival**: no fight began on arrival, at either map's landings.
- **Three reapers are hard at level 5**, so the third now comes with a quarter of the pairs, not half.
- Not seen: a failed save against the howlers' gaze or the wyvern's poison.

**Found and fixed**

- **The third reaper and the second wyvern waited** until the first ones were dead, then fought alone. On sight a hostile
  creature calls its own group only. (Packs, below, took the place of this fix.)
- **The wyverns were not drawn.** They stood there, fought and died, over bare floor. The game keeps walls and creatures in one
  store by picture number, and loads all of a map's walls first. The wyvern's pictures are 1204 and 1205; area 12's fifth and sixth walls
  have those numbers. The two walls now lie under free numbers.
- **The Cliff had the same fault**, unseen until now: objects 9094, 9099 and 9100 (pictures 108, 113, 114) are 22 columns and
  broken columns, and bits of cliff stood in their place. Fixed the same way, and looked at in the game.
- **Quest items dropped in Draj's market** looked like bits of wall. The market is area 46, so its walls take 4600 to 4609, and the
  first ten of the mod's own items had those pictures (the Skimmer Key, the Halfling Cure, the Signet Ring and others). A Halfling Cure
  was dropped on the same square before and after: a dark sliver of wall, then the green flask. In the pack they always looked right. The items'
  ground pictures now start at 28100 (`areaitems.SL_PICTURE_FIRST`), and `test_arealimits.py` looks for such a clash on every map.

**Then: how a pack appears** (`claude/draj-dropped-items`, PR 1603). The user asked for our random encounters to look like the
original's, so both were filmed ten times a second (`ImageGrab` of the game's window).

- **The original**: GPL 98 puts the whole pack on one of eight places when the party arrives, with `25h` again and again on one square,
  so the pack stands in a knot (eight sand howlers in 3 by 3 squares). It is already there: no pop-in, sound or message. `1Bh 22 74`
  sees the party from 18 squares, script 74 sends them running, and the fight starts at 5 squares.
- **Ours before**: spread over about 9 by 7 squares, the same every visit, waiting until the party was 5 squares away.
- **Ours now**: the same calls. All nine packs were played with their chance at 100%: 3 reapers, 8 howlers, 8 runners, 2 wyverns, 4 silt
  spawn, 3 floaters (ruins), 5 runners (village), 4 floaters on each of the two isles. Each stood in a knot at one of its places, ran in
  and began one fight. On the merchants' isle two floaters without a clear view stayed behind until the fight began.
- The game blacks out a creature's picture for a moment as a fight starts, the original's reapers and ours alike.
- Not played again: whole fights. Foes and chances are the same, but the party now has less time to prepare.

**Learned**

- A creature between the party and the pack (Hadra) stops `walkto.py`. Start 17 squares from the pack instead: it charges at once.

- A save made beside the ghost in area 5 opens her talk on the next step, and `startat.py` waits for ever: close it with
  `talkpick.py` first.
- Each trip between maps takes 4 to 6 hours of the game's clock, so a visit begun at noon can end at night with the night's foes.
- `walkto.py` won't click the lower right, where the log's panel sits, even with the panel hidden.
