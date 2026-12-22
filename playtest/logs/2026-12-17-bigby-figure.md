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

## View from above (run slope)

Built on d37e9ff0. The party's shoulders and the Magma Golem's bent fists show
a broad upper plane in the light. The new south drawing leads with the knuckles
below that plane. The curled fingers sit in the shade underneath. North shows
the tendons running away from the wrist. The side drawing leads with the
knuckles on the right, mirrored by the game for west.

Compared the Loader's OBJEX2 object 4000 with the previous figure. The SCMD
is byte-for-byte unchanged. All 11 frames still measure 26×20 and share the
same three rows of ground shadow. Compared with frames 0, 1 and 2, the hand in
4 moves one pixel down, 7 one up and 9 one right. The shadow stays put.

Ran the stock high spells script with `LIST="92 96"` at preserver 18. Ar'Anda
cast from wizard level 8 at (192,52). On Gerakis's turn Thy'rokh stood at
(176,32) and the fist at (208,48). The shadow was visible on the street.
For comparison at the same spot I temporarily cycled the display frames
and mirror flags, then restored them. The cast and combat shots use the
game's own facings. No test edits were saved.

The fist missed in round 2 and rolled a natural 20 in round 3. Its name and
300/300 HP were visible above the fight. The burst and Detail log agreed.

```
Bigby's Fist attacks Draxan#21: d20 = 20 (natural 20), needs 5+ (80%), hits AC -8, target AC 7 -> HIT
  Bigby's Fist hits Draxan#21 for 16: 5d4 = [3 + 3 + 4 + 2 + 4]
  Draxan now 368/60 HP (-16)
```

## Knuckle and thumb contrast (run ridge)

The drawings keep the slant from 14ffa8dd. Dark lines divide four light
knuckle tops, and a separate band of light follows the thumb below them.
A short dark wrist marks the trailing edge. The shadow spans 22 pixels
across three rows with lighter, broken edges.

Compared the Loader's OBJEX2 object 4000 against round 3. Its animation
script is identical. All 11 frames retain the 26×20 canvas, (13,20) foot
point and blue rays. The south, north and east strikes still shift the
hand by one pixel while the shadow stays put.

Ran the stock high spells script with `LIST="92 96"` at preserver 18. With
Terrannus at (168,112), Ar'Anda aimed at (192,104) on Tyr's street. On
Thy'rokh's turn the fist stood at (176,48) beside Terrannus at (144,48).
Checked the street at 1× and 3×. For the four views at the same spot I
temporarily cycled the live display frames and mirror flags and restored
them. The cast and combat screenshots show the game's own directions.
No test edits were saved.

The fist missed twice, then hit in round 4. The burst and Detail log
both showed 12.

```
Bigby's Fist attacks Draxan#23: d20 = 16, needs 11+ (50%), hits AC -4, target AC 1 -> HIT
  Bigby's Fist hits Draxan#23 for 12: 5d4 = [2 + 4 + 2 + 3 + 1]
  Draxan now 388/70 HP (-12)
```

## Review play of the seated fist (Claude, run fy1, merged with PR #1022's later work)

Aimed beside the party: the fist stood on its square next to Thy'rokh at ground height, its knuckles and thumb clear,
nothing drawn over a neighbour's head. `Bigby's Fist hits Draxan#23 for 11: 5d4`, and Monster Summoning VI with it
out gave "Your summoning goes unanswered".
![the seated fist beside the party](files/2026-12-17-bigby-fist-v2-review.png)

## Round 4 played (run fz1, Claude)

Codex's d21159a2 with this branch's guard and the spell fixes (claude/spells-all-levels-review) merged locally,
start-up tests 5/5. Preserver 18, `LIST="92 96"`: the fist came up beside Thy'rokh and two Draxans, facing right,
and floats over a wide dithered shadow; four knuckle rolls and the thumb curl read at game size. A Draxan's two
blows missed it (AC -10); on its turn it struck Draxan 26 for 15 (5d4) and turned to face him (left). Pictures in
project files spells-review/2026-12-17-fist-v4-*.png.

## Lighter hand (run silver5)

Starting from d21159a2, only the pixels in FRONT, BACK and SIDE changed
in the figure source. Counted without the sparks or shadow, the hand
went from 246 to 184 pixels facing south, 224 to 176 north and 216 to
172 in profile. The short wrist tapers away from the four lit knuckles.
The darkest shades separate the fingers and mark the underside of the
thumb. The Loader's SCMD, 26×20 canvas, (13,20) anchor, blue rays,
shadow and one-pixel strike shifts match round 4.

Ran the stock high spells script with `LIST="92 96"` at preserver 18.
With Ar'Anda at (160,32), aimed at (192,48) from the level 8 page.
Checked the cast beside her at 1× and 3×. The status panel partly
covered the hand on Terrannus's turn during a temporary display-frame
check. Restored the display before advancing combat. No test edits saved.

The two facing screenshots come from the game's own movement in round 2.
The fist faced south beside Ar'Anda, then west as it closed on Draxan 26.
It missed twice before hitting in round 4. The damage burst and Detail
log both showed 13.

```
Bigby's Fist attacks Draxan#26: d20 = 19, needs 11+ (50%), hits AC -7, target AC 1 -> HIT
  Bigby's Fist hits Draxan#26 for 13: 5d4 = [4 + 4 + 3 + 1 + 1]
  Draxan now 364/70 HP (-13)
```

## Round 5 played (run f5, Claude)

Codex's 05d2096a with this branch's guard and the spell fixes (claude/spells-all-levels-review, DSCLOG2 rebuilt)
merged locally, start-up tests 5/5. Preserver 18, `LIST="92 96"`, aimed beside the party: the lighter, slimmer
fist stood on its square beside Gerakis, four knuckles and the thumb clear at game size, a thin shadow under it.
Three Draxan blows missed it (AC -10); in round 2 it moved in beside two Draxans and struck Draxan 21 for 12
(5d4). Pictures in project files spells-review/2026-12-17-fist-v5-*.png.

## Round 6 played (run f6, Claude)

Codex's 098c7c83 (thumb folded over the fingers, softer ground shadow) with this branch and the spell fixes merged
locally (DSCLOG2 rebuilt), start-up tests 5/5. Preserver 18, `LIST="92 96"`, aimed beside the party: the shadow is
now a soft oval right under the hand, no longer a separate stroke; the hand as round 5. Pictures in project files
spells-review/2026-12-17-fist-v6-*.png.
