# Every spell, every level: what it should do, its description, its icon, whether it works

*Status: phase 1 of Daaki's plan (2026-12-17), in progress. Phase 1a (icons and descriptions, both games) done;
phase 1b (each record against what the spell should do) done for Wake of the Ravager's records, waiting on the
Dragon Kings texts for its 10th-level wizard and 8th- to 10th-level priest spells; plays of the doubtful ones to
come. Nothing changed in the game yet: phase 1c makes the fixes.*

Daaki's plan, in order: (1) for every spell of every level, find what it is meant to do, make its description
accurate and its icon a real one, and make it do what it should; (2) wizard 10th-level and priest 8th- to
10th-level slots, and the thief's XP past 20th as Dragon Kings has it (the gladiator's stays the ranger's: the
book's "3,000,000 + 250,000" is the fighter's paragraph repeated); (3) thieves get illusion spells from 21st,
and the Shinobi's list and slots are checked against Dragon Kings; (4) every document follows.

Earlier checks this builds on: [spells-against-the-manual.md](spells-against-the-manual.md) (Shattered Lands,
every spell against its manual) and [ravager-spells-against-the-manual.md](ravager-spells-against-the-manual.md)
(the sequel against its own manual; 10 record fixes merged 2026-12-06), and the play of the sequel's own 8th- to
10th-level spells ([test log](../playtest/logs/2026-12-17-ravager-stock-high-spells.md)).

## How

Both games' files as the Loader writes them (`launch.prepare_patched_game`, `ravager.prepare`, every switch at
its default, on origin/obsidian-edition ea178364): each spell's icon (`ICON` 21000 + the spell) and description
(`SPIN` the spell + 1), and in the sequel its 73-byte record (`DATA` the spell). Icons decoded with
`sequelicons.decode` and laid out on one sheet per game to look at; an icon counted as shared when its bytes are
another spell's.

## Phase 1a: icons

**Every spell in both games has an icon of its own drawing**, none of them a placeholder: the 23 wizard spells
of 8th to 10th level and the four priest spells above 7th included (fists for Bigby's two, an hourglass for Time
Stop, rays for Prismatic Spray and Sphere, and so on). The ones that share an icon:

| Game | Spells sharing one icon | Verdict |
|---|---|---|
| both | Dispel Magic (wizard, priest); Hold Person (wizard, priest); Wall of Fire (wizard, priest) | right: the same spell |
| both | Fear / Cause Fear; Dismissal / Abjure; Protection from Evil / Protection from Evil, 10' Radius | right: the same magic |
| Shattered Lands | Gaze Reflection / Minor Spell Turning | doubtful: two different spells |
| Ravager | Spell Turning / Spell Immunity | doubtful: two different spells |
| Ravager | Raise Dead / Restoration | doubtful: two different spells |

Whether each icon *shows* its spell well is a matter of taste rather than a fault; none is plainly wrong.

## Phase 1a: descriptions

**Shattered Lands:** every spell has a description that names it (the mod's new spells included).

**Wake of the Ravager:** 21 spells need one written or corrected:

- **Only the spell's name** (the game's placeholder): Incendiary Cloud, Otiluke's Telekinetic Sphere ("Oteluke's"),
  Otto's Irresistible Dance, Power Word Blind, Prismatic Wall, Spell Immunity ("Serten's"), Crystal Brittle, Level
  Drain, Meteor Swarm, Mordenkainen's Disjunction, Power Word Kill, Prismatic Sphere, Time Stop (wizard 8th-9th);
  Magical Plague, Rift, Wall of Ash (wizard 10th); Reverse Winds, Disruption, Insect Host, Rift (priest 8th-10th).
- **Another spell's text:** Mass Charm shows Charm Person's; Mind Blank (wizard) shows the psionic defence mode's
  ("Protects the psionicist...").
- Bigby's Clenched Fist and Crushing Hand: the game's were a DOS command line; the mod's own since PR #619.

