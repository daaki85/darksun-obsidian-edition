# 2026-12-23: Flesh to Stone, Stone to Flesh and the prismatic walls (Wake of the Ravager)

Under test: branch `claude/flesh-to-stone`. A game of its own (work folder, display, a copy of the mod's folder), GOG's DOSBox. All edits
in memory, nothing saved. Tyr's street, the Draxans' fight, Ar'Anda a preserver of 18 who knows spells 78, 79, 100 and 109; the
Draxans' hit points 400. Their five saves were written in memory where a save had to pass or fail.

## Flesh to Stone (79) and Stone to Flesh (78)

| Cast | Seen |
|---|---|
| On a Draxan, its own save (13) | saved twice (d20 15 and 18): nothing happens to it |
| On a Draxan, a save of 20 | d20 17, failed: `Ar'Anda#0 gives Petrified to Draxan#26`. It stands in its pose, had no turn in rounds 4, 5 and 6, though each round rolled it an initiative, and the effect was still there |
| On Terrannus | `INVALID TARGET`: it takes only foes |
| Stone to Flesh on Terrannus, turned to stone in memory | freed: Petrified off him at once. The spell can be put on a portrait on the USE screen, which shows `Petrified` under it |
| Stone to Flesh on Gerakis, not of stone | nothing, and it cost him no turn |

Stone to Flesh's log said `gives Petrified to Terrannus#1, in place of the one it had` and then `Petrified ends`: it says only the end now.

![Terrannus of stone on the USE screen](files/2026-12-23-ravager-petrified-use.png)

## Prismatic Sphere (109) and Prismatic Wall (100), whose layers are the same

1. **Every layer turned to stone** (run p1, saves of 20): the four Draxans were Petrified at the first failed save, the red layer's, and then
   killed. The wall's own record gave Petrified a turn a level with each layer. Since Petrified holds (the same day's Prismatic
   Spray), a failed save against 20 points of damage took a creature out of the fight. Mended: only the stone layer turns to stone.
2. **The poison layer killed whoever saved, too** (run p2, saves of 11): both Draxans saved against it, took 10, and died of it before the
   stone layer. The game asks whether the poison did any damage, not whether the save failed. Mended with the game's own "death on
   a failed save".

Then, both mended (run p4):

| Cast | Seen |
|---|---|
| The sphere on a Draxan, saves of 11 | failed all five: 20, 40 and 80 points, then the poison killed it |
| The sphere round Ar'Anda, two rounds | she and Gerakis took 10d8 at the round's start (36 and 2, then 40), no save, no stone. With her hit before her turn, her icons were crossed out |
| The wall over three Draxans, saves of 9 | one failed against the poison and died; one saved against every layer but the last and is **of stone, with 320 of 400 hit points left**; one saved against the stone too, and attacked on its turn |
| The wall on those who stay in it | 1 point a round and a save; Gerakis stood in it and was not turned to stone |

![The wall over the Draxans](files/2026-12-23-ravager-prismatic-wall-stone.png)

The sphere's description was written again after the play ("Foes caught in it may be turned to stone or slain. All in it take 10 to
80 pts a round."): seven lines by the measure of `test_spelltexts_fit.py`, which gave the lines of the box seen in the game for the wording
before it.
