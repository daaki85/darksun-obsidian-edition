# 2026-12-17: Wake of the Ravager's high summons fixed, played

The spell review's summons fix (reports/spells-all-levels-review.md, PR #1022), played in the sequel through the
Loader with this branch's DSCLOG2 and Loader. Ar'anda (member 0), preserver 18, at the Draxans' fight in Tyr
(`logs/files/2026-12-17-ravager-stock-high-spells-run.sh TAG`, with `LIST="88 92 96 106"` for the spells taught;
HP 250 for all four and the Draxans 400 as there: test edits, never saved). Runs sm1 to sm7.

## What was played

| Spell | Run | Seen |
|---|---|---|
| Bigby's Clenched Fist (92) | sm2 | The summons is creature 4, named **Bigby's Fist**, 300 HP (DSCLOG2's HS_SUMMON makes it the Sword's summons, HS_BLADE names it). But it was set down at x = 2,190 (the party near 150): far out of the fight, as the stock game's Magma Golem from this spell was (inside a house, 12-17's first play). It never acted. |
| the same, record range 360 | sm3 | With the record's range 360 + 0 a level (the Sword's) in place of 0 + 60 a level, it appears beside the spot aimed at (ravfight.py `state`: object 4 at (228,-15), the caster at (184,20)). But at each of its turns it only moved, and stood beside Ar'anda for 15 rounds: no attack. |
| Mordenkainen's Sword (88), the game's own | sm4 | The same: "Mordenk's Sword#4's turn" each round, beside a Draxan, never an attack. **The game's own Mordenkainen's Sword never strikes.** Its sheet (OBJEX RDFF 22Fh) has the natural attack's dice, 5d4 (+28h 5, +2Bh 4), but 0 attacks a round (+24h, in halves) and 0 of that attack (+25h), and no weapon (creature +8, +0Ah, +0Ch all 270Fh). The Magma Golem has 2 and 2. |
| Bigby's Clenched Fist, sheet fixed | sm5 | `sword_fixed` gives the sheet +24h 2 and +25h 2: "Bigby's Fist attacks Draxan#21: d20 = 6, needs 4+ (85%) -> HIT", "Bigby's Fist hits Draxan#21 for 9: 5d4 = [2 + 4 + 1 + 1 + 1]". The Draxans swing at it and need a 20 (AC -10). Its figure is the Sword's (a blade): ![the fist](files/2026-12-17-ravager-summons-fist.png) |
| Monster Summoning VI (96) | sm6 | A **Beasthead Giant** (110 HP), rolled on DSCLOG2's SM_SIX table: "Beasthead Giant attacks Draxan#23 ... -> HIT", "hits Draxan#23 for 15: 1d8 = [1] +14 weapon"; the Draxans fight back (108/110). |
| Monster Summoning VII (106) | sm7 | A **Great Feyr** (100 HP), from SM_SEVEN: "Great Feyr hits Draxan#23 for 6: 2d6 = [1 + 5]", then its special attack (294, 5 rounds unless saved). ![the Feyr, right](files/2026-12-17-ravager-summons-ms7.png) |

Monster Summoning IV and V's filled rolls (Giant Snake, Obsidian Golem, Magma Golem, Aurumvorax) are byte patches
of the creature number (SUMMON_ROLLS); not rolled in play.

## Prismatic Sphere (runs ps1 to ps5)

The 12-17 play had it quit the game ("Math Err"). Temporary record changes in the Loader's copy, one run each, cast
beside the caster on the 9th-level page: damage dice 1d0 made 1d4: **quit**; and its kinds FFFFh made the Wall's
0200h: **quit**; and its area 3Dh made the Wall's 37h: **no quit**, a prismatic wall stood by the Draxans; area 3Dh
again but target kind 7 and range -1 (on the caster, as Globe of Invulnerability): no quit, but it struck her:
"Prismatic Sphere damage: 1d4 = [1]", "Petrified on Ar'Anda#0". So the area entry 3Dh (selector 3D0h's table:
`6d 00 33 df 20 94 00 01 ff 55 01 10 58 02 a0 00 a0 00`) aimed is what quits. The temporary changes were taken out.

Then (run gl1) as a globe on the caster (the record made target 7, range -1, effect 55, no damage; its own area
3Dh kept): no quit, "Spell Invulnerability on Ar'Anda#0", her effect 55 from spell 6Dh (109), 311 left:
![the globe](files/2026-12-17-ravager-prismatic-globe.png)

