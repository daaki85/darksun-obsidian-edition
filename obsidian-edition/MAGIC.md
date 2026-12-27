# Obsidian Edition: magic

Spells in **Dark Sun: Shattered Lands** with the Obsidian Edition mod, which [needs both
games](README.md#requirements): spell slots, how a preserver learns spells, how spells work, the spells and psionics
as the game's manual describes them, the spell lists, status effects and resting. It is part of [the player's
guide](PLAYER-GUIDE.md) and, like it, **spoiler-free**, but for one [table of
monsters](#the-monsters-as-the-manual-describes-them) with mild spoilers. The page is written for the mod's
**default options**. **Wake of the Ravager** (the sequel) plays by the same rules, unless an *In Wake of the Ravager*
line says what differs. Psionics are in [the player's guide](PLAYER-GUIDE.md#psionics). **The Loader** is the program
that starts the game with the mod.

## Contents

- [Magic](#magic)
  - [Spell slots](#spell-slots)
  - [Learning preserver spells](#learning-preserver-spells)
  - [How spells work](#how-spells-work)
  - [Spells and psionics as the manual describes them](#spells-and-psionics-as-the-manual-describes-them),
    [AD&D's turning table](#adds-turning-table)
  - [Spell lists](#spell-lists)
  - [Status effects](#status-effects)
  - [Resting](#resting)

## Magic

### Spell slots

Casting uses a slot of the spell's level; resting fills them. There is nothing to memorise: any spell
the caster knows can be cast while a slot of its level is left.

AD&D's tables (the slots at 1st, 2nd, 3rd... spell level), to the highest
level each class reaches under the XP cap (a druid's 12th, a cleric's and a
preserver's 11th, a ranger's 10th). – means none: a ranger's priest slots
start at 8th level, and the last rows are past a preserver's or a ranger's
highest level:

| Level | Cleric, druid | Preserver | Ranger |
|---|---|---|---|
| 1 | 1 | 1 | – |
| 2 | 2 | 2 | – |
| 3 | 2 1 | 2 1 | – |
| 4 | 3 2 | 3 2 | – |
| 5 | 3 3 1 | 4 2 1 | – |
| 6 | 3 3 2 | 4 2 2 | – |
| 7 | 3 3 2 1 | 4 3 2 1 | – |
| 8 | 3 3 3 2 | 4 3 3 2 | 1 |
| 9 | 4 4 3 2 1 | 4 3 3 2 1 | 2 |
| 10 | 4 4 3 3 2 | 4 4 3 2 2 | 2 1 |
| 11 | 5 4 4 3 2 1 | 4 4 4 3 3 | – |
| 12 (druid) | 6 5 5 3 2 2 | – | – |

The 6th-level slots are for the mod's 6th-level priest spells. Preservers have
no 6th-level spells.

A **ranger** casts as a priest of its level less 7
([how spells work](#how-spells-work)) and has no more slots for WIS. Its slots
are the game's own count, which is AD&D's at these levels; a Seeker's and a
Justifier's are [their kits'](KITS.md#kits-spell-slots).

*Without the mod:* one table for clerics, druids and preservers: 1; 2; 2 1;
2 2; 3 2 1; 3 2 2; 4 3 2 1; 4 3 2 2; 5 4 3 2 1; 5 4 3 2 2. A ranger's slots
are the same as with it.

*In Wake of the Ravager:* the same, and on past Shattered Lands' levels: to 20th by the Player's
Handbook's tables and to 30th by AD&D's high-level ones, as far as
[the cap](CHARACTERS.md#in-wake-of-the-ravager) lets a class go (a druid's stop growing at 15th, a ranger's at
16th). The 7th-level priest slots and the preserver's 6th to 9th are for the sequel's own spells
([its lists](#spell-lists)). From 20th, Dragon Kings' tables add a cleric's 8th to 10th levels and a
preserver's 10th (a druid's stop at 7th): the sequel's own spells of those levels, but for Rift, which
stays the monsters':

| Level | Cleric | Druid | Preserver | Ranger |
|---|---|---|---|---|
| 11 | 5 4 4 3 2 1 | 5 4 4 3 2 1 | 4 4 4 3 3 | 2 2 |
| 12 | 6 5 5 3 2 2 | 6 5 5 3 2 2 | 4 4 4 4 4 1 | 2 2 1 |
| 13 | 6 6 6 4 2 2 | 6 6 6 4 2 2 | 5 5 5 4 4 2 | 3 2 1 |
| 14 | 6 6 6 5 3 2 1 | 6 6 6 5 3 2 1 | 5 5 5 4 4 2 1 | 3 2 2 |
| 15 | 6 6 6 6 4 2 1 | 6 6 6 6 4 2 1 | 5 5 5 5 5 2 1 | 3 3 2 |
| 16 | 7 7 7 6 4 3 1 | 6 6 6 6 4 2 1 | 5 5 5 5 5 3 2 1 | 3 3 3 |
| 17 | 7 7 7 7 5 3 2 | the same | 5 5 5 5 5 3 3 2 | the same |
| 18 | 8 8 8 8 6 4 2 | the same | 5 5 5 5 5 3 3 2 1 | the same |
| 19 | 9 9 8 8 6 4 2 | the same | 5 5 5 5 5 3 3 3 1 | the same |
| 20 | 9 9 9 8 7 5 2 1 | the same | 5 5 5 5 5 4 3 3 2 1 | the same |
| 21 | 9 9 9 9 8 6 2 1 | the same | 5 5 5 5 5 4 4 4 2 1 | the same |
| 22 | 9 9 9 9 9 6 3 2 | the same | 5 5 5 5 5 5 4 4 3 1 | the same |
| 23 | 9 9 9 9 9 7 3 2 1 | the same | 5 5 5 5 5 5 5 5 3 2 | the same |
| 24 | 9 9 9 9 9 8 3 2 2 | the same | 5 5 5 5 5 5 5 5 4 2 | the same |
| 25 | 9 9 9 9 9 8 4 3 2 | the same | 5 5 5 5 5 5 5 5 5 2 | the same |
| 26 | 9 9 9 9 9 9 4 3 2 1 | the same | 6 6 6 6 5 5 5 5 5 3 | the same |
| 27 | 9 9 9 9 9 9 5 4 2 1 | the same | 6 6 6 6 6 6 6 5 5 3 | the same |
| 28 | 9 9 9 9 9 9 6 4 3 1 | the same | 6 6 6 6 6 6 6 6 6 3 | the same |
| 29 | 9 9 9 9 9 9 7 4 3 2 | the same | 7 7 7 7 6 6 6 6 6 4 | the same |
| 30 | 9 9 9 9 9 9 8 4 3 3 | the same | 7 7 7 7 7 7 7 6 6 4 | the same |

A ranger's are the Player's Handbook's there, cast at its level less 7, no higher than 9th.
*Without the mod:* the game's own count gave a ranger more from 12th: 3 2 1 at 12th, 3 2 2 at 13th,
and 3 3 2 with a 4th-level slot at 14th.

**A thief past 20th** casts illusions, as Dragon Kings' rogues do (in Wake of the Ravager, with AD&D's
class tables; a thief with a preserver class casts as a preserver instead). Its slots by thief level, from
1st to 7th spell level (a single-class thief stops at 28th, so it never has a 7th-level slot):

| Thief level | Slots |
|---|---|
| 21 | 2 1 |
| 22 | 3 2 1 |
| 23 | 4 3 2 1 |
| 24 | 4 4 2 2 |
| 25 | 5 4 3 2 1 |
| 26 | 5 5 4 3 2 |
| 27 | 5 5 5 4 3 1 |
| 28 | 5 5 5 5 4 2 |

It casts at its thief level less 14 (7th at 21st, 14th at 28th) and learns one spell at each thief level up
from 21st, and from scrolls after a read languages roll, as [the Shinobi](KITS.md#shinobi) does. Its spells:
**1st** Color Spray, Wall of Fog, Reflected Image, Spook; **2nd** Invisibility, Mirror Image, Blur; **3rd**
Blink, Protection from Normal Missiles; **4th** Improved Invisibility, Fear, Rainbow Pattern; **5th** Summon
Shadow; **7th** Mass Invisibility. Its USE screen has a MAGE list, as a preserver's.

**Clerics and druids** have more for WIS, the game's own rule (the bonus
slots at 1st, 2nd, 3rd... spell level). They count only at spell levels the
class level reaches, the 6th-level ones too (AD&D's class tables bring the
6th-level slots):

| WIS | 1st | 2nd | 3rd | 4th | 5th | 6th |
|---|---|---|---|---|---|---|
| 13 | 1 | | | | | |
| 14 | 2 | | | | | |
| 15 | 2 | 1 | | | | |
| 16 | 2 | 2 | | | | |
| 17 | 3 | 2 | 1 | | | |
| 18 | 3 | 2 | 2 | | | |
| 19 | 3 | 3 | 2 | 1 | | |
| 20 | 3 | 3 | 2 | 2 | | |
| 21 | 3 | 3 | 3 | 2 | 1 | |
| 22 | 3 | 3 | 3 | 2 | 2 | |
| 23 | 3 | 3 | 3 | 3 | 2 | 1 |
| 24 | 3 | 3 | 3 | 3 | 2 | 2 |
| 25 | 3 | 3 | 3 | 3 | 3 | 2 |

These are more than AD&D's own table gives (WIS 18: 2 2 1 1 there). The game's
rule also gives WIS 25 a 7th-level slot, of no use in Shattered Lands, which has no 7th-level
spells.

*In Wake of the Ravager:* the same bonus slots, and WIS 25's 7th-level slot counts there, for
the sequel's 7th-level priest spells.

A character's classes add up their slots. Several [kits](CHARACTERS.md#kits) have more or
fewer. The game's USE screen shows what is left of each level.

### Learning preserver spells

A preserver chooses a spell at each level up, and can learn more from scrolls
(right-click the scroll in the inventory, then click its icon; the result
shows on the line under the paper doll). A spell of a higher level than it can
cast yet may be learnt too, and waits until that level is reached. INT sets two
limits:

| INT | Chance to learn from a scroll | Most spells of each level |
|---|---|---|
| 9 | 35% | 6 |
| 10 | 40% | 7 |
| 11 | 45% | 7 |
| 12 | 50% | 7 |
| 13 | 55% | 9 |
| 14 | 60% | 9 |
| 15 | 65% | 11 |
| 16 | 70% | 11 |
| 17 | 75% | 14 |
| 18 | 85% | 18 |
| 19 | 95% | all |
| 20-23 | 96-99% | all |
| 24-25 | 100% | all |

- **A failed roll uses the scroll up.**
- **A full spell level** learns no more: the scroll is kept.
- The level-up choice leaves out levels already full.
- **A Shinobi** learns only its own spells from scrolls, and first has to read
  the scroll: a roll against its read languages, then INT's chance.
- **Defilers sometimes carry scrolls:** each defiler in a fight has a 1 in 20
  chance of carrying a scroll of a random preserver spell, found on its body
  when it dies.

*Without the mod:* every scroll is learnt, and there is no limit.

### How spells work

- **Damage** grows with the caster's level up to **10th**: Fireball and
  Lightning Bolt do at most 10d6. Someone Out Cold or Paralyzed gets no save and
  takes the most the dice can do.
- **Interrupted spells.** A caster hit in a round can't choose a spell until the next round, and one
  chosen before the hit is dropped. A Battle Mage isn't interrupted ([initiative](PLAYER-GUIDE.md#initiative)).
- **Duration** is so much a caster level plus dice; a round is a minute of game
  time.
- **Caster level** is the caster's best level in a class whose sphere has the
  spell. A ranger casts at its level less 7, for what it may cast and for
  damage and duration alike (a 9th-level ranger's Protection from Evil lasts 6 rounds, not 27); a
  Seeker at its level less 5, a Justifier less 9. *Without the mod:* damage and duration by its
  whole ranger level. An elemental spell works only for a priest of
  that element.
- **Area spells catch the caster** and the party.
- **Hold Person, Charm Person and Charm Person or Mammal** don't work on a
  large target (a half-giant, a large monster, anyone Enlarged), with no save;
  Charm Person or Mammal still charms a large beast ([size](PLAYER-GUIDE.md#size)).
  *Without the mod:* the game keeps no sizes.
- **Hold Person and Charm Person never work on a thri-kreen** (the game's own
  rule, both games: a person is one of the peoples, human to mul) nor on a
  monster; Charm Person or Mammal still charms a mammal. Shattered Lands spends
  the shot with no save: the dice log says why
  (`Hold Person: Champion is a thri-kreen, not a person -> unaffected`). Wake of
  the Ravager refuses the target as you aim (NO TARGET).
- **When a spell aimed at one creature can't touch it, the dice log says why** (both games):
  `Hold Person: Templar has Free Action: can't be Paralyzed -> unaffected`. These are the game's own
  immunities, and none of them gets a saving throw:
  - protections: Free Action or Protection from Paralysis keep holds and slows off; a Minor Globe of
    Invulnerability stops spells of the 3rd level or lower;
  - ability scores: WIS 19 or more shrugs off mind-affecting spells up to the 1st level (WIS 20 the
    2nd, and so on), and INT 19 or more illusions the same way;
  - kinds of creature: the undead ignore charms, holds, poison and draining, and Hold Undead holds
    only the undead; a fire cleric of the 5th level takes nothing from fire.
- **Spells roll to hit** (a rule change, always on). The missile spells,
  Acid Arrow, Turn Pebble to Boulder, Magical Stone, Condense and each of Minute
  Meteors' five globes (at +2), roll a d20 against the target's AC as a weapon
  would (Acid Arrow with a fighter's THAC0 of the caster's level, the rest with
  the caster's own, and DEX's missile adjustment), and so does a touch spell
  cast at an enemy (Chill Touch, Shocking Grasp, Vampiric Touch, the Cause
  Wounds spells, Cause Disease, Poison), with STR's. A 20 always hits, a 1
  always misses, and a miss does nothing (no damage, no Acid burning on, no
  effect; the dice log shows the damage roll that was lost): "Miss" floats
  over the target. The roll is the game's own for an attack: the target's AC
  as the game works it out for a blow (armour, DEX, Shield, Blur), with Bless,
  Prayer, Curse and the rest, and for a monster the game's difficulty setting.
  A touch spell on one's own side lands as before, and a spell from a weapon's
  hit (a spell arrow, a magical weapon) doesn't roll again. Monsters' spines
  roll too. Magic Missile, Flame Arrow (neither the manual nor AD&D gives its
  bolts an attack roll), areas, cones and psionic powers are left as they
  are. *Without the mod:* they always landed.
- **Spells and psionics as the manual describes them** (always on): twenty-four spells, two psionic
  powers and seven monsters ([below](#spells-and-psionics-as-the-manual-describes-them)).
- **Turn Undead**, the cleric's button on the USE screen, follows [AD&D's turning
  table](#adds-turning-table): a turned undead flees for 3d4 rounds, the strongest results destroy,
  and a cleric who fails against an undead can't try it again that fight. *Without the mod:* each
  success destroyed, and a failure could be tried again and again.
- **By day and at night**: a cleric, druid or ranger of fire under the open sky by day casts priest
  spells a level higher, for their duration and damage, the mod's new priest spells too (with Day
  and night off, every hour is day). At night (Day and night on) undead count a hit die more against
  Turn Undead, so they are harder to turn; what the night does to hitting is under
  [hitting](PLAYER-GUIDE.md#hitting). [Day and night](PLAYING-WITH-THE-MOD.md#day-and-night).

  ```
  Seneca turns Zombie: d20 = 9, needs 13+ (priest level 3 vs 3 HD, 1 more at night, AD&D's table) -> not turned: can't try again on it this fight
  ```
- **Resting** heals by the priests' spells left and a night's rest, not to
  full: [Resting](#resting).
- **Mirror Image**'s images take each hit, and each foe's spell aimed at one
  creature, three times in four (Reflected Image's half the time), the image
  vanishing and the blow or spell lost; your own side's spells always get
  through. *Without the mod:* the images stopped no weapon blow, and took the
  caster's own Armor.
- **Armor** uses a charge for each damaging hit. *Without the mod:* two for
  each hit, and one for any spell landing on its wearer, a friend's Bless too.
- **A blow that carries a power** (the rampager's acid claw) uses one charge of
  Stoneskin, Ironskin or Armor, for the blow and its power together, and a power
  riding a blow that got past Mirror Image's images gets past them too (both
  games). The dice log says `the blow stopped, one charge used`. *Without the
  mod:* a charge for the blow and another for its power, and the power could
  still strike an image of its own.
- **Share Strength** ends on its receiver when the power ends. *Without the
  mod:* the receiver kept the strength.
- **Dispel Magic** only dispels. *Without the mod:* the preserver's also stopped
  everyone it caught casting spells, your own party too.
- **Negative Plane Protection** gives a save against an undead's draining
  touch; saved, the touch is stopped and the undead takes 2d6. *Without the
  mod:* it never stopped anything.
- **Cloak of Bravery** gives +4 on saves against fear spells. *Without the
  mod:* the bonus never applied.
- **Absorb Disease** takes the disease only. *Without the mod:* it gave the
  psionicist STR too.
- **Cause Serious and Critical Wounds** do 2d8+1 and 3d8+3, as the Cure spells
  heal (Light: 1d8 both ways). *Without the mod:* 2d9 and 3d9.
- **Enlarge** adds 10% a caster level to the weapon's dice only, rounded up;
  STR and magic are added after, as the Player's Handbook (p. 133) has it, and an Enlarged creature
  counts as large ([size](PLAYER-GUIDE.md#size)). *Without the mod:* to the whole melee damage, STR included,
  rounded down.

  ```
  Gerakis hits Screamer Beetle for 21: 1d8 = [4] -1 bone +2 specialized +3 Wild Fighting +12 STR 24 +1 Enlarge (the dice 4 x110% = 5, level 1)
  ```
- Shillelagh, Flame Blade and Spiritual Hammer need an empty hand. The Flame Blade lights
  the night as a torch does while it lasts. A weapon
  spec counts with them as with a club, a long sword and a mace. Flame Blade
  does 2 more to an undead target, and Spiritual Hammer is +1 to hit and damage
  at caster levels 1-6, +2 at 7-12 and +3 from 13th ([as the books](#spells-and-psionics-as-the-manual-describes-them)); the dice log names
  each (`+2 Flame Blade on undead`, `+2 Spiritual Hammer (level 13)`). All three end when a druid
  [changes shape](PLAYER-GUIDE.md#shapeshift).
- Six **new wizard spells**, from AD&D's *Spells & Magic*, the *Player's Handbook* and the Dark Sun
  books, added to the game's own 69 and learnt like any other (at a level up, as starting spells,
  or from a scroll), with their own icons, descriptions, sounds and Effects screen entries. A
  Shinobi can learn Fogbolt, Reflected Image, Spook and Friends. Right-click one on the USE screen
  for its description:

  ![The descriptions on the USE screen (right-click a spell): Cat's Grace's paw, Erdlu Claw's scratches, Fogbolt's cloud](docs/new-spells.png)

  ![More descriptions: Reflected Image's hand mirror, Spook's ghost and Friends' heart](docs/new-spells-2.png)

  ![The Effects screen for Cilla: Erdlu Claw, Cat's Grace and Armor on her, the pointer on Erdlu Claw and its name at the foot](docs/new-spells-effects.png)

  ![Fogbolt in an ambush at the slave pens' fountain: its name over Lex (left), in his outfit, and the grey bolt in flight to the Templar (right)](docs/fogbolt.png)

  - **Cat's Grace** (2nd level, on a party member): DEX up by a die that
    depends on the class (a rogue 1d8; a wizard, warrior or psionicist 1d6; a
    priest 1d4; a multiclass character's best; at most 24) for an hour of game
    time a caster level, which betters AC, initiative, thief skills and
    dodging.
  - **Erdlu Claw** (1st level, on a party member): talons for 5 rounds a
    caster level. Unarmed attacks, a thri-kreen's claws but not its bite, do
    1d6+1 where that's better, are +1 to hit and count as a +1 magical edged
    weapon (a thri-kreen's claws and bite cut even without it). With Body Weaponry or
    Animal Affinity, their dice are +1 (2d4+1, 1d10+1; Body Weaponry's 1d6+2 on
    a large target); those powers, as the game has them, change only the first
    of a creature's natural attacks.
  - **Fogbolt** (1st level): a dark grey bolt of clinging fog at one creature
    in a clear line, for 2d4 rounds unless it saves: −3 to its attacks, +2 to
    attacks on it.
  - **Reflected Image** (1st level, on the caster): one image, which a hit or a
    foe's spell strikes half the time instead of the caster, and which then
    vanishes (Mirror Image's images are struck three times in four). It and
    Mirror Image replace each other; Dispel Magic ends it.
  - **Spook** (1st level): one creature flees in fear for 3 rounds unless it
    saves, at −1 for every 2 caster levels (at most −6). Undead aren't
    affected; magic resistance applies, and Cloak of Bravery gives +4 against
    it.
  - **Friends** (1st level, on the caster): CHA + 2d4 (at most 25) for 1d4
    rounds and 1 a caster level, for better prices when the party leader casts
    it. Casting it again replaces it; a CHA of 25 already is left as it is.

### Spells and psionics as the manual describes them

A rule change, always on ([the feature](FEATURES.md#spells-and-psionics-as-the-manual-describes-them)).
Twenty-four of the manual's spells and two psionic powers whose saves, times, damage or effects part from
the manual (pp. 30-86: the bestiary, spells and psionics) are set as the manual has them (the mod's Cat's
Grace by the Tome of Magic's dice; the mod's Heal cures Feeblemind), a priest's Turn Undead goes by AD&D's
turning table ([below](#adds-turning-table)), a monster's level for its
saves is its hit dice, and seven monsters' powers are as the manual describes them
([below](#the-monsters-as-the-manual-describes-them)). Some spells are left as the game has them
([known differences](#known-differences-left-as-they-are)). What the game does without the mod, spell by
spell: [How the game works](HOW-THE-GAME-WORKS.md#spells-and-effects).

#### The spells and powers it changes

| Spell | The game | As the manual |
|---|---|---|
| Bestow Curse | no saving throw; gone by the target's next turn (0 rounds); Dispel Magic and Bless ended it | Cursed, −1 to hit (not the manual's −4 on attacks and saves), on a failed save; it lasts until Remove Curse ends it, and Dispel Magic and Bless don't |
| Remove Curse | ends no curse | ends Cursed: Bestow Curse's and Curse's |
| Dispel Magic, Bless | end a curse | leave it |
| Blood Flow | Paralyzed 1d4 rounds, no save | a save negates it |
| Flaming Sphere | 2d4 fire, a save halves it | a save negates it |
| Grease | whoever slipped was Stuck for no time at all, so it stopped nobody | whoever slips is Stuck for the round, and saves again each round in it |
| Solid Fog | Stuck until removed | Stuck 1d3 rounds + 1 a caster level |
| Minor Spell Turning | turns one spell, then never ends | turns 1st- to 3rd-level spells for 3 rounds a caster level |
| Cause Fear | Afraid 1 round a caster level | Afraid 1d4 rounds |
| Quicksand | Stuck while in it, a save allowed | Stuck while in it, no save |
| Turn Pebble to Boulder | 6d6 (6-36) | 3d6+8 (11-26) |
| Ironskin | 1d6 blows stopped | a blow stopped for each caster level |
| Stinking Cloud | 1d6 rounds | 1d4+1 rounds |
| Chaos | only warriors may save | warriors, and creatures of INT 21 or more or 4 or less |
| Free Action | ends Paralyzed and Slowed only | also frees the Stuck: Web, Solid Fog, Quicksand, Entangle, Grease (a Poisoned creature stays Paralyzed, as in the game) |
| Color Spray | every creature saves | only creatures of more levels than the caster save (the rest at −100: they can't, even on a natural 20, as against Chaos and Cloudkill) |
| Hold Undead | two undead of any level | up to three undead, as its description says, of no more levels (hit dice) than the caster's level; the rest are immune |
| Minute Meteors | one blast of 1d4 a caster level (at most 10d4) | five globes of 1d4, each aimed and landing on its own (with [Spells roll to hit](#how-spells-work), each rolls with +2) |
| Flame Arrow | one blast of 5d6 for every five caster levels (10d6 at level 10) | a bolt of 1d6 + 4d6 fire (5d6) for every five caster levels, at least one, each aimed and landing on its own (AD&D's bolts; no attack roll, no save, as the manual) |
| Fire Shield | the caster takes half damage from fire and cold spells, and a melee attacker takes damage back | and saves at +2 against them (its description includes this) |
| Blur | attackers −2 to hit | and +1 on its creature's saves against spells |
| Chill Touch | 1 STR off on a failed save, gone at once (the spell gives the effect no time); an undead takes the damage | 1 STR off (Weakened) for an hour; an undead takes no damage and is Afraid 1d4 rounds instead |
| Cloudkill | 1d10 poison, a save at −2 halves it; creatures of 6th level or lower "can't save" (and so saved: [the game's saving throws](HOW-THE-GAME-WORKS.md#the-games-saving-throws)) | under 4 levels (hit dice): dies, no save; 4 or 5: a failed save kills; 6 and up: the damage, a save halving it |
| Feeblemind | INT and WIS 3, no spells; nothing cures it | no psionic powers either; Heal cures it, INT and WIS as they were |
| Lower Resistance | magic resistance halved while it lasts | 30% + 1% a caster level off (at least 0); the cast's own check the same, the two not added up |
| Strength | STR + 1d6 for anyone | 1d8 for a warrior (fighter, gladiator, ranger), 1d6 a priest, rogue or psionicist, 1d4 a wizard; a multiclass character's best; not added to Adrenalin Control's (the bigger counts) |
| Cat's Grace (the mod's) | DEX + 1d6 for anyone | 1d8 a rogue, 1d6 a wizard, warrior or psionicist, 1d4 a priest (the Tome of Magic's); the best; two not added up |
| Rainbow Pattern | Paralyzed 1d3 rounds, whatever happens to it | Paralyzed 1 round a caster level, ended by any damage to the creature |
| Cell Adjustment (psionic) | heals 2 HP, cures disease | heals 1d4 HP, cures disease |
| Biofeedback (psionic) | AC −1, and 2 off each blow (and other crushing, edged or pointed damage), leaving 0 of a blow of 2 or less | the same, but at least 1 left |
| Turn Undead | a d20 against its own number: destroyed or nothing, as often as the priest likes | AD&D's turning table ([the table](#adds-turning-table)): turned undead flee, D destroys, D\* destroys more of the kind, and a priest who fails can't try that undead again in the fight |

**As the AD&D books have them** (the *Player's Handbook* and the *Complete Psionics Handbook*, where
the game parts from them and the manual says nothing different), in both games:

| Spell | The game | As the books |
|---|---|---|
| Flame Blade | 1d4+4, nothing more against undead | 2 more damage against undead (p. 205) |
| Spiritual Hammer | +1 at any level | +1 to hit and damage at caster levels 1-6, +2 at 7-12, +3 from 13th (p. 207) |
| Entangle | holds 1 round | holds 1 turn, 10 rounds (p. 200) |
| Psychic Crush | 1d8, half on a save | 1d8, nothing on a save (p. 76) |
| Animal Affinity | claws crushing | claws cutting (p. 50) |

**A monster's level for saves.** A monster with no class (an elemental, a slaad, Mastyrial, the
Rampager) had level 0 for its saves, so Cloudkill slew it whatever its size, Scare frightened it,
and Dismissal's and Color Spray's level checks took it for the weakest there is: with the mod
its level for saving throws is its hit dice (the game's level everywhere else is left as it
was).

**The saves that couldn't fail.** In the game a creature that "can't save" (Chaos for all but
warriors, Cloudkill on the weak, Scare below 6th level, and the mod's Color Spray) always saved.
That is [a bug fixed](GAME-BUGS.md#spells-and-psionics): "can't
save" fails, even on a natural 20 ([what the game did](HOW-THE-GAME-WORKS.md#the-games-saving-throws)).

#### AD&D's turning table

A priest's Turn Undead (the USE screen's button) looks up AD&D's table (2nd edition) by the undead's hit
dice and the priest's level, in place of the game's own number ([the game's rule](HOW-THE-GAME-WORKS.md#turn-undead)).
It tries each undead in its area, one at a time; each use ends the priest's turn, and magic resistance
is still checked first.

| Hit dice \ priest level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10-11 | 12-13 | 14+ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 or less | 10 | 7 | 4 | T | T | D | D | D\* | D\* | D\* | D\* | D\* |
| 2 | 16 | 13 | 10 | 7 | 4 | T | T | D | D | D\* | D\* | D\* |
| 3-4 | 19 | 16 | 13 | 10 | 7 | 4 | T | T | D | D | D\* | D\* |
| 5 | 20 | 19 | 16 | 13 | 10 | 7 | 4 | T | T | D | D | D\* |
| 6 | --- | --- | 20 | 19 | 16 | 13 | 10 | 7 | 4 | T | T | D |
| 7 | --- | --- | --- | 20 | 19 | 16 | 13 | 10 | 7 | 4 | T | T |
| 8 | --- | --- | --- | --- | 20 | 19 | 16 | 13 | 10 | 7 | 4 | T |
| 9 | --- | --- | --- | --- | --- | 20 | 19 | 16 | 13 | 10 | 7 | 4 |
| 10 | --- | --- | --- | --- | --- | --- | 20 | 19 | 16 | 13 | 10 | 7 |
| 11 or more | --- | --- | --- | --- | --- | --- | --- | 20 | 19 | 16 | 13 | 10 |

- A number: a d20 of it or more **turns** the undead: it is Afraid (as Cause Fear makes a creature,
  though the undead are otherwise immune to fear spells) and flees for 3d4 rounds. The Player's
  Handbook says turned undead flee or are kept at bay but gives no time; 3d4 rounds is the first
  edition's, used by the 2nd-edition-compatible rules too.
- **T** turns it with no roll; **D** destroys it with no roll (the game's own destruction); **D\***
  destroys it, and up to 2d4 more of its kind (the same monster: one sheet) caught by the same turning
  are destroyed with no roll.
- **---**: no chance; nothing is rolled.
- A d20 under the number: not turned, and **that priest can't try again on that undead in this fight**
  (the button's own text: "May be used once per creature"): a second try ends at once, the turn spent,
  with no roll. Another priest still can. The failures are forgotten when the next fight's first round
  starts; a turning out of a fight starts a fight of its own.
- The game has no kinds of undead, so its hit dice pick the row (AD&D's zombie, ghast and special rows
  aren't used: the game's 2 HD Zombie uses the 2 HD row). At night (Day and night on) the undead count
  a hit die more.

The dice log says the number, the roll and the outcome (`Seneca turns Zombie: d20 = 14, needs 10+
(priest level 3 vs 2 HD, AD&D's table) -> turned: flees 3d4 = 7 rounds (Afraid)`).

#### Each spell in more detail

- **Chill Touch**: the game already takes 1 STR off a creature that fails its
  save (Weakened), but gave the effect no time, so it ended at once; it now
  lasts an hour (60 rounds), the STR coming back after (AD&D's lost Strength
  comes back a point an hour). Each touch takes 1 more. On an undead (which, in
  AD&D, takes no damage or STR loss and flees) it does nothing but make the
  undead Afraid for 1d4 rounds, no save:
  `Chill Touch on Zombie, undead: no damage, no STR lost; Afraid 1d4 = 3 rounds instead`.
  With [Spells roll to hit](#how-spells-work) the touch rolls first.
- **Cloudkill** by the target's level for saves (a monster with no class: its
  hit dice): under 4, it dies with no saving throw; 4 or 5, it saves against
  poison (at the record's −2) or dies; 6 and up, the damage as before, a save
  halving it. The death is the cloud's own damage a thousand times over, each
  time the cloud strikes (as cast and at each round in it):
  `Cloudkill: Guard dies (under 4 HD: no save; its level for saves 3)`.
  AD&D's bands are by hit dice (4+1, 6); the game's levels are whole numbers.
- **Feeblemind**: the game already makes INT and WIS 3 while it lasts, and
  they come back as they were when it ends; it stops spells. With the mod it
  stops psionic powers too (each fails its power
  check, costing half the PSP as any failed check does:
  `Seneca is feebleminded: Biofeedback can't be used (no psionics)`), and the
  mod's Heal (with [the new spells](FEATURES.md#6th-level-priest-spells)) cures it: `Heal cures Seneca's Feeblemind: INT and WIS as they were`.
  Dispel Magic still can't (the game's rule). The scores are worked out afresh
  from the character sheet's, which Feeblemind never changes.
- **Lower Resistance**: the creature's magic resistance 30% + 1% a level of the
  caster lower, at least 0 (`-40 Lower Resistance on it, level 10`), where the
  game halved it; the level is the cast's, kept with the effect. Cast at a
  creature already under one, the bigger of the two counts.
- **Strength** and **Cat's Grace** roll by the target's classes, the best die of
  a multiclass character's: `Strength: 1d8 = 6 (fighter) -> Ester's STR +6`.
  Adrenalin Control stays 1d6. Strength and Adrenalin Control on one creature
  don't add up: the bigger counts (Strength 1 and Adrenalin Control 4 make STR +4).
  A second Strength or Cat's Grace replaces the first (the game's own).
- **Rainbow Pattern** holds 1 round a caster level (its record's time), and a
  creature it holds is freed by any damage, a blow or a spell
  (`Guard takes 20 damage: Rainbow Pattern's hold on it ends`); Hold Person's
  and the others' Paralyzed aren't touched. The pattern itself stays on the
  ground for a few rounds (2d3, the game's), and anyone in it (the caster too)
  saves again each turn.

#### The monsters as the manual describes them

*Mild spoilers: some monsters and people by name.*

In the original game some monsters lack a power that the manual gives them (pp. 30-54, the bestiary), or have one that
it doesn't. **The game** is how the original plays. **As the manual** is how the monster is with the mod, always:

| Monster | The game | As the manual |
|---|---|---|
| Shadow | 1d4+1, and 2d6 cold, each hit; cold hurts it | its chilling grasp's light 1d4+1, and **1 STR drained** each hit, no save (Weakened for 2d4 turns; each hit its own, so they add up, STR never below 3); unaffected by cold, +1 weapons to hurt it (as before) |
| Greater Shadow (the 6-HD Shadow, Shadow Guard, King, Prince and Worker, Cragg, Tanelyv, Tristram, Tynan) | 2 attacks of 2d6, each paralysing for 2d6 rounds (a save); any spell hurts it in full | 2 attacks of 2d6 and **1 STR drained** each hit, as the shadow's; "unaffected by cold-based attacks"; +1 weapons, AC 4, HD 6 and THAC0 15 as before |
| Babau | its claws a corroding touch (worn armour and the weapon held may be eaten) | its horn's **deadly poison** (the priests' Poison, AD&D's: a save against poison, else death, in a fight too) |
| Blue Slaad | disease, 1 rake in 10 | its bite's **deadly poison**, as the babau's |
| Tari | no disease; HD 2, THAC0 18, AC 10, a 1d2 bite | a bite of **1d3** that brings **disease 1 in 20** (a save against poison), HD 3, THAC0 17, AC 6 (better with the leather some wear) |
| Styr | no breath; any weapon hurts it; HD 10, THAC0 11 | **breathes fire for 3d6** one turn in four (a save halves), **+1 weapons** to hurt it, HD 14, THAC0 7; MR 30%, AC 0, 4 attacks of 2d10 as before |
| Djinn | a fighter | at its first turn of a fight it **turns invisible** (Improved Invisibility, 14 rounds) and makes **1d4+3 mirror images** of itself ("their ability to use illusions and become invisible") |

The Look box and its description show this (`1 STR drained (Weakened, 2d4 turns;
no save)`, `Breathes fire for 3d6 one turn in four`), and the dice log names
each: `Shadow drains 1 STR from Gerakis: Weakened for 2d4 = 5 turns (no save)`,
`Tari's bite on Seneca: 1 in 10, and a d2 for the manual's 1 in 20: 2 -> no
disease`, `Djinn turns invisible (14 rounds) and makes 6 mirror images of
itself`. The Styr, the Djinn and the Tari are made so in the Loader's copy of
the game's objects, and in a saved game too, as they come on the map with the
Loader running.

#### Known differences left as they are

The game has no way to do these as the
manual says, or the change would make a different spell rather than fix one:

| Spell | The manual | The game |
|---|---|---|
| Confusion, Chaos | a save each round | one save, as the spell lands |
| Mirror Image | images last 3 rounds a level | images last until struck (an effect lasts either uses or a time) |
| Shield | better saves against missiles | the game has no saves against missiles; Shield's AC 4 works, and it stops Magic Missile |
| Invisibility | ends when its creature casts any spell | ends on an attack, or a spell at an enemy |
| Protection from Normal Missiles, Deflection, Inertial Barrier | stop normal missiles (Inertial Barrier: halves breath, missiles, gas, acid) | one effect for all three: a missile weapon's hit does no damage, and breath weapons miss outright; no spell is stopped, Magic Missile included. They differ only in time (a turn a level; level + 5d3 rounds; while kept up), who can have them (anyone touched; the caster alone) and cost |
| Control Body | the controlled creature fights at −6 | Charmed 5 rounds, no −6 |
| Detonate | 1d10 to everyone within 10' | the target only |
| Quicksand | held 1 turn + 1 round a level | Stuck a round at a time, put on again each round while the quicksand lasts (5d3 rounds of its own); its record's time changes nothing |
| Feeblemind | INT and WIS drop "dramatically" | to 3 (the game's own choice, an idiot's in AD&D) |
| Chill Touch | Strength back a point an hour, repeated touches | each touch's point back after an hour |
| Rainbow Pattern | one save, as it is cast (a time of its own: "special") | the pattern stays on the ground for 2d3 rounds of its own and makes everyone in it, the caster too, save again each turn (a round a level and damage ending a hold are the manual's: above) |
| Biofeedback | damage −2 | −2 from blows and any crushing, edged or pointed damage, not from fire or other spells |

What else the manual and the game disagree on, and why the rest is left:
[spells against the manual](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/spells-against-the-manual.md)
(a report in the repository).

### Spell lists

**Preservers' spells** (with the mod's six new ones):

| Level | Spells |
|---|---|
| 1 | Armor, Burning Hands, Charm Person, Chill Touch, Color Spray, Enlarge, Erdlu Claw, Fogbolt, Friends, Gaze Reflection, Grease, Magic Missile, Reflected Image, Shield, Shocking Grasp, Spook, Wall of Fog |
| 2 | Acid Arrow, Blur, Cat's Grace, Detect Invisibility, Flaming Sphere, Fog Cloud, Glitterdust, Invisibility, Mirror Image, Protection from Paralysis, Scare, Stinking Cloud, Strength, Web |
| 3 | Blink, Dispel Magic, Fireball, Flame Arrow, Haste, Hold Person, Hold Undead, Lightning Bolt, Minor Malison, Minute Meteors, Monster Summoning I, Protection from Normal Missiles, Slow, Spirit Armor, Vampiric Touch |
| 4 | Black Tentacles, Charm Monster, Confusion, Fear, Fire Shield, Ice Storm, Improved Invisibility, Minor Globe of Invulnerability, Minor Spell Turning, Monster Summoning II, Rainbow Pattern, Solid Fog, Stoneskin, Turn Pebble to Boulder, Wall of Fire, Wall of Ice |
| 5 | Chaos, Cloudkill, Cone of Cold, Conjure Elemental, Dismissal, Domination, Feeblemind, Hold Monster, Lower Resistance to Magic, Monster Summoning III, Summon Shadow, Wall of Force, Wall of Stone |

**Priests' spells.** Every cleric, druid and ranger has the common ones of the
levels it can cast; druids alone (and a cleric with the Healer kit) have the
common 4th and 5th-level ones; and each has its own element's. A Healer or
Lifebinder never knows the harming ones: the Cause spells, Cause Disease,
Poison, Slay Living and Harm.

| Level | Every priest | Druids only |
|---|---|---|
| 1 | Bless, Cause Fear, Cause Light Wounds, Cure Light Wounds, Curse, Entangle, Invisibility to Undead, Protection from Evil, Remove Fear, Shillelagh | |
| 2 | Aid, Barkskin, Charm Person or Mammal, Find Traps, Hold Person, Spiritual Hammer | |
| 3 | Bestow Curse, Cause Blindness or Deafness, Cause Disease, Cure Blindness or Deafness, Cure Disease, Dispel Magic, Magical Vestments, Negative Plane Protection, Prayer, Remove Curse, Remove Paralysis | |
| 4 | | Abjure, Cause Serious Wounds, Cloak of Bravery, Cloak of Fear, Cure Serious Wounds, Free Action, Neutralize Poison, Poison, Protection from Evil 10' Radius |
| 5 | | Cause Critical Wounds, Cure Critical Wounds, Dispel Evil, Raise Dead, Slay Living |
| 6 | | Harm, Heal, Restore Youth |

| Level | Air | Earth | Fire | Water |
|---|---|---|---|---|
| 1 | | Magical Stone | | |
| 2 | Dust Devil | Dust Devil | Flame Blade, Resist Cold, Resist Fire | |
| 3 | Conjure Lesser Air Elemental, Summon Insects | Conjure Lesser Earth Elemental | Conjure Lesser Fire Elemental, Protection from Fire | Conjure Lesser Water Elemental |
| 4 | Dust Cloud, Protection from Lightning | Condense, Dust Cloud | Focus Heat, Produce Fire | Blood Flow, Dehydrate |
| 5 | Conjure Air Elemental, Deflection, Insect Plague | Conjure Earth Elemental, Ironskin, Quicksand | Conjure Fire Elemental, Flame Strike, Wall of Fire | Conjure Water Elemental, Quicksand |
| 6 | Blade Barrier, Whirlwind | Heartseeker, Wall of Thorns | Fire Seeds, Sunstroke | Heartseeker, Water of Life |

An Elementalist has its second sphere's column too.

*In Wake of the Ravager:* the sequel's own lists, which go higher (to 10th level for a preserver and a cleric, 7th
for a druid), with the mod's six wizard spells, its nine 8th and 9th-level ones and its Whirlwind and Restore Youth
added. A spell
both games have works as in Shattered Lands; the sequel's own work as the sequel has them.

Preservers' spells of 1st and 2nd level are those above. The sequel has no Monster Summoning I (3rd
level), II (4th) or III (5th) and no Black Tentacles (4th), and its 4th level adds Otiluke's Resilient
Sphere, Psionic Dampener and Spider Strand. Above 5th level:

| Level | Spells |
|---|---|
| 6 | Anti-Magic Shell, Chain Lightning, Death Fog, Death Spell, Disintegrate, Flesh to Stone, Globe of Invulnerability, Improved Haste, Improved Slow, Monster Summoning IV, Reincarnation, Stone to Flesh, Tenser's Transformation |
| 7 | Conjure Greater Elemental, Control Undead, Delayed Blast Fireball, Finger of Death, Force Cage, Mass Invisibility, Monster Summoning V, Mordenkainen's Sword, Power Word Stun, Prismatic Spray, Spell Turning |
| 8 | Bigby's Clenched Fist, Incendiary Cloud, Iron Body, Laeral's Invisible Blade, Lightning Storm, Mass Charm, Mind Blank, Monster Summoning VI, Mystic Shield, Otiluke's Telekinetic Sphere, Otto's Irresistible Dance, Power Word Blind, Prismatic Wall, Spell Immunity, Sunburst, Sunstrike |
| 9 | Bigby's Crushing Hand, Crystal Brittle, Immunity to Undeath, Level Drain, Meteor Swarm, Monster Summoning VII, Mordenkainen's Disjunction, Power Word Kill, Prismatic Sphere, Tempest, Time Stop, Volcanic Circle |

**The mod's nine 8th and 9th-level wizard spells** (the sequel's alone, with the **New spells** switch on;
learnt only at a level up's CHOOSE A SPELL, never from a scroll or book), from AD&D's *Tome of Magic*,
the Forgotten Realms books and *Defilers and Preservers*. Each has an icon drawn for it and its own
description (right-click it on the USE screen). Shattered Lands has none: its wizards stop below 8th
level.

- **Lightning Storm** (8th): bolts through a wide area, 6d12 electricity, half on a save.
- **Sunstrike** (8th): one creature, 8d8, half on a save. It is sunfire, not fire: protection from fire
  doesn't help.
- **Laeral's Invisible Blade** (8th): a sword of force, Laeral's Blade, that fights for the caster as
  Mordenkainen's Sword does but at the caster's whole wizard level, not half: a better swordsman with more
  hit points.
- **Mystic Shield** (8th, touch): spells of 7th level and lower don't reach the creature, as a Minor Globe
  holds off the low ones. A round a level.
- **Sunburst** (8th): a burst of light; each creature in it that fails a save is blinded for 2d4 rounds.
- **Iron Body** (8th, the caster): STR 20, no harm from lightning or from a blow of a weapon below +3, half
  from fire. An iron body casts no wizard spell: one tried does nothing and the spell is spent. A round
  a level.
- **Tempest** (9th): the Cerulean Storm's fury over a wide area, 20d10; a save escapes it whole.
- **Volcanic Circle** (9th): lava wells up in a circle: 8d10 fire, no save. Mind the party.
- **Immunity to Undeath** (9th): everyone in the area gets it (its Effects name is Undead Ward), but it
  helps only the party and its summons: +20 to saves against level drain, Energy Drain, paralysis, fear,
  charm and domination, and against every monster's power (the undead's touches and gazes among them).

Priests' spells are sorted as in Shattered Lands (the common ones of 4th level and up for druids and a
Healer cleric). The common ones are those above and these more:

| Level | Every priest, more | Druids only, more |
|---|---|---|
| 1 | Sanctuary |  |
| 2 | Altruism, Hesitation, Music of the Spheres, Silence 15' Radius |  |
| 3 | Plant Growth, Spike Growth, Strength of One, Summon Insects |  |
| 4 |  | Intensification of Weather, Protection from Weather |
| 5 |  | Rainbow |

Druids alone (and a Healer cleric) have the common 6th-level spells, Harm, Heal, Restore Youth, and
a 7th level: Confusion, Creeping Doom, Energy Drain, Restore, Sunray, Symbol of Hopelessness, Symbol of Pain, Symbol of Persuasion. The spheres' own (a spell of two spheres in both columns):

| Level | Air | Earth | Fire | Water |
|---|---|---|---|---|
| 1 | | Magical Stone | | |
| 2 | Channel Stench, Dust Devil, Steal Breath | Dust Devil | Flame Blade, Resist Cold, Resist Fire | |
| 3 | Air Lens, Create Smoke | Bramblestaff, Sand Spray, Stone Shape | Create Smoke, Heat Exhaustion, Protection from Fire | Bramblestaff |
| 4 | Dust Cloud, Intensification of Weather, Protection from Lightning, Protection from Weather | Condense, Dust Cloud, Return to Earth, Thorns of Binding | Focus Heat, Magma Blade, Produce Fire, Quench Fire | Blood Flow, Dehydrate, Lungs of Water, Soothe, Thorns of Binding |
| 5 | Conjure Air Elemental, Deflection, Insect Plague, Sandstorm | Conjure Earth Elemental, Crumble, Ironskin, Quicksand, Spike Stones | Conjure Fire Elemental, Flame Strike, Wall of Fire | Conjure Water Elemental, Crumble, Quicksand |
| 6 | Blade Barrier, Whirlwind | Heartseeker, Wall of Thorns | Fire Seeds, Sunstroke | Heartseeker, Water of Life |
| 7 | Conjure Greater Air Elemental, Scirocco, Sunray | Conjure Greater Earth Elemental, Glass Storm | Conjure Greater Fire Elemental, Firestorm, Sunray | Conjure Greater Water Elemental |

**The highest levels.** A preserver's 10th level and a cleric's 8th to 10th have slots from 20th
([the table above](#spell-slots)), for the sequel's own spells of those levels. Every one of them has a
real description on the USE screen (the game had only the spell's name for most):

| Level | Spells |
|---|---|
| Preserver 10th | Dome of Invulnerability, Magical Plague, Wall of Ash |
| Cleric 8th | Reverse Winds (every element) |
| Cleric 9th | Disruption (air) |
| Cleric 10th | Insect Host (air) |

- **Dome of Invulnerability**: spells of 1st to 4th level don't reach those under it.
- **Magical Plague**: each creature in the area that fails a save can't cast spells for a round a level.
- **Wall of Ash**: a long wall of grey ash where aimed; a creature in it or crossing it saves against death
  at +6 or dies. Mind the party.
- **Reverse Winds**: shifting winds over the area for a round a level; every missile shot into, out of or
  within them is at −5 to hit.
- **Disruption**: every foe it reaches can't cast spells for the rest of the fight, no save; the caster's
  side is spared. It reaches out from where it is aimed: aim it at the middle of the fight.
- **Insect Host**: stinging insects fill the area; each creature in it takes 5 a round and can't cast
  spells that round.

**Rift** (wizard 10th and priest 10th: undead in the area gain nine times their hit points) is the
monsters' alone: no character learns it.

*Without the mod:* Magical Plague and Disruption could not be cast anywhere ("out of range"), Wall of Ash
drew no wall, Reverse Winds and Rift did nothing.

**The sequel's 6th to 9th-level wizard spells the mod puts right** (the others work as the game has them):

- **Flesh to Stone** (6th): a creature that fails its save against spells is turned to stone and loses every turn until
  the fight ends. A foe of stone still has to be struck down before the fight can end. In the game the stone wore off at once.
  **Stone to Flesh** (6th) frees someone turned to stone.
- **Bigby's Clenched Fist** summons Bigby's Fist, a fist of force with its own figure, that fights for the
  caster at its whole level (the game summoned a Magma Golem).
- **Monster Summoning VI and VII** each roll on their own list of monsters (the game always sent a Magma
  Golem); IV's and V's rolls that named no monster now name one.
- **Prismatic Spray** (7th) strikes each creature in its cone with one of seven rays at random, as in the
  Player's Handbook: red, orange or yellow for 20, 40 or 80 damage (half on a save); green, a poison that
  kills (20 damage on a save); blue, turned to stone; indigo, insane; violet, sent to another plane for
  good (a save stops each). One creature in eight is struck by two rays, and one of fewer than 8 Hit Dice is
  blinded for 2 to 8 rounds as well, with no save. Stone and insanity end with the fight for your party. In
  the game the spell did 1d4 damage and no more. The Lord Warrior knows it too.
- **Mordenkainen's Sword** (7th) and **Laeral's Invisible Blade** strike: the game's sword had no attacks.
- **Incendiary Cloud**: 1d2 fire a round for every 2 caster levels (5d2 at most), half on a save (the game's
  was 1d4).
- **Mass Charm** leaves the caster's own side alone.
- **Level Drain**: the creature loses two levels (−4 to saves, easier to hit); in the game it lost none.
- **Mordenkainen's Disjunction**: Dispel Magic over a wide area, friend and foe alike (the game's could not
  be cast anywhere).
- **Prismatic Wall** (8th): a foe that crosses it takes 20, 40 and 80 damage (half on a save each), then a poison that kills
  (10 damage on a save), and then it saves or is turned to stone, as by Flesh to Stone. In the game the poison killed whether the
  creature saved or not. Your party is spared.
- **Prismatic Sphere** (9th): a barrier of the seven colours where aimed (the game's quit to DOS). A foe caught in it goes
  through the wall's layers. Anyone in it at a round's start takes 10d8, with no save, your party too.

**The 6th-level spells** are the mod's, for priests of 11th level and up (with
the **New spells** switch on), after AD&D's and Wake of the Ravager's. A cleric or druid gets them
at 11th level, with AD&D's class tables: one 6th-level slot at 11th, two at 12th (only a druid
reaches it). Each is built on a spell the game has, so the game's own code casts it. Their icons,
and the walls' pictures, are Wake of the Ravager's, read from your copy; Restore Youth, which the
sequel hasn't, has the mod's own. The spells that
stay on the map: [spells on the ground](PLAYING-WITH-THE-MOD.md#how-the-party-looks).

![The ten 6th-level priest spells' description boxes from the USE screen, cut from the screen so they read at full size: Heal, Harm, Blade Barrier, Whirlwind, Wall of Thorns, Heartseeker, Sunstroke, Fire Seeds, Water of Life and Restore Youth with its fountain icon](docs/new-priest-spells.png)

- **Heal** (touch): every wound healed, disease, blindness and Feeblemind
  cured.
- **Harm** (touch): the creature is left 1d4 hit points, a helpless one too;
  no save. It also leaves the creature Diseased, as in AD&D, which here only
  keeps a STR lowered by something else from coming back.
- **Restore Youth** (touch; the mod's, the reverse of AD&D's Age Creature):
  takes back a year of magical aging (from Haste) a caster level, never below
  the creature's true age (its starting age and the game's years). It must
  survive a system shock first; one with no magical years rolls nothing. It
  does nothing to a monster, which has no age.
- **Blade Barrier** and **Wall of Thorns**: a wall that does 8d8 (blades,
  edged, a save for none) or 8 plus the creature's AC (thorns, no save: the
  less armour, the worse; a party member's AC as the game last worked it out
  when something attacked them, anyone else's from armour, shield, DEX and a
  gladiator's levels, not spells) to each creature in it or passing through:
  circling blades or a tangle of thorns. Any number can stand at once. Mind
  where you put it: it hurts your party too.
- **Sunstroke**: one creature collapses, helpless as Hold Person holds, for 2
  rounds a level unless it saves, and the heat burns it for 1d4 fire at the
  start of each round (a fire resistance counts), until the paralysis ends or
  is cured.
- **Fire Seeds**: four seeds of 2d8 burst together where you aim, one burst of
  8d8 rather than one by one, a save for half.
- **Heartseeker**: a spell of death, not an arrow: one creature saves against
  death or dies; if it saves, it takes half of 4d8, as from Slay Living.
- **Water of Life** (touch): the creature's wounds pass to the caster, who
  keeps at least 5 hit points.
- **Whirlwind**: a turning funnel of dust that stays where it is cast a round
  a caster level. At the start of each round, before anyone acts, and as it is
  cast, it does 2d8 crushing to each creature in it, a save for half; one that
  fails is swept off its feet and loses its turn (that round's if it hasn't
  acted yet, else the next), without being helpless. Walking into it does
  nothing until the next round starts. Nothing can be shot or cast through it.
  Keep your own people out of it: it strikes them too, and anyone knocked out
  in it.

### Status effects

| Effect | Does |
|---|---|
| Blessed / Cursed | +1 / −1 to hit (Bless also +1 on saves); a curse ends a Bless, a Bless on someone cursed cancels the −1 while both last, and only Remove Curse ends a curse |
| Hasted / Slowed | Hasted: double movement and attacks, +2 initiative; a system shock roll and a year older. Slowed: half, loses every other turn, −4 to hit, AC 4 worse, −2 initiative |
| Paralyzed | no turns; fails every save; every blow hits it |
| Petrified (in Wake of the Ravager) | turned to stone: loses every turn; [what frees it](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead) |
| Stuck (Grease, Web, Entangle and the like) | can't move; Free Action stops it |
| Tangled ([cahulaks](PLAYER-GUIDE.md#cahulaks)) | loses its next turn: no movement, no attack |
| Nauseated ([a stinkpot](PLAYER-GUIDE.md#stinkpots)) | −2 to hit |
| Afraid | runs; can't attack or cast |
| Charmed | fights for the caster |
| Confused | each turn: runs off, does nothing, fights for a side picked at random, or acts normally |
| Berserk | fights for a side picked at random; can't cast |
| Can't attack | can't attack or cast harmful spells |
| Blind | AC 4 worse, −2 initiative; can't cast spells that need sight |
| Acid | 2d4 a round |
| Poisoned | fatal if time passes out of a fight (resting, for one) before it wears off or is cured |
| Stoneskin, Mirror Image | each blow stopped, or image struck, uses a charge (an image takes a hit, or a foe's spell for one creature, three times in four); a blow and the power it carries use one |
| Invisible | ends with an attack or a harmful spell (Improved Invisibility doesn't) |

### Resting

**Cure poison first:** anyone still Poisoned when the rest ends dies, and so on a [long way](PLAYING-WITH-THE-MOD.md#travel-and-waiting).

Use a **fire ring** (the Look pointer on it, out of a fight) and pick **Rest for eight hours** (it can also [only
pass the time](PLAYING-WITH-THE-MOD.md#travel-and-waiting)).
The game then fills every member's spell slots and PSP, brings STR back (but
a diseased member's), and a cleric or druid of 5th level or more among those
Okay casts Cure Disease, Remove Curse and Remove Paralysis on everyone, a
druid of 7th or more Neutralize Poison too.

With **Resting as in AD&D** (a rule change, always on), the rest heals as
AD&D's does:

1. **The priests' spells first.** Before the slots fill again, each cleric,
   druid and ranger who can cast spends the priest spells it has left on the
   party, in party order: Neutralize
   Poison on the Poisoned, Cure Blindness on the Blind, Cure Disease on the
   Diseased (when no cleric or druid of 5th level would cure it free), then
   Cure Light, Serious and Critical Wounds and Heal on the most wounded, the
   cure that fits what the night won't heal (Cure Light for a wound of 4 or
   more, Serious 10, Critical 16, Heal 30, else the smallest left). A priest
   casts only if it can (Okay, not feebleminded, paralysed, charmed or barred
   from spells). A ranger casts at its level less 7 (a Seeker's less 5, a
   Justifier's less 9), so from 8th level its Cure Light Wounds count too; it
   never casts the free cures above. So a 4th-level slot kept back
   keeps a poisoned friend alive.
2. **Then psionicists' Cell Adjustment** (5 PSP each, or what the kit makes it cost: 1d4 HP and a
   disease cured), on the Diseased, then the wounded, while their PSP last.
3. **A night's natural healing:** each member heals **3 hit points plus CON's
   hit point bonus** (its bonus a level, [hit points](CHARACTERS.md#hit-points): a warrior's
   in full, +1 at CON 15 up to +7, anyone else's at most +2), up to its most. Hit points above the most (Aid's, Vampiric Touch's) are gone after a rest. CON 20 or more also regenerates through the
   8 hours.

Slots and PSP still fill to the most, STR still comes back, the 8 hours pass,
and a script's full rest is as the game has it.

So rest more than once to heal a badly hurt party with no priest, or keep cure
spells back for the night. The dice log shows each: `At rest: Seneca casts Cure
Light Wounds on Gerakis (1st-level slots: 1 left)` and `Gerakis rests 8 hours:
+3, +2 (CON 16) = +5, now 35/40 HP`.

*In Wake of the Ravager:* the same rules. The party rests at a fire ring, or for a night in a room
paid for at an inn, which is the same 8-hour rest; there is no camping anywhere else.
