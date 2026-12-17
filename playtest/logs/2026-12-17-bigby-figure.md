# Bigby's Fist in Tyr, 2026-12-17
PR #1022 plus the new figure. Fresh Tyr start, Ar'anda at level 18, LIST=92, edits never saved.

The Loader ran the rebuilt DSCLOG2 in DOSBox at 640×480. ravtail.py found the expected tail and tables.
On the USE screen I pressed LEVEL three times (1, 2, 3, 8) and picked the fist at game (176,58).

In run `fist` I aimed at (96,52). Creature 4 stood at (78,18), beside Draxan 26.
A wall covered part of the fist. On round 2 the panel showed Bigby's Fist with 300/300 HP.
The log recorded one swing on its turn.

```
Bigby's Fist#4's turn
Bigby's Fist attacks Draxan#26: d20 = 16, needs 11+ (50%), hits AC -4, target AC 1 -> HIT
    THAC0 12 = 12
  Bigby's Fist hits Draxan#26 for 12: 5d4 = [1 + 4 + 1 + 2 + 4]
  Draxan now 388/70 HP (-12)
```

In run `open` I aimed at (136,77) in the street. The entire hand was visible next to
Thy'rokh and Draxan 26. It attacked Draxan 23 once each round, missing in rounds 2 and 3,
then hitting in round 4. The damage burst showed 17, followed by the combat panel's hit line.

```
Bigby's Fist#4's turn
Bigby's Fist attacks Draxan#23: d20 = 15, needs 11+ (50%), hits AC -3, target AC 1 -> HIT
    THAC0 12 = 12
  Bigby's Fist hits Draxan#23 for 17: 5d4 = [4 + 3 + 4 + 3 + 3]
  Draxan now 383/70 HP (-17)
```

![Front, side and back of the new figure](files/2026-12-17-bigby-art.png)

## Silver redraw in Tyr

Run `steel` uses the same level 18 setup, spell 92 alone and the same helper. ravtail.py verified its tables.
The LEVEL button reached 8 after three clicks. I picked (176,58) and aimed at (146,103).
The summoned hand stood at (148,53). The bright knuckles and the dark underside both
showed against the gray street. Draxan 21 missed it in the first round.

On round 2 the fist turned toward the Draxan and the damage burst showed 12.

```
Bigby's Fist#4's turn
Bigby's Fist attacks Draxan#21: d20 = 11, needs 5+ (80%), hits AC 1, target AC 7 -> HIT
    THAC0 12 = 12
  Bigby's Fist hits Draxan#21 for 12: 5d4 = [3 + 2 + 2 + 1 + 4]
  Draxan now 388/60 HP (-12)
```

![Redrawn fist at four times game size](files/2026-12-17-bigby-art-4x.png)

## Review play (Claude, run fx3, merged with PR #1022's later work)

The Fist skipped the game's switch and with it the game's one-summons check (86728h): HS_SUMMON now reads that guard
(selector 388h, the combatants' segment, load + 3F49h) for all three of its own spells before choosing. The first
review run (fx1) still gave a Magma Golem: the guard was read at the wrong segment and fell back to the game's
path; fixed on PR #1022 (SM_GUARD_SEG = FIGHTERS_SEG). Run fx3: the Fist appeared beside the Draxans as "Bigby's
Fist" 300/300, swung on its turns (two misses, then `Bigby's Fist hits Draxan#21 for 12: 5d4`, the burst on
screen), and Monster Summoning VI with the Fist out gave "Your summoning goes unanswered".
![the Fist's hit](files/2026-12-17-bigby-fist-review-hit.png)

## Lowered fist beside Gerakis (run low)

Started from the reviewed merge 18620fc8 with the compact hand. The Sword's north
and east frames put the anchor at (2,20) on 5×20 and (10,5) on 20×5. The Magma
Golem uses (14,44) on 29×44. The fist uses (13,20) on 26×20 throughout, leaving
one empty row under the wrist. The fingers span at most 22 pixels.

Ran the stock high spells script with `LIST="92 96"` at preserver 18. Ar'Anda
cast from wizard level 8 at (192,108). On Terrannus's turn Gerakis stood at
(176,64) and the fist at (208,64). For the facing screenshots I temporarily
selected the front, back and side frames and mirror flags in the live display,
redrew and restored them. Neither creature moved. The wrist stayed level and
Gerakis's head remained visible. No test edits were saved.

On Ar'Anda's next turn Monster Summoning VI gave "Your summoning goes unanswered".
The original fist took its turn at 300/300 and the burst showed 9.

```
Bigby's Fist attacks Draxan#21: d20 = 17, needs 5+ (80%), hits AC -5, target AC 7 -> HIT
  Bigby's Fist hits Draxan#21 for 9: 5d4 = [1 + 3 + 2 + 2 + 1]
  Draxan now 391/60 HP (-9)
```

## Review play of the seated fist (Claude, run fy1, merged with PR #1022's later work)

Aimed beside the party: the fist stood on its square next to Thy'rokh at ground height, its knuckles and thumb clear,
nothing drawn over a neighbour's head. `Bigby's Fist hits Draxan#23 for 11: 5d4`, and Monster Summoning VI with it
out gave "Your summoning goes unanswered".
![the seated fist beside the party](files/2026-12-17-bigby-fist-v2-review.png)