**Daaki's choice: an aimed barrier** (run pb1): DSCLOG2's HS_AREAS puts Prismatic Wall's area in place 3Dh (keyed
to 109), the record's dice 10d8 and kinds 0200h. Aimed beside the Draxans: no quit, a ring of colours, and the
Draxans in it struck through the game's own prismatic layers: "Draxan#27's saving throw vs Prismatic Wall ...
failed", "Petrified on Draxan#27", "takes 20 / 80 from Prismatic Wall", "Flesh to Stone ... takes 260", killed; no
party member touched. The dice log names the layers "Prismatic Wall" (the area's template). (The globe above was
the card's first pick, played before Daaki asked for the options again.)
![the barrier](files/2026-12-17-ravager-prismatic-barrier.png)

**Codex's review (the one-summons guard)**, run gd1: Bigby's Fist out, then Monster Summoning VI: "Your summoning
goes unanswered", the Fist still creature 4 (HS_SUMMON's tables now wait for the game's guard, 0388h:0C3Fh).

**That guard was misread (found reviewing Codex's fist figure, PR #1027):** HS_SUMMON read 0388h as a segment (DS +
388h - 47E0h), but 388h is the combatants' selector, load + 3F49h (FIGHTERS_SEG, as the combatants at 388h:0C33h). The
byte it read was never 0, so Monster Summoning VI and VII always fell back to the game's Magma Golem, and gd1's refusal
was the game's own check on that path. SM_GUARD_SEG is now FIGHTERS_SEG. Run fx2: Monster Summoning VI with nothing
out brought a Great Feyr (its table); cast again with the Feyr out: "Your summoning goes unanswered".
![refused with the Feyr out](files/2026-12-17-ravager-summons-guard-refused.png)

## Level Drain (run ld1)

Level Drain (104) and Energy Drain (225) share one case of the game's own spell code (the 81-case switch at file
656D6h, its words at 66BA3h, cs base 642E2h; both handlers 158Ch, file 6586Ch): a target whose sheet +1Eh (level) is
1 or less, or whose level is at most a value read from an effect slot (370h:255h, slot x 10) + 1, takes 1,000 damage
and dies; otherwise the switch's default applies the record's Life Drained (effect 59). The record's time, 0d1 + 0 a
level of unit -1, is nothing: the effect ended as it was given (the 12-17 play). Made permanent (`level_drain_lasts`,
`energy_drain_lasts`). Played on two Draxans (sheet level 8): **each died outright** ("Draxan now 0/70 HP (-400)",
"Draxan is killed"). **Why** (found later the same day): the routine adding an effect keeps a time below 0 as
charges in the active effect's +8 (as Stoneskin's blows), and the game keeps a drain's levels there (the dice log's
own Life Drained: -2 a level to saves and to be hit, `ravlog.LIFE_DRAINED`). -9999 put F1h there, 241 levels
drained, so the kill test (level at most drained + 1) took every target. The record's time is now 2d1 of unit -1:
2 levels, the book's (`level_drain_levels`, `energy_drain_levels`; the permanent fixes taken out).

**Run ld2** (Level Drain alone, preserver 18): "Level Drain has 2 charges (caster level 18: 2 from the dice; dice
2d1)", "Ar'Anda#0 gives Life Drained to Draxan#23"; the Draxan lived, its active effect `3b 00 02` (59, 2 levels).
A second cast at it wasn't made: the spell is touch and the panel hid the caster; by the code it finds the first
drain (2), 8 > 3, so the Draxan is drained again, not killed. Energy Drain (same record bytes, same code) not cast.

Energy Drain is now 1 level (its own description: "one life energy level"), Level Drain 2.

