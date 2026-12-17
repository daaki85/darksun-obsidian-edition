# 2026-12-17: Wake of the Ravager's own 8th, 9th and 10th-level wizard spells, cast by a player

**Daaki's question**: the sequel always had 8th and 9th-level wizard spells, but a preserver never got past 15th in
the game as it shipped (8th-level spells come at 16th, 9th at 18th). Can a player learn them, and do they work? Then:
the same for the spells only its monsters have (wizard 10th level, priest 8th and up).

**The build**: `origin/obsidian-edition` at 302488c6 (the 2.21.6 release merge), no change. The Loader's start of a fresh
copy of the sequel (`logs/files/2026-12-17-ravager-stock-high-spells-run.sh TAG`): Ar'anda knows spells 92-110 (the
game's 19 of 8th and 9th level; 92-114 with the 10th-level four), preserver 18 (20 for the 10th), 3 casts at every
level, HP 250 for the party, the Draxans in Tyr's street 400 HP. From a4 on the Draxans were held (`ravkeys.py effect C
69`) so that no blow crossed out her icons. Test edits only, nothing saved. Five fights (a1-a5).

**Learning them**: the level up offers all of them (logs/2026-12-06-ravager-high-spells.md, its pictures: 10 of the
game's at LEVEL 8, 9 at LEVEL 9, before the mod's). No scroll or book of them was looked for.

## The 8th and 9th level

| Spell | Run | Seen |
|---|---|---|
| Bigby's Clenched Fist (8th) | a4 | a summons appears, named Magma Golem (the golem's figure, 250 HP, side 4), far from the spot aimed at (inside a house to the west); it fights: a 10d6 fire attack on a Draxan |
| Incendiary Cloud (8th) | a1 | a lasting cloud: 1d4 a round, a save halves it, for 7-9 rounds. It burnt Ar'anda each turn, which crossed out her icons |
| Mass Charm (8th) | a4 | Draxan "Controlled" (joins the party); Thy'rokh, in the area, failed his save and was charmed too |
| Mind Blank (8th) | a4 | dropped on Terrannus's portrait: Mind Barred (effect 64) |
| Monster Summoning VI (8th) | a4, a5 | a4, with the fist's summons out: "Your summoning goes unanswered", the slot spent. a5, with none out: a Magma Golem, 75 HP. One summons at a time |
| Otiluke's Telekinetic Sphere (8th) | a4 | Otiluke's Sphere (effect 56) on the Draxan |
| Otto's Irresistible Dance (8th) | a4 | touch range (OUT OF RANGE from 3 squares): Dancing, no attacks, can't cast, move or use psionics, 22 rounds |
| Power Word Blind (8th) | a4 | Blind: AC 4 worse |
| Prismatic Wall (8th) | a4 | the rainbow wall stands where placed; nobody walked through it (its damage dice are 0-sided: below) |
| Spell Immunity (8th) | a4 | on Gerakis's portrait: Spell Immunity (effect 49) |
| Bigby's Crushing Hand (9th) | a1 | no line at the cast, the slot spent; then the target Paralyzed, 1d10 a round |
| Crystal Brittle (9th) | (12-14) | works: logs/2026-12-14-acid-told-once.md |
| Level Drain (9th) | a2 | touch range; on a Draxan "gives Life Drained" then "Life Drained ends" at once, twice: no change to its HP, level (sheet +1Eh), XP or the creature record. On a party member: not tried (out of reach) |
| Meteor Swarm (9th) | a1 | 10d4 to each in the area, a save halves it; it reached the party too |
| Monster Summoning VII (9th) | a2 | a Magma Golem, 75 HP, fights |
| Mordenkainen's Disjunction (9th) | a2, a3 | **can't be cast**: OUT OF RANGE at a foe, at her own square and at every spot between |
| Power Word Kill (9th) | a2 | a Draxan at 50 HP killed outright |
| Prismatic Sphere (9th) | a2, a3 | **the game quits to DOS**: "Math Err" (the game's printing, `RAV_STDOUT=1`), twice, once under Time Stop and once not |
| Time Stop (9th) | a2 | Time Stopped on her, 1d3 rounds; she acted again at once (Power Word Kill, then more) |

## The 10th level (the monsters' alone)

At preserver 20 with the four known, USE's LEVEL went 1, 2, 3, 8, 9, 10, and the 10th-level page showed Dome of
Invulnerability, Magical Plague, Rift and Wall of Ash (SPELLS LEFT shows no WIZ count there). A 10th-level cast written in
memory (`ravmem.py wslots=0:10:3`; no class has 10th-level slots, by the mod's table or the game's):

- **Dome of Invulnerability**: Spell Invulnerability on her, 60 rounds. Works.
- **Magical Plague**: OUT OF RANGE on a Draxan beside her: can't be cast (as Disjunction).
- **Rift** (on the caster, target kind 7): the slot spent, nothing else seen (no line, no effect, no creature).
- **Wall of Ash**: a dice line (23d4 = 51), the slot spent; the wall wasn't seen (the view had moved). Not settled.

The priests' 8th-level and up (Reverse Winds, Disruption, Insect Host, Rift) were not cast: a priest's casts in memory
are 7 levels.

## Why the two can't be aimed, and the crash's likely cause

- **The aim's range** is the sequel's 92082h: (the record's word at +1 + its byte at +3 x the caster's level) x 4 (+1 -2
  gives 1Ch, -1 gives 8). A spot farther than that sets DS:43FAh to FBh, which the aim's message switch (1EB2Dh) shows as
  OUT OF RANGE. Disjunction (107) and Magical Plague (112) have both 0 with target kind 1 (an aimed area): a range of 0,
  so no spot is ever in reach. AD&D's Disjunction has range 0 and a 30-foot radius round the caster. Spell Turning, Time
  Stop and the others with a range of 0 are cast on the caster (kinds 3-5, 7, 8 skip the test).
- **Prismatic Sphere** (109) and **Prismatic Wall** (100) have damage bytes (+1Ch..+1Eh) 00 09 00: dice with 0 sides
  (Crushing Hand's 00 09 0A, Prismatic Spray's 00 08 04). The likely cause of "Math Err"; not proved.

## What the guide gained

- The 8th to 10th-level wizard pages in a test, the effects list for every creature, holding the foes, OUT OF RANGE's
  meaning, one summons at a time, Time Stop's extra actions: RESEARCH-RAVAGER.md's spells recipe.
- A wedged Xvfb after a killed DOSBox: PLAYTESTING.md's checklist.

## Water

No new area (Tyr's street, as before).