Smaller slips in the sequel's texts: "IIMPROVED HASTE"; "invisable" (Anti-Magic Shell); Psionic Dampener named
"PSIONIC DAMPER"; the priest's Conjure Greater Elementals say "the wizard"; Bestow Curse says "temporarily",
though since 2026-12-06 it lasts until Remove Curse; Symbol of Pain's text says -4 to attacks and -2 Dexterity
while its record blinds (already on the manual report's list).

**Done 2026-12-17 (ravtexts):** the slips mended (Improved Haste's and Psionic Dampener's names, "invisible", the
priest's four Conjure Greater Elementals each its element and "the priest"); Harm takes Shattered Lands' text (no
save, as the sequel's record). Of the 21 below, 17 were already Shattered Lands' (ravtexts.SHARED); Insect Plague's
and Heal's own texts are right for the sequel (Heal doesn't cure blindness there: Shattered Lands' HEAL_SIGHT was
never ported), Remove Curse's said "temporarily" (both games now say it ends Curse's and Bestow Curse's, the only spell that
does: spelltexts 104, ravtexts.SHARED 157), and the sequel has no
Cat's Grace.

**Texts the mod mended in Shattered Lands but never in the sequel.** Shattered Lands' descriptions were rewritten
when its spells were fixed against its manual, and the fixes were ported to the sequel in November, but not the
texts: 21 of the sequel's shared spells still describe the old rules. Each would take Shattered Lands' text once
the rule is confirmed the same in the sequel: Charm Person (not thri-kreen or half-giants), Charm Person or Mammal,
Hold Person (wizard and priest), Strength (dice by class), Cat's Grace (the same), Flame Arrow (an arrow every 5
levels), Fire Shield (half damage from fire and cold, +2 saves), Minor Spell Turning (3 rounds a level), Solid Fog
(holds fast 1d3 rounds + 1 a level), Chaos (only warriors and the very clever or dull save), Remove Curse, Bestow
Curse (-1, until Remove Curse: the sequel's says -4 and "temporarily"), Blood Flow (a save), Free Action (web,
solid fog, quicksand, entangle, grease), Insect Plague, Ironskin (a blow a level, as the sequel's
since 2026-12-06), Blade Barrier, Heal (blindness too), Harm (no save), Wall of Thorns, Water of
Life (the caster keeps 5 HP).

## Phase 1b: the sequel's records against what each spell should do