**Run tx1**: the new descriptions of Level Drain and Prismatic Sphere on USE, each inside the box.
![the two texts](files/2026-12-17-ravager-drain-sphere-texts.png)
Codex's review: the last line gave a fixed 3 levels, but the game kills a 1st-level target, or one of no more
levels than 1 + those already drained (so 2 after Energy Drain's one). Reworded; run tx2: it fits.
![Level Drain's text, reworded](files/2026-12-17-ravager-level-drain-text.png)

## Disjunction and Magical Plague (runs dj1-dj3, pl2)

Tried as record fixes alone, then taken out:
- **Disjunction with target 7** (its area 3Bh is one round the caster, `03 FD`, as Time Stop's 3Eh): it casts, but
  gives only the caster its effect, Anti Magic Shell (4), which ends at once (time 0d1 of unit 0). Not a disjunction:
  it needs Dispel Magic's code (case 26, handler 1D2Dh, file 6600Fh) for each creature round her.
- **Disjunction, kept (runs dj2, dj3):** DSCLOG2's NS_CAST (site 144, the switch's number) sends 107 to Dispel Magic's
  case (26); HS_AREAS puts Meteor Swarm's area (3Ah) in its place 3Bh; the record has Dispel Magic's range (200).
  With no effect of its own (dj2) the cast spent the slot and reached nobody: given Dispel Magic's (Can't Cast, 68,
  for no time) in dj3, aimed at the party's edge it reached Terrannus, Gerakis, Thy'rokh, Ar'Anda and Draxans 21 and
  26 (Dispel Magic's own cast, beside it in dj2, reached the four round its spot), and "Detect Invisible ends on
  Ar'Anda#0". Like Dispel Magic it leaves Cannot Move (66) alone (both tried on Draxans given it as a test edit).
  ![Disjunction cast](files/2026-12-17-ravager-disjunction.png)
- **Magical Plague with range 200, a round a level and no dice** (its effect is Can't Cast, 68; not kept): at preserver 20
  with 10th-level slots written (`ravmem.py wslots=0:10:3`) the cast spent a slot and nothing was logged: no save,
  no Can't Cast on anyone; again with its kinds 0 (pl2).
- **Plague, kept (runs pl3-pl6):** its area 40h is a lasting one (+0Ah 41h, as Dome's): DSCLOG2's HS_AREAS puts Dispel
  Magic's (0Ah) in its place, keyed 112. Then each creature saved or got Can't Cast. With the record's +9 and +0Bh
  both 120 it reached the whole party beside the Draxans, and in pl5 a pedestrian 600 pixels off; +9 80 (Fireball's)
  and +0Bh 0 (Fireball's and Dispel Magic's) in pl6: only Draxans 21, 23 and 26 round the spot, the party beside them
  untouched; Draxan 23 failed and has Can't Cast. (Mass Charm's area, tried in pl3, made no difference to the reach.)
  ![Plague cast](files/2026-12-17-ravager-plague.png)

**Run tx3**: the two new descriptions on USE, each inside the box.
![Disjunction's and Plague's texts](files/2026-12-17-ravager-disjunction-plague-texts.png)

## Mass Charm spares its caster's side (runs mc1, mc2)

**mc1 (before the fix)**: aimed between Ar'Anda's party and the Draxans: every creature in the area saved, the
caster herself and her whole party too (Draxan 26 failed: Controlled, its creature's side +15h 7 made 0). A party
member who failed would have been charmed by his own wizard.
**DSCLOG2's MC_FRIEND** (in PROBE_SAVE's SIZE_SPARED, always on): Mass Charm (94) on a creature on the caster's side
(+15h; the party's summons, 4, counted as the party) saves at 101, unaffected; the dice log says "on Ar'Anda's side
-> unaffected". **mc2**: once over the party alone, all four unaffected; then over the party and four Draxans: the
party unaffected (Terrannus's own natural 20 came first), Draxans 21 and 23 failed and are Controlled (side 0),
26 and 27 saved. ![The party unaffected](files/2026-12-17-ravager-summons-mass-charm-party.png)
![A Draxan Controlled](files/2026-12-17-ravager-summons-mass-charm-draxans.png)

## Incendiary Cloud by caster level (runs ic1, ic2)

Its record gave a flat 1d4 a round. ic1, with 1d2 for every 3 levels: the cloud's damage counted the caster's
level as 10 (the game's damage cap, game.SPELL_LEVEL_CAP) though she was 18th: 3d2. So 1d2 for every 2 levels
(RAV_SPELL_FIXES incendiary_by_level), 5d2 for any caster of it. ic2: 5d2 to each in the cloud, half on a save,
at the cast and again each round after (the party in it too, as the book). Both new texts inside the box (ic1,
ic2). ![The cloud](files/2026-12-17-ravager-summons-incendiary.png)
![Its text](files/2026-12-17-ravager-summons-incendiary-box.png)
![Mass Charm's text](files/2026-12-17-ravager-summons-mass-charm-box2.png)

## Rift (runs rf1-rf5, preserver 20, `ravmem.py wslots=0:10:3`)

Draxans 21 and 23 made undead for the test (their sheets' +12h 9; sheets are 48h bytes: a first try at 42h wrote
the wrong bytes; 23, 26 and 27 share sheet 16). **rf1 (stock)**: cast on herself (target 7), "Rift lasts 60
rounds", nothing on anyone. The switch's case (1546h, file 65828h) gives Extra Hit Points (34) of 9 times the hit
points, but it took its creature from BX, still the switch table's place, and the hit points from the caster's
sheet; and with no effect of its own the record never reached the case. **rf2**: aimed (range 200) with effect 34:
Extra Hit Points of 0 on Terrannus and Draxan 23 alike. **rf3**: the case patched, NOPs over its `mov ax,388h`:
"Illegal Op (gpl=53)" at the cast (the load relocates that selector). **rf4**: that kept, a short jump after it;
effect Can't Cast for no time (Dispel Magic's way): the undead take no Can't Cast, so the case never came for them.
**rf5**: its own Extra Hit Points for no time: Draxan 23 got Extra Hit Points for 6 turns (the case's), the living
in the area theirs for no time (on and ended at once). But the effect's amount is a byte (630 kept as 118) and the
game reads Extra Hit Points only as Soothe's mark (-2 to hit in melee, 85A55h): no hit points gained, none soaked.
How to give them is Daaki's choice. ![Rift on the undead Draxans](files/2026-12-17-ravager-summons-rift.png)
**rh2 (Daaki's choice, 17:04 UTC: hit points at once, and Rift a monsters' spell, not offered to players)**: the
case now adds 9 times the sheet's hit points (+8) to the creature's own (+0) and ends (`rift_hp`): two undead
Draxans in the area went 400 to 1,030 (+630, 9 x 70), the living untouched; still 1,030 after the round turned
(1 to 2). The dice log prints the gain ("Draxan now 1030/70 HP (+630)").
![Rift's hit points on two undead Draxans](files/2026-12-17-ravager-rift-hp.png)

## The stock areas with New Spells off (run off1, Codex's review on #1022)

`RAV_SETTINGS=1` with `new_spells`, `autosave` and `quick_save` false in settings.json (put back after): left out
"new_spells, priest6_spheres, ww_draw, ww_gate" (WW_SETUP kept now). Disjunction (107) aimed at a Draxan dispelled
everyone in Meteor Swarm's area as with the switch on; Prismatic Sphere (109) petrified and killed Draxan 23, no
crash. ![Disjunction, switch off](files/2026-12-17-ravager-off-disjunction.png)
![Prismatic Sphere, switch off](files/2026-12-17-ravager-off-sphere.png)

Wall of Ash (rf5): the first click shows the wall's line, a second click cast nothing seen.

## Wall of Ash (runs wa3-wa5, preserver 20)

Its own area (42h: key 114, flags 03h, picture word 0C04h where every working area has 20xxh, 20 by 20) draws and
does nothing. **wa3**: HS_AREAS gives 42h Wall of Fire's entry (16h) with key 114: a long wall of Wall of Fire's
flames stood where aimed, and Ar'Anda, under its line, failed her save (natural 1) and dropped from 250 to 0
("full damage, 59", then all her hit points: the record's kinds 800h kill on a failed save).
![Wall of Fire's look, the test](files/2026-12-17-ravager-ash-wall-fire-test.png) **wa4**: WW_SETUP then puts
Dust Cloud's picture (20D3h) in its place: a long line of grey ash, still standing three rounds on.
![Wall of Ash, grey ash](files/2026-12-17-ravager-ash-wall.png) **wa5**: Gerakis walked into it: "Wall of Ash
damage: 10d10 = 68", his save vs death at +6 (19 vs 10) "saved: no damage". Text 114 (and Rift's 113) in
ravtexts.OWN.

## The descriptions seen

The USE screen's right-click box on the 8th-level page: Bigby's Clenched Fist (the mod's text since #619), Mass Charm
and Mind Blank (the new texts): ![Mass Charm](files/2026-12-17-ravager-summons-mass-charm-box.png)
**Mind Blank's overflowed**: its "75%" showed as "75" (the box prints no "%") and its eighth line, "dispelled.", fell
off the box: ![Mind Blank](files/2026-12-17-ravager-summons-mind-blank-box.png)
The box holds 7 lines of 25 letters, about 20 beside the icon (`test_ravtexts.box_lines`, which wraps Mind Blank's
old text exactly as the box did). Mind Blank, Incendiary Cloud, Otiluke's, Otto's and Power Word, Kill made shorter;
three of Shattered Lands' texts carried over (Charm Person, Fire Shield, Ironskin) come to 8 lines by the same count:
to look at in play.

## Learned (in the guide)

- **The USE screen's LEVEL button skips the levels with no spell known** (Ar'anda's pages 1, 2, 3, 7, 8, 9), and
  **the window can show the page before the last click** for a second or more: a grab right after a click showed
  LEVEL 3 while the game was on 8, and the next icon click cast a Fireball from page 3 onto the party. Click LEVEL
  once, wait 3.5 s, move the pointer off, wait 2 s, grab, read the button; only then click the icon.
- **ravclick.py's y is scaled 2.4** to the 640x480 grab (game y = grab y / 2.4): an icon on the grab's row at y 140 is
  game y 58, not 70 (70 hit the row below: Otiluke's sphere on the caster herself).
- **A summons out blocks another** ("Your summoning goes unanswered"): one run a summons.
- `ravfight.py until 4` doesn't wait for creature 4 (the summons isn't a party turn): use the dice log's
  "Bigby's Fist#4's turn" lines and screenshots taken in a loop with the log's line count beside each.
- A hit on the caster crosses out her icons for the turn (MS VI's on sm6): end the turn and cast at the next.

## Prismatic Wall walked into (run pw2, preserver 18)

Cast across the street between the party and the Draxans (two clicks): a tall wall of seven colours stood there,
Ar'Anda under it unharmed. Terrannus, walked at it, would not step in (his move kept, 9). In the Draxans' turns two
of them came through it: each layer a save at 13 and a blow (10, 40, 80, 10: the record's 0-sided dice never
reached, the layers' own), Draxan 23 and 27 petrified and killed. No crash in four rounds (the 0-sided dice in
its record are not what the wall uses). ![Prismatic Wall](files/2026-12-17-ravager-prismatic-wall.png)

Prismatic Wall's text (100, ravtexts.OWN) in the USE box (run tx5): six lines, fits.
![Prismatic Wall's text](files/2026-12-17-ravager-prismatic-wall-box.png)

## Finger of Death kills (runs fd1, fd2, preserver 18, `LIST="84"`)

The record's 2d8 + 1 a level fire with a half on a save (save kind 5) killed nobody; given the death kind (+1Bh 8,
as Slay Living's and Wall of Ash's) and the save vs death: **fd1** Draxan 27 "saved: half damage, 7 of 14". **fd2**
(the save at -8 for the test only, put back after): Draxan 26 saved (half); Draxan 23 "failed: full damage, 18",
then "Draxan takes 400 from Finger of Death, now 0/70 HP", "Draxan is killed".
![Finger of Death's kill](files/2026-12-17-ravager-finger-of-death.png)


## Symbol of Pain: -4 to attacks, -2 Dexterity (run sp1, Daaki's choice of new code)

The game's own record gave Cursed (effect 10, -1 to hit) where its text promises -4 to attacks and -2 Dexterity.
It now gives effect 119, "In Pain" (ns_effects, with the spell's icon), and DSCLOG2 reads it: STINK_SWING adds 4
to the attacker's THAC0, NS_ABILITY takes 2 from its Dexterity (not below 3). No priest in the test party knows the
spell, so the effect was given straight to the four Draxans and to Ar'Anda (`ravkeys.py effect C 119`, a test edit,
never saved). Draxans' swings: "THAC0 13, +3 STR, -2 stone, -4 In Pain = 16" (needs 14+ against AC 2 where 10+ did
before). Initiative after the effect: Ar'Anda's Dexterity bonus +4 to +3, each Draxan's +3 to +2. The party board
shows "In Pain" under her name. The cast itself (the record's effect 119) is untested: no priest knows it.
![In Pain on the party board](files/2026-12-17-ravager-symbol-of-pain.png)

## Heat Exhaustion, Symbol of Pain and Channel Stench cast (runs sp2, sp3)

Terrannus made a 20th-level druid for the test (`ravlevel.py set 1 5500000 1 7,0,0 20,0,0`, fire, then `5,0,0`, air;
`ravmem.py slots=1:L:3`; test edits, never saved). The Draxans paralysed (`ravkeys.py effect C 69`) while he cast, so
a hit before his turn could not cross out his spells, then freed (`ravkeys.py effect del C 69`: `del` comes after
`effect`). The USE page holds 5 or 6 icons a row (by how many there are): hover them for the names before a cast.
- **Heat Exhaustion** (3rd, fire): "Terrannus#1 gives Heat Exhaustion to Draxan#23"; its swings "THAC0 13, -2 Heat
  Exhaustion, +3 STR, -2 stone = 14".
- **Symbol of Pain** (7th, the druids'): an area like the game's other symbols. Each creature in it saves every round
  ("Draxan#27's saving throw vs Symbol of Pain (spell): d20 = 8, needs 13 -> failed", "effect 119 on Draxan#27"), the
  caster too (Terrannus saved). In Pain ends when the creature is out of the symbol. Their swings: "-4 In Pain = 16".
- **Channel Stench** (2nd, air): "Can't Cast on Draxan#26", #27, #23 for 1d6 rounds each ("Channel Stench lasts 4
  rounds (caster level 20: 4 from the dice; dice 1d6 = [4])"); Terrannus and Ar'Anda in the cloud saved.
  ![Channel Stench](files/2026-12-17-ravager-channel-stench.png)

**Found in sp2 and fixed:** a Draxan's second swing in the same attack read "THAC0 13 base, -7 in bonuses = 20":
STINK_SWING added In Pain's 4 on every swing, and [BP+0Ah] keeps the first swing's sum, so it piled up (Stinking
Cloud's Nauseated 2 the same, since it was written). Now both only on the call's first swing (NS_SWING's check).
**sp3**: both swings "-4 In Pain = 16", needs 14+ each; Nauseated given instead: both swings "-2 Nauseated = 14",
needs 12+ each.

## The priests' 8th to 10th: Reverse Winds and Disruption made to work (runs w2-w4)

Played in a worktree of this branch with the slots branch (#1053) merged in: Thy'rokh made a 30th-level air cleric with
three slots at 8th-10th, the party at 250 HP, the Draxans at 400 (test edits, never saved;
[script](files/2026-12-17-ravager-priest-fight.sh)). Daaki's choices (2026-12-17): Reverse Winds gives -5 to hit to
every missile shot into, out of or within its swirl; Disruption stops every foe casting for the rest of the fight, no
save, the caster's side spared.
- **Reverse Winds** (231): before, a pink swirl and nothing else. Now its swirl stays a round a level in Insect Host's
  lasting area; DSCLOG2's WW_GATE marks each creature in it every round
  ([marks](files/2026-12-17-ravager-winds-marks.py): "now [1, 2, 23, 26, 27]"), and a missile from or at a marked
  one is 5 worse. With the area at 80 the swirl covered the whole street and hid every figure, so the record's size
  is 32 now (w2: the Draxans round the spot). Ar'Anda's sling at a Draxan in the swirl: "Leather Sling (1d4): d20 = 19,
  needs 17+ (20%) ... THAC0 17, +4 DEX, -5 Reverse Winds = 18" (12+ before the cast); her blade beside it untouched.
  Tab's line counts it too (w3): "Metal Shadowseeker +1 needs 12+ (45%) ... Leather Sling needs 17+ (20%)", and the
  shot after it needed 17+.
  ![A sling shot into the swirl](files/2026-12-17-ravager-reverse-winds-shot.png)
- **Disruption** (232): before, OUT OF RANGE everywhere. Now Dispel Magic's range and area, the whole map's reach
  (120 and 120), Can't Cast for good, a save the foes always fail and the caster's side always makes (MC_FRIEND).
  Aimed at the fight (w2): all four Draxans failed and have Can't Cast; Terrannus, Gerakis, Ar'Anda and Thy'rokh
  "saves automatically"; a pedestrian far up the street got it too (harmless: he casts nothing). **Its reach follows
  the aim**: cast first at the Draxan farthest off, it reached only him and that pedestrian. Aim it at the fight.
  ![Disruption on the four Draxans](files/2026-12-17-ravager-disruption.png)
- **Their texts** (w4), each inside the box:
  ![Reverse Winds, Disruption and Insect Host](files/2026-12-17-ravager-priest-8-10-texts.png)

**Shooting in this fight** ([script](files/2026-12-17-ravager-shoot.py)): Tab and Enter, and the sword pointer on a
foe, walk Ar'Anda up and strike with her blade while any foe stands beside her; the arrow keys step the member whose
turn it is a square (an attack of opportunity from a foe beside), and from two squares off the sword pointer shoots.
