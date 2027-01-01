# Wake of the Ravager's spells against its manual

*Status: the record slips and the two parity points fixed (2026-12-06, Daaki's choice: `ravager.RAV_SPELL_FIXES`); the new-code points and the plays wait. Kept as the reference for each spell the sequel's
manual describes and what the game does with it, as [spells-against-the-manual.md](spells-against-the-manual.md)
is for Shattered Lands.*

What *Wake of the Ravager* does with each spell and psionic power, set against **its own** manual
(`Manual.pdf` of the GOG release, 41 pages; the page numbers below are the manual's own), with a
suggested resolution where the two part ways.

**Why a second report.** Shattered Lands' check led to about two dozen fixes, and every one was ported
to the sequel and played there in November ([DEVELOPMENT-RULES](../obsidian-edition/DEVELOPMENT-RULES.md#spells-and-psionics-as-the-manual-describes-them)).
Nobody had read the sequel's spells against the sequel's manual: its 100 spells that Shattered Lands
lacks were never checked, and its manual words some of the shared spells differently.

**How this was found.** The 73-byte spell records were read from the unpatched `RESOURCE.GFF` (DATA
chunks 0-319, the first 32 bytes Shattered Lands' layout: `ravlog.spell_table`), and again with the
Loader's record fixes applied (`ravager.spell_fixed`); the spell levels from the program's table at
file 4D656h (`ravlog.SPELL_STARTS`); the psionic powers' scores and costs from its table at file 478F0h
(3 bytes a power: the score as 8 x modifier + ability, the cost, the upkeep, 99 for none); and the list
of spells with **rules of their own** (code beyond the record) from the 80 cases at file 66BA3h. Each
of the 166 spells both games have was compared field by field with Shattered Lands' record (both with
the mod's fixes). Nothing here was cast in DOSBox: **"unverified"** marks a point the record can't
settle because the spell has code of its own, and every fix would be played before it ships.

Record fields used: +4 the time's dice (count low nibble, sides high), +5 time a level, +7 the unit
(60 a round, 600 a turn; negative: charges), +19h the effect, +1Ah damage kinds, +1Ch-1Eh the damage
dice, +1Fh the save (bit 0 a save allowed, bits 1-4 its modifier, 5-7 its kind).

## In short

- **The 166 shared spells** work as in Shattered Lands, mod fixes included, but for four record
  differences (below): Lower Resistance lasts 9 rounds less than both manuals say, Ironskin stops 6d6
  blows (Shattered Lands: one a caster level), and Bestow Curse and Produce Fire last longer.
- **The sequel's own spells**: about a dozen do clearly less, or other, than the manual says (Sand
  Spray deals no damage, Finger of Death doesn't kill, priest Confusion allows no save and lasts ten
  times longer, Symbol of Pain blinds, Sandstorm protects its targets from lightning, Thorns of Binding
  lasts minutes not turns...). Another dozen have code of their own and need a play to settle.
- **Psionic powers**: every score and cost matches the manual. Control Body and Life Draining have no
  upkeep, as in Shattered Lands.
- **No manual text at all** for the 27 spells of 8th to 10th level. With the mod's level cap a
  preserver learns 8th- and 9th-level spells (19 of them), so a player can learn spells the manual
  never describes.

## Shared spells: where the sequel's record differs from Shattered Lands'

With the mod's fixes on both sides. Spells not listed here have the same damage, save, time, targets
and effect in both games (effect numbers aside: the games number effects differently).

| Spell | Sequel | Shattered Lands | The sequel's manual | Resolution (size) |
|---|---|---|---|---|
| **Lower Resistance** (wizard 5th) | 1 round + 1 a level (+4 `11h`) | 1 turn + 1 round a level (`1Ah`) | 1 turn + 1 round/level | **+4 `11h` → `1Ah`** in `RAV_SPELL_FIXES` (small): a slip of SSI's, the manual and Shattered Lands agree |
| **Ironskin** (priest 5th) | 6d6 blows stopped (+4 `66h`) | one a caster level (the mod's `ironskin_charges`) | Special | parity: one a caster level, as Shattered Lands (small), or keep the sequel's 6d6 (average 21) as its designers' choice for a higher-level game |
| **Bestow Curse** (priest 3rd) | 1 turn a level | 0 rounds (+4 `10h`, 0d1, none a level): the curse wears off by the target's next turn (seen in DOSBox 2026-12-06; this row said "stays until removed" before) | Permanent | parity: as Shattered Lands (small), or leave (the sequel's Remove Curse has code of its own, unverified whether it ends it). *Done as parity (`bestow_curse_lasting`), which by the record makes the sequel's curse as short as Shattered Lands' (not played in the sequel)* *2026-12-06 (Daaki's choice): until Remove Curse ends it in both games (not Dispel Magic nor Bless), the unit -9999 (`bestow_curse_lasting`), and the sequel's Remove Curse ends it (`remove_curse_ends_curse_rav`)* |
| **Produce Fire** (priest 4th) | its fire burns 1 round a level | 1 round | 1 round | leave (a ground fire that lasts; the 1d6 was made Shattered Lands' already, 2026-11-28) |
| Insect Plague (priest 5th) | no damage in the record | 1 HP (1d1) | 1 HP a round, no spells | both have code of their own (unverified): check in play |
| Conjure Water Elemental (priest 5th) | 1 turn a level | 10 rounds + 1 a level | 1 turn/level | leave (the sequel's three others: 10 rounds + 1 a level) |
| Summon Insects (priest 3rd) | an effect, every priest | a summons, air priests | | known: user's choice 2026-11-30 to keep both ([spell lists](../obsidian-edition/MAGIC.md#who-gets-which-priest-spells)) |

Cloudkill (1 round a level, no save) and Prayer, Remove Paralysis and Remove Curse (times on spells
that act at once) differ too, but as the sequel's manual has them or with no effect in play.

## Shared spells: what the sequel's manual says differently

The sequel's manual repeats most of Shattered Lands' text; where it words a shared spell otherwise:

| Spell | The sequel's manual | Game (both) | Resolution |
|---|---|---|---|
| **Entangle** (1st) | 1 turn; held helpless; **outdoors only** | Stuck 1 round, a save negates, anywhere (Shattered Lands' report: left) | leave; the outdoor rule is a choice for Daaki |
| **Focus Heat** (4th) | only **outdoors in daylight** | anywhere, any time | a choice for Daaki: with the mod's day and night it could be refused at night and indoors (medium) |
| Lightning Bolt (3rd) | bounces off walls, may hit twice | a line, no bounce (unverified) | leave |
| Life Draining (psionic) | the HP last until the fight ends | Shattered Lands' manual: an hour | check in play which (small) |
| Flesh Armor (psionic) | armour of a random kind | Shattered Lands' manual: by level | check in play which |
| Abjure (4th) | elementals only | Shattered Lands' manual: any extraplanar creature | leave |
| Spiritual Hammer (2nd) | a throwing hammer, hits what needs magic weapons | Shattered Lands' manual: +1 weapons | leave |
| Wall of Stone (5th) | permanent | Shattered Lands' manual: a day | leave |
| Haste (3rd) | ages its target a year | the mod's aging does (both games) | nothing to do |

## The sequel's own spells

### Do clearly less or other than the manual (no code of their own)

| Spell | Manual | Game (record) | Resolution (size) |
|---|---|---|---|
| **Sand Spray** (priest 3rd) | save vs breath, else blinded 1-6 rounds **and 1-10 damage** | save vs spell; Blind with no time; **no damage** | record: 1d10 damage, the breath save, 1d6 rounds (small) |
| **Finger of Death** (wizard 7th) | save or **die**, not raisable | 2d8 + 1 a level fire, half on a save; no death kind (Slay Living's 800h) | AD&D's: death on a failed save, the damage on a saved one (medium: Slay Living's way). **DONE 2026-12-17** (`finger_of_death_*`, played fd2: killed on a failed save) |
| **Confusion** (priest 7th) | 1 round a level; a save | **1 turn** a level; **no save** (save byte `1Ch`) | record: rounds, the save bit (small) |
| **Thorns of Binding** (priest 4th) | 1 turn + 1 turn a level; 1-4 damage + the AC | 2 rounds a level + 1; no damage dice | record: the time (small); the damage as the mod's Thorns (medium) |
| **Symbol of Pain** (priest 7th) | -4 to hit, -2 DEX, 1 turn a level | **Blind** 2d10 turns | an effect of -4 to hit (medium); the time (small) |
| **Symbol of Persuasion** (priest 7th) | friendly 1-20 turns | Controlled 1d4 turns | record: 1d20 turns (small) |
| Symbol of Hopelessness (priest 7th) | 1 turn a level | No Attacks 3d4 turns | leave (close) |
| **Sandstorm** (priest 5th) | 2-12, half on a save, 3 rounds a level | 2d6 half on a save **at +5**, at once; its targets get **Protected vs Lightning** | record: no effect (an SSI slip), no +5 (small) |
| **Heat Exhaustion** (priest 3rd) | **no save**; -2 to attacks and saves | a save allowed; Cursed (in Shattered Lands -1 to hit) with no time | record: no save (small); -2 and saves (medium). **2026-12-17**: the record now gives the game's own Heat Exhaustion effect (44: its to-hit and save routines take 2 off) for 1 turn a level (`heat_exhaustion_effect`, `_time`); not yet cast in play (the test party's cleric doesn't know it) |
| **Channel Stench** (priest 2nd) | gag 1-6 rounds: no spells or psionics; 5 HD and up immune | No Attacks; no hit dice limit | Can't Cast + no psionics 1d6 rounds (medium); the limit (medium). **2026-12-17**: Can't Cast for 1d6 rounds (`channel_stench_*`; no psionics and the 5 HD limit would need code); not yet cast in play |
| Sunray (priest 7th) | blinded 1-3 rounds | Blind 2d6 rounds | record: 1d3 (small); its undead damage is code (unverified) |
| Bramblestaff (priest 3rd) | 1 turn | 1 turn a level (code of its own) | leave |
| Psionic Dampener (wizard 4th) | no PSPs "for the duration" | Cannot Use Psionics, no time in the record | check in play |

### Code of their own: unverified

Their records don't tell all they do: Spike Growth (manual 2-8 damage moving through, save or slowed;
record no damage), Strength of One (2-6 rounds; record until removed), Soothe (1 HP a round, 1 round
a 2 levels; record Extra Hit Points 1 round), Restoration (a level back; record cures poison), Harm,
Tenser's Transformation (double hit points; record Berserk), Power Word Stun, Improved Haste,
Globe of Invulnerability, Air Lens, Crumble, Heartseeker, Heal, Waters of Life, Creeping Doom, Energy
Drain. With no case of their own and nothing in the record, **Death Spell** and the wizard's
**Disintegrate** must be worked elsewhere (unverified what they do). Chain Lightning does 1d6 a level
to each target (AD&D: a die less each arc; unverified). **Prismatic Spray** is one record (1d4
poison, a save, Petrified) for the manual's seven rays and blinding (unverified).

### Match the manual

Otiluke's Resilient Sphere, Spider Strand, Anti-Magic Shell, Death Fog, Improved Slow (its aim reached nobody: mended 2026-12-28), Delayed Blast
Fireball (+1 a die), Forcecage, Mass Invisibility, Mordenkainen's Sword, Spell Turning, Control Undead,
Monster Summoning IV and V (but see [spell lists](../obsidian-edition/MAGIC.md#wizard-spells-of-level-6):
rolls that may summon nothing, user's choice 2026-11-30 to leave), Stone to Flesh, Flesh to Stone,
Reincarnation, Sanctuary, Altruism, Hesitation, Music of the Spheres, Silence 15' Radius, Steal Breath,
Create Smoke, Magical Vestment, Plant Growth, Stone Shape, Lungs of Water, Magma Blade, Quench Fire,
Protection from and Intensification of Weather, Return to Earth, Rainbow, Spiked Stones, Blade Barrier,
Fire Seeds, Sunstroke, Wall of Thorns, Firestorm, Glass Storm (blinds besides), Scirocco.

## Psionic powers

The program's table (file 478F0h) against the manual (pp. 69-74): every power score and initial cost
matches, and every upkeep but two: **Control Body** (manual 8 a round) and **Life Draining** (5 a
round) have none, as in Shattered Lands (Control Body is Controlled 5 rounds there too). What each
power does is the same as Shattered Lands' (the same records, the mod's fixes ported).

## No manual entry

Wizard 8th (Bigby's Clenched Fist, Incendiary Cloud, Mass Charm, Mind Blank, Monster Summoning VI,
Otiluke's Telekinetic Sphere, Otto's Irresistible Dance, Power Word Blind, Prismatic Wall, Spell
Immunity), 9th (Bigby's Crushing Hand, Crystal Brittle, Level Drain, Meteor Swarm, Monster Summoning
VII, Mordenkainen's Disjunction, Power Word Kill, Prismatic Sphere, Time Stop) and 10th (four), and
priest 8th to 10th (Reverse Winds, Disruption, Insect Host, Rift). The manual stops at 7th; the mod
lets a preserver learn up to 9th, so a player can learn the 19 of 8th and 9th with no description.
Suggested: a line each in the player guide, read from their records (small).

## Suggested order

1. **Record slips, small, no rule changed** (as the "can't save" fixes were): Lower Resistance's time,
   Sand Spray's damage, save and time, priest Confusion's save and time, Sandstorm's effect and +5,
   Heat Exhaustion's save, Thorns of Binding's time, Symbol of Persuasion's and Sunray's times.
2. **Parity with Shattered Lands** (the user's rule): Ironskin and Bestow Curse.
3. **New code (medium)**: Finger of Death's kill, Symbol of Pain's penalties, Channel Stench, Heat
   Exhaustion's -2.
4. **A play** for the unverified ones, and the player guide's lines for 8th and 9th level.
5. Daaki's call: Focus Heat outdoors by day only, Entangle outdoors only.
