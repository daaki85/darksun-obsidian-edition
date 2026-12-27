# Obsidian Edition: characters

Making a party for **Dark Sun: Shattered Lands** with the Obsidian Edition mod, which [needs both
games](README.md#requirements): the ability scores, races and ages, more than one class, the classes and what each may
use, kits, weapon specialization and the attacks a round, and experience, levels, hit points and THAC0. It is part of
[the player's guide](PLAYER-GUIDE.md) and, like it, **spoiler-free** and written for the mod's **default options**;
**Wake of the Ravager** (the sequel; "Ravager" by itself is a fighter's kit) plays by the same rules, unless an *In
Wake of the Ravager* line says what differs. **The Loader** is the program that starts the game with the mod. The
[Kits](KITS.md) and [Weapon specs](WEAPON-SPECS.md) pages have the numbers.

## Contents

- [Making a party](#making-a-party)
  - [Ability scores](#ability-scores)
  - [Races](#races)
  - [Ages](#ages)
  - [More than one class](#more-than-one-class)
  - [On the creation screen](#on-the-creation-screen), [the game's own party](#the-games-own-party)
- [The classes](#the-classes)
  - [What each class may use](#what-each-class-may-use)
  - [Fighter](#fighter), [Gladiator](#gladiator), [Ranger](#ranger),
    [Thief](#thief), [Preserver](#preserver), [Cleric](#cleric),
    [Druid](#druid), [Psionicist](#psionicist)
- [Kits](#kits)
  - [Multiclass kits](#multiclass-kits)
- [Weapon specialization and attacks](#weapon-specialization-and-attacks)
- [Experience and levels](#experience-and-levels)
  - [XP stops at the cap](#xp-stops-at-the-cap)
  - [In Wake of the Ravager](#in-wake-of-the-ravager)
  - [Hit points](#hit-points)
  - [THAC0 by level](#thac0-by-level)

## Making a party

On the main menu choose **CREATE CHARACTERS**, right-click an empty slot and
choose **NEW**, then set race, classes, sphere and alignment, roll, and press
**DONE**. [Choosing a kit](KITS.md#choosing-a-kit) walks through the panel,
the mod's **KIT** page among it (the **KITS** button). After DONE a preserver picks its spells, every
character its psionic powers ([after DONE](#on-the-creation-screen)), and a warrior (and a
Swashbuckler, Battle Mage, Crusader or Mind Warrior) its weapon specs
([weapon specialization](#weapon-specialization-and-attacks)), in that order, one window at a time
(on Dark Sun Recompiled's wide view, from the board before DONE too). A party has one to four characters, all good or neutral.

A new character starts at **3rd level**, or with several classes at **2nd level in each** (a thief who is
also a preserver starts at 3rd as a thief).
*In Wake of the Ravager:* 7th level, or 6th in each class, some of them 7th.

**Take a druid, or a cleric with the [Healer](KITS.md#healer) kit.** No other class can cure poison
(from 7th level) or cast Raise Dead (from 9th). A character who is still poisoned when the party rests
dies ([getting started](PLAYER-GUIDE.md#getting-started)).

### Ability scores

Each click of the die rolls a whole character:

- Each score is rolled **four times as 4d4 + 4** and the best kept (8 to 20),
  then the race's adjustment is added.
- A score below what the classes need is raised to it: each class's least is
  the manual's (the table below), and a character of several classes takes
  the highest of each score.
- **What the die gives is what you get.** A score can be lowered with a right
  click, and the points freed raise others with a left click, but the six
  never add up to more than the die gave. Under CHR, `SUM:99/101` is what
  they add up to now and the most they may: 2 points to spare. A new class
  that raises a score to its minimum raises the most with it, and both go
  back when the class goes. *Without the mod:* a click raises any score to
  its most.
- **STORE and RECALL**, under the hit points, keep a roll and bring it back
  (scores, hit points and PSP), as in Baldur's Gate: store a good roll, try
  the die again, and recall it if nothing better comes. Changing the race,
  sex, classes or kit forgets the stored roll.

| Class | Prime requisites | Least at creation |
|---|---|---|
| Fighter | STR | STR 9 |
| Gladiator | STR | STR 13, DEX 12, CON 15 |
| Ranger | STR, DEX, WIS | STR 13, DEX 13, CON 14, WIS 14 |
| Thief | DEX | DEX 9 |
| Preserver | INT | INT 9 |
| Cleric | WIS | WIS 9 |
| Druid | WIS, CHA | WIS 12, CHA 15 |
| Psionicist | CON, WIS | CON 11, INT 12, WIS 15 |

*Without the mod:* the die raised the prime requisite to 17, and every other
score to 9 to 14.

What the scores do:

- **STR:** to-hit and damage in melee, and how much is carried.
- **DEX:** AC (−1 at 15, down to −6 at 24), to-hit with missiles,
  [initiative](PLAYER-GUIDE.md#initiative), thief skills, the
  [two-weapon penalty](PLAYER-GUIDE.md#two-weapons), and dodging fire, cold and electricity
  ([saving throws](PLAYER-GUIDE.md#saving-throws)).
- **CON:** hit points, saves against paralysis, poison and death; at 20 or
  more, a hit point comes back now and then.
- **INT:** for preservers, the chance to learn a spell from a scroll and how
  many spells of each level they can know
  ([learning spells](MAGIC.md#learning-preserver-spells)).
- **WIS:** priests' bonus spell slots, and saves against mind-affecting magic.
- **CHA:** how some people take to the party, and the **party leader's** CHA
  lowers what shops ask:

  | Leader's CHA | 17 or less | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
  |---|---|---|---|---|---|---|---|---|---|
  | Shops ask | full price | 5% less | 10% less | 15% less | 20% less | 25% less | 30% less | 35% less | 40% less |
  | On a festival day | 10% less | 15% less | 20% less | 25% less | 30% less | 35% less | 40% less | 40% less | 40% less |

  Each figure is off the item's own price: a festival day of the Merchants' Calendar
  ([festivals](PLAYING-WITH-THE-MOD.md#festivals)) adds 10 to the percentage off, 40% the most.
  Shops pay 60% of an item's price when you sell, so nothing can be bought and sold back at a
  profit. A magical item you sell (a plus or a power, and the Eternal Light Coin) stays in the
  merchant's stock, offered at its price less the CHA discount, to buy back; anything else sold is
  gone. *Without
  the mod:* CHA makes no difference to prices, shops pay the full price, and
  everything sold is gone. *In Wake of the Ravager:* the same, with a
  shopkeeper's own discount on top.

### Races

*Human.* The most common people of Athas, of every build and colour, many subtly marked by
centuries of magic. Tolerant of other races, they often stand between them.

*Dwarf.* Short, broad toilers who give themselves wholly to one great task, their focus, and set
it aside only grudgingly. Hardy and stubborn, and no wizards.

*Elf.* Tall, long-limbed desert nomads who cross the wastes running and scorn to ride. Anyone
outside the tribe is a stranger, and trust comes slowly.

*Half-elf.* Children of elves and humans, accepted by neither and fiercely self-reliant for it.
They may follow any calling.

*Half-giant.* Ten to twelve feet tall, made long ago by magic from giants and humans. Slow of wit
but eager to please, they take on the ways of those around them.

*Halfling.* Small, quick folk of the jungles beyond the Ringing Mountains, with the faces of wise
children. Close to their own kind and their land, and puzzled by outsiders' ways.

*Mul.* The tough, sterile children of a human and a dwarf, bred in the slave pits as gladiators
and labourers. A mul can work for days without rest.

*Thri-kreen.* Mantis warriors of the wastes who hunt in packs and never sleep. Their hard shell
is their armour.

| Race | STR | DEX | CON | INT | WIS | CHA | Notes |
|---|---|---|---|---|---|---|---|
| Human | | | | | | | can dual class |
| Dwarf | +1 | −1 | +2 | | | −2 | CON save bonus against poison, wizard spells and wands; infravision |
| Elf | | +2 | −2 | +1 | −1 | | +1 to hit with a bow, long sword or short sword; infravision |
| Half-elf | | +1 | −1 | | | | infravision |
| Half-giant | +4 | −5 | +2 | −5 | −3 | −3 | double hit dice; can wield a two-handed weapon in one hand; large (below) |
| Halfling | −2 | +2 | −1 | | +2 | −1 | CON save bonus against poison, wizard spells and wands; +1 to hit with a sling or staff sling (the game [never gave it](GAME-BUGS.md#sides-and-blows)) |
| Mul | +2 | | +1 | −1 | | −2 | |
| Thri-kreen | | +2 | | −1 | +1 | −2 | base AC 5; moves 15; four claws and a bite; paralysing bite at 5th level (below); dodge missiles at 7th level; immune to Hold Person and Charm Person |

*In Wake of the Ravager:* the same. The sequel's table of score adjustments is Shattered Lands' byte for
byte, and the rules in the notes hold there too: an elf's +1 (the sequel's Bloodletter counts as a long sword), a
half-giant's two-handed weapon in one hand and its size, a halfling's sling, a human's dual class, a thri-kreen's
edged claws and bite and its chatkcha; hit dice, AC and moves are the game's own in both, and a dwarf's or
halfling's save bonus is Dark Sun's in both ([saving throws](PLAYER-GUIDE.md#saving-throws)).

**A half-giant** is large: weapons roll their larger dice against it, Hold and Charm Person fail on
it, and cahulaks can't tangle it ([size](PLAYER-GUIDE.md#size)).

**A thri-kreen** has four claws (1d4) and a bite (1d4+1) a round, that cut (edged, not crushing);
with weapons in hand, the weapons take the claws' place, and the bite stays. From 5th level (its
highest class's) a bite that hits paralyses for 2d8 rounds unless the target saves (paralysis,
poison and death). From 7th level it dodges missiles, the game's own rule: an arrow, a sling stone or
a thrown weapon that hits it does nothing on a d20 over 8 (60%), with no save (the dice log shows the
roll). It throws a chatkcha once more a round, and wears no armour (but the
[Chitinward](ITEMS.md#the-chitinward), made for it), cloaks, belts, boots or rings.

**An elf** can't be brought back by the spell Raise Dead ([raising the
dead](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead)). *In Wake of the Ravager* the wizard spell
Reincarnation can bring one back, in a new race.

With each score rolled 8 to 20 before the adjustment, a race's scores run from
8 to 20 plus its adjustment: a half-giant's STR 12 to 24, its DEX and INT 3 to
15, its WIS and CHA 5 to 17. (The Dark Sun book caps a half-giant's DEX and
INT at 15 and its WIS and CHA at 17, with smaller adjustments; the game gets
the same caps from these larger ones.)

**Classes by race** (the creation screen greys the rest):

| Race | Cleric | Druid | Fighter | Gladiator | Preserver | Psionicist | Ranger | Thief |
|---|---|---|---|---|---|---|---|---|
| Human | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Dwarf | ✓ | | ✓ | ✓ | | ✓ | | ✓ |
| Elf | ✓ | | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Half-elf | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Half-giant | ✓ | | ✓ | ✓ | | ✓ | ✓ | |
| Halfling | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | ✓ |
| Mul | ✓ | ✓ | ✓ | ✓ | | ✓ | | ✓ |
| Thri-kreen | ✓ | ✓ | ✓ | ✓ | | ✓ | ✓ | |

*In Wake of the Ravager:* the same, whatever the sequel's manual says ("thieves: all races" is
wrong there).

**Alignment:** a druid must be true neutral, a ranger good (lawful, neutral
or chaotic good). The others may be any good or neutral alignment, but a thief is never lawful good.

### Ages

With [ages and magical aging](FEATURES.md#ages-and-magical-aging), each character has an
age from the Dark Sun rules: it changes the scores, ends in death of old age, and magic
makes it pass faster. *Without the mod:* no ages, and Haste costs nothing.

| Race | Starting age | Middle age | Old age | Venerable | Most it lives |
|---|---|---|---|---|---|
| Human | 15 + 1d8 | 40 | 53 | 80 | 80 + 2d20 |
| Dwarf | 25 + 4d6 | 100 | 133 | 200 | 200 + 3d20 |
| Elf | 15 + 3d4 | 50 | 67 | 100 | 100 + 2d20 |
| Half-elf | 15 + 2d4 | 45 | 60 | 90 | 90 + 2d20 |
| Half-giant | 20 + 5d4 | 60 | 80 | 120 | 120 + 1d100 |
| Halfling | 25 + 3d6 | 45 | 60 | 90 | 90 + 4d12 |
| Mul | 15 + 1d6 | 40 | 53 | 80 | 80 + 1d10 |
| Thri-kreen | 6 | – | – | 25 | 25 + 1d10 |

*In Wake of the Ravager:* the same, the grey hair too, and the party ages between the games ([taking
the party across](RAVAGER.md#taking-the-party-to-wake-of-the-ravager)).

- **The scores change** on reaching each age, once and for good, adding up:
  middle age −1 STR and CON, +1 INT and WIS; old age −2 STR and DEX, −1 CON,
  +1 WIS; venerable −1 STR, DEX and CON, +1 INT and WIS. A thri-kreen has only
  a venerable age, and loses 1 STR and 1 DEX there. At the most its race lives
  (its own roll, kept secret) a character dies of old age.
- **The starting age.** *Making a character:* each roll of the die and each change of race, sex or
  class rolls a new starting age, and DONE keeps it. *A character who has none yet* (one of the game's
  own party, or one made with an older mod that had no ages): the Loader rolls the age the first time
  it sees them; the inventory and the Characters tab show it. The dice go by the character's name, race
  and scores, so the roll comes out the same each time until a save keeps it; loading that save again doesn't change it.
- **Each character has a birthday** on the Merchants' Calendar (Athas's year of 375 days: twelve months of 30
  days and three festivals of 5), the same day every time for the same name and race, and is a year older
  on it (`16 Fortuary is Gerakis's birthday: Gerakis is 35.`): a party that rests 5000 times (8 hours each) is only 4 or 5
  years older ([the Merchants' Calendar](PLAYING-WITH-THE-MOD.md#the-merchants-calendar): when each game begins). The birthday and the year the character was born
  show on Recompiled's wide inventory (`Born 16 Fortuary`, the year under it) and in the Characters
  tab; the birthday line shows in the combat log too. A birthday counts while the Loader watches the clock run; one
  passed with the game run without the Loader, or inside a jump of the clock of more than 2 days (but for the caravan to the Jann), is
  not made up. A save from before birthdays: each character's first birthday after the update may
  come up to a year early or late.
- **Haste** makes each creature it hastes roll **system shock** (85% at CON 13,
  88% at 14, 90% at 15, 95% at 16, 97% at 17, 99% at 18 to 24, 100% at 25) or
  die; a party member who survives is a year older, and **Restore Youth** gives
  magical years back. Monsters have no ages: for them it is the roll alone. A
  thri-kreen, venerable at 25, feels it most.
- **Grey hair:** iron grey streaks when middle-aged, grey when old, white when
  venerable, on the map (a helm or cloak over the hair is left as it is; dwarves,
  muls and thri-kreen have no hair to grey).
- The age shows on the creation screen, the inventory panel (`AGE: 23`, under the saves) and
  the Loader's Characters tab, with the category and the next age to come
  (`Age: 45, middle-aged; old at 53`).

### More than one class

**Multiclass (any race but human).** A character takes two or three classes at
once. Experience is split evenly between them, so each rises more slowly; hit
points are shared out ([hit points](#hit-points)); and the strictest class
decides what may be worn and wielded
([what each class may use](#what-each-class-may-use)). **Gladiators never
multiclass.** The combinations, by race:

| Race | Two classes | Three classes |
|---|---|---|
| Dwarf | cleric/fighter, cleric/psionicist, fighter/psionicist, fighter/thief, psionicist/thief | cleric/fighter/psionicist, fighter/psionicist/thief |
| Elf | any two of cleric, fighter, preserver, psionicist, ranger and thief but fighter/ranger | any three of them without both fighter and ranger |
| Half-elf | as the elf, and a druid with fighter, preserver, psionicist or thief | as the elf, and a druid with any two of fighter, preserver, psionicist and thief |
| Half-giant | cleric/fighter, cleric/psionicist, cleric/ranger, fighter/psionicist, psionicist/ranger | none |
| Halfling | cleric or druid with fighter, psionicist or thief (and cleric/ranger); fighter/psionicist, fighter/thief, psionicist/ranger, psionicist/thief, ranger/thief | fighter/psionicist/thief, psionicist/ranger/thief |
| Mul | cleric or druid with fighter, psionicist or thief; fighter/psionicist, fighter/thief, psionicist/thief | cleric/fighter/thief, druid/fighter/thief, fighter/psionicist/thief |
| Thri-kreen | cleric or druid with fighter or psionicist; cleric/ranger, fighter/psionicist, psionicist/ranger | cleric/fighter/psionicist, cleric/psionicist/ranger, druid/fighter/psionicist |

No character is both cleric and druid, druid and ranger (a druid is true
neutral, a ranger good), or fighter and ranger.

**What each combination gives and allows** (the creation screen shows the row when no kit is
chosen; the limits are [what each class may use](#what-each-class-may-use)'s, the strictest class
winning):

| Classes | What it gives | What it may use | Races |
|---|---|---|---|
| cleric/fighter | A cleric's spells of its sphere; a fighter's THAC0 and weapon spec. | Any armour and shield; its sphere's weapons. | dwarf, elf, half-elf, half-giant, halfling, mul, thri-kreen |
| cleric/preserver | A cleric's spells of its sphere; a preserver's spells. | Any armour and shield; its sphere's weapons. No spells in armour. | elf, half-elf |
| cleric/psionicist | A cleric's spells of its sphere; a psionicist's powers. | Light armour only; a leather shield; a psionicist's weapons, of its sphere's materials. | dwarf, elf, half-elf, half-giant, halfling, mul, thri-kreen |
| cleric/ranger | A cleric's spells of its sphere; a ranger's bow, two weapons and hiding outdoors. | Any armour and shield; its sphere's weapons (and a bow). | elf, half-elf, half-giant, halfling, thri-kreen |
| cleric/thief | A cleric's spells of its sphere; a thief's skills and backstab. | Any armour; leather shields only; its sphere's weapons. No thief skills or backstab in armour heavier than light. | elf, half-elf, halfling, mul |
| druid/fighter | A druid's spells; a fighter's THAC0 and weapon spec. | No armour or shield; any non-gladiator weapon. | half-elf, halfling, mul, thri-kreen |
| druid/preserver | A druid's spells; a preserver's spells. | No armour or shield; a druid's weapons. | half-elf |
| druid/psionicist | A druid's spells; a psionicist's powers. | No armour or shield; a psionicist's weapons. | half-elf, halfling, mul, thri-kreen |
| druid/thief | A druid's spells; a thief's skills and backstab. | No armour or shield; any non-gladiator weapon. | half-elf, halfling, mul |
| fighter/preserver | A fighter's THAC0 and weapon spec; a preserver's spells. | Any armour and shield; any non-gladiator weapon. No spells in armour. | elf, half-elf |
| fighter/psionicist | A fighter's THAC0 and weapon spec; a psionicist's powers. | Light armour only; a leather shield; a psionicist's weapons. | dwarf, elf, half-elf, half-giant, halfling, mul, thri-kreen |
| fighter/thief | A fighter's THAC0 and weapon spec; a thief's skills and backstab. | Any armour; leather shields only; any non-gladiator weapon. No thief skills or backstab in armour heavier than light. | dwarf, elf, half-elf, halfling, mul |
| preserver/psionicist | A preserver's spells; a psionicist's powers. | Light armour only; no shield; a psionicist's weapons. No spells in armour. | elf, half-elf |
| preserver/ranger | A preserver's spells; a ranger's bow, two weapons and hiding outdoors. | Any armour and shield; any non-gladiator weapon. No spells in armour. | elf, half-elf |
| preserver/thief | A preserver's spells; a thief's skills and backstab. | Light armour only; no shield; any non-gladiator weapon but a javelin. No spells in armour. | elf, half-elf |
| psionicist/ranger | A psionicist's powers; a ranger's bow, two weapons and hiding outdoors. | Light armour only; a leather shield; a psionicist's weapons. | elf, half-elf, half-giant, halfling, thri-kreen |
| psionicist/thief | A psionicist's powers; a thief's skills and backstab. | Light armour only; no shield; a psionicist's weapons. | dwarf, elf, half-elf, halfling, mul |
| ranger/thief | A ranger's bow, two weapons and hiding outdoors; a thief's skills and backstab. | Any armour; leather shields only; any non-gladiator weapon. No thief skills or backstab in armour heavier than light. | elf, half-elf, halfling |
| cleric/fighter/preserver | A cleric's spells of its sphere; a fighter's THAC0 and weapon spec; a preserver's spells. | Any armour and shield; its sphere's weapons. No spells in armour. | elf, half-elf |
| cleric/fighter/psionicist | A cleric's spells of its sphere; a fighter's THAC0 and weapon spec; a psionicist's powers. | Light armour only; a leather shield; a psionicist's weapons, of its sphere's materials. | dwarf, elf, half-elf, thri-kreen |
| cleric/fighter/thief | A cleric's spells of its sphere; a fighter's THAC0 and weapon spec; a thief's skills and backstab. | Any armour; leather shields only; its sphere's weapons. No thief skills or backstab in armour heavier than light. | elf, half-elf, mul |
| cleric/preserver/psionicist | A cleric's spells of its sphere; a preserver's spells; a psionicist's powers. | Light armour only; a leather shield; a psionicist's weapons, of its sphere's materials. No spells in armour. | elf, half-elf |
| cleric/preserver/ranger | A cleric's spells of its sphere; a preserver's spells; a ranger's bow, two weapons and hiding outdoors. | Any armour and shield; its sphere's weapons (and a bow). No spells in armour. | elf, half-elf |
| cleric/preserver/thief | A cleric's spells of its sphere; a preserver's spells; a thief's skills and backstab. | Any armour; leather shields only; its sphere's weapons. No spells in armour; no thief skills or backstab in armour heavier than light. | elf, half-elf |
| cleric/psionicist/ranger | A cleric's spells of its sphere; a psionicist's powers; a ranger's bow, two weapons and hiding outdoors. | Light armour only; a leather shield; a psionicist's weapons, of its sphere's materials. | elf, half-elf, thri-kreen |
| cleric/psionicist/thief | A cleric's spells of its sphere; a psionicist's powers; a thief's skills and backstab. | Light armour only; a leather shield; a psionicist's weapons, of its sphere's materials. | elf, half-elf |
| cleric/ranger/thief | A cleric's spells of its sphere; a ranger's bow, two weapons and hiding outdoors; a thief's skills and backstab. | Any armour; leather shields only; its sphere's weapons (and a bow). No thief skills or backstab in armour heavier than light. | elf, half-elf |
| druid/fighter/preserver | A druid's spells; a fighter's THAC0 and weapon spec; a preserver's spells. | No armour or shield; any non-gladiator weapon. | half-elf |
| druid/fighter/psionicist | A druid's spells; a fighter's THAC0 and weapon spec; a psionicist's powers. | No armour or shield; a psionicist's weapons. | half-elf, thri-kreen |
| druid/fighter/thief | A druid's spells; a fighter's THAC0 and weapon spec; a thief's skills and backstab. | No armour or shield; any non-gladiator weapon. | half-elf, mul |
| druid/preserver/psionicist | A druid's spells; a preserver's spells; a psionicist's powers. | No armour or shield; a psionicist's weapons. | half-elf |
| druid/preserver/thief | A druid's spells; a preserver's spells; a thief's skills and backstab. | No armour or shield; any non-gladiator weapon. | half-elf |
| druid/psionicist/thief | A druid's spells; a psionicist's powers; a thief's skills and backstab. | No armour or shield; a psionicist's weapons. | half-elf |
| fighter/preserver/psionicist | A fighter's THAC0 and weapon spec; a preserver's spells; a psionicist's powers. | Light armour only; a leather shield; a psionicist's weapons. No spells in armour. | elf, half-elf |
| fighter/preserver/thief | A fighter's THAC0 and weapon spec; a preserver's spells; a thief's skills and backstab. | Any armour; leather shields only; any non-gladiator weapon. No spells in armour; no thief skills or backstab in armour heavier than light. | elf, half-elf |
| fighter/psionicist/thief | A fighter's THAC0 and weapon spec; a psionicist's powers; a thief's skills and backstab. | Light armour only; a leather shield; a psionicist's weapons. | dwarf, elf, half-elf, halfling, mul |
| preserver/psionicist/ranger | A preserver's spells; a psionicist's powers; a ranger's bow, two weapons and hiding outdoors. | Light armour only; a leather shield; a psionicist's weapons. No spells in armour. | elf, half-elf |
| preserver/psionicist/thief | A preserver's spells; a psionicist's powers; a thief's skills and backstab. | Light armour only; no shield; a psionicist's weapons. No spells in armour. | elf, half-elf |
| preserver/ranger/thief | A preserver's spells; a ranger's bow, two weapons and hiding outdoors; a thief's skills and backstab. | Any armour; leather shields only; any non-gladiator weapon. No spells in armour; no thief skills or backstab in armour heavier than light. | elf, half-elf |
| psionicist/ranger/thief | A psionicist's powers; a ranger's bow, two weapons and hiding outdoors; a thief's skills and backstab. | Light armour only; a leather shield; a psionicist's weapons. | elf, half-elf, halfling |

*In Wake of the Ravager:* the same combinations.

**Dual class (humans only).** A human has one class, and can change to another
with **DUAL** on a portrait's right-click menu when:

- it is **3rd level or more** (as the manual says: [dual-classing as the manual has
  it](FEATURES.md#dual-classing-as-the-manual-has-it); the game's own let a 2nd-level one) and has
  changed class at most once before;
- **every prime requisite of its current class is 15 or more**, and **every
  one of the new class's 17 or more** (the table below: a ranger's STR, DEX
  and WIS, a druid's WIS and CHA, a psionicist's CON and WIS; the game's own
  asked for one score a class: STR for fighters and gladiators, WIS for
  clerics, druids, psionicists and rangers, INT for preservers, DEX for
  thieves);
- the new class is of **another group** than every class it has had: priests
  (cleric, druid), warriors (fighter, gladiator, ranger), preserver,
  psionicist, thief;
- its alignment suits the new class (a druid true neutral, a ranger good).

The new class starts at 1st level. The old class stops rising. Its hit points
stay, as in AD&D, but the rest it gives (its THAC0, saves, weapon specs and kit)
**sleeps until the new class's level passes the old one's**; then both count. *Without the mod:*
the old class's saves counted all along. A human keeps its kit and takes no
other; one with none may take one for the new class, and some kits rule out
classes ([kits](#kits)).

The change starts the new class at 0 XP, and any XP past the old level's need
is lost: change as soon as the level you want comes. How far the new class can
then rise: [XP stops at the cap](#xp-stops-at-the-cap).

### On the creation screen

Beside the game's own scores and hit points, the creation screen shows:

- **THAC0**, right of the hit points (`THAC0: M18 R19`): melee with STR's to-hit adjustment, ranged
  with DEX's, as the classes and kit stand, no weapon counted. A click on STR or DEX shows at once
  what it does.
- **AGE** under it ([ages](#ages)), and **SUM** under CHR (the screen's word for CHA; [ability scores](#ability-scores)).
- **STORE** and **RECALL** under the hit points. STORE keeps the whole roll on screen: the scores,
  the die's total, hit points, PSP and age. RECALL brings it back however many times the die has been
  rolled since. A new race or class drops the stored roll.
- **KITS** at the end of the disciplines' or spheres' panel ([choosing a kit](KITS.md#choosing-a-kit)).
- The small figure at the top wears the outfit of the class (or classes) picked, and the full-length
  picture at the top left is that class's painting ([how the party looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks)).

![The creation screen with STORE and RECALL under the hit points and PSP, a stored roll recalled: SUM:102/102, 33/33 hit points with THAC0: M16 R16 beside them, 25/25 PSP under them with AGE: 18 beside it; KITS below the psionic disciplines, the full-length picture at the top left the human fighter's painting, and the small figure at the top in the fighter's outfit](docs/creation-store-recall.png)

A new character starts with **nothing chosen**: no class, no psionic discipline, no sphere and no
kit is marked when the screen opens or the race changes, so nothing is picked for you. The die rolls
all six scores with no class picked (the least of each score is 3 then). **DONE** does nothing until
a class, a discipline and, for a cleric, druid or ranger, a sphere are chosen.

**On Dark Sun Recompiled's wide view** with the mod, the picks can be made before DONE: under the
board, **SPELLS**, **PSIONICS** and **WEAPONS** (those the character has picks of) open the same
windows as below. A diamond over a button marks its picks all made, and pressing it again starts
that group over. At DONE the board's picks go in by themselves, and any still to make come up as
below. In the game's own 4:3 view, the picks come after DONE.

![Making a Battle Mage in Shattered Lands, the game's own board beside the wide board with SPELLS and WEAPONS side by side under it](docs/wide-creation-sl.png)

**After DONE** come up to three windows, one at a time; each goes once its picks are made, so only
one shows over the creation screen. *Without the mod:* a closed window's picture stayed on the
screen, and the next was drawn over it.

1. **A preserver's first spells**, on the game's **CHOOSE A SPELL** window: four 1st-level and two
   2nd-level spells, or four 1st-level ones for a multiclass preserver, who starts at 2nd level (in Wake
   of the Ravager, [ten or nine](#preserver)). A [Scholar](KITS.md#preserver-kits) picks one more for
   each level it starts at. A human who becomes a preserver picks its first two the same way (four in Wake of
   the Ravager; a Scholar one more). *Without the mod:* the game handed out Grease and Magic Missile
   (and more at higher starting levels).
2. **Psionic powers**, on the game's **PICK A PSIONIC POWER** window: anyone not a psionicist picks
   **four** of its chosen discipline's; a psionicist as many as the game gives for its starting level
   (6 at 2nd, 10 at 3rd, more than rising to 3rd brings; 17 at 7th in Wake of the Ravager), from all three. Everyone still knows **Mind Blank**. **EDIT** on
   a member that keeps its classes, race, kit and discipline keeps its powers. *Without the mod:* the
   game always handed out the same ones.
3. **Weapon specs**, for a warrior and a few kits ([choosing at
   creation](WEAPON-SPECS.md#choosing-at-creation)).

**EXIT** (twice) on the spells' or the powers' window ends the picking: the game picks the rest, in
its own order. The character is already saved, so EXIT can't take you back.

### The game's own party

**START GAME** with no party made plays the game's own four, made before these choices existed. In
the first moments of a new game the Loader fits them to weapon specialization and class
restrictions (always on), and to kits and fuller starting gear when those are on. The dice log
notes each change ([its lines](DICE-LOG.md#everything-else)).

| Character | Weapon specialization | Class restrictions | With kits |
|---|---|---|---|
| **Gerakis**, half-giant gladiator | specializes in the long sword and the gythka; with half-giants' two-handed weapons on, his club is a bone gythka, a two-handed weapon beside his long sword, the gythka in his right hand (the weapon hand) and the sword in his left | | **Wild Fighting**, as a [Wild Fury](KITS.md#multiclass-kits) has it, as each fight starts |
| **K'ratchek**, thri-kreen fighter, druid and psionicist | specializes in the chatkcha, her only weapon | | casts and uses psionics as a [Wasteland Seer](KITS.md#multiclass-kits) does (druid spells 2 levels higher under the open sky, 1 lower under a roof; psionic powers 2 PSP less under the open sky, 1 more under a roof); her chatkcha's one throw more a round is every thri-kreen's (specialized, 3 a round, 4 from 7th level; [attacks a round](WEAPON-SPECS.md#attacks-a-round)), not hers alone |
| **Cermak**, human preserver, once a gladiator | specializes in the long sword and the axe, which count once his gladiator levels do again (when his preserver level passes them) | | an **Arcanist**, the kit of his preserver class: his preserver spells cast a level higher |
| **Cilla**, elf preserver, druid and thief | | no leather armour (a druid wears none), and she knows the **Armor** spell in its place | an **Elven Shadow-walker** (her own feature): her [hiding in shadows](PLAYER-GUIDE.md#hiding-in-shadows) is never halved in daylight |

The features are their own, not kits', and show where kits do. Cermak keeps his gear and hit points
(the Arcanist's d3 counts from his next level). With fuller starting gear Gerakis gets a sling and
leather chest and leg armour, the others nothing more. Cermak and Cilla keep the game's starting
spells, and the whole party keeps the game's psionic powers. Cilla is drawn as the elf she is ([how
the party looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks)).

![The USE screen in the arena: Cilla's 1st-level mage spells, the first named ARMOR in the bar below, WIZ 2/2, and the party's small figures in their outfits on the left](docs/default-party-armor.png)

![Gerakis's inventory at the start of a new game: a Gythka in his right hand and a Long Sword in his left, 1.5 attacks a round with the gythka and one with the sword in the off hand; his full-length painting and the party column's small figures in their class outfits](docs/default-party-gerakis.png)

## The classes

| Class | Hit die | Prime requisites | Races | Armour | Weapons | Kits |
|---|---|---|---|---|---|---|
| [Fighter](#fighter) | d10 | STR | all | any | any non-gladiator | Myrmidon, Sentinel, Ravager |
| [Gladiator](#gladiator) | d10 | STR | all | any | any | Arena Champion, Twin-blade, Brute |
| [Ranger](#ranger) | d10 | STR, DEX, WIS | not dwarf, mul | any (two weapons without penalty in light only) | any non-gladiator | Stalker, Justifier, Seeker |
| [Thief](#thief) | d6 | DEX | not half-giant, thri-kreen | light (with another class: heavier, without thief skills) | most | Swashbuckler, Assassin, Shinobi |
| [Preserver](#preserver) | d4 | INT | elf, half-elf, human | none | a few light ones | Scholar, Battle Mage, Arcanist |
| [Cleric](#cleric) | d8 | WIS | all | any | its sphere's | Elementalist, Healer, Crusader |
| [Druid](#druid) | d8 | WIS, CHA | half-elf, halfling, human, mul, thri-kreen | none | most | Grove Warden, Lifebinder, Shapeshifter |
| [Psionicist](#psionicist) | d6 | CON, WIS | all | light | small ones | Mind Bender, Mind Warrior, Kineticist |

The [THAC0](#thac0-by-level) and [experience](#experience-and-levels) tables
cover every class; [new items](PLAYER-GUIDE.md#new-items) lists what the mod adds to find, and
[magic weapons by class](ITEMS.md#magic-weapons-by-class) which of them each class can wield.
Each class's weapons in full: [what each class may use](#what-each-class-may-use).

**In Wake of the Ravager** the classes go on past Shattered Lands' levels: its XP cap, 5,625,000
shared by a character's classes, takes a single class up to 30th ([the highest levels, class by
class](#in-wake-of-the-ravager)). Each class's section says what it gains there; in short:

| Class | THAC0 at best | Hit points a level past 10th | What goes on growing |
|---|---|---|---|
| [Fighter](#fighter) | 1 (20th) | +3 | a second weapon spec at 13th, mastery at 17th, grand mastery at 21st; attacks a round a step up from 13th |
| [Gladiator](#gladiator) | 1 (20th) | +3 | a weapon spec more at 13th, 17th, 21st and 25th; armour AC 1 better every 5 levels (5 at 25th); attacks from 13th |
| [Ranger](#ranger) | 1 (20th) | +3 | priest slots to 3 3 3 at 16th; hiding and moving silently to 17th; attacks from 13th |
| [Thief](#thief) | 11 (19th) | +2 (a d6 to 10th) | thief skills to 17th; backstab ×5 from 13th |
| [Preserver](#preserver) | 14 (19th) | +1 | spell slots to 30th, spells of 6th to 9th level (10th from 20th) |
| [Cleric](#cleric) | 8 (19th) | +2 | spell slots to 30th, 7th-level spells from 14th (8th to 10th from 20th) |
| [Druid](#druid) | 8 (19th) | +2 | spell slots to 15th, then the same |
| [Psionicist](#psionicist) | 11 (19th) | +2 | a power a level (two at odd levels and at 4th); with all 34, a known power's number |

Every class's saves go on to their table's last row ([saving throws](PLAYER-GUIDE.md#saving-throws)), and its
[kits](KITS.md#past-13th-level) go on with it.

**More than one class.** Each class's section gives its dual-class rule. The
multiclass combinations and their races are in [More than one
class](#more-than-one-class) (a gladiator never multiclasses), and some kits rule
out a change of class ([which](KITS.md#kits-that-rule-out-classes-and-each-other)).

**Starting gear.** Each class's section names what a new character starts
with. A character of several classes gets one class's gear (the first of
fighter or ranger, cleric, thief, psionicist, preserver and druid), less what
its classes can't use. The mod then adds plain gear, as each section says: a
weapon in hand it can use (a thief/psionicist, which can't use the long sword,
gets a bone short sword), a sling if it has no bow or sling, leather armour
where it may wear it, and a cloak for a Stalker, an Assassin or a Shinobi
(kits' own weapons: [Starting gear](KITS.md#starting-gear)). A thri-kreen gets
nothing more than the game's own starting gear: its claws serve it better than
another weapon, and it wears none of the rest; its weapon spec is the chatkcha
if none is picked. A multiclass preserver starts with no armour, so it can
cast. Nothing is given that the character can't use or already has. The
game's own party gets the same. *Without the mod:* the class's gear only,
armour it can't use in the backpack.

### What each class may use

Each class's armour, shields and weapons in full. A character of several classes needs only one of
them to be on the game's own list for an item; on top of that, the mod's limits below apply to every
class, the strictest winning:

| Class | Armour and helms | Shields | Weapons |
|---|---|---|---|
| Fighter | any | any | every one but double spears and trikals (gladiators' alone) |
| Gladiator | any | any | every one |
| Ranger | any (light only to fight with two weapons without penalty) | any | every one but double spears and trikals |
| Psionicist, whatever its other classes | light only (leather, hide, silk) | none alone; leather with a fighter, gladiator, ranger or cleric class | daggers, darts, clubs, chatkchas, bows, bone and obsidian short swords; with another class, also the maces, metal short sword and slings its lists allow |
| Thief | light only; with a warrior or cleric class, as that class allows, but no thief skills in heavier armour | leather ones only; with another class, only if that class is fighter, gladiator, ranger or cleric | every one but javelins, double spears and trikals; with another class, as its classes allow |
| Preserver, one class | none | none | daggers, darts, quarterstaffs, slings, staff slings |
| Druid | none but the mod's magic robes | none | every one but great axes, two-handed swords, double spears and trikals |
| Cleric | any | any | its sphere's: [weapons by sphere](#cleric) lists them |

- A preserver with another class may wear what that class allows, but casts
  no spells while wearing armour (a helm counts, a shield doesn't). Bracers
  of defense aren't armour.
- A thief with another class (a fighter/thief, a cleric/thief) may wear what
  that class allows, but in armour heavier than leather, hide or silk it has
  no thief skills (all 0) and no backstab.
- A human who was a fighter, gladiator or ranger and is now a thief or a
  preserver (or the other way round) is treated the same way: it may wear the
  warrior's armour, losing its thief skills, or its spells, while it does. So
  is a human cleric who became a thief: the cleric's armour, without thief
  skills. Both wait until the old class wakes (the new level passes the old):
  before that, a thief wears light armour only and a preserver none.
- A ranger may always use a bow (a Seeker only where its sphere allows one).
- A human who changed class is held by its new class (but for the warrior's
  or cleric's armour above), and may use the weapon specs it specialized in
  once its old class wakes (in both games).
- A thief, alone or with other classes, holds only leather shields, as in the game too:
  the game's own lists leave thieves out of the wooden shield, and the mod's
  metal one. (A human once a warrior or cleric may hold those too, once the
  old class wakes.)
- A new character starts without the weapons, armour and shields its classes
  can't use: the Loader leaves them behind and names them in the dice log
  (`Yilballa's Chest Armor is left behind: their classes can't use it`), and
  one left without a weapon gets one with fuller starting gear.

*Without the mod:* an item was allowed if **any** of the character's classes
allowed it, and a preserver with another class cast in armour.

Which magic weapons that leaves each class: [magic weapons by class](ITEMS.md#magic-weapons-by-class) and
[in the sequel](ITEMS-RAVAGER.md#magic-weapons-by-class-in-the-sequel).

**Weaker materials.** Athas is short of metal, and the game makes a plain
weapon of anything else worse: wood −3 to hit and −2 damage, bone −1 and −1,
stone and obsidian −2 and −1. A weapon with a plus has no penalty, nor do clubs
and staves, which are meant to be wooden. The inventory, View Character and the
dice log all count it, and the weapon's item box (right-click it) shows the
to-hit under its damage: "Hit -1" for bone, the damage line already less the
material's.

### Fighter

*d10 · STR · any race · XP for 2nd level 2,000, for 10th 500,000*

**How it plays.** The steadiest front-liner: any armour, any shield, any non-gladiator weapon, the
best THAC0, and it masters its weapon spec. Choose your weapon specialization with care: fighters
increase in skill with their weapon as they level.

**What the mod changes.**

- [Weapon specialization](#weapon-specialization-and-attacks): one weapon
  type, +1 to hit and +2 damage with 3/2 attacks a round; **mastery** at 5th
  level (+3 and +3), **grand mastery** at 9th (the damage die the next size
  up, against large targets too: a long sword 1d10, 1d20 against a large one;
  and one more attack). Other weapons attack once a round until 7th level.
  *Without the mod:* 3/2 attacks with any weapon, no other bonus.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).
- [Two weapons](PLAYER-GUIDE.md#two-weapons) cost to-hit, and the off hand attacks once a
  round.

**In Wake of the Ravager** (to 30th alone; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)): a **second weapon spec** at 13th, specialized at once,
mastery at 17th and grand mastery at 21st (a Myrmidon's third), and from 13th every
[attack rate](WEAPON-SPECS.md#attacks-a-round) is a step higher (5/2 with a chosen weapon spec in
melee, 7/2 for a grand master). [Weapon specs past 13th](WEAPON-SPECS.md#past-13th-level).

**Weapons and armour.** Any armour and shield, and nearly every weapon ([what each class may use](#what-each-class-may-use)).
A fighter with other classes is held to theirs.

**Kits.**

*Myrmidon.* Drilled in a sorcerer-king's legions, where a soldier who falls out of step is left for
the kanks. Years of orders have left their minds open to any voice that commands.

*Sentinel.* Caravan guards and city-gate wardens who live behind their shields
and are lost without one, last to give ground. They trust bone and
obsidian over sorcery, and spells bite them harder for it.

*Ravager.* Raiders of the wastes who fight half-naked under the crimson sun, scarred hide hardening
with every season. They prefer to stay in melee, and have adapted to such combat.

Each kit's gains, costs and starting gear:
[Fighter kits](KITS.md#fighter-kits) on the Kits page.

**Starting gear.** A plain weapon of its weapon spec (in a material its
classes allow), a shield, leather chest, arm and leg armour; with fuller
starting gear, also a sling.

**Dual class.** With STR 15 and [17 in the new class's scores](#more-than-one-class), a human fighter can become a cleric, druid, preserver, psionicist or
thief, never a gladiator or ranger. Its weapon specs sleep with the class; once awake, its
specialized weapon specs stay usable whatever the new class allows.

### Gladiator

*d10 · STR · any race · XP for 2nd level 2,250, for 10th 600,000*

**How it plays.** The arena's finest: trained in many weapons rather than one, and they learn to
adjust their armour for better AC. A gladiator is **always a single class** (a human may still change
class).

**What the mod changes.**

- [Weapon specialization](#weapon-specialization-and-attacks) in **two** weapon
  types at 1st level, a third at 6th and a fourth at 9th: +1 to hit, +2 damage
  and 3/2 attacks with each. *Without the mod:* 3/2 attacks with any weapon.
- AC 2 better at 10th level, with the [XP cap](#experience-and-levels) letting it get there (the game's own AC 1 better from 5th), in armour only. *Without the mod:* with or without armour.
- AD&D's experience table. *Without the mod:* the fighter's.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager** (to 26th, still one class; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)): a **weapon spec more** at 13th, 17th, 21st
and 25th (eight in all), and the attack rates a step higher from 13th
([past 13th](WEAPON-SPECS.md#past-13th-level)). The armour optimizing goes on, 1 better every 5
gladiator levels: AC 3 better at 15th, 4 at 20th, 5 at 25th.

**Weapons and armour.** Everything ([what each class may use](#what-each-class-may-use)).

**Kits.**

*Arena Champion.* Crowd favourites of the fighting pits, schooled to turn every
blow with a shield and answer it before the cheering dies. Without one they
feel naked on the sand, and fight like it.

*Twin-blade.* Showfighters who carry a weapon in each hand and make the crowd
count the blows. They have no use for a shield, nor for a weapon so heavy it
needs both hands.

*Brute.* Pit fighters bought for size and fed for strength, swinging great axes
and mauls that end a bout in one blow. Anything smaller looks like a toy in
their hands, and they treat it like one.

Each kit's gains, costs and starting gear:
[Gladiator kits](KITS.md#gladiator-kits) on the Kits page.

**Starting gear.** A plain weapon of its first weapon spec, a club in the off
hand, leather arm armour; with fuller starting gear, also leather chest and
leg armour and a sling.

**Dual class.** With STR 15 and [17 in the new class's scores](#more-than-one-class), a human gladiator can become a cleric, druid, preserver, psionicist or
thief.

### Ranger

*d10 · STR, DEX, WIS · elf, half-elf, half-giant, halfling, human, thri-kreen · good
alignment · XP for 2nd level 2,250, for 10th 600,000*

**How it plays.** A warrior of the wastes: expert with the bow and their selected weapon. Rangers
can wield two weapons with no penalty in light armour. They are able to hide and move silently under
the open sky to strike from behind, and learn clerical magic later on. Any non-gladiator weapon and any armour.

**What the mod changes.**

- [Expertise](#weapon-specialization-and-attacks) with the bow and one more
  weapon spec: a specialist's attacks a round. *Without the mod:* 3/2 in melee
  with any weapon.
- [Hiding in shadows](PLAYER-GUIDE.md#hiding-in-shadows) in a fight with a thief's numbers for
  its level, halved indoors (day or night); a successful hide and move silently makes its next
  attack from behind.
- Priest spells of its sphere from 8th level, cast as a priest of its level
  less 7 for damage and duration too (1 slot at 8th, 2 at 9th, 2 and 1 at
  10th). The cures it has left are cast on the party at a
  [rest](MAGIC.md#resting), as a cleric's and a druid's are. *Without the mod:* cast
  at its full level, and none at a rest.
- AD&D's experience table (2,250 for 2nd level; *without the mod:* 2,200).
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager** (to 26th alone; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)): **priest slots** go on by AD&D's table, to 3 3 3 from 16th, cast at its level less 7, no
higher than 9th ([spell slots](MAGIC.md#spell-slots)). Hiding in shadows and moving silently follow the thief's table
to 17th, and the attack rates are a step higher from 13th.

**Weapons and armour.** Any armour and shield, and nearly every weapon ([what each class may use](#what-each-class-may-use)).
Any multiclass ranger keeps the bow whatever its other classes allow (a Seeker: its sphere's weapons).

**Kits.**

*Stalker.* Hunters of the scrub and the city's shadowed alleys alike, moving
where no one is watching and striking before anyone knows they are there. Heavy
armour would only slow them down and give them away.

*Justifier.* Hunters hired to deal with whatever is too dangerous for anyone else: a tribe's
chieftain, a defiler's lair, a beast that has emptied a village. They train their weapons to a
killer's edge and leave prayers last.

*Seeker.* Wanderers on a lifelong pilgrimage through the wastes, looking for
the spirit that still lives in Athas's broken land. As they come to understand
it, the elements begin to answer them, though only through the arms a priest
would carry.

Each kit's gains, costs and starting gear:
[Ranger kits](KITS.md#ranger-kits) on the Kits page.

**Starting gear.** A plain weapon of its weapon spec, bow and arrows, leather
chest and arm armour; with fuller starting gear, also leather leg armour (a
Stalker a cloak too).

**Dual class.** With STR, DEX and WIS 15 and [17 in the new class's scores](#more-than-one-class), a human ranger can become a cleric, preserver, psionicist
or thief (a druid must be neutral, a ranger good). A human of another class with STR, DEX and WIS 17
and a good alignment can become a ranger.

### Thief

*d6 · DEX · not half-giant or thri-kreen · XP for 2nd level 1,250, for 10th
160,000*

**How it plays.** Thieves are able to pick locks, disarm traps and pick pockets; in combat, thieves
will attempt to remain unnoticed to backstab their enemies. Any non-gladiator weapon but a javelin; light armour only (leather,
hide or silk) and leather shields.

**What the mod changes.**

- [Thief skills](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets) from AD&D's table with
  Dark Sun's race and DEX adjustments, none above 95. *Without the mod:* the game's own,
  much higher, with penalties for what is held.
- [Hiding in shadows](PLAYER-GUIDE.md#hiding-in-shadows) in a fight to backstab, halved in
  daylight. *Without the mod:* backstabs only when the target faces someone
  else. A backstab multiplies the weapon's dice more as the thief rises
  ([backstabs](PLAYER-GUIDE.md#from-behind-and-backstabs)).
- **Picking pockets** with a thief's Pick Pockets button, from anyone in sight. A thief who fails
  may slip away unnoticed (move silently); one who is caught must talk fast ([fast-talking](PLAYER-GUIDE.md#fast-talking), on CHA) or is attacked; at night, away from any light, a thief hides in shadows first for a better chance.
- A worn cloak, boots and belt help hiding, moving silently, picking pockets
  and opening locks.
- AD&D's experience table (1,250 for 2nd level; *without the mod:* 1,200).
- A d6 at 10th too; hit dice rolled twice; levels up to the
  [XP cap](#experience-and-levels).

**In Wake of the Ravager** (to 28th alone; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)): the [skills](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets)
go on to 17th (the table's open locks and find/remove traps reach 99 at 17th, hide in shadows from 15th;
still no chance above 95), the same past it; a backstab
multiplies the weapon's dice ×5 from 13th (an Assassin's ×6).

**Weapons and armour.** Most weapons ([what each class may use](#what-each-class-may-use)), but only one no heavier than a long sword
backstabs (see [Equipment](PLAYER-GUIDE.md#equipment)); light armour only (leather, hide,
silk), and of shields only leather ones (the game's own rule), with another
class only if that class allows shields. A thief with a warrior or cleric
class, or a human once a warrior or cleric (once that class wakes), may wear heavier armour that class allows,
but has no thief skills and no backstab while it does; an Assassin or Shinobi
may not while its kit is awake (the limit sleeps with the kit after a change of
class).

**Kits.**

*Swashbuckler.* Swaggering rogues of the merchant houses and the elven markets, as handy with a
blade as any soldier. Their luck is another matter: a lock that opens for them one day sticks the
next, and every try at a thief's craft may go a little or a lot worse.

*Assassin.* Knives for hire in the templars' cities, where a noble house pays
well to see a rival fall. They leave locks and purses to lesser thieves.

*Shinobi.* Spies trained in secret by the Veiled Alliance, who carry a few spells beside their
knives. Their masters teach them only what they need. They learn from a scroll only if they can make
out its script. The Effects screen (Current Spell Effects) shows a Shinobi's chance to read a scroll
under its kit ([the Effects screen's kit line](KITS.md#the-kits-in-play)).

Each kit's gains, costs and starting gear: [Thief kits](KITS.md#thief-kits),
and the Shinobi's slots by level in
[Kits' spell slots](KITS.md#kits-spell-slots), on the Kits page.

**Starting gear.** Bone long sword, sling, leather chest armour; with fuller
starting gear, also leather arm and leg armour (an Assassin or Shinobi a cloak
too).

**Dual class.** With DEX 15 and [17 in the new class's scores](#more-than-one-class), a human thief can become a cleric, druid, fighter, gladiator,
preserver, psionicist or ranger.

### Preserver

*d4 · INT · elf, half-elf, human · XP for 2nd level 2,500, for 10th 250,000*

**How it plays.** The strongest magic and the weakest body: no armour, few weapons, a d4 hit die. If
hit in a round, the preserver is [unable to cast](PLAYER-GUIDE.md#initiative) that round. Its spells are chosen at
character creation, and at every level up. Preservers may also learn new spells from scrolls found
around Athas. No armour or shield; daggers, darts, quarterstaffs, slings and staff slings.

**What the mod changes.**

- **INT limits learning:** a chance to learn each scroll's spell, and a limit on
  the spells it knows of each level ([learning
  spells](MAGIC.md#learning-preserver-spells)). *Without the mod:* every scroll learnt,
  no limit.
- It **chooses** its starting spells and one at each level up. EXIT while
  choosing its starting spells gives it the game's usual ones for the rest.
- AD&D's wizard [spell slots](MAGIC.md#spell-slots) (4 2 1 at 5th level; *without the
  mod:* 3 2 1).
- Six **new spells**: Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image,
  Spook and Friends.
- With another class it may wear that class's armour but **can't cast in
  it**. **Bracers of Defense** and the mod's magic **robes** give AC without
  being armour.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager** (to 25th alone, the cap's XP exactly; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)): [spell
slots](MAGIC.md#spell-slots) go on to 30th with **6th- to 9th-level
spells** (6th at 12th, 7th at 14th, 8th at 16th, 9th at 18th: 5 5 5 5 5 3 3 2 1 there). They come
from the sequel's own [spell lists](MAGIC.md#spell-lists). The level up offers a spell up to 9th level
(10th from 20th, in Dragon Kings' 10th-level slots).

**Weapons and armour.** No armour or shield as a single class. A few light weapons
([what each class may use](#what-each-class-may-use)), and the odd magic weapon the game allows them.

**Kits.**

*Scholar.* Keepers of forbidden lore who have spent more time in hidden libraries than learning to
hold a weapon.

*Battle Mage.* Preservers of the arena and the legions, where a spell is no use if you are dead before
you finish it. They keep casting even while bleeding.

*Arcanist.* Scholars of the Veiled Alliance who live for the Art, hoarding
spells while their bodies wither from years of study in hiding. Their spells
strike and last as a preserver's a level beyond them.

Each kit's gains, costs and starting gear:
[Preserver kits](KITS.md#preserver-kits) on the Kits page.

**Starting gear.** Quarterstaff, sling; and the spells it chooses: four of 1st level and two of 2nd, or
with another class four of 1st ([after DONE](#on-the-creation-screen)). *In Wake of the Ravager:* four of 1st level, three
of 2nd, two of 3rd and one of 4th, or with another class the same without the 4th-level one.

**Dual class.** With INT 15 and [17 in the new class's scores](#more-than-one-class), a human preserver can become a cleric, druid, fighter, gladiator,
psionicist, ranger or thief. A human who becomes a preserver chooses its first two spells (four in Wake of the Ravager).

### Cleric

*d8 · WIS · any race · XP for 2nd level 1,500, for 10th 450,000*

**How it plays.** A priest who follows an elemental sphere (air, earth, fire or water) and is able to
wear any armour. They have greater access to their elemental sphere and minor access to the Sphere
of the Cosmos. They receive bonus spell slots based on their WIS score. Each elemental sphere has
its own limitation for the weapons the priest is able to use.

**Spheres.** Every priest (a cleric, a druid, a ranger) serves one element, its sphere, chosen
on the creation screen.

*Air.* The wind and the open sky: storms of dust and of insects, missiles turned aside, blades
of wind, and the air's elementals.

*Earth.* The ground and the stone beneath it: magical stones, quicksand and walls of thorns,
skin as hard as iron, and the earth's elementals.

*Fire.* The sun and the flame: blades, walls and seeds of fire, strikes of flame from the sky,
the sun's stroke, and fire's elementals. A cleric, druid or ranger of fire draws on the sun: by day
under the open sky, its spells are cast a level higher.

*Water.* The rarest thing on Athas: water drawn out of a foe's body or given back as life, and
water's elementals.

**What the mod changes.**

- AD&D's priest [spell slots](MAGIC.md#spell-slots) (3 3 1 at 5th level; *without the
  mod:* 3 2 1) and THAC0 (20 to 3rd level, 18 at 4th; *without the mod:* 19 at
  3rd).
- With another class, its sphere still limits weapons. *Without the mod:* the
  other class's list was enough.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager** (to 30th alone; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)): [spell slots](MAGIC.md#spell-slots) go on to 30th, **7th-level spells** from 14th
(6 6 6 5 3 2 1 there, 9 9 9 9 9 9 8 and Dragon Kings' 8th to 10th, 4 3 3, at 30th). They come from the
sequel's own [spell lists](MAGIC.md#spell-lists), with WIS's bonus slots as ever.

**Weapons and armour.** Any armour and shield. Weapons by sphere:

| Sphere | May wield | Plain weapons |
|---|---|---|
| Air | missile and thrown weapons, daggers, cahulaks | daggers (any material), cahulaks, chatkcha, bow, sling, staff sling; obsidian and metal javelins; darts |
| Earth | stone, obsidian, metal, wood | obsidian and metal long swords, daggers and short swords; stone dagger; metal and obsidian maces, axes and great axes; club; stone and metal picks; quarterstaff; metal polearm; metal and obsidian cahulaks; chatkcha; bow; obsidian and metal two-handed swords; stone, obsidian and metal lotulises; obsidian and metal javelins; darts |
| Fire | obsidian | obsidian long sword, dagger, short sword, mace, axe, great axe and cahulaks; chatkcha; obsidian two-handed sword, lotulis and javelin |
| Water | bone, wood | bone long sword, dagger, short sword, mace, axe, great axe, polearm, gythka and cahulaks; club; quarterstaff; bow; bone two-handed sword; darts |

*In Wake of the Ravager:* the same rule, by the weapon's material: each sphere wields the sequel's
weapons of the materials above, and the sequel's club and bow are wood and its sling leather with
the mod, as here (by itself the sequel gave them no material, so an earth or water cleric was
refused them).

**Kits.**

*Elementalist.* Priests who have bargained with two of the elemental lords at
once and wield both powers. Divided worship comes slowly, and their spells lag
a level behind.

*Healer.* Water priests who walk the caravan roads and city gates, tending the dying. They pray to
the cosmos as well as to water. They keep a free hand for the work and won't fill it with a weapon.

*Crusader.* Warrior priests who carry their element's anger into battle, as
deadly with a weapon as any soldier. Their prayers are fewer for it.

Each kit's gains, costs and starting gear:
[Cleric kits](KITS.md#cleric-kits) on the Kits page.

**Starting gear.** Shield, leather chest and arm armour, a club in the
backpack (earth and water; the other spheres can't use one); with fuller starting gear, also a weapon of its sphere in hand (the
club; an air cleric an obsidian dagger, a fire cleric an obsidian mace),
leather leg armour and a missile weapon its sphere allows (air a sling, earth
and fire a chatkcha; water none).

**Dual class.** With WIS 15 and [17 in the new class's scores](#more-than-one-class), a human cleric can become a fighter, gladiator, preserver, psionicist,
ranger (if good) or thief; never a druid.

### Druid

*d8 · WIS, CHA · half-elf, halfling, human, mul, thri-kreen · true neutral · XP
for 2nd level 2,000, for 10th 125,000*

**How it plays.** A priest of the land and its element: no armour, but any non-gladiator weapon save great axes and two-handed swords, the cheapest
levels in the game, and greater access to the Sphere of the Cosmos. Druids have +2 to saves against
fire and electricity. From 7th level they can [take a beast's shape](PLAYER-GUIDE.md#shapeshift) in a fight, three times a day ([the kits differ](KITS.md#druid-kits)).

**What the mod changes.**

- AD&D's priest [spell slots](MAGIC.md#spell-slots) and THAC0, as the cleric's.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager** (to 20th alone: its 21st, at 6,000,000 XP, is past the cap; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)):
[spell slots](MAGIC.md#spell-slots) grow as a cleric's to 15th
(6 6 6 6 4 2 1, 7th-level spells from 14th) and stay there.

**Weapons and armour.** No armour or shield, but the mod's magic robes. Most weapons, by the game's
lists ([what each class may use](#what-each-class-may-use)).

**Kits.**

*Grove Warden.* Guardians of an oasis or a hidden grove, whose skin toughens like bark the longer
they keep watch. They take up only the weapons their element allows.

*Lifebinder.* Druids devoted to the life in what defilers have left behind, mending wounds as they
would mend a dying field.

*Shapeshifter.* Druids more at home in a beast's skin than in their own. They change so often that
sometimes the beast won't let go.

Each kit's gains, costs and starting gear:
[Druid kits](KITS.md#druid-kits) on the Kits page.

**Starting gear.** Club, sling.

**Dual class.** With WIS and CHA 15 and [17 in the new class's scores](#more-than-one-class), a human druid can become a fighter, gladiator, preserver,
psionicist or thief; never a cleric, nor a ranger (who must be good). A human of another class
becomes a druid only if true neutral.

### Psionicist

*d6 · CON, WIS · any race · XP for 2nd level 2,200, for 10th 400,000*

**How it plays.** The master of the mind's three disciplines, with a new power at each level (two at
odd levels and at 4th) paid for in PSP. +2 on saves against mind-affecting spells and charms. Light
armour or a robe; daggers, darts, bone and obsidian short swords, clubs, chatkchas and bows.

Every other character has one discipline and uses it as a 1st-level psionicist. Every new character
picks its powers when it is made: four of its discipline, or a psionicist as many as its level
gives, from all three; all know Mind Blank ([after DONE](#on-the-creation-screen)).

**What the mod changes.**

- Its limits on armour and weapons hold whatever its other classes. *Without
  the mod:* another class's lists were enough.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager** (to 27th alone, by the psionicist's own XP table; [its levels, THAC0, hit points and saves](#in-wake-of-the-ravager)): it still
picks a power at each level (two at odd levels and at 4th). A pick can raise a known power's number
instead, and with all 34 known every pick does ([psionics](PLAYER-GUIDE.md#psionics)).

**Weapons and armour.** Light armour, or one of the mod's
robes. Small weapons: the game's lists leave out its maces, slings and the metal short sword, which it
may use with another class whose lists allow them ([what each class may use](#what-each-class-may-use)). No shield alone; a leather one with a fighter, gladiator, ranger or
cleric class.

**Kits.**

*Mind Bender.* Masters of other minds, at ease reaching into thoughts and
bending wills. Moving the world with thought alone comes harder to them.

*Mind Warrior.* Students of the Way who turned their discipline to the body,
fighting like trained soldiers with minds as sharp as their blades. Their
training leaves a little less room for the powers of the mind.

*Kineticist.* Psionicists who move the world with their minds, throwing stone
and flame with a thought. Reaching into another mind costs them more.

Each kit's gains, costs and starting gear: [Psionicist
kits](KITS.md#psionicist-kits) on the Kits page. The powers and their costs are
in [Psionics](PLAYER-GUIDE.md#psionics).

**Starting gear.** Club, bow and arrows, leather chest armour; with fuller
starting gear, also leather arm and leg armour.

**Dual class.** With CON and WIS 15 and [17 in the new class's scores](#more-than-one-class), a human psionicist can become a cleric, druid, fighter,
gladiator, preserver, ranger or thief.

## Kits

A character takes a kit, or none, when it is made, on the creation panel's
**KIT** page. [The Kits page](KITS.md) has who may take which, and each kit's
numbers and starting gear; the class sections above, and the multiclass kits
below, say who takes each kit on Athas.

- After DONE, on the weapon window, the **Myrmidon** picks its first weapon spec as any fighter
  does and is given the polearm as its second; the **Battle Mage**, **Crusader** and **Mind
  Warrior** pick their one (a melee weapon; a thri-kreen Mind Warrior may take the chatkcha), and
  the **Swashbuckler** its weapon of choice (long sword, dagger or short sword)
  ([who picks what](WEAPON-SPECS.md#who-picks-what)). The **Elementalist** picks its second sphere on the CLERICAL SPHERE list.
- A kit belongs to its class: a human who changes class keeps it, asleep until
  the new class's level passes the old. **One kit a character:** a human with a
  kit takes no other when it changes class; one with none may take one for
  the new class.
- Some kits rule out classes a human could change to; the DUAL window and the
  kit menu leave them out
  ([which, and why](KITS.md#kits-that-rule-out-classes-and-each-other)).
- The dice log names each change a kit makes to a new character's gear.
- Which kits change spell slots, and by how much at each level: [Kits' spell
  slots](KITS.md#kits-spell-slots) on the Kits page.

### Multiclass kits

Only the race named may take these, with all its classes taken at once. "Under the
open sky" is an outdoor map, or open ground outside a city's buildings. The
roofless slave pens, the Gemfields and the serfs' trading field count as under a roof.

*Battle Dancer* (elf cleric/fighter). Elven warrior-priests who fight as they
dance, to a rhythm only they hear. A good start lifts the whole fight; a stumble
costs them dearly.

*Shadowblade* (half-elf fighter/thief). Shadowblades are half-elves who learnt
that no one notices someone who belongs nowhere.

*Military Scout* (half-elf fighter/thief). Scouts range ahead of armies and
caravans: in the open they are at home, under a roof less so.

*Wilderness Avenger* (half-elf druid/fighter). Sworn to the land, they hunt
whoever profanes it, as quiet in the wild as any ranger. No healing spells, but
their wounding spells cut deeper.

*Rescuer* (half-elf cleric/ranger). They bring the lost back from the wastes
alive: their healing runs strong, and they cover ground quickly in a fight,
with no shield to slow them.

*Ghetto Fighter* (dwarf fighter/thief). Ghetto Fighters grew up in the cities'
poorest quarters, where a dagger in each hand settles most arguments.

*Wayfinder* (dwarf fighter/thief). Wayfinders are dwarves whose focus is the
hidden road: they slip past unseen, but have little use for other people's
purses, and a party they guide acts that little bit quicker, the guide quickest
of all.

*Spellarcher* (half-elf fighter/preserver). Half-elf freedom fighters who weave a little magic into
their arrows. The bow is all they train with, and they wear no armour. Out of a fight a spell slot
weaves one of its touch spells into an arrow, and it starts with a Fine Bow and arrows of the touch
spells it picked ([spell arrows](KITS.md#spellarcher)).

*Titan Mind* (half-giant fighter/psionicist). Half-giants who turned the Way
inward, to their own great bodies; other minds remain a puzzle to them.

*Poisoner* (halfling fighter/thief). Halfling hunters of the Forest Ridge whose blades carry its
venoms.

*Spirit Caller* (halfling cleric/psionicist). Shamans of the halfling tribes,
who speak to the spirits of sky and land. Under the open sky the spirits answer
loudly; behind walls, hardly at all.

*Wasteland Seer* (thri-kreen druid/fighter/psionicist). Thri-kreen who read the wastes as
others read books. The open land lends their spells and their minds its strength; walls
dull both.

*Wild Fury* (mul druid/fighter). Muls who broke out of the fighting pits for
the wastes, and found the land's own fury waiting there. When the blood starts
to flow they call on it: some days it answers; some days it only makes them
reckless.

Each kit's gains, costs and starting gear:
[Multiclass kits](KITS.md#multiclass-kits) on the Kits page.

With kits on, the game's own party gets Cermak an Arcanist and the other three a feature of their
own, after the Wild Fury, the Wasteland Seer and the Assassin: [the game's own
party](#the-games-own-party).

## Weapon specialization and attacks

Warriors train in **weapon specs**: kinds of weapon, whatever their material
(a bone, obsidian or metal long sword is the long sword spec alike). Pick
them in a window of weapon pictures that comes up after **DONE** on the
creation screen, and again at a level up that brings another (point at one for
its name; only those it can pick are shown); EXIT leaves the rest to the mod.
A fighter specializes in one (+1 to hit, +2 damage), on to mastery at 5th level
and grand mastery at 9th; a gladiator in two, a third at 6th level and a fourth
at 9th; a ranger has expertise with the bow and one more. With a chosen weapon
spec a warrior keeps 3/2 attacks a round in melee (2 from 7th level) and shoots
faster; with any other weapon it attacks once a round until 7th level. The
Battle Mage, Crusader, Mind Warrior and Swashbuckler pick one too.

Who picks what, the twenty-two weapon specs, the attacks a round with every kind of
weapon, grand mastery's dice and the starting weapons: [Weapon
specs](WEAPON-SPECS.md).

*Without the mod:* every warrior has 3/2 attacks a round in melee (2 from 7th
level) with any weapon, and no other bonus; missile weapons shoot at the
weapon's own rate for everyone.

## Experience and levels

Experience comes from kills (an equal share for each character, split again
between a character's classes) and from deeds along the way. A foe pays the same whoever fells
it, an ally too. A member who is Out Cold, Dead or Petrified at that moment gets nothing, and their share is
lost, not passed to the others. A level up comes
by itself, with hit points, a better THAC0 and saves, spell slots, a new
preserver spell or psionic power, and any weapon spec due.

A class whose **prime requisites are all 16 or more** ([the
table](#ability-scores)) gains **10% more XP** from everything, as the manual
has it: a fighter with STR 16, a ranger with STR, DEX and WIS 16. The
character's own scores count, not what an item or a spell gives. A character
of several classes has one XP for them all, so each class with the bonus adds
10% divided by the classes: a fighter/thief with both 10%, with one 5%. A
human counts the class it follows now. The Loader adds the bonus as each
award comes (the dice log shows it: `+12 for Fighter, STR 17`), so it needs the
Loader following the game; a level that the bonus alone reaches comes with the
next award. In Wake of the Ravager too. *Without the mod:* no bonus.

Levels stop at a cap of **749,999 XP** (the most that keeps a druid from 13th and a preserver from
12th, where it would cast 6th-level spells), shared out: a character of one class
goes up while its next level needs no more; two classes share it evenly
(374,999 each), three too (249,999); and a human who changed class has the
cap less what its old classes' levels needed (the game starts the new class
at 0 XP). XP stops at the cap too ([XP stops at the cap](#xp-stops-at-the-cap)). The
highest levels:

| Class | One class | Two classes | Three classes |
|---|---|---|---|
| Fighter | 10 | 9 | 8 |
| Gladiator | 10 | – | – |
| Ranger | 10 | 9 | 8 |
| Thief | 13 | 11 | 11 |
| Preserver | 11 | 10 | 9 |
| Cleric | 11 | 9 | 9 |
| Druid | 12 | 12 | 11 |
| Psionicist | 11 | 9 | 9 |

*Without the mod:* every class stops at 9th.

Past 9th everything is the game's own, which it had all along: its XP tables
go on to 20th, and THAC0,
saves, spell slots and thief skills are worked out from the level ([hit
points](#hit-points), [THAC0](#thac0-by-level), [spell slots](MAGIC.md#spell-slots)). A
gladiator's armour optimizing goes on (AC 2 better at 10th). A preserver still
picks a spell on CHOOSE A SPELL at each level, offered from spell level (class
level + 1) / 2 down but no higher than 5th; a psionicist picks a power (two at
odd levels and 4th). Spell damage that grows with the caster's level stops at level
10. The level up is the game's usual one, and View Character stops showing the
next level's XP at the cap.

AD&D's tables:

| To reach level | Fighter | Gladiator, ranger | Thief | Preserver | Cleric | Druid | Psionicist |
|---|---|---|---|---|---|---|---|
| 2 | 2,000 | 2,250 | 1,250 | 2,500 | 1,500 | 2,000 | 2,200 |
| 3 | 4,000 | 4,500 | 2,500 | 5,000 | 3,000 | 4,000 | 4,400 |
| 4 | 8,000 | 9,000 | 5,000 | 10,000 | 6,000 | 7,500 | 8,800 |
| 5 | 16,000 | 18,000 | 10,000 | 20,000 | 13,000 | 12,500 | 16,500 |
| 6 | 32,000 | 36,000 | 20,000 | 40,000 | 27,500 | 20,000 | 30,000 |
| 7 | 64,000 | 75,000 | 40,000 | 60,000 | 55,000 | 35,000 | 55,000 |
| 8 | 125,000 | 150,000 | 70,000 | 90,000 | 110,000 | 60,000 | 100,000 |
| 9 | 250,000 | 300,000 | 110,000 | 135,000 | 225,000 | 90,000 | 200,000 |
| 10 | 500,000 | 600,000 | 160,000 | 250,000 | 450,000 | 125,000 | 400,000 |
| 11 | 750,000 | 900,000 | 220,000 | 375,000 | 675,000 | 200,000 | 600,000 |
| 12 | 1,000,000 | 1,200,000 | 440,000 | 750,000 | 900,000 | 300,000 | 800,000 |
| 13 | 1,250,000 | 1,500,000 | 660,000 | 1,125,000 | 1,125,000 | 750,000 | 1,000,000 |

A new character starts with the XP of the level it starts at. *Without the mod:* a gladiator needs
what a fighter does, a ranger 2,200 for 2nd level and a thief 1,200.

### XP stops at the cap

A character's XP stops at its share of the cap: once it gets there, nothing
more counts. The Loader holds it there as each award comes, and the dice log
says what wasn't counted (`Jenna's XP held at the cap: 749,999 (30 not
counted)`); View Character shows the XP held. So no XP is banked past the top: a character at its share is at its
highest level, and the XP between that level's need and the share brings no
level. *Without the mod* (or the game played without the Loader following it):
XP counts on to the game's own limit, 2,000,000,000, and no level comes of it.

What is left over at the highest level (the XP between that level's need and the share), with one,
two or three classes:

| Class | One class | Two classes | Three classes |
|---|---|---|---|
| Fighter | 249,999 | 124,999 | 124,999 |
| Gladiator | 149,999 | – | – |
| Ranger | 149,999 | 74,999 | 99,999 |
| Thief | 89,999 | 154,999 | 29,999 |
| Preserver | 374,999 | 124,999 | 114,999 |
| Cleric | 74,999 | 149,999 | 24,999 |
| Druid | 449,999 | 74,999 | 49,999 |
| Psionicist | 149,999 | 174,999 | 49,999 |

The share is also, for a human, the room a new class has: dual-classing starts the new class at 0 XP,
and it may rise only as far as the cap less the XP the old class's level needed
([AD&D's tables](#experience-and-levels), above). A fighter who changes at 9th (250,000) has 499,999,
enough for a 10th-level cleric (450,000); one who changes at 10th (500,000) has 249,999, enough for a
9th. A human who changes class twice has the cap less both old levels' XP.

*Without the mod:* all XP past 9th's need is left over, and a human who changes class loses it.

### In Wake of the Ravager

Started from the Loader, the sequel has a cap of its own: **5,625,000 XP**, shared
out the same way (one class all of it, two 2,812,500 each, three 1,875,000 each, a
human the cap less what its old classes' levels needed). It replaces the game's
stop at 15th, and levels go on past the sequel's XP table (20th) by AD&D's
tables, up to 30th, as far as the share allows. Most characters of three classes
reach 15th; one or two classes go higher:

| Class | One class | Two classes | Three classes | XP for 20th | XP for 21st | Then a level | XP for 30th |
|---|---|---|---|---|---|---|---|
| Cleric | 30 | 20 | 16 | 2,700,000 | 2,925,000 | +225,000 | 4,950,000 |
| Druid | 20 | 14 | 14 | 5,500,000 | 6,000,000 | +500,000 | 10,500,000 |
| Fighter | 30 | 19 | 15 | 3,000,000 | 3,250,000 | +250,000 | 5,500,000 |
| Gladiator | 26 | – | – | 3,600,000 | 3,900,000 | +300,000 | 6,600,000 |
| Preserver | 25 | 17 | 15 | 3,750,000 | 4,125,000 | +375,000 | 7,500,000 |
| Psionicist | 27 | 19 | 16 | 3,000,000 | 3,300,000 | see below | 7,000,000 |
| Ranger | 26 | 17 | 14 | 3,600,000 | 3,900,000 | +300,000 | 6,600,000 |
| Thief | 28 | 22 | 18 | 2,200,000 | 2,500,000 | see below | 6,200,000 |

A psionicist needs 3,300,000, 3,600,000, 4,000,000, 4,400,000, 4,800,000,
5,200,000, 5,600,000, 6,000,000, 6,500,000 and 7,000,000 for 21st to 30th, and a
thief, by Dragon Kings, 2,500,000, 2,800,000, 3,150,000, 3,500,000, 3,900,000,
4,300,000, 4,750,000, 5,200,000, 5,700,000 and 6,200,000. A
druid's 21st is a hierophant's count on top of 20th (6,000,000), past the cap.

**XP stops at the cap there**: unlike Shattered Lands, nothing is left over. At
each level up (each award) a character's XP is held at its share, so a fighter
alone stays at 5,625,000 and a fighter/preserver/thief at 1,875,000; a human's
share is the cap less what its old classes' levels needed. (The game also holds
XP to three levels ahead of each class, so one award raises a class four levels at
most: a fighter at 20th with 5,600,000 XP goes to 24th and keeps 4,000,000, and the
next award takes it on. Past 27th only the share holds it.) A new character starts at 7th level, or with several
classes at 6th or 7th in each, far below any share. XP a character banked past Shattered Lands' cap in an older save stays
behind when the party goes across: it arrives with its Shattered Lands share at
most.

What the higher levels bring there:

- **Saving throws** are the Player's Handbook's, by class group and level, as
  in Shattered Lands ([the table](PLAYER-GUIDE.md#saving-throws)).
  *Without the mod:* the same bugs as Shattered Lands', a warrior at 11/11/11/13/11
  from 10th level, a psionicist saving as a thief.
- **A thief rolls a d6 for hit points up to 10th level** (then +2 a level); a
  psionicist rolls to 9th. *Without the mod:* the game counts both to 9th.
- **Thief skills** go on to 17th ([the table](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets)),
  the same past it. A ranger's hide in shadows and move silently follow them.
- **Spell slots** go on to 20th by the Player's Handbook's tables, then to 30th
  by AD&D's high-level tables, with Dragon Kings' 10th-level wizard and 8th- to
  10th-level cleric slots from 20th: [the table](MAGIC.md#spell-slots), and the
  spells ([the highest levels](MAGIC.md#spell-lists)). A preserver's level up offers
  10th-level spells from 20th (never Rift, the monsters'). *Without the mod:* from 20th
  the window opened on that 10th-level page, with no slots to cast them.
- **A thief past 20th** casts illusions, Dragon Kings' rogues' spells: [Magic: spell
  slots](MAGIC.md#spell-slots); a Shinobi has more ([Kits](KITS.md#shinobi)).
- **Hit points** past 20th keep the fixed gains (warriors +3, priests,
  psionicists and thieves +2, preservers +1), and the saves stay at their last
  row. **THAC0** stops at AD&D's best (High Level Campaigns): a warrior's 1
  (reached at 20th), a priest's 8, a thief's or psionicist's 11, a preserver's 14
  ([the table](#thac0-by-level)).
- **Psionic powers**: a psionicist still picks one a level (two at odd levels and at 4th).
  A pick can raise a known power's number instead, and with all 34 known every pick does.
- **View Character** shows no next level at the cap, and for a character of two
  or three classes it names the class the next XP is for (`(2,000,000 F)`).
- **The level up's message** says "21st", "22nd", "23rd" past 20th. *Without
  the mod:* the game's message ends every level past 3rd in "th".

### Hit points

| Class | Hit die | At 10th level | Past 10th |
|---|---|---|---|
| Fighter, gladiator, ranger | d10 | +3 | +3 |
| Cleric, druid | d8 | +2 | +2 |
| Psionicist | d6 | +2 | +2 |
| Thief | d6 | d6 | +2 |
| Preserver | d4 | d4 | +1 |

*In Wake of the Ravager:* the same, and past 20th the same gains a level.

- **Every hit die is rolled twice and the better kept,** at creation (one die
  for every starting level) and at every level up (the switch *Hit dice: the better of two*, on
  by default). It is not AD&D's rule, but it softens a bad roll: a d10 gives 7.15 on average
  instead of 5.5, a d4 3.1 instead of 2.5. CON's least, a half-giant's double and a multiclass
  share come after (`Cilla's 3rd Ranger level: hit points d10 = 2 and 7, the better 7`).
  *Without the mod:* one roll.
- **The hit points are as rolled:** clicking them on the creation screen does
  nothing. Changing CON there adds or takes off its bonus for every level.
  *Without the mod:* a click sets them anywhere the dice could have, and a
  higher CON adds nothing unless they are below the new least.
- Half-giants roll double. A roll counts at least 2 with CON 20, 3 with CON
  21-22 and 4 with CON 23 or more.
- CON 20 or more gives a party member hit points back by themselves, one an
  hour at CON 20, 50 minutes at 21, 40 at 22, 30 at 23, 20 at 24 and 10 at
  25 ([CON as in AD&D](FEATURES.md#con-as-in-add)); minutes short of the next
  one count towards it later (`Gerakis regenerates 1 HP (CON 22), now 12/54
  HP`). *Without the mod:* one every 5 minutes at any of them.
- Two [kits](#kits) change the die: a **Battle Mage** rolls a d6, an **Arcanist** a d3.
- **CON's bonus** comes with every level: for a fighter, gladiator or ranger
  +1 at CON 15, +2 at 16, +3 at 17, +4 at 18, +5 at 19-20, +6 at 21-23 and +7 at
  24-25 (−1 at 4-6); for anyone else at most +2.
- **A character of several classes** adds CON's bonus to every die (the
  fighter's bonus on every die if one of its classes is a warrior), and the
  total is divided by the number of classes, as *Demihuman Deities* (TSR, 1998) sets out AD&D's
  rule (`Gerrard's 4th Fighter level: hit points d10 = 8, +3 CON 17, into the total shared by 2
  classes`). A human who changed class isn't affected. *Without the mod:* the dice are
  added and the total divided, and CON's bonus counts once a level of the
  highest class.
- At 0 hit points a character is Out Cold; at −10, dead.

### THAC0 by level

AD&D's tables; a character of several classes uses its best. The creation
screen shows it with STR and DEX counted, right of the hit points
(`THAC0: M18 R19`: melee with STR's to-hit adjustment, ranged with DEX's
missile adjustment), so a click on either shows what it does; the inventory
screen's THAC0 counts the weapon in hand too.

| Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Fighter, gladiator, ranger | 20 | 19 | 18 | 17 | 16 | 15 | 14 | 13 | 12 | 11 | 10 | 9 | 8 |
| Cleric, druid | 20 | 20 | 20 | 18 | 18 | 18 | 16 | 16 | 16 | 14 | 14 | 14 | 12 |
| Thief | 20 | 20 | 19 | 19 | 18 | 18 | 17 | 17 | 16 | 16 | 15 | 15 | 14 |
| Psionicist | 20 | 20 | 19 | 19 | 18 | 18 | 17 | 17 | 16 | 16 | 15 | 15 | 14 |
| Preserver | 20 | 20 | 20 | 19 | 19 | 19 | 18 | 18 | 18 | 17 | 17 | 17 | 16 |

In Wake of the Ravager, where levels go past 20th, THAC0 goes on the same way
up to each class's best and stays there:

| Level | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21-30 |
|---|---|---|---|---|---|---|---|---|
| Fighter, gladiator, ranger | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 1 |
| Cleric, druid | 12 | 12 | 10 | 10 | 10 | 8 | 8 | 8 |
| Thief, psionicist | 14 | 13 | 13 | 12 | 12 | 11 | 11 | 11 |
| Preserver | 16 | 16 | 15 | 15 | 15 | 14 | 14 | 14 |

*Without the mod (the sequel past 20th):* THAC0 went on falling, a fighter's
to −9 at 30th.

*Without the mod:* clerics and druids improve by about 2/3 a level (19 at
3rd, 17 at 6th, 15 at 9th); the rest are as above.