Spells of 1st to 7th level: the 2026-12-06 report stands (its remaining points: Finger of Death doesn't kill,
Symbol of Pain blinds, Channel Stench, Heat Exhaustion's -2, and a play of the spells with code of their own).
Nothing new found reading every record beside its description again.

8th level and up, from AD&D's Player's Handbook where the spell is one of its own:

| Spell | The book | The record / the play | Fix |
|---|---|---|---|
| Bigby's Clenched Fist | a fist of force that strikes for the caster | summons a **Magma Golem**: the summoning code has no case for it (it falls to its first value) though it gives it the caster's level as it does the Sword | a fist of force with its own figure and the Sword's corrected sheet |
| Incendiary Cloud | smoke, then fire for 3 rounds, damage by caster level | flat 1d4 a round; worked | FIXED (played): 1d2 a round for every 2 caster levels; the game counts levels up to 10 for damage, so 5d2 a round for any caster of it (about the book's fire over the cloud's 5-10 rounds) |
| Mass Charm | charms 2 HD a level in an area, save -2 | worked, but charms the caster's own party in the area too | FIXED (played): DSCLOG2's MC_FRIEND, a creature on the caster's side (the party with its summons) is unaffected; new text |
| Mind Blank | shields the mind from charm, ESP, psionics; 1 day | "Mind Barred", lasts until removed; worked | text (the wizard's spell, not the psionic mode) |
| Monster Summoning VI, VII | stronger monsters than V | **always a Magma Golem**: no case in the summoning code | their own roll tables |
| Otiluke's Telekinetic Sphere | a sphere of force, weightless | as Resilient Sphere, 2 rounds a level; worked | text |
| Otto's Irresistible Dance | touch; dancing: AC -4, no saves, no attacks | 1d4+1 rounds; worked | text |
| Power Word Blind | blinds up to 100 HP of creatures | blinds in an area; worked | text |
| Prismatic Wall | seven layered colours | damage dice 1d**0**; stands | WORKS (played pw2): foes walking through take each layer (a save at 13, 10 to 80 a layer, petrified) and die; the party won't step in; the caster under it unharmed; no crash (the record's dice aren't used); text 100 written, seen in game |
| Serten's Spell Immunity | immunity to chosen spells | worked | text |
| Bigby's Crushing Hand | crushing damage each round | 1d10 + held; worked | (text done) |
| Crystal Brittle | turns metal to brittle crystal | worked (2026-12-14) | text |
| Level Drain (Energy Drain) | the target loses two levels | "Life Drained" given and ended at once; same record as the priest's Energy Drain | FIXED (played): the game keeps the levels drained as the effect's charges; the record gave none. Now 2 (`level_drain_levels`, `energy_drain_levels`): Life Drained, 2 levels, -4 to saves and to be hit; a target already drained to 1 level more than its own dies |
| Meteor Swarm | four spheres of fire, 10d4 each... | 10d4 in a burst; worked | text |
| Mordenkainen's Disjunction | dispels all magic around the caster | **range 0 with an aimed area: OUT OF RANGE everywhere** | FIXED (played): Dispel Magic's code (DSCLOG2 DISJUNCTION) in Meteor Swarm's area, at Dispel Magic's range; friend and foe alike, as the book |
| Power Word Kill | kills one creature of up to 60 HP | killed a 50 HP Draxan | text |
| Prismatic Sphere | a globe of the seven colours | damage dice 1d**0**: **the game quits ("Math Err")** | real dice, play |
| Time Stop | the caster acts while time stands | extra actions; worked | text |
| Dome of Invulnerability (10th) | Dragon Kings | worked | from the book |
| Magical Plague (10th) | Dragon Kings | **OUT OF RANGE** (range 0), and damage 1d0 as the prismatic two | FIXED (played): Dispel Magic's range and area, no damage, save vs spell or Can't Cast a round a level (the book's days made a fight's rounds) |
| Rift (10th, wizard and priest) | Dragon Kings: undead round the caster gain 9 times their hit points for a night | nothing seen: its case read a random creature and the caster's hit points, and the record (caster only, no effect) never reached it | FIXED (played rh2, wizard's): each undead in the area gains 9 times its hit points at once (400 to 1,030); Daaki 12-17: a monsters' spell, NOT offered to players (phase 2 must keep wizard 113 and priest 234 off the learn lists when 10th slots come); priest's record in phase 2 |
| Wall of Ash (10th) | Dragon Kings: a wall of ash, deadly to touch or cross | no wall: its own area 42h is broken (picture 0C04h, flags out of every working area's run) | FIXED (played wa3-wa5): area 42h given Wall of Fire's entry with Dust Cloud's grey picture; one in it saves vs death at +6 or dies; text 114 |
| Reverse Winds, Disruption, Insect Host (priest 8th-10th) | Dragon Kings | not cast yet | from the book |

**The summoning spells' monsters** (the summoning routine, file 86715h): Monster Summoning IV rolls 1 to 12 from
Giant Snake, Kartang, Skeleton Warrior, Giant Skeleton, Umber Hulk, Shambling Mound, one roll naming a creature
that doesn't exist; Monster Summoning V from Beasthead Giant, Air Drake, Mindflayer, Psurlon, **five rolls of 12
naming creatures that don't exist**; VI, VII and the Clenched Fist have no table at all.

**Fixed and played 2026-12-17** (playtest/logs/2026-12-17-ravager-summons.md): Monster Summoning VI and VII roll
a d12 on their own tables (DSCLOG2's SUMMONS FIXED: VI from Beasthead Giant, Great Feyr, Kartang, Obsidian and
Magma Golems, Air Drake, Yuan-ti, Psurlon, Aurumvorax; VII from the Air, Earth and Fire Drakes, Greater Feyr,
Beasthead Giant, Kartang, Great Feyr): played, a Beasthead Giant and a Great Feyr, both fought. IV and V's dead rolls
name real creatures (Giant Snake; Obsidian Golem, Magma Golem, Aurumvorax). The Clenched Fist summons Bigby's Fist
at the caster's whole level. Its record's range (0 + 60 a level) set it down 2,000 pixels away,
now 360 as the Sword's: played, it appears where aimed and hits for 5d4.
**Also found: the game's own Mordenkainen's Sword never strikes** (nor, so, the mod's Laeral's Blade, which the
12-06 play had as fighting): its creature's sheet has its 5d4 but no attacks a round and holds no weapon. Given one
a round as the Magma Golem's (`ravager.sword_fixed`). Bigby's Fist now has its own object and figure (4000).
The Sword and Laeral's Blade keep the original blade (object 22Fh).

**Prismatic Sphere's crash traced, 2026-12-17** (playtest/logs/2026-12-17-ravager-summons.md, runs ps1 to ps5): not
its 0-sided dice nor its damage kinds (FFFFh): with 1d4 and the Wall's kinds it still quit the game. **Its area entry
(3Dh in the areas' table, selector 3D0h) is the cause**: aimed with the Wall's area (37h) it cast, no quit, and left a
prismatic wall. Cast on the caster (target kind 7, range -1, its own area) it cast too, but struck the caster herself:
"Prismatic Sphere damage: 1d4", "Petrified on Ar'Anda". The book's sphere is a globe around the caster that harms only
those who pass through it, which the game's areas can't do as such: a choice for Daaki (the thread's card).

**Prismatic Sphere, Daaki's choice 2026-12-17: an aimed barrier** (Prismatic Wall's area in its own place, 10d8 pure
magic): played, it cast with no quit and the Draxans in it took the prismatic layers (petrified, 20 to 80 a layer).
