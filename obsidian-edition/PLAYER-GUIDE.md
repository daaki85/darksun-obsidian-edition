# Obsidian Edition: the player's guide

How **Dark Sun: Shattered Lands** plays with the Obsidian Edition mod: making
a party, the classes and kits, fighting, magic, psionics, equipment and
levels, with the tables you need.

It is **spoiler-free**: no places, people or quests past the opening arena but
those the Loader's Options tab names (the slave pens, Kalzith, Semyon, Dinos's
cooked vulture, Scar and the champions' bout, in the labels of [the Options tab](README.md#the-options-tab-at-a-glance)),
and no word of where any item is found (the mod's new items are listed by what
they are).

Everything here is the mod with its **default options**, which is how the
Loader starts. Most of the rule changes are always on; a few, and the new content, have a switch on
the Loader's **Options** tab: [the Options tab at a glance](README.md#the-options-tab-at-a-glance), in the
README, gives each switch's default and when it takes effect, and lists the changes that are always on.
Where it helps to know what the mod changes, a **Without the mod** note says what the game does
without it.

**Wake of the Ravager**, started from the Loader, plays by the same rules: every table here holds
there too, unless an *In Wake of the Ravager* line under it says what differs (most often the levels
past Shattered Lands' cap: [the higher levels](#in-wake-of-the-ravager)). What the sequel hasn't
got yet is on [the Wake of the Ravager page](RAVAGER.md#not-in-the-sequel-yet).
This guide holds the rules in full. The [features page](FEATURES.md) is the catalogue: each
change in a few lines, its switch, and a link here; the [Kits](KITS.md) page has each kit's numbers,
and the [Weapon specs](WEAPON-SPECS.md) page weapon specialization's.

## Contents

- [Getting started](#getting-started)
- [Playing](#playing)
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
  - [Hit points](#hit-points)
  - [THAC0 by level](#thac0-by-level)
- [Fighting](#fighting)
  - [Initiative](#initiative)
  - [Moving in a fight](#moving-in-a-fight)
  - [Hitting](#hitting)
  - [Two weapons](#two-weapons)
  - [From behind, and backstabs](#from-behind-and-backstabs)
  - [The chance shown before the swing](#the-chance-shown-before-the-swing)
  - [Hiding in shadows](#hiding-in-shadows)
  - [Saving throws](#saving-throws)
  - [Monsters](#monsters)
- [Thieves' skills and picking pockets](#thieves-skills-and-picking-pockets)
- [Magic](#magic)
  - [Spell slots](#spell-slots)
  - [Learning preserver spells](#learning-preserver-spells)
  - [How spells work](#how-spells-work)
  - [Spells and psionics as the manual describes them](#spells-and-psionics-as-the-manual-describes-them)
  - [Spell lists](#spell-lists)
  - [Status effects](#status-effects)
  - [Resting](#resting)
- [Psionics](#psionics)
- [Equipment](#equipment)
  - [Size](#size), [Cahulaks](#cahulaks), [Stinkpots](#stinkpots), [Polearm reach](#polearm-reach)
  - [Magic weapons by class](#magic-weapons-by-class)
  - [Armour](#armour), [Protection](#protection), [Acid](#acid)
  - [New items](#new-items)
- [Quality of life](#quality-of-life)
  - [The combat log on the map](#the-combat-log-on-the-map), [looking at a
    monster](#looking-at-a-monster), [names over figures](#names-over-figures)
  - [Choosing an enemy: Tab and Enter](#choosing-an-enemy-tab-and-enter), [Alt](#showing-what-can-be-used-alt),
    [the map, the view and the pointer](#the-map-the-view-and-the-pointer), [keys on the
    screens](#keys-on-the-screens-t-s-m-u-and-i), [shops](#shops)
  - [What the screens show](#what-the-screens-show), [saving and loading](#saving-and-loading)
  - [Day and night](#day-and-night), [game speed](#game-speed), [how the party looks](#how-the-party-looks),
    [no manual check](#no-manual-check)
- [Worth knowing](#worth-knowing)
- [Glossary](#glossary)

## Getting started

Installing and starting the game, and carrying on a saved game, are in the
[README](README.md#running-it-windows); before the first fight, skim [Worth knowing](#worth-knowing).

## Playing

The pointer has three modes, changed with a right-click: **Walk**, **Attack**
and **Look**; a left-click acts. Look at someone to **Talk**, at a thing to
**Use** or **Pick Up** it, and at a monster in a fight to see its hit points,
AC and defences. Resting at a fire ring fills PSP and spell slots; the party's priests and
psionicists first cure the party with the spells and powers they have left, and each member
heals 3 hit points plus CON's bonus a night, not all of them ([resting](#resting)).
What the mod adds to the game's screens and controls is under [Quality of
life](#quality-of-life).

## Making a party

On the main menu choose **CREATE CHARACTERS**, right-click an empty slot and
choose **NEW**, then set race, classes, sphere and alignment, roll, and press
**DONE**. [Choosing a kit](KITS.md#choosing-a-kit) walks through the panel,
the mod's **KIT** page among it (the **KITS** button). After DONE a preserver picks its spells, every
character its psionic powers ([after DONE](#on-the-creation-screen)), and a warrior (and a
Swashbuckler, Battle Mage, Crusader or Mind Warrior) its weapon specs
([weapon specialization](#weapon-specialization-and-attacks)), in that order, one window at a time. A party has one to four characters, all good or neutral.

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
  that raises a score to its minimum raises the most with it. *Without the
  mod:* a click raises any score to its most.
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
  [initiative](#initiative), thief skills, the
  [two-weapon penalty](#two-weapons), and dodging fire, cold and electricity
  ([saving throws](#saving-throws)).
- **CON:** hit points, saves against paralysis, poison and death; at 20 or
  more, a hit point comes back now and then.
- **INT:** for preservers, the chance to learn a spell from a scroll and how
  many spells of each level they can know
  ([learning spells](#learning-preserver-spells)).
- **WIS:** priests' bonus spell slots, and saves against mind-affecting magic.
- **CHA:** how some people take to the party, and the **party leader's** CHA
  lowers what shops ask:

  | Leader's CHA | 17 or less | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
  |---|---|---|---|---|---|---|---|---|---|
  | Shops ask | full price | 5% less | 10% less | 15% less | 20% less | 25% less | 30% less | 35% less | 40% less |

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
| Dwarf | +1 | −1 | +2 | | | −2 | better poison saves (+1 per 3.5 CON); sees in the dark (no −2 to shoot at night) |
| Elf | | +2 | −2 | +1 | −1 | | +1 to hit with a bow, long sword or short sword; sees in the dark (no −2 to shoot at night) |
| Half-elf | | +1 | −1 | | | | sees in the dark (no −2 to shoot at night) |
| Half-giant | +4 | −5 | +2 | −5 | −3 | −3 | double hit dice; can wield a two-handed weapon in one hand; large (below) |
| Halfling | −2 | +2 | −1 | | +2 | −1 | better poison saves (+1 per 3.5 CON); +1 to hit with a sling or staff sling (the game [never gave it](GAME-BUGS.md#sides-and-blows)) |
| Mul | +2 | | +1 | −1 | | −2 | |
| Thri-kreen | | +2 | | −1 | +1 | −2 | base AC 5; moves 15; four claws and a bite a round, the bite paralysing from 5th level (below); dodges missiles 60% from 7th level; immune to Hold Person and Charm Person |

*In Wake of the Ravager:* the same. The sequel's table of score adjustments is Shattered Lands' byte for
byte, and the rules in the notes hold there too: an elf's +1 (the sequel's Bloodletter counts as a long sword), a
half-giant's two-handed weapon in one hand and its size, a halfling's sling, a human's dual class, a thri-kreen's
edged claws and bite and its chatkcha; poison saves, hit dice, AC and moves are the game's own in both.

**A half-giant** is large: weapons roll their larger dice against it, Hold and Charm Person fail on
it, and cahulaks can't tangle it ([size](#size)).

**A thri-kreen** has four claws (1d4) and a bite (1d4+1) a round, that cut (edged, not crushing);
with weapons in hand, the weapons take the claws' place, and the bite stays. From 5th level (its
highest class's) a bite that hits paralyses for 2d8 rounds unless the target saves (paralysis,
poison and death). It throws a chatkcha once more a round, and wears no armour (but the
[Chitinward](ITEMS.md#the-chitinward), made for it), cloaks, belts, boots or rings.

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
or chaotic good). The others may be any good or neutral alignment.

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
- **The starting age** is rolled on the creation screen with each roll of the
  die and each choice of race, sex or class, and kept at DONE; the game's own
  party, or a character made before ages, gets its roll the first time the
  Loader sees it (the dice log says so: `Cermak is 22 (a human: 15 + 1d8 = [7]);
  middle-aged at 40.`).
- **A year passes each 365 days** of the game's own clock, from the start of
  the game (`A year has passed: Cermak is 23.`): a party that rests 5000 times
  is only 5 to 9 years older. The years counted are kept in the save, so a
  loaded game shows the ages as they were, and none is counted twice or missed
  (one that passes in the arena counts as the party leaves it).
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
| druid/preserver | A druid's spells; a preserver's spells. | No armour or shield; any weapon but a great axe. | half-elf |
| druid/psionicist | A druid's spells; a psionicist's powers. | No armour or shield; a psionicist's weapons. | half-elf, halfling, mul, thri-kreen |
| druid/thief | A druid's spells; a thief's skills and backstab. | No armour or shield; any non-gladiator weapon. | half-elf, halfling, mul |
| fighter/preserver | A fighter's THAC0 and weapon spec; a preserver's spells. | Any armour and shield; any non-gladiator weapon. No spells in armour. | elf, half-elf |
| fighter/psionicist | A fighter's THAC0 and weapon spec; a psionicist's powers. | Light armour only; a leather shield; a psionicist's weapons. | dwarf, elf, half-elf, half-giant, halfling, mul, thri-kreen |
| fighter/thief | A fighter's THAC0 and weapon spec; a thief's skills and backstab. | Any armour; leather shields only; any non-gladiator weapon. No thief skills or backstab in armour heavier than light. | dwarf, elf, half-elf, halfling, mul |
| preserver/psionicist | A preserver's spells; a psionicist's powers. | Light armour only; no shield; a psionicist's weapons. No spells in armour. | elf, half-elf |
| preserver/ranger | A preserver's spells; a ranger's bow, two weapons and hiding outdoors. | Any armour and shield; any non-gladiator weapon. No spells in armour. | elf, half-elf |
| preserver/thief | A preserver's spells; a thief's skills and backstab. | Light armour only; no shield; any non-gladiator weapon. No spells in armour. | elf, half-elf |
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

The new class starts at 1st level. The old class stops rising, and what it
gives (its hit points, THAC0, saves, weapon specs and kit) **sleeps until the
new class's level passes the old one's**; then both count. A human keeps its kit and takes no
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
- **AGE** under it ([ages](#ages)), and **SUM** under CHR ([ability scores](#ability-scores)).
- **STORE** and **RECALL** under the hit points. STORE keeps the whole roll on screen: the scores,
  the die's total, hit points, PSP and age. RECALL brings it back however many times the die has been
  rolled since.
- **KITS** at the end of the disciplines' or spheres' panel ([choosing a kit](KITS.md#choosing-a-kit)).
- The small figure at the top wears the outfit of the class (or classes) picked, and the full-length
  picture at the top left is that class's painting ([how the party looks](#how-the-party-looks)).

![The creation screen with STORE and RECALL under the hit points and PSP, a stored roll recalled: SUM:94/94, 33/33 hit points with THAC0: M18 R17 beside them, 24/24 PSP under them with AGE: 17 beside it; KITS below the psionic disciplines, the full-length picture at the top left the fighter's painting, and the small figure at the top in the fighter's outfit](docs/creation-store-recall.png)

A new character starts with **nothing chosen**: no class, no psionic discipline, no sphere and no
kit is marked when the screen opens or the race changes, so nothing is picked for you. The die rolls
all six scores with no class picked (the least of each score is 3 then). **DONE** does nothing until
a class, a discipline and, for a cleric, druid or ranger, a sphere are chosen.

**After DONE** come up to three windows, one at a time; each goes once its picks are made, so only
one shows over the creation screen. *Without the mod:* a closed window's picture stayed on the
screen, and the next was drawn over it.

1. **A preserver's first spells**, on the game's **CHOOSE A SPELL** window: two 1st-level spells at
   1st level, four at 2nd, four 1st-level and two 2nd-level at 3rd. A multiclass preserver picks
   too, and a [Scholar](KITS.md#preserver-kits) one more each level. A human who becomes a preserver
   picks its first two the same way. *Without the mod:* the game handed out Grease and Magic Missile
   (and more at higher starting levels).
2. **Psionic powers**, on the game's **PICK A PSIONIC POWER** window: anyone not a psionicist picks
   **four** of its chosen discipline's; a psionicist as many as the game gives for its starting level
   (4 at 1st, 5 at 2nd, 10 at 3rd), from all three. Everyone still knows **Mind Blank**. **EDIT** on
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
says so ([its lines](DICE-LOG.md#everything-else)).

| Character | Weapon specialization | Class restrictions | With kits |
|---|---|---|---|
| **Gerakis**, half-giant gladiator | specializes in the long sword and the gythka; with half-giants' two-handed weapons on, his club is a bone gythka, a two-handed weapon beside his long sword, the gythka in his right hand (the weapon hand) and the sword in his left | | **Wild Fighting**, as a [Wild Fury](KITS.md#multiclass-kits) has it, as each fight starts |
| **K'ratchek**, thri-kreen fighter, druid and psionicist | specializes in the chatkcha, her only weapon | | casts and uses psionics as a [Wasteland Seer](KITS.md#multiclass-kits) does (druid spells 2 levels higher under the open sky, 1 lower under a roof; psionic powers 2 PSP less under the open sky, 1 more under a roof); her chatkcha's one throw more a round is every thri-kreen's (specialized, 3 a round, 4 from 7th level; [attacks a round](WEAPON-SPECS.md#attacks-a-round)), not hers alone |
| **Cermak**, human preserver, once a gladiator | specializes in the long sword and the axe, which count once his gladiator levels do again (when his preserver level passes them) | | an **Arcanist**, the kit of his preserver class: his preserver spells cast a level higher |
| **Cilla**, elf preserver, druid and thief | | no leather armour (a druid wears none), and she knows the **Armor** spell in its place | an **Elven Shadow-walker** (her own feature): her [hiding in shadows](#hiding-in-shadows) is never halved in daylight |

The features are their own, not kits', and show where kits do. Cermak keeps his gear and hit points
(the Arcanist's d3 counts from his next level). With fuller starting gear Gerakis gets a sling and
leather chest and leg armour, the others nothing more. Cermak and Cilla keep the game's starting
spells, and the whole party keeps the game's psionic powers. Cilla is drawn as the elf she is ([how
the party looks](#how-the-party-looks)).

![The USE screen in the arena: Cilla's 1st-level mage spells, the first named ARMOR in the bar below, WIZ 2/2, and the party's small figures in their outfits on the left](docs/default-party-armor.png)

![Gerakis's inventory in the game: a Gythka in his right hand and a Long Sword in his left, 1.5 attacks a round with the gythka and one with the sword in the off hand; his full-length painting and the party column's small figures in their class outfits](docs/default-party-gerakis.png)

## The classes

| Class | Hit die | Prime requisites | Races | Armour | Weapons | Kits |
|---|---|---|---|---|---|---|
| [Fighter](#fighter) | d10 | STR | all | any | any | Myrmidon, Sentinel, Ravager |
| [Gladiator](#gladiator) | d10 | STR | all | any | any | Arena Champion, Twin-blade, Brute |
| [Ranger](#ranger) | d10 | STR, DEX, WIS | not dwarf, mul | any (two weapons without penalty in light only) | any | Stalker, Justifier, Seeker |
| [Thief](#thief) | d6 | DEX | not half-giant, thri-kreen | light (with another class: heavier, without thief skills) | any | Swashbuckler, Assassin, Shinobi |
| [Preserver](#preserver) | d4 | INT | elf, half-elf, human | none | daggers, quarterstaffs, slings and staff slings | Scholar, Battle Mage, Arcanist |
| [Cleric](#cleric) | d8 | WIS | all | any | its sphere's | Elementalist, Healer, Crusader |
| [Druid](#druid) | d8 | WIS, CHA | half-elf, halfling, human, mul, thri-kreen | none | any but great axes | Grove Warden, Lifebinder, Wanderer |
| [Psionicist](#psionicist) | d6 | CON, WIS | all | light | small weapons | Mind Bender, Mind Warrior, Kineticist |

The [THAC0](#thac0-by-level) and [experience](#experience-and-levels) tables
cover every class; [new items](#new-items) lists what the mod adds to find, and
[magic weapons by class](#magic-weapons-by-class) which of them each class can wield.

**In Wake of the Ravager** the classes go on past Shattered Lands' levels: its XP cap, 5,625,000
shared by a character's classes, takes a single class up to 30th ([the highest levels, class by
class](#in-wake-of-the-ravager)). Each class's section says what it gains there; in short:

| Class | THAC0 at best | Hit points a level past 10th | What goes on growing |
|---|---|---|---|
| [Fighter](#fighter) | 1 (20th) | +3 | a second weapon spec at 13th, mastery at 17th, grand mastery at 21st; attacks a round a step up from 13th |
| [Gladiator](#gladiator) | 1 (20th) | +3 | a weapon spec more at 13th, 17th, 21st and 25th; armour AC 1 better every 5 levels (5 at 25th); attacks from 13th |
| [Ranger](#ranger) | 1 (20th) | +3 | priest slots to 3 3 3 at 16th; hiding and moving silently to 17th; attacks from 13th |
| [Thief](#thief) | 11 (19th) | +2 (a d6 to 10th) | thief skills to 17th; backstab ×5 from 13th |
| [Preserver](#preserver) | 14 (19th) | +1 | spell slots to 30th, spells of 6th to 9th level |
| [Cleric](#cleric) | 8 (19th) | +2 | spell slots to 30th, 7th-level spells from 14th |
| [Druid](#druid) | 8 (19th) | +2 | spell slots to 15th, then the same |
| [Psionicist](#psionicist) | 11 (19th) | +2 | a power a level (two at odd levels); with all 34, a known power's number |

Every class's saves go on to their table's last row ([saving throws](#saving-throws)), and its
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

The game's own lists still need only one of a character's classes; on top of
them, the mod's limits below apply to every class, the strictest winning:

| Class | Armour and helms | Shields | Weapons |
|---|---|---|---|
| Psionicist, whatever its other classes | light only (leather, hide, silk) | none alone; leather with a fighter, gladiator, ranger or cleric class | daggers, bone and obsidian short swords, clubs, chatkchas, bows; with another class, also the maces, metal short sword and slings its lists allow |
| Thief | light only; with a warrior or cleric class, as that class allows, but no thief skills in heavier armour | leather ones only; with another class, only if that class is fighter, gladiator, ranger or cleric | as its classes allow |
| Preserver, one class | none | none | as the game's lists allow: a preserver's |
| Druid | none | none | as the game's lists allow: any but great axes |
| Cleric | any | any | air: missile and thrown weapons, daggers, cahulaks; earth: stone, obsidian, metal, wood; fire: obsidian; water: bone, wood |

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
  skills.
- A ranger may always use a bow (a Seeker only where its sphere allows one).
- A human who changed class is held by its new class (but for the warrior's
  or cleric's armour above), and may use the weapon specs it specialized in
  once its old class wakes (in both games).
- A thief of any kind holds only leather shields, as in the game too:
  the game's own lists leave thieves out of the wooden shield, and the mod's
  metal one.
- A new character starts without the weapons, armour and shields its classes
  can't use: the Loader leaves them behind and says so in the dice log
  (`Yilballa's Chest Armor is left behind: their classes can't use it`), and
  one left without a weapon gets one with fuller starting gear.

*Without the mod:* an item was allowed if **any** of the character's classes
allowed it, and a preserver with another class cast in armour.

Which magic weapons that leaves each class: [magic weapons by class](#magic-weapons-by-class).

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
- [Two weapons](#two-weapons) cost to-hit, and the off hand attacks once a
  round.

**In Wake of the Ravager.** Up to 30th alone (19th with two classes, 15th with three):
5,500,000 XP for 30th. THAC0 reaches 1 at 20th; +3 hit points a level; the warriors' saves
reach their best, 3/5/4/4/6, at 17th. A **second weapon spec** at 13th, specialized at once,
mastery at 17th and grand mastery at 21st (a Myrmidon's third), and from 13th every
[attack rate](WEAPON-SPECS.md#attacks-a-round) is a step higher (5/2 with a chosen weapon spec in
melee, 7/2 for a grand master). [Weapon specs past 13th](WEAPON-SPECS.md#past-13th-level).

**Weapons and armour.** Everything. A fighter with other classes is held to
theirs ([what each class may use](#what-each-class-may-use)).

**Kits.**

*Myrmidon.* Drilled in a sorcerer-king's legions, where a soldier who falls out of step is left for
the kanks. They master the polearm and a weapon of their own, but years of orders leave them waiting
for commands and their minds open to any voice that commands.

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

**Dual class.** With STR 15, a human fighter can become a cleric, druid, preserver, psionicist or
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

**In Wake of the Ravager.** Up to 26th, still a single class: 5,400,000 XP for 26th. THAC0 1 at 20th; +3 hit points a
level; the warriors' saves at their best from 17th. A **weapon spec more** at 13th, 17th, 21st
and 25th (eight in all), and the attack rates a step higher from 13th
([past 13th](WEAPON-SPECS.md#past-13th-level)). The armour optimizing goes on, 1 better every 5
gladiator levels: AC 3 better at 15th, 4 at 20th, 5 at 25th.

**Weapons and armour.** Everything.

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

**Dual class.** With STR 15, a human gladiator can become a cleric, druid, preserver, psionicist or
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
- [Hiding in shadows](#hiding-in-shadows) in a fight with a thief's numbers for
  its level, halved indoors (day or night); a successful hide and move silently makes its next
  attack from behind.
- Priest spells of its sphere from 8th level, cast as a priest of its level
  less 7 for damage and duration too (1 slot at 8th, 2 at 9th, 2 and 1 at
  10th). The cures it has left are cast on the party at a
  [rest](#resting), as a cleric's and a druid's are. *Without the mod:* cast
  at its full level, and none at a rest.
- AD&D's experience table (2,250 for 2nd level; *without the mod:* 2,200).
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager.** Up to 26th alone (17th with two classes, 14th with three):
5,400,000 XP for 26th. THAC0 1 at 20th; +3 hit points a level; the warriors' saves at their best
from 17th. **Priest slots** go on by AD&D's table, to 3 3 3 from 16th, cast at its level less 7, no
higher than 9th ([spell slots](#spell-slots)). Hiding in shadows and moving silently follow the thief's table
to 17th, and the attack rates are a step higher from 13th.

**Weapons and armour.** Everything; any multiclass ranger keeps the bow
whatever its other classes allow (a Seeker: its sphere's weapons).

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

**Dual class.** With STR, DEX and WIS 15, a human ranger can become a cleric, preserver, psionicist
or thief (a druid must be neutral, a ranger good). A human of another class with STR, DEX and WIS 17
and a good alignment can become a ranger.

### Thief

*d6 · DEX · not half-giant or thri-kreen · XP for 2nd level 1,250, for 10th
160,000*

**How it plays.** Thieves are able to pick locks, disarm traps and pick pockets; in combat, thieves
will attempt to remain unnoticed to backstab their enemies. Any non-gladiator weapon; light armour only (leather,
hide or silk) and leather shields.

**What the mod changes.**

- [Thief skills](#thieves-skills-and-picking-pockets) from AD&D's table with
  Dark Sun's race and DEX adjustments, none above 95. *Without the mod:* the game's own,
  much higher, with penalties for what is held.
- [Hiding in shadows](#hiding-in-shadows) in a fight to backstab, halved in
  daylight. *Without the mod:* backstabs only when the target faces someone
  else. A backstab multiplies the weapon's dice more as the thief rises
  ([backstabs](#from-behind-and-backstabs)).
- **Picking pockets** with a thief's Pick Pockets button, from anyone in sight.
- A worn cloak, boots and belt help hiding, moving silently, picking pockets
  and opening locks.
- AD&D's experience table (1,250 for 2nd level; *without the mod:* 1,200).
- A d6 at 10th too; hit dice rolled twice; levels up to the
  [XP cap](#experience-and-levels).

**In Wake of the Ravager.** Up to 30th alone (22nd with two classes, 18th with three):
4,400,000 XP for 30th. A d6 for hit points to 10th, then +2 a level. THAC0 11 from 19th; the
thieves' saves at their best, 8/4/7/11/5, from 21st. The [skills](#thieves-skills-and-picking-pockets)
go on to 17th (open locks and find/remove traps 99 at 17th, hide in shadows from 15th), the
same past it; a backstab
multiplies the weapon's dice ×5 from 13th (an Assassin's ×6).

**Weapons and armour.** Any non-gladiator weapon, but only one no heavier than a long sword
backstabs (see [Equipment](#equipment)); light armour only (leather, hide,
silk), and of shields only leather ones (the game's own rule), with another
class only if that class allows shields. A thief with a warrior or cleric
class, or a human once a warrior, may wear heavier armour that class allows,
but has no thief skills and no backstab while it does; an Assassin or Shinobi
may not while its kit is awake (the limit sleeps with the kit after a change of
class).

**Kits.**

*Swashbuckler.* Swaggering rogues of the merchant houses and the elven markets, as handy with a
blade as any soldier. Their luck is another matter: a lock that opens for them one day sticks the
next, and every try at a thief's craft may go a little or a lot worse.

*Assassin.* Knives for hire in the templars' cities, where a noble house pays
well to see a rival fall. They learn to vanish in the full glare of the sun,
strike from behind deadlier than any other thief, and leave locks and purses
to lesser thieves.

*Shinobi.* Spies trained in secret by the Veiled Alliance, who carry a few spells beside their
knives. Their masters teach them only what they need, so a scroll is theirs only if they can make
out its script. The Effects screen (Current Spell Effects) shows a Shinobi's chance to read a scroll
under its kit ([the Effects screen's kit line](KITS.md#the-kits-in-play)).

Each kit's gains, costs and starting gear: [Thief kits](KITS.md#thief-kits),
and the Shinobi's slots by level in
[Kits' spell slots](KITS.md#kits-spell-slots), on the Kits page.

**Starting gear.** Bone long sword, sling, leather chest armour; with fuller
starting gear, also leather arm and leg armour (an Assassin or Shinobi a cloak
too).

**Dual class.** With DEX 15, a human thief can become a cleric, druid, fighter, gladiator,
preserver, psionicist or ranger.

### Preserver

*d4 · INT · elf, half-elf, human · XP for 2nd level 2,500, for 10th 250,000*

**How it plays.** The strongest magic and the weakest body: no armour, few weapons, a d4 hit die. If
hit in a round, the preserver is [unable to cast](#initiative) that round. Its spells are chosen at
character creation, and at every level up. Preservers may also learn new spells from scrolls found
around Athas. No armour or shield; daggers, quarterstaffs, slings and staff slings.

**What the mod changes.**

- **INT limits learning:** a chance to learn each scroll's spell, and a limit on
  the spells it knows of each level ([learning
  spells](#learning-preserver-spells)). *Without the mod:* every scroll learnt,
  no limit.
- It **chooses** its starting spells and one at each level up. EXIT while
  choosing its starting spells gives it the game's usual ones for the rest.
- AD&D's wizard [spell slots](#spell-slots) (4 2 1 at 5th level; *without the
  mod:* 3 2 1).
- Six **new spells**: Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image,
  Spook and Friends.
- With another class it may wear that class's armour but **can't cast in
  it**. **Bracers of Defense** and the mod's two **robes** give AC without
  being armour.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager.** Up to 25th alone, the cap's XP exactly (17th with two
classes, 15th with three). +1 hit point a level; THAC0 14 from 19th; the wizards' saves at their
best, 8/3/5/7/4, from 21st. [Spell slots](#spell-slots) go on to 30th with **6th- to 9th-level
spells** (6th at 12th, 7th at 14th, 8th at 16th, 9th at 18th: 5 5 5 5 5 3 3 2 1 there), from the
sequel's own [spell lists](#spell-lists), and the level up offers a spell up to 9th level.

**Weapons and armour.** No armour or shield as a single class. Daggers,
quarterstaffs, slings and staff slings (and the odd magic weapon the game
allows them).

**Kits.**

*Scholar.* Keepers of forbidden lore who have spent more time over hidden libraries than learning to
hold a weapon. A Scholar learns two spells at each level where another preserver learns only one,
and so has the right one on hand more often; however, they are less proficient in combat so some of
their spells miss a little more often for it.

*Battle Mage.* Preservers who learned in the arena or the legions that a spell is no use if you are
dead before you finish it. They fight in leather with a chosen weapon and keep casting even while
bleeding, at the cost of a little of their magic.

*Arcanist.* Scholars of the Veiled Alliance who live for the Art, hoarding
spells while their bodies wither from years of study in hiding. Their spells
strike and last as a preserver's a level beyond them.

Each kit's gains, costs and starting gear:
[Preserver kits](KITS.md#preserver-kits) on the Kits page.

**Starting gear.** Quarterstaff, sling; two 1st-level spells of its choice.

**Dual class.** With INT 15, a human preserver can become a cleric, druid, fighter, gladiator,
psionicist, ranger or thief. A human who becomes a preserver chooses its first two spells.

### Cleric

*d8 · WIS · any race · XP for 2nd level 1,500, for 10th 450,000*

**How it plays.** A priest following an elemental sphere (air, earth, fire or water), and is able to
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

- AD&D's priest [spell slots](#spell-slots) (3 3 1 at 5th level; *without the
  mod:* 3 2 1) and THAC0 (20 to 3rd level, 18 at 4th; *without the mod:* 19 at
  3rd).
- With another class, its sphere still limits weapons. *Without the mod:* the
  other class's list was enough.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager.** Up to 30th alone (20th with two classes, 16th with three):
4,950,000 XP for 30th. +2 hit points a level; THAC0 8 from 19th; the priests' saves at their best,
2/6/5/8/7, from 19th. [Spell slots](#spell-slots) go on to 30th, **7th-level spells** from 14th
(6 6 6 5 3 2 1 there, 9 9 9 9 9 9 8 at 30th), from the sequel's own [spell lists](#spell-lists);
WIS's bonus slots as ever.

**Weapons and armour.** Any armour and shield. Weapons by sphere:

| Sphere | May wield | Plain weapons |
|---|---|---|
| Air | missile and thrown weapons, daggers, cahulaks | daggers (any material), cahulaks, chatkcha, bow, sling, staff sling; obsidian and metal javelins; darts |
| Earth | stone, obsidian, metal, wood | obsidian and metal long swords, daggers and short swords; metal and obsidian maces, axes and great axes; club; stone and metal picks; quarterstaff; metal polearm; metal and obsidian cahulaks; chatkcha; bow; obsidian and metal two-handed swords; stone, obsidian and metal lotulises; obsidian and metal javelins; darts |
| Fire | obsidian | obsidian long sword, dagger, short sword, mace, axe, great axe and cahulaks; chatkcha; obsidian two-handed sword, lotulis and javelin |
| Water | bone, wood | bone long sword, dagger, short sword, mace, axe, great axe and polearm; club; quarterstaff; gythka; cahulaks; bow; bone two-handed sword; darts |

*In Wake of the Ravager:* the same rule, by the weapon's material: each sphere wields the sequel's
weapons of the materials above, and the sequel's club and bow are wood and its sling leather with
the mod, as here (by itself the sequel gave them no material, so an earth or water cleric was
refused them).

**Kits.**

*Elementalist.* Priests who have bargained with two of the elemental lords at
once and wield both powers. Divided worship comes slowly, and their spells lag
a level behind.

*Healer.* Water priests who serve the dying before the temples. They pray to the cosmos as well as
to water, so they have access to the Greater Sphere of the Cosmos' curative magics. They keep a free
hand for the work and won't fill it with a weapon.

*Crusader.* Warrior priests who carry their element's anger into battle, as
deadly with a weapon as any soldier. Their prayers are fewer for it.

Each kit's gains, costs and starting gear:
[Cleric kits](KITS.md#cleric-kits) on the Kits page.

**Starting gear.** Shield, leather chest and arm armour, a club in the
backpack; with fuller starting gear, also a weapon of its sphere in hand (the
club; an air cleric an obsidian dagger, a fire cleric an obsidian mace),
leather leg armour and a missile weapon its sphere allows (air a sling, earth
and fire a chatkcha; water none).

**Dual class.** With WIS 15, a human cleric can become a fighter, gladiator, preserver, psionicist,
ranger (if good) or thief; never a druid.

### Druid

*d8 · WIS, CHA · half-elf, halfling, human, mul, thri-kreen · true neutral · XP
for 2nd level 2,000, for 10th 125,000*

**How it plays.** A priest of the land and its element: no armour, but any non-gladiator weapon, the cheapest
levels in the game, and greater access to the Sphere of the Cosmos. Druids have +2 to saves against
fire and electricity.

**What the mod changes.**

- AD&D's priest [spell slots](#spell-slots) and THAC0, as the cleric's.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager.** Up to 20th alone, its 5,500,000 XP within the cap (its 21st
needs 6,000,000; 14th with two or three classes). +2 hit points a level; THAC0 8 from 19th; the
priests' saves at their best from 19th. [Spell slots](#spell-slots) grow as a cleric's to 15th
(6 6 6 6 4 2 1, 7th-level spells from 14th) and stay there.

**Weapons and armour.** No armour or shield, but the mod's two robes. Every
weapon but the great axes (the game's lists).

**Kits.**

*Grove Warden.* Guardians of an oasis or a hidden grove, whose skin toughens like bark the longer
they keep watch. They take up only the weapons their element allows.

*Lifebinder.* Druids devoted to the life in what defilers have left behind, mending wounds as they
would mend a dying field. They fight only with blunt weapons, and never learn any spells that can
harm.

*Wanderer.* Druids with no grove of their own, crossing salt flats and stony barrens under the sun
and the freezing night. Heat and cold barely touch them, but they rarely stop long enough to defend
themselves properly.

Each kit's gains, costs and starting gear:
[Druid kits](KITS.md#druid-kits) on the Kits page.

**Starting gear.** Club, sling.

**Dual class.** With WIS and CHA 15, a human druid can become a fighter, gladiator, preserver,
psionicist or thief; never a cleric, nor a ranger (who must be good). A human of another class
becomes a druid only if true neutral.

### Psionicist

*d6 · CON, WIS · any race · XP for 2nd level 2,200, for 10th 400,000*

**How it plays.** The master of the mind's three disciplines, with a new power at each level (two at
odd levels and at 4th) paid for in PSP. +2 on saves against mind-affecting spells and charms. Light
armour or a robe; daggers, bone and obsidian short swords, clubs, chatkchas and bows.

Every other character has one discipline and uses it as a 1st-level psionicist. Every new character
picks its powers when it is made: four of its discipline, or a psionicist as many as its level
gives, from all three; all know Mind Blank ([after DONE](#on-the-creation-screen)).

**What the mod changes.**

- Its limits on armour and weapons hold whatever its other classes. *Without
  the mod:* another class's lists were enough.
- Hit dice rolled twice; levels up to the [XP cap](#experience-and-levels).

**In Wake of the Ravager.** Up to 27th alone (19th with two classes, 16th with three):
the psionicist's own XP table, 3,000,000 for 20th and 7,000,000 for 30th. A d6 for hit points to
9th, then +2 a level; THAC0 11 from 19th; its saves at their best, 8/5/5/9/7, from 21st. It still
picks a power at each level (two at odd levels); with all 34 known, a pick raises a known power's
number instead ([psionics](#psionics)).

**Weapons and armour.** Light armour, a leather shield, or one of the mod's
robes. Daggers, bone and obsidian short swords, clubs, chatkchas and bows (the
game's lists leave out its maces, slings and the metal short sword). With
another class, also the maces, metal short sword and slings that class's lists
allow. No shield alone; a leather one with a fighter, gladiator, ranger or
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
in [Psionics](#psionics).

**Starting gear.** Club, bow and arrows, leather chest armour; with fuller
starting gear, also leather arm and leg armour.

**Dual class.** With CON and WIS 15, a human psionicist can become a cleric, druid, fighter,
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
open sky" is an outdoor map, or open ground outside a city's buildings.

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
their arrows. The bow is all they train with, and they wear no armour. A Spellarcher starts with a
Fine Bow (+1 to hit, not magic) and 24 arrows of each touch spell it picked (24 plain arrows if
neither). Outside a fight, it can spend a spell slot to weave one of its touch spells (Chill Touch,
Shocking Grasp, Vampiric Touch) into an arrow that casts the spell on what it hits; the arrows last
until shot, a stack of each spell of up to 24, and what one hits saves only as the spell allows
(against Chill Touch, not the others) ([how](KITS.md#spellarcher)).

*Titan Mind* (half-giant fighter/psionicist). Half-giants who turned the Way
inward, to their own great bodies; other minds remain a puzzle to them.

*Poisoner* (halfling fighter/thief). Halfling hunters whose blades carry the jungle's venoms: their
blade's first wound in a fight can poison. They train with the dagger and the short sword alone, and
travel light.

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

**The game's own party** (START GAME with no party made), with kits on: Cermak
is an Arcanist, and the other three are given a feature of their own, not a
kit's. Gerakis fights wild, as a Wild Fury does; K'ratchek's spells and psionics
are stronger under the open sky, as a Wasteland Seer's are;
Cilla's hiding is never halved in daylight, as an Assassin's isn't (the dice
log calls her an Elven Shadow-walker). What each is given, and her chatkcha's
throws: [the game's own party](#the-games-own-party).

## Weapon specialization and attacks

Warriors train in **weapon specs**: kinds of weapon, whatever their material
(a bone, obsidian or metal long sword is the long sword spec alike). Pick
them in a window of weapon pictures that comes up after **DONE** on the
creation screen, and again at a level up that brings another (point at one for
its name; those you can't pick are greyed); EXIT leaves the rest to the mod.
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
between a character's classes) and from deeds along the way. A level up comes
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
points](#hit-points), [THAC0](#thac0-by-level), [spell slots](#spell-slots)). A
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

*Without the mod:* a gladiator needs what a fighter does, a ranger 2,200 for
2nd level and a thief 1,200.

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

*Without the mod:* every class stops at 9th, all
XP past 9th's need is left over, and a human who changes class loses it.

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
| Thief | 30 | 22 | 18 | 2,200,000 | 2,420,000 | +220,000 | 4,400,000 |

A psionicist needs 3,300,000, 3,600,000, 4,000,000, 4,400,000, 4,800,000,
5,200,000, 5,600,000, 6,000,000, 6,500,000 and 7,000,000 for 21st to 30th. A
druid's 21st is a hierophant's count on top of 20th (6,000,000), past the cap.

**XP stops at the cap there**: unlike Shattered Lands, nothing is left over. At
each level up (each award) a character's XP is held at its share, so a fighter
alone stays at 5,625,000 and a fighter/preserver/thief at 1,875,000; a human's
share is the cap less what its old classes' levels needed. (The game also holds
XP to three levels ahead of each class, so one award raises a class four levels at
most: a fighter at 20th with 5,600,000 XP goes to 24th and keeps 4,000,000, and the
next award takes it on. Past 27th only the share holds it.) A new character starts at 6th to 8th level, far below any
share. XP a character banked past Shattered Lands' cap in an older save stays
behind when the party goes across: it arrives with its Shattered Lands share at
most.

What the higher levels bring there:

- **Saving throws** are the Player's Handbook's, by class group and level, as
  in Shattered Lands ([the table](#saving-throws)).
  *Without the mod:* the same bugs as Shattered Lands', a warrior at 11/11/11/13/11
  from 10th level, a psionicist saving as a thief.
- **A thief rolls a d6 for hit points up to 10th level** (then +2 a level); a
  psionicist rolls to 9th. *Without the mod:* the game counts both to 9th.
- **Thief skills** go on to 17th ([the table](#thieves-skills-and-picking-pockets)),
  the same past it. A ranger's hide in shadows and move silently follow them.
- **Spell slots** go on to 20th by the Player's Handbook's tables, then to 30th
  by AD&D's high-level tables (no true dweomers): [the table](#spell-slots). The
  sequel has four 10th-level wizard spells (Dome of Invulnerability, Magical Plague,
  Rift, Wall of Ash): they stay the monsters'. A preserver's level up offers
  spells up to 9th level only (the window opens on 9th or lower, and LEVEL pages
  1 to 9). *Without the mod:* from 20th the window opened on that 10th-level
  page, with no slots to cast them.
- **Hit points** past 20th keep the fixed gains (warriors +3, priests,
  psionicists and thieves +2, preservers +1), and the saves stay at their last
  row. **THAC0** stops at AD&D's best (High Level Campaigns): a warrior's 1
  (reached at 20th), a priest's 8, a thief's or psionicist's 11, a preserver's 14
  ([the table](#thac0-by-level)).
- **Psionic powers**: a psionicist still picks one a level (two at odd levels);
  with all 34 known, a pick raises a known power's number instead.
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

## Fighting

### Initiative

At the start of each round everyone's initiative is **20 + a 0-9 roll + DEX's
adjustment**, +2 Hasted, −2 Slowed, −2 Blind; highest acts first. The weapon
makes no difference. **Wait** drops a character to act later.

| DEX | 1 | 2 | 3 | 4 | 5 | 6-15 | 16 | 17-18 | 19-20 | 21-23 | 24-25 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Adjustment | −6 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 | +5 |

A character hit in a round can't cast a spell until the next round: the game
won't let it choose a spell, and drops one chosen before the hit. The Battle
Mage isn't stopped.

### Moving in a fight

Each round a character has **ten movement points for each point of Move** (the
name box shows what is left, in Move); Hasted doubles them, Slowed halves
them. A step costs **10 straight, 14 diagonally**. With fewer than 10 left the
walk is over.

- **R marks the squares still in reach** with small crosses on the floor, on a party member's
  turn ([squares in reach](FEATURES.md#squares-in-reach)):
  - **R shows them, and R again hides them**, on the map in a fight, as L does the combat log. They
    are hidden at first. The dice log says which (`Squares in reach: shown (R hides them)`), and
    "Squares hidden" or "Squares shown" floats over the member whose turn it is (with names over
    figures on). The choice is remembered for the next fight and the next start. The game has no
    use for R on the map. With the switch off there are no crosses and R does nothing.
  - **A light cross** on sand, dirt and paving, **a dark one** on a floor of other colours. The
    crosses follow the turn: fewer as the member walks and its movement is spent, none once it is
    spent, and the next member's as the turn passes.
  - They are drawn on the floor, so figures and walls stand on them. A square a figure stands on
    (an ally's too) has none, and nor does a square under what lies on the floor (a rug, the
    arena's stone platform), though it can be walked on.
  - **A marked square is one a single click walks to**, counted as the game counts a walk, by the
    shortest way round walls, through doorways and past whoever stands in the way. **One limit:**
    where a wall or a doorway makes the game go round, its own way can cost a little more than the
    shortest, so the farthest crosses behind a wall may be a step out of one click's reach: click a
    nearer cross first, then the far one. Walking past an enemy costs no more movement, and a click
    on an enemy's figure is still an attack, not a walk.
  - **A red cross** is a square a walk to would draw attacks of opportunity (below).

  ![Seneca's turn, most of her movement spent: light crosses on the squares she can still reach; an Arena Guard, chosen with Tab, stands outside them in his red ring](docs/squares-in-reach.png)
- Nobody walks through anybody, allies included; corners can be cut.
- **Attacks of opportunity** (*Player's Option: Combat & Tactics*' threatened squares, for the
  party and its foes alike): an enemy beside a creature (one square, diagonals too) gets a free blow
  at it when it:
  - **walks out of the enemy's reach**, a step from a square beside it to one that isn't; walking
    past an enemy draws its blow too, once;
  - **shoots or throws** at anyone but that enemy, in the round the enemy first came beside it (a
    foe already beside the shooter when the round began strikes no more for a shot);
  - **attacks bare-handed** (no melee weapon in its hands; a thri-kreen fights with its claws),
    unless its target has no weapon either: each enemy beside it strikes.

  Casting a spell draws no blow, and there is no facing: an enemy threatens every square round it.
  An enemy has **blows a round**: a warrior (a ranger too) or a monster 3, anyone else 1, and 1 more
  for each 5 levels (a monster's hit dice), by its best class. It strikes a creature once at most
  until its own next turn, and not while helpless, Paralyzed or Afraid. A character's blow is one
  swing, a monster's its whole set of attacks, and it costs the striker nothing of its own turn. A
  walker or shooter felled by a blow stops there. R's crosses are red where a walk draws blows, and
  with the walk arrow on one, "2 attacks of opportunity" floats over the member. The dice log says
  each: `Seneca walks out of Templar's reach: an attack of opportunity (1 more this round)`, then
  the blow.
- **F10 takes a move back** (the game's own key): the character stands where
  its turn began, with its movement, and can walk again, after the last step
  too ([F10 takes a whole move back](FEATURES.md#f10-takes-a-whole-move-back)).
  The dice log says so (`F10: Ester's move taken back (can walk again)`).
  *Without the mod:* once the movement is all spent F10 puts the character
  back, and the name box shows its Move again, but no click walks it that turn. An attack is never
  taken back, and after one (one that kills can leave the member its turn) F10 gives no walk. A
  character held or stuck (Paralyzed, Stuck) isn't moved by F10 at all, whatever the switch
  *(without the mod: put back on its first square, with its points, as if it could still move)*.

The detail: [how the game works](HOW-THE-GAME-WORKS.md#moving-in-a-fight).

### Hitting

An attack hits on **d20 ≥ THAC0 − the target's AC**. A 20 always hits and a 1
always misses, but **there are no critical hits**: a 20 does ordinary damage.
To-hit changes with:

- STR in melee, DEX with missiles;
- an elf's +1 with a bow, a long sword or a short sword (`+1 elf` in the dice log), a halfling's with
  a sling or a staff sling;
- the weapon's plus, or a plain weapon's material
  ([weaker materials](#what-each-class-may-use));
- weapon specialization;
- Bless and Prayer +1, Curse −1, Slow −4;
- attacking from behind +2, a backstab +2 more;
- two weapons ([below](#two-weapons)).

Damage is the weapon's dice, its plus, specialization's bonus and, in melee,
STR's bonus; at least 1.

A **held** (Paralyzed) or **Out Cold** target is hit automatically, a 1 too,
for normal damage, as in AD&D; a held party member too. A Mirror Image can still take the
blow. *Without the mod:* the
d20 was rolled as ever, and a hit did double damage.

### Two weapons

With a melee weapon in each hand:

- **−2 to hit with the main (right) hand and −4 with the off (left) hand,** and
  the DEX adjustment from [initiative](#initiative) added, which can lessen the
  penalty to 0 but never make it a bonus: DEX 17 is 0 and −2, DEX 21 is 0 and 0,
  DEX 3 is −5 and −7.
- **Rangers, Twin-blades and Battle Dancers** have no penalty while all their
  armour is light (leather, or none), a Twin-blade with cahulaks too; a Justifier has none in any armour, and a
  Ghetto Fighter's is 0 and −2.
- **The off hand attacks once a round.** Extra attacks are the main hand's: a
  warrior at 3/2 attacks 3/2 + 1 (one round 1 + 1, the next 2 + 1).
- **The main hand swings first**, so a hidden thief's backstab is made with the
  main hand's weapon (if it can backstab: one no heavier than a long sword).

A weapon and a shield, or a weapon and a bow or sling, aren't two weapons.
[Cahulaks](#cahulaks), a head in each hand, fight under the same penalties.

*Without the mod:* no penalty (a small bonus at DEX 5 or less), each hand
attacks at the character's full rate, and the weapons swing in the order they were got, a left
hand's first if it was got first.

### From behind, and backstabs

- Each round a creature turns to face the first one to attack it, and keeps
  facing that way. An attacker in the square directly behind it attacks
  **from behind**: +2 to hit, and the target loses its DEX bonus and its
  shield.
- A **backstab** is a thief's attack from behind, in melee, with a weapon no
  heavier than a long sword (see [Equipment](#equipment)): +4 to hit in all,
  and the thief's first attack of the round multiplies the **weapon's dice**
  **×2** at levels 1-4, **×3** at 5-8, **×4** at 9-12 and **×5** at 13 (an
  Assassin's one step more); STR's bonus and the weapon's plus are added once
  after. *Without the mod:* the whole damage, STR included, is multiplied, on
  the round's first two attacks.

### The chance shown before the swing

With an enemy chosen with **Tab** ([the chance to hit before the
swing](FEATURES.md#the-chance-to-hit-before-the-swing)), the dice log's line and the combat log's
header say what the member whose turn it is must roll, and the chance, before anything is swung: the
dice log's line that names the enemy (`Chosen with Tab: Guard (50 HP), needs 14+ (35%) - Enter
attacks it`), and the combat log's header, in place of the round's line while the enemy is chosen
(`Needs 14+ (35%)`). With the game's pointer resting on an enemy, on a party member's turn, the same
number floats over it, as "Miss" does: `12+ (45%)`; Tab's choice is left alone. It is the number the
dice log shows for the attack itself, worked out the way the game does: THAC0 with the weapon less
the enemy's AC as it counts against this attacker. A 20 always hits and a 1 always misses, so the
chance is never above 95% or below 5%. Each has its switch on the Options tab.

![Jenna's turn in round 3 of the ambush, the pointer on the Arena Guards beside the party: "13+ (40%)" floats over them](docs/hit-chance-hover.png)

| | With Tab (the dice log and the header) | Under the pointer |
|---|---|---|
| **Which weapon** | Next to the enemy, the weapon in hand (each of two, named, when their numbers differ). Farther off, Enter walks the member up to fight hand to hand and the attack pointer shoots, so both are given: `Bone Long Sword needs 14+ (35%); Short Bow needs 12+ (45%)`. They are listed in the order the game swings them (often the left hand's first), and the header gives the first | One weapon, the first a click would swing. Next to the enemy, the first weapon in hand (often the left hand's). Farther off, the pointer decides as it does for the click: the walk arrow walks the member up, so the number is the first melee weapon's; the attack pointer shoots, so it is the missile weapon's when it reaches the enemy and the quiver isn't empty. With the look pointer (the eye) there is no number: a click there only looks |
| **[From behind](#from-behind-and-backstabs)** | Next to the enemy: `needs 10+ (55%) from behind`, `a backstab` for a thief's. Farther off it depends on where the walk ends, so both numbers are given: `needs 14+ (35%), from behind 10+ (55%)` (in the header `14+ 35%, behind 10+`) | Next to the enemy: `Behind 10+ (55%)`, `Backstab 8+ (65%)`. Farther off, where the walk decides: `14+ (35%), behind 10+` |
| **A hidden archer's shot** | `unseen` (no other shot is from behind) | `Unseen 10+ (55%)` |
| **A held enemy** (Paralyzed or Out Cold) | `hits whatever the roll (Paralyzed)` | `Hits` |

With Tab, also:

- An enemy nobody has attacked yet this round turns to face its first attacker, so only the first
  number is given.
- **A hidden thief** ([hiding in shadows](#hiding-in-shadows)) attacks from behind wherever it
  stands, and the number is the backstab's.

Under the pointer, also:

- The number follows the pointer from enemy to enemy and goes when the pointer leaves, the turn
  passes, or a menu or window opens. It shows the enemy a click there would attack: where figures
  overlap, the one in front, and nothing where an ally stands in front.
- "Miss", a spell's name and a spell's charges take its place over the same figure while they
  show, and it comes back after them. It doesn't show through the combat log's panel.
- The pointer writes no line: the dice log's `Chosen with Tab` line still gives every weapon.

What it can't know: the number is for things as they stand when Tab is pressed (the header's
follows them while the enemy stays chosen, the pointer's while it rests there); a spell cast or an
effect ending before the swing changes it. After a kill that leaves the member its turn, the
weapons it has already swung that turn are still counted, so the pointer's number can be the
first weapon's when only the second is left to swing. An enemy's AC is counted from the game's own rules and its rings of protection; what
else the mod's rules add to it (a kit's AC, a cloak of protection, the Boots of Speed) is known from
the first attack on that enemy in the fight on, so before it the number can be off by that much
for an enemy that has one of them. The swing's own line in the dice log is always the game's.

### Hiding in shadows

A thief or ranger whose turn comes in a fight **with no enemy in the eight
squares around** first tries to **hide in shadows**, then to **move
silently**. With both, their next attack that turn is from behind: a thief's is
a backstab with a light enough weapon (not a Military Scout's). Attacking,
ending the turn or the fight's end gives them away. A soft breath sounds as one hides. An enemy beside them when the turn comes
means no hiding: get clear first (a Shadowblade tries anyway).

- Thieves' hiding is **halved in daylight**: by day (06:00 to 18:00) under the
  open sky; not an Assassin's, a Military Scout's or Cilla's. **At night**, and
  under a roof at any hour, a thief hides with the whole chance. With **Day and
  night** off on the Options tab every hour counts as day. Rangers' hiding goes
  by the ground instead: whole under the open sky, day or night, and halved
  indoors. Open desert and rock, the villages' open ground and the arena are
  under the open sky; the roofless slave pens, the Gemfields and the serfs'
  field are open to the sun too; underground and roofed places aren't. Where
  buildings stand on open ground,
  it goes by the floor under the hider: in a building it is out of the sun, in
  a roofless ruin it isn't.
- **A lit light gives a hider away at night**: a held torch with fuel left, a
  lantern or the Eternal Light Coin halves its bearer's hiding, under a roof
  too (by day it makes no difference).
- **Out of a fight**, Merzol, the named gladiator in the slave pens, warns
  the party off his haystack. The party's best thief (or ranger) tries to hide and then move
  silently past him first, with the same chances (at night Merzol is drowsy:
  +10 to moving silently); with both, the hay is searched unseen and nobody
  warns or fights.
- A worn cloak adds 10 to hiding in shadows and worn boots 10 to moving
  silently, up to 95. A worn belt adds 5 to a thief's picking pockets and
  opening locks. Plain ones cost 24 each, and their item boxes say what they add. The inventory screen's thief skills count them.
- The **Cloak of Elvenkind** makes its wearer all but invisible: it hides at
  95 under the open sky and 90 under a roof, never halved by the light (or
  with its own chance, if that is better). The **Boots of Elvenkind** make it
  silent: it moves silently at 95 at least. Thieves and rangers only.

![Item boxes in the game: a Leather Belt's "Pick +5, Lock +5", Leather Boots' "Silent +10" and a Leather Cloak's "Hide +10", each at 24](docs/gear-boxes.png)

![Item boxes in the game: the Cloak of Elvenkind's "Hide 90-95%", 25,000; the Boots of Elvenkind's "Silent 95%", 20,000; both icons shimmering green](docs/elvenkind.png)

*Without the mod:* thieves backstab only a target that has turned to face
someone else, and no one hides in a fight.

*In Wake of the Ravager:* the same, with the sequel's own places under the open sky
([which](RAVAGER.md#the-mod-in-the-sequel)). Two of its own items do more than any here: its Boots
(movement +6) add 20 to moving silently, and its Gloves +3, held in a hand, 10 to climbing walls.

### Saving throws

A save succeeds when **d20 + its modifiers reaches the save's number**; a 1
always fails and a 20 always saves. Everyone has five: paralysis, poison and
death (`PPD`), rod, staff and wand (`RSW`), petrification and polymorph
(`PP`), breath weapon (`BW`) and spell (`SP`). Each character's five numbers,
by class and level, are on the inventory screen's panel and on View Character.
They are the Player's Handbook's by class group and level, a psionicist's Dark
Sun's own (a character of several classes has the best of each; kits change some of these
tables), set at each
level up and again each time a game is loaded (so a party from before is put
right at once). A dwarf's or halfling's CON bonus comes off a warrior's, but no
save goes below 2. PPD/RSW/PP/BW/SP:

| Group | Level: saves |
|---|---|
| Priests (clerics, druids) | 1-3: 10/14/13/16/15; 4-6: 9/13/12/15/14; 7-9: 7/11/10/13/12; 10-12: 6/10/9/12/11; 13-15: 5/9/8/11/10; 16-18: 4/8/7/10/9; 19+: 2/6/5/8/7 |
| Warriors (fighters, gladiators, rangers) | 1-2: 14/16/15/17/17; 3-4: 13/15/14/16/16; 5-6: 11/13/12/13/14; 7-8: 10/12/11/12/13; 9-10: 8/10/9/9/11; 11-12: 7/9/8/8/10; 13-14: 5/7/6/5/8; 15-16: 4/6/5/4/7; 17+: 3/5/4/4/6 |
| Wizards (preservers) | 1-5: 14/11/13/15/12; 6-10: 13/9/11/13/10; 11-15: 11/7/9/11/8; 16-20: 10/5/7/9/6; 21+: 8/3/5/7/4 |
| Thieves | 1-4: 13/14/12/16/15; 5-8: 12/12/11/15/13; 9-12: 11/10/10/14/11; 13-16: 10/8/9/13/9; 17-20: 9/6/8/12/7; 21+: 8/4/7/11/5 |
| Psionicists | 1-4: 13/15/10/16/15; 5-8: 12/13/9/15/14; 9-12: 11/11/8/13/12; 13-16: 10/9/7/12/11; 17-20: 9/7/6/11/9; 21+: 8/5/5/9/7 |

*In Wake of the Ravager:* the same table, its last rows to 30th.

*Without the mod:* each save improved by a step a level but never by more than
the table's last row, so a warrior stayed at 11/11/11/13/11 from 10th level and
no save went below 8; and a psionicist saved as a thief.

- **Spells are saved against with the spell save**, except those marked for paralysis, poison and
  death, as in AD&D: the poison clouds, Poison, Slay Living and the psionic attacks. The dice log and
  the Loader's Spells tab name the save used.
- **Against fire, cold and electricity spells** (and nine monsters' attacks of the kind), **DEX
  helps you dodge**, its defensive adjustment added as AD&D does for what can be dodged: 35% to
  save a Fireball at DEX 12, where the game's doubled d20 gave 70%, and 60% at DEX 21 (`+5 DEX 21
  dodging`):

  | DEX | 1-2 | 3 | 4 | 5 | 6 | 7-14 | 15 | 16 | 17 | 18-20 | 21-23 | 24-25 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Modifier | −5 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 | +5 | +6 |

*Without the mod:* almost every spell is saved against with petrification and
polymorph, and against fire, cold and electricity the d20 counts double, so
most saves against a Fireball succeed.

Other modifiers:

| Modifier | On |
|---|---|
| WIS: −6 at 1, −4 at 2, −3 at 3, −2 at 4, −1 at 5-7, +1 at 15, +2 at 16, +3 at 17, +4 at 18 or more | mind-affecting spells, charms, holds, fear and illusions |
| CON: −2 at 1, −1 at 2, +1 at 19-20, +2 at 21-22, +3 at 23-24, +4 at 25; dwarves and halflings +1 more for every 3.5 points of CON (against poison, with [CON as in AD&D](FEATURES.md#con-as-in-add), in place of CON's own: a dwarf with CON 19 saves at +5, not +6) | paralysis, poison and death |
| Druids +2 | fire and electricity |
| Psionicists +2 | mind-affecting spells and charms |
| Bless +1, Barkskin +1, Spirit Armor +3 (not PPD), Prayer ±1, a ring or cloak of protection +1 | every save |
| Protection from Evil +2; from Fire, from Cold +3; from Lightning +4 | against the matching caster or spell |
| +4 | against a spell at you alone, when its caster can't see you |

Creatures of 6th level or less can't save against Cloudkill; only warriors
save against Chaos; against Scare, 6th level and up always save, an elf or
half-elf priest below that saves as usual, and others can't. *Without the
mod:* no one below 6th level could save against Scare.

### Monsters

Monsters have defences of their own: some need magic weapons, some are hurt
only by edged weapons or immune to crushing ones, some shrug off fire, cold,
poison or the powers of the mind, some can't be charmed or held. **Look** at
one in a fight: the box shows its hit points, AC, THAC0, alignment, magic
resistance and chief defence (`NEEDS +1 WEAPON`, `IMM FIRE COLD`, `NO CRUSH`,
`HALF FROM WPNS`, `UNDEAD`), and closing it tells the rest. Undead take
nothing from poison or draining, and mind-affecting spells don't work on them.

## Thieves' skills and picking pockets

A thief's skills come from the table by thief level, plus the race's and
DEX's adjustments, and for read languages INT's. A thief who isn't Okay, or is Blind, Afraid, Confused,
Berserk or Paralyzed, can't use them. Worn gear doesn't lower the skills.
The one exception: a thief with another class, in armour heavier than leather,
hide or silk, has all skills at 0. No skill goes above 95, whatever the table
says (its 99s are 95 in play).

| Thief level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Pick pockets | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 70 | 80 | 90 | 95 | 99 |
| Open locks | 25 | 29 | 33 | 37 | 42 | 47 | 52 | 57 | 62 | 67 | 72 | 77 | 82 |
| Find/remove traps | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 | 70 | 75 | 80 |
| Move silently | 15 | 21 | 27 | 33 | 40 | 47 | 55 | 62 | 70 | 78 | 86 | 94 | 99 |
| Hide in shadows | 10 | 15 | 20 | 25 | 31 | 37 | 43 | 49 | 56 | 63 | 70 | 77 | 85 |
| Hear noise | 10 | 10 | 15 | 15 | 20 | 20 | 25 | 25 | 30 | 30 | 35 | 35 | 40 |
| Climb walls | 85 | 86 | 87 | 88 | 90 | 92 | 94 | 96 | 98 | 99 | 99 | 99 | 99 |
| Read languages | 0 | 0 | 0 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 | 65 |

In Wake of the Ravager the table goes on to 17th, the same past it:

| Thief level | 14 | 15 | 16 | 17 |
|---|---|---|---|---|
| Pick pockets | 99 | 99 | 99 | 99 |
| Open locks | 87 | 92 | 97 | 99 |
| Find/remove traps | 85 | 90 | 95 | 99 |
| Move silently | 99 | 99 | 99 | 99 |
| Hide in shadows | 93 | 99 | 99 | 99 |
| Hear noise | 40 | 50 | 50 | 55 |
| Climb walls | 99 | 99 | 99 | 99 |
| Read languages | 70 | 75 | 80 | 80 |

| Race | Pick pockets | Open locks | Find/remove traps | Move silently | Hide in shadows | Hear noise | Climb walls | Read languages |
|---|---|---|---|---|---|---|---|---|
| Dwarf | 0 | +10 | +15 | 0 | 0 | 0 | −10 | −5 |
| Elf | +5 | −5 | 0 | +5 | +10 | +5 | 0 | 0 |
| Half-elf | +10 | 0 | 0 | 0 | +5 | 0 | 0 | 0 |
| Halfling | +5 | +5 | +5 | +10 | +15 | +5 | −15 | −5 |
| Mul | 0 | −5 | 0 | +5 | 0 | 0 | +5 | −5 |

(Humans, half-giants and thri-kreen have none.)

| DEX | Pick pockets | Open locks | Find/remove traps | Move silently | Hide in shadows |
|---|---|---|---|---|---|
| 9 | −15 | −10 | −10 | −20 | −10 |
| 10 | −10 | −5 | −10 | −15 | −5 |
| 11 | −5 | 0 | −5 | −10 | 0 |
| 12 | 0 | 0 | 0 | −5 | 0 |
| 13-15 | 0 | 0 | 0 | 0 | 0 |
| 16 | 0 | +5 | 0 | 0 | 0 |
| 17 | +5 | +10 | 0 | +5 | +5 |
| 18 | +10 | +15 | +5 | +10 | +10 |
| 19 | +15 | +20 | +10 | +15 | +15 |
| 20 | +20 | +25 | +12 | +20 | +17 |
| 21 | +25 | +27 | +15 | +25 | +20 |
| 22 | +27 | +30 | +17 | +30 | +22 |

| INT | 8 or less | 9 | 10 | 11-17 | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|---|---|---|
| Read languages | −15 | −10 | −5 | 0 | +5 | +10 | +12 | +15 | +17 |

Rangers hide and move silently with the thief's numbers for their ranger level
and the same race and DEX adjustments.

**When the skills are rolled:**

- **Open locks, find/remove traps, climb walls, hear noise** and the one
  pocket the game has to pick: when the game asks, at certain locks, traps
  and walls. A locked and trapped chest the mod adds asks a thief to check
  it for traps first, then to pick the lock (a thief who fails must gain a thief
  level before trying that lock again, though another thief may try, as *Player's Option: Skills &
  Powers* has it); anyone
  else may try to bash it open, which sets off a trap still in it. A trap
  that goes off may still be avoided by the party's best at find/remove
  traps.
- **Hide in shadows and move silently:** at the start of a thief's or ranger's
  turn in a fight ([hiding in shadows](#hiding-in-shadows)). A human who has
  changed class hides, and picks pockets, with the old class only once the new
  class's level passes it.
- **Picking pockets** (the mod's): on the **USE** screen, press the thief's
  **Pick Pockets** button (a purse, where a priest's Turn Undead is), then
  click someone in sight with the talking pointer, which shows a purse over
  someone while the pick is ready (not in a fight; a right click
  on the map that changes the pointer puts the try away). Any thief can, party
  leader or not, so long as their backpack has room: with a full one nothing is
  rolled, and it doesn't count ("Daaki's backpack is full."). The thief rolls
  **pick pockets**:
  - **success:** one small thing from them goes into the thief's backpack, with
    a purse's jingle: something of 1 lb or less (a bag or arrows weigh 1 lb, a
    helm 1.5, a long sword 3) that isn't worn on the body (armour, a belt,
    boots, a helm, a cloak), wherever its owner keeps it: a dagger, a ring, an
    amulet, a gem, food. Keys stay, as scripts may look for them;
  - **failure:** the thief rolls **move silently** to slip away. Made, they can
    try again at once; missed, they are caught, and that person keeps a hand on
    their pockets until that thief has gained a level (another thief may try at
    once): the dice log says why the thief can't try yet (the person "remembers
    Daaki, and keeps a close hand on their purse").
  - **at night** (with Day and night on) people are drowsy: +10 to both rolls,
    up to 95.

  When nothing worth taking is left, the thief takes 2 to 5 ceramic pieces
  from the purse for each thief level (a 4th-level thief 8 to 20), and that is
  the last try on them. A cleric/thief has both buttons outside fights, the
  purse beside Turn Undead; in a fight, Turn Undead alone. The one pocket the
  story itself has you pick is left to its own conversation.

  Three weapons some of the game's people carry can be lifted whatever their
  weight ([Items](ITEMS.md#every-magic-item) says which, with spoilers): each is
  worth 200 XP to the thief once a game, given as a quest's is, with its sound
  (split among a multiclass thief's classes; sold and lifted back, it is worth
  nothing more).

  The Loader keeps who has caught a thief, or been emptied of coins, for this
  party, by the time on the game's clock: load a game saved before the try and
  the clock goes back past it, so the try is forgotten and that person can be
  tried again. The game's message window and the dice log say what happened:
  `Daaki picks Kalzith's pocket: d100 = 71, needs 63 or less -> failed`, then
  `Daaki moves silently to get away: d100 = 12, needs 55 or less -> success`.
- **Read languages** is rolled when a Shinobi reads a scroll, and when a thief
  reads old writing the story puts in the party's way that not everyone can read: the character who
  reads it, if a thief, rolls, and on a success reads it as the story's own readers do.
  - Shattered Lands: Dagolar's slime-covered book, which only a cleric, druid, preserver or
    psionicist could read before (they still read it as before).
  - Wake of the Ravager: the Pay Schedule, which INT 17 or more read at once. Now a thief rolls read
    languages first, and anyone it fails, or who isn't a thief, rolls INT at each look: a d20 no
    higher than INT less 16 (5% at INT 17, 10% at 18, 20% at 20, 30% at 22; none below 17). Reading
    it shows its pages and sets nothing the story checks.
  - Wake of the Ravager: Zydeko's scroll shelf, where a thief who reads the old records, once a
    game, earns 500 XP and finds a Stone Skin scroll among them.

  Nothing the story checks later is set earlier than it would be. The Effects screen shows every
  thief's chance, `READ LANG. 35%`.

*Without the mod:* the game's own chances, which run much higher (a base of its
own plus 4 a level), and a penalty when a thief holds anything in either hand,
or has anything in the quiver or on the legs.

## Magic

### Spell slots

Casting uses a slot of the spell's level; resting fills them.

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
[the cap](#in-wake-of-the-ravager) lets a class go (a druid's stop growing at 15th, a ranger's at
16th). The 7th-level priest slots and the preserver's 6th to 9th are for the sequel's own spells
([its lists](#spell-lists)):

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
| 20 | 9 9 9 8 7 5 2 | the same | 5 5 5 5 5 4 3 3 2 | the same |
| 21 | 9 9 9 9 8 6 2 | the same | 5 5 5 5 5 4 4 4 2 | the same |
| 22 | 9 9 9 9 9 6 3 | the same | 5 5 5 5 5 5 4 4 3 | the same |
| 23 | 9 9 9 9 9 7 3 | the same | 5 5 5 5 5 5 5 5 3 | the same |
| 24 | 9 9 9 9 9 8 3 | the same | 5 5 5 5 5 5 5 5 4 | the same |
| 25 | 9 9 9 9 9 8 4 | the same | 5 5 5 5 5 5 5 5 5 | the same |
| 26 | 9 9 9 9 9 9 4 | the same | 6 6 6 6 5 5 5 5 5 | the same |
| 27 | 9 9 9 9 9 9 5 | the same | 6 6 6 6 6 6 6 5 5 | the same |
| 28 | 9 9 9 9 9 9 6 | the same | 6 6 6 6 6 6 6 6 6 | the same |
| 29 | 9 9 9 9 9 9 7 | the same | 7 7 7 7 6 6 6 6 6 | the same |
| 30 | 9 9 9 9 9 9 8 | the same | 7 7 7 7 7 7 7 6 6 | the same |

A ranger's are the Player's Handbook's there, cast at its level less 7, no higher than 9th.
*Without the mod:* the game's own count gave a ranger more from 12th: 3 2 1 at 12th, 3 2 2 at 13th,
and 3 3 2 with a 4th-level slot at 14th.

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

A character's classes add up their slots. Several [kits](#kits) have more or
fewer. The game's USE screen shows what is left of each level.

### Learning preserver spells

A preserver chooses a spell at each level up, and can learn more from scrolls
(right-click the scroll in the inventory, then click its icon; the result
shows on the line under the paper doll), of a level it can cast. INT sets two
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
  Lightning Bolt do at most 10d6. Someone Out Cold gets no save and takes the
  most the dice can do.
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
  Charm Person or Mammal still charms a large beast ([size](#size)).
  *Without the mod:* the game keeps no sizes.
- **Hold Person and Charm Person never work on a thri-kreen** (the game's own
  rule, both games: a person is one of the peoples, human to mul) nor on a
  monster; Charm Person or Mammal still charms a mammal. Shattered Lands spends
  the shot with no save: the dice log says why
  (`Hold Person: Champion is a thri-kreen, not a person -> unaffected`). Wake of
  the Ravager refuses the target as you aim (NO TARGET).
- **When a spell can't touch its target, the dice log says why** (both games,
  the game's own immunities, all with no saving throw): Free Action or Protection
  from Paralysis keep holds and slows off; WIS 19 or more shrugs off
  mind-affecting spells up to the 1st level (WIS 20 the 2nd, and so on), INT 19+
  illusions the same way; the undead ignore charms, holds, poison and draining;
  Hold Undead holds only the undead; a Minor Globe of Invulnerability stops
  spells of the 3rd level or lower; a fire cleric of the 5th level takes nothing
  from fire (`Hold Person: Templar has Free Action: can't be Paralyzed ->
  unaffected`). Only for a spell aimed at one creature.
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
- **Spells and psionics as the manual describes them** (a rule change, always
  on): twenty-four spells and two psionic powers, and seven monsters, as the manual
  has them (Solid Fog for a few rounds, not the whole fight; Hold Undead only
  on undead of the caster's level or lower; Strength by class; shadows that
  drain STR; the list is [below](#spells-and-psionics-as-the-manual-describes-them)).
- **Turn Undead**, the cleric's button on the USE screen, follows AD&D's
  turning table (part of the manual's spells, above): it tries each undead in its area,
  one at a time; by the undead's hit dice and the cleric's level, a d20 turns it
  (it flees for 3d4 rounds), or it is turned or destroyed with no roll, or
  can't be turned at all. A cleric who fails against an undead can't try it
  again that fight. At night (with Day and night on) undead count a hit die
  more, so they are harder to turn, and hit 1 better.
  *Without the mod:* each success destroyed, and a failure
  could be tried again and again.
- **By day and at night**: a cleric, druid or ranger of fire under the open
  sky by day casts priest spells a level higher, for their duration and damage, the mod's new
  priest spells too (with Day and night off, every hour is day); at
  night (Day and night on) under the open sky a shot is 2 worse to hit unless
  the shooter is a dwarf, elf or half-elf (the races that see in the dark: by the Dark Sun rules
  humans, half-giants, halflings, muls and thri-kreen don't). Undead are 1 better to hit at night,
  and count a hit die more against Turn Undead. [Day and night](#day-and-night).

  ```
  Tezral attacks Zombie with Bow (1d6): d20 = 11, needs 13+ (40%), hits AC 1, target AC 3 -> miss
      THAC0 14, +1 DEX, -2 in the dark = 15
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
  STR and magic are added after, as the Player's Handbook (p. 173) has it, and an Enlarged creature
  counts as large ([size](#size)). *Without the mod:* to the whole melee damage, STR included,
  rounded down.

  ```
  Gerakis hits Screamer Beetle for 21: 1d8 = [4] -1 bone +2 specialized +3 Wild Fighting +12 STR 24 +1 Enlarge (the dice 4 x110% = 5, level 1)
  ```
- Shillelagh, Flame Blade and Spiritual Hammer need an empty hand. A weapon
  spec counts with them as with a club, a long sword and a mace.
- Six **new wizard spells**, from AD&D's *Spells & Magic*, the *Player's Handbook* and the Dark Sun
  books, added to the game's own 69 and learnt like any other (at a level up, as starting spells,
  or from a scroll), with their own icons, descriptions, sounds and Effects screen entries. A
  Shinobi can learn Fogbolt, Reflected Image, Spook and Friends. Right-click one on the USE screen
  for its description:

  ![The descriptions on the USE screen (right-click a spell): Cat's Grace's paw, Erdlu Claw's scratches, Fogbolt's cloud](docs/new-spells.png)

  ![More descriptions: Reflected Image's hand mirror, Spook's ghost and Friends' heart](docs/new-spells-2.png)

  ![The Effects screen for Cilla: Cat's Grace, Erdlu Claw and Armor on her, the pointer on Erdlu Claw and its name at the foot](docs/new-spells-effects.png)

  ![Fogbolt in an ambush at the slave pens' fountain: its name over Lex (right), in his outfit, with the casting's sparkle; the Templar it struck darkened in the fog (top left)](docs/fogbolt.png)

  - **Cat's Grace** (2nd level, on a party member): DEX up by a die that
    depends on the class (a rogue 1d8; a wizard, warrior or psionicist 1d6; a
    priest 1d4; a multiclass character's best; at most 24) for an hour of game
    time a caster level, which betters AC, initiative, thief skills and
    dodging.
  - **Erdlu Claw** (1st level, on a party member): talons for 5 rounds a
    caster level. Unarmed attacks, a thri-kreen's claws but not its bite, do
    1d6+1 where that's better, are +1 to hit and count as a +1 magical edged
    weapon (a thri-kreen's claws and bite cut even without it). With Body Weaponry or
    Animal Affinity, their dice are +1 (2d4+1, 1d10+1); those powers, as the
    game has them, change only the first of a creature's natural attacks.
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
turning table ([how the game works](HOW-THE-GAME-WORKS.md#adds-turning-table)), a monster's level for its
saves is its hit dice, and seven monsters' powers are as the manual describes them
([below](#the-monsters-as-the-manual-describes-them)). Some spells are left as the game has them
([known differences](#known-differences-left-as-they-are)). What the game does without the mod, spell by
spell: [How the game works](HOW-THE-GAME-WORKS.md#spells-and-effects).
How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#spells-and-psionics-as-the-manual-describes-them).

#### The spells and powers it changes

| Spell | The game | As the manual |
|---|---|---|
| Bestow Curse | no saving throw; gone by the target's next turn (0 rounds); Dispel Magic and Bless ended it | Cursed, −1 to hit (not the manual's −4 on attacks and saves), on a failed save; it lasts until Remove Curse ends it, and Dispel Magic and Bless don't |
| Remove Curse | ends no curse | ends Cursed: Bestow Curse's, Curse's and the sequel's Heat Exhaustion's |
| Dispel Magic, Bless | end a curse | leave it |
| Blood Flow | Paralyzed 1d4 rounds, no save | a save negates it |
| Flaming Sphere | 2d4 fire, a save halves it | a save negates it |
| Solid Fog | Stuck until removed | Stuck 1d3 rounds + 1 a caster level |
| Minor Spell Turning | turns one spell, then never ends | turns 1st- to 3rd-level spells for 3 rounds a caster level |
| Cause Fear | Afraid 1 round a caster level | Afraid 1d4 rounds |
| Quicksand | Stuck while in it, a save allowed | Stuck while in it, no save |
| Turn Pebble to Boulder | 6d6 (6-36) | 3d6+8 (11-26) |
| Ironskin | 1d6 blows stopped | a blow stopped for each caster level |
| Stinking Cloud | 1d6 rounds | 1d4+1 rounds |
| Chaos | only warriors may save | warriors, and creatures of INT 21 or more or 4 or less |
| Free Action | ends Paralyzed and Slowed only | also frees the Stuck: Web, Solid Fog, Quicksand, Entangle, Grease (a Poisoned creature stays Paralyzed, as in the game) |
| Color Spray | every creature saves | only creatures of more levels than the caster save (the rest at -100: they can't, even on a natural 20, as against Chaos and Cloudkill) |
| Hold Undead | any undead | only undead of no more levels (hit dice) than the caster's level; the rest are immune |
| Minute Meteors | one blast of 1d4 a caster level (at most 10d4) | five globes of 1d4, each aimed and landing on its own (with [Spells roll to hit](#how-spells-work), each rolls with +2) |
| Flame Arrow | one blast of 5d6 for every five caster levels (10d6 at level 10) | a bolt of 1d6 + 4d6 fire (5d6) for every five caster levels, at least one, each aimed and landing on its own (AD&D's bolts; no attack roll, no save, as the manual) |
| Fire Shield | the caster takes half damage from fire and cold spells | and saves at +2 against them (its description says so) |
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
| Turn Undead | a d20 against its own number: destroyed or nothing, as often as the priest likes | AD&D's turning table ([the table](HOW-THE-GAME-WORKS.md#adds-turning-table)): turned undead flee, D destroys, D\* destroys more of the kind, and a priest who fails can't try that undead again in the fight |

**A monster's level for saves.** A monster with no class (an elemental, a slaad, Mastyrial, the
Rampager) had level 0 for its saves, so Cloudkill slew it whatever its size, Scare frightened it,
and Dismissal's and Color Spray's level checks took it for the weakest there is: with the mod
its level for saving throws is its hit dice (the game's level everywhere else is left as it
was).

**The saves that couldn't fail.** In the game a creature that "can't save" (Chaos for all but
warriors, Cloudkill on the weak, Scare below 6th level, and the mod's Color Spray) always saved.
That is [a bug fixed](GAME-BUGS.md#spells-and-psionics): "can't
save" fails, even on a natural 20 ([what the game did](HOW-THE-GAME-WORKS.md#the-games-saving-throws)).

#### Each spell in more detail

- **Fire Shield**: +2 on its caster's saves against spells of fire or cold
  (`+2 Fire Shield` in the log's save line); the half damage from them and the
  damage a melee attacker takes back are the game's own.
- **Blur**: +1 on its creature's saves against spells (`+1 Blur`), beside the
  game's −2 to attackers.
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
- **Cell Adjustment** heals 1d4 hit points (the game's 2), and its record already
  cures disease: `Cell Adjustment: 1d4 = 3 -> Seneca healed 3 HP, and Seneca is cured of disease`.
- **Biofeedback**: the game already takes 2 off each blow (melee or missile) and
  any other crushing, edged or pointed damage, but a blow of 2 or less did none;
  now at least 1. The log's hit line shows it (`-2 Biofeedback`).

#### The monsters as the manual describes them

*Mild spoilers: some monsters and people by name.*

Where the manual (pp. 30-54, the bestiary) gives a monster a power its record hasn't, or the record
a power the manual hasn't:

| Monster | The game | As the manual |
|---|---|---|
| Shadow | 1d4+1, and 2d6 cold, each hit; cold hurts it | its chilling grasp's light 1d4+1, and **1 STR drained** each hit, no save (Weakened for 2d4 turns; each hit its own, so they add up, STR never below 3); unaffected by cold, +1 weapons to hurt it (as before) |
| Greater Shadow (the 6-HD Shadow, Shadow Guard, King, Prince and Worker, Cragg, Tanelyv, Tristram, Tynan) | 2 attacks of 2d6, each paralysing for 2d6 rounds (a save); any spell hurts it in full | 2 attacks of 2d6 and **1 STR drained** each hit, as the shadow's; "unaffected by cold-based attacks"; +1 weapons, AC 4, HD 6 and THAC0 15 as before |
| Babau | its claws a corroding touch (worn armour and the weapon held may be eaten) | its horn's **deadly poison** (the priests' Poison, AD&D's: a save against poison, else death, in a fight too) |
| Blue Slaad | disease, 1 rake in 10 | its bite's **deadly poison**, as the babau's |
| Tari | no disease; HD 2, THAC0 18, AC 10, a 1d2 bite | a bite of **1d3** that brings **disease 1 in 20** (a save against poison), HD 3, THAC0 17, AC 6 (better with the leather some wear) |
| Styr | no breath; any weapon hurts it; HD 10, THAC0 11 | **breathes fire for 3d6** one turn in four (a save halves), **+1 weapons** to hurt it, HD 14, THAC0 7; MR 30%, AC 0, 4 attacks of 2d10 as before |
| Djinn | a fighter | at its first turn of a fight it **turns invisible** (Improved Invisibility, 14 rounds) and makes **1d4+3 mirror images** of itself ("their ability to use illusions and become invisible") |

The Look box and its description say so (`1 STR drained (Weakened, 2d4 turns;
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
| Control Body | the controlled creature fights at -6 | Charmed 5 rounds, no -6 |
| Mass Domination | up to five creatures | one |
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

*In Wake of the Ravager:* the sequel's own lists, which go higher (to 9th level for a preserver, 7th
for a priest), with the mod's six wizard spells, its nine 8th and 9th-level ones and its Whirlwind and Restore Youth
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

The sequel's 10th-level wizard spells (Dome of Invulnerability, Magical Plague, Rift, Wall of Ash) and
its priest spells of 8th level and up (Reverse Winds, Disruption, Insect Host, Rift) are its monsters'
alone: no character has slots for them.

**The 6th-level spells** are the mod's, for priests of 11th level and up (with
the **New spells** switch on), after AD&D's and Wake of the Ravager's. A cleric or druid gets them
at 11th level, with AD&D's class tables: one 6th-level slot at 11th, two at 12th (only a druid
reaches it). Each is built on a spell the game has, so the game's own code casts it. Their icons,
and the walls' pictures, are Wake of the Ravager's, read from your copy; Restore Youth, which the
sequel hasn't, has the mod's own ([without the sequel](README.md#requirements)). The spells that
stay on the map: [spells on the ground](#how-the-party-looks).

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
| Stuck (Grease, Web, Entangle and the like) | can't move; Free Action stops it |
| Tangled ([cahulaks](#cahulaks)) | loses its next turn: no movement, no attack |
| Nauseated ([a stinkpot](#stinkpots)) | −2 to hit |
| Afraid | runs; can't attack or cast |
| Charmed | fights for the caster |
| Confused | each turn: runs off, does nothing, fights for a side picked at random, or acts normally |
| Berserk | fights for a side picked at random; can't cast |
| Can't attack | can't attack or cast harmful spells |
| Blind | AC 4 worse, −2 initiative; can't cast spells that need sight |
| Acid | 2d4 a round |
| Poisoned | fatal if time passes out of a fight (resting, for one) before it wears off or is cured |
| Stoneskin, Mirror Image | each blow stopped, or image struck, uses a charge (an image takes a hit, or a foe's spell for one creature, three times in four) |
| Invisible | ends with an attack or a harmful spell (Improved Invisibility doesn't) |

### Resting

Use a **fire ring** (the Look pointer on it, out of a fight) to rest 8 hours.
The game then fills every member's spell slots and PSP, brings STR back (but
a diseased member's), and a cleric or druid of 5th level or more among those
Okay casts Cure Disease, Remove Curse and Remove Paralysis on everyone, a
druid of 7th or more Neutralize Poison too. Anyone still **Poisoned** when the
rest ends dies.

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
2. **Then psionicists' Cell Adjustment** (5 PSP each: 1d4 HP and a disease
   cured), on the Diseased, then the wounded, while their PSP last.
3. **A night's natural healing:** each member heals **3 hit points plus CON's
   hit point bonus** (its bonus a level, [hit points](#hit-points): a warrior's
   in full, +1 at CON 15 up to +7, anyone else's at most +2), up to its most. CON 20 or more also regenerates through the
   8 hours.

Slots and PSP still fill to the most, STR still comes back, the 8 hours pass,
and a script's full rest is as the game has it.

So rest more than once to heal a badly hurt party with no priest, or keep cure
spells back for the night. The dice log shows each: `At rest: Seneca casts Cure
Light Wounds on Gerakis (1st-level slots: 1 left)` and `Gerakis rests 8 hours:
+3, +2 (CON 16) = +5, now 35/40 HP`.

*In Wake of the Ravager:* the same rules. The party rests at a fire ring, or for a night in a room
paid for at an inn, which is the same 8-hour rest; there is no camping anywhere else.

## Psionics

A power costs PSP to use, and one kept up costs more at the start of each
round; when the PSP run short, it drops.

Against a psionic attack (Psychic Crush, Ego Whip, Id Insinuation, Psionic Blast), everyone defends
with WIS − 7, Mind Blank's score, free and always on (at least 1; a monster with its level if that's
better). As the manual says, the game also picks the best defence mode a party member knows and has
the PSP for, at the manual's power score, and pays the mode's PSP for each attack it meets:

| Defence | Score | PSP | Guards |
|---|---|---|---|
| Tower of Iron Will | WIS − 2 | 6 | its owner |
| Mental Barrier | WIS − 2 | 3 | its owner |
| Intellect Fortress | WIS − 3 | 4 | its owner, and the party members a square from it (its owner pays) |
| Thought Shield | WIS − 3 | 1 | its owner |
| Mind Blank | WIS − 7 | none | everyone, always on |

A mode picked again at a level up scores 1 more each time. On a tie the cheaper is used, so Mental
Barrier before Tower of Iron Will; one that does no better than WIS − 7 isn't used. A kit's PSP
costs count ([psionicist kits](KITS.md#psionicist-kits)). The dice log names the defence and who paid (`Dag's
psionic defence (Intellect Fortress from Kael, 4 PSP): d15 = ...`). *Without the mod:* a mode
counted only once used from the USE screen, and then at 1 plus half its PSP, so Mind Blank and
Thought Shield never helped, and the others only at WIS 10 or less.

*In Wake of the Ravager:* the same.

Every character has psionic powers: a psionicist from all three disciplines, anyone else four
from its one discipline, used as a 1st-level psionicist. All know Mind Blank.

*Psychokinesis.* Mind over matter: force thrown at a foe, things hurled or torn apart, a body
held still, a barrier against blows.

*Psychometabolism.* Mind over body: the psionicist's own flesh made armour or a weapon, its
strength and speed raised, wounds and disease healed, life drawn from others or lent to them.

*Telepathy.* Mind against mind: foes dominated or struck by psychic attacks, the mind's own
defences against them, and the psionicist hidden from sight.

| Power | Discipline | PSP to use | Each round kept up |
|---|---|---|---|
| Detonate | psychokinesis | 18 | |
| Disintegrate | psychokinesis | 40 | |
| Project Force | psychokinesis | 10 | |
| Ballistic Attack | psychokinesis | 5 | |
| Control Body | psychokinesis | 8 | |
| Inertial Barrier | psychokinesis | 7 | 5 |
| Animal Affinity | psychometabolism | 15 | 4 |
| Energy Containment | psychometabolism | 10 | |
| Life Draining | psychometabolism | 11 | |
| Absorb Disease | psychometabolism | 12 | |
| Adrenalin Control | psychometabolism | 8 | 4 |
| Biofeedback | psychometabolism | 6 | 3 |
| Body Weaponry | psychometabolism | 9 | 4 |
| Cell Adjustment | psychometabolism | 5 | |
| Displacement | psychometabolism | 6 | 3 |
| Enhanced Strength | psychometabolism | (24 − STR) × 2 | 8 |
| Flesh Armor | psychometabolism | 8 | 4 |
| Graft Weapon | psychometabolism | 10 | 1 |
| Lend Health | psychometabolism | 4 | |
| Share Strength | psychometabolism | 6 | 2 |
| Domination | telepathy | 3, 8, 13 or 18 by the target's level | |
| Mass Domination | telepathy | 3, 8, 13 or 18 by the target's level | |
| Psychic Crush (attack) | telepathy | 7 | |
| Superior Invisibility | telepathy | 5 | 5 |
| Tower of Iron Will (defence) | telepathy | 6 | |
| Ego Whip (attack) | telepathy | 4 | |
| Id Insinuation (attack) | telepathy | 5 | |
| Intellect Fortress (defence) | telepathy | 4 | |
| Mental Barrier (defence) | telepathy | 3 | |
| Mind Bar | telepathy | 6 | 4 |
| Mind Blank (defence) | telepathy | 0 | |
| Psionic Blast (attack) | telepathy | 10 | |
| Synaptic Static | telepathy | 15 | 10 |
| Thought Shield (defence) | telepathy | 1 | |

*In Wake of the Ravager:* the same 34 powers at the same costs, and the same defences.

Psionic Blast leaves a victim that fails its save at a fifth of its hit
points; the wounds are imagined, so a party member gets them back as the fight
ends, and until then a blow that would kill it only knocks it out (it wakes
with them). Mind Bar gives 75% magic resistance to mind-affecting spells. Body Weaponry
makes unarmed blows 2d4, and Animal Affinity at least 1d10: a thri-kreen's
claws, not its bite. The Mind Bender, Kineticist and Titan Mind
[kits](#kits) change some costs.

## Equipment

**Weapons.** Most are wood, bone, stone or obsidian; plain ones of those hit
worse than metal ([hitting](#hitting)), and can break (1 chance in 160 after a
hit; not clubs or quarterstaffs). Weapons of every type come in several
materials, the short sword among them.

| Weapon | Damage | Against a large foe | Can backstab |
|---|---|---|---|
| Dagger | 1d4 | 1d3 | yes |
| Short sword | 1d6 | 1d8 | yes |
| Long sword | 1d8 | 1d12 | yes |
| Club | 1d6 | 1d3 | yes |
| Quarterstaff (two-handed) | 1d6 | 1d6 | yes |
| Axe | 1d8 | 1d10 | bone and obsidian ones (not metal) |
| Pick | 1d6+1 | 2d4 | yes |
| Great axe (two-handed) | 1d10 | 2d8 | no |
| Mace | 1d6+1 | 1d6 | no |
| Cahulaks (both hands) | 1d6 | 1d6 | no |
| Gythka (two-handed) | 2d4 | 1d10 | no |
| Polearm (two-handed) | 1d10 | 2d6 | no |
| Two-handed sword (two-handed) | 1d10 | 3d6 | no |
| Lotulis (two-handed) | 1d10 | 1d12 | no |
| Double spear (two-handed; gladiators only) | 1d8 | 1d8 | no |
| Trikal (two-handed; gladiators only) | 1d10 | 1d10 | no |
| Chatkcha | 1d6+2 | 1d4+2 | no: missiles never backstab |
| Bow (two-handed) | 1d8: the bow's own dice, whatever the arrows | the same | no |
| Sling | 1d4: the sling's own | the same | no |
| Staff sling (two-handed) | 1d3: a stinkpot | the same | no |
| Javelin | 1d6 | 1d6 | no |
| Darts | 1d3 | 1d2 | no |

A half-giant holds a two-handed weapon in one hand, with a shield or a light
weapon in the other (the switch *Half-giants' two-handed weapons*, on by default). Two heavy
weapons still can't be held at once, and cahulaks still take both hands. The inventory's "2
handed" is the weapon's type, not a limit.

### Size

Against a **large** target (a half-giant, a large monster such as the
Mountain Stalker, anyone Enlarged) a weapon rolls AD&D's dice for large
targets, the table's third column; its plus, STR and specialization are added
as before. Shillelagh does 1d6+1 against smaller foes and 2d4 against large
ones, Spiritual Hammer 1d4+1 and 1d4. A weapon's item box shows both
(`1D8-1/1D12-1`; a line too long for the row beside the box's INFO button shows the first alone); the
inventory and View Character show the first. Hold Person
and Charm Person don't work on a large target ([how spells
work](#how-spells-work)). [The creatures' table](CREATURES.md) (spoilers) gives
every creature's size (`Guard is too big for Hold Person -> unaffected`). The pick does the footman's
pick's 1d6+1 (the table), where the game had the horseman's 1d4+1. *Without the mod:* the game keeps
no sizes.

### Cahulaks

Cahulaks are two four-bladed heads on a rope, one in each hand, as Dark Sun's rules describe them. Their wielder
attacks one more time a round, with the off head, at the [two-weapon](#two-weapons)
penalties: −2 for the main head and −4 for the off, DEX's adjustment added but
never making it a bonus (a ranger in light armour has none, a Justifier in any, a Ghetto Fighter 0
and −2). A hit that does damage **tangles** a man-sized or smaller foe unless
it saves against petrification: it loses its next turn. Half-giants, large monsters,
anyone Enlarged, the bodiless (elementals, slimes, swarms, shadows) and a few
other beasts can't be tangled: who is too big, or has no body a rope could hold, is the mod's call,
and [the creatures' table](CREATURES.md) (spoilers) marks each. Twin-blades fight with them as with any two weapons, with no
penalty in light armour; Battle Dancers and Brutes can't use them.
*Without the mod:* a plain two-handed 1d6 weapon.

```
Lex attacks Templar with Bone Cahulaks (1d6): d20 = 16, needs 16+ (25%), hits AC 4, target AC 4 -> HIT
    THAC0 18, +3 STR, -1 bone, -4 cahulaks, off head at DEX 10 = 20
  Lex hits Templar for 12: 1d6 = [5] -1 bone +8 STR 20
    Lex's cahulaks tangle Templar? Save against petrification: d20 = 2, needs 19+ -> tangled: loses its next turn
```

### Gythka

The gythka's first swing each round is a **piercing attack** (*Thri-Kreen of Athas*' called shot):
it is at −4 to hit, and a hit that does damage opens a hole in the foe's hide, so every attack on
it is against an AC 1 worse until the fight ends (a wound for each such hit, never worse than AC
10). The round's other gythka swings are plain. It works for anyone with a gythka, foes too, and
on any foe. The wounds last to the end of the fight: nothing is kept on a character's sheet or in a
save. *Without the mod:* a plain two-handed 2d4/1d10 polearm.

```
Lex attacks Arena Guard with Bone Gythka (2d4): d20 = 18, needs 16+ (25%), hits AC 2, target AC 4 -> HIT
    THAC0 18, +3 STR, -1 bone, -4 piercing attack = 20
  Lex hits Arena Guard for 12: 2d4 = [1 + 4] -1 bone +8 STR 20
    Lex's gythka pierces Arena Guard: AC 5 till the fight ends (1 wound)
```

### Lotulis, double spear and trikal

Wake of the Ravager's weapons have their sequel's traits, for a character specialized in them (its
weapon spec chosen; mastery too). The **lotulis** and **double spear** have a head at each end: in a
round of two swings or more, the last goes to a second foe beside the wielder, on the first
target's side, if there is one (with none, the swing stays on the first); the double spear's second
head does 1 less damage, no less than 1. A **trikal**
hit that does damage **trips** a man-sized or smaller foe unless it saves against paralysis: it
loses its next turn (who is too big, as for the [cahulaks](#cahulaks)). A trikal also has a
polearm's [reach](#polearm-reach), for anyone who holds it. The double spear and
trikal are for gladiators only, as in the sequel. *Without the mod:* the game has none of them.

```
  Jenna hits Arena Guard for 14: 1d8 = [4] +2 specialized +8 STR 20
    Jenna turns the double spear's last swing from Arena Guard to Arena Guard, beside it (a specialist's second foe, 1 less damage)
  Jenna hits Arena Guard for 15: 1d10 = [5] +2 specialized +8 STR 20
    Jenna's trikal trips Arena Guard? Save against paralysis: d20 = 12, needs 13+ -> tripped: loses its next turn
```

### Stinkpots

The staff sling throws clay pots of burning sulphur, as AD&D's *Arms and Equipment Guide* has it:
1d3 damage against any size, and a target hit saves against poison or is **nauseated** for 1d3+1
rounds, −2 on its attack rolls (`Lex's stinkpot: Templar is nauseated, -2 to hit for 1d3+1 = 2 + 1
= 3 rounds`). Undead, and anything immune to poison, shrug it off. It is fumes, so Dispel Magic
doesn't end it. Grand mastery's damage: [Weapon specs](WEAPON-SPECS.md#grand-masterys-damage). *Without the mod:* the staff sling shot for 1d4, nothing
more.

### Polearm reach

A polearm held with no other weapon in the hands (a shield,
which only a half-giant can hold beside it, is fine; a bow in the missile slot
too) strikes a foe two squares away as well as an adjacent one: two squares
straight, or two across and one along, not two diagonally. The attack pointer
shows the sword over such a foe; it reaches over a creature in between, not
through a wall. Every polearm has it, ***Thornwall*** and ***Linebreaker*** too, and the trikal, a
polearm with three blades. Foes with polearms have the reach too. With a bow in the
missile slot, a click on a foe two squares away swings the polearm; from three
on, the bow shoots. *Without the mod:* a polearm strikes only an adjacent foe.

### Magic weapons by class

The magic weapons each class can wield, by the rules in [what each class may
use](#what-each-class-may-use). A character of several classes may wield those
any of its classes may, less what any class's limits forbid (a cleric's sphere,
a psionicist's weapons). Those the mod adds or changes are marked \* ([new
items](#new-items) says what they are).

**Every magic weapon,** by weapon spec: long swords Dragonsbane +4, Swiftbite +2, El's Drinker +2,
Dark Flame +2, Draketooth +1, Hornblade +1, Bloodwrath +1; short swords
Greenbright\* +2, Searing Blade\* +2, Shadowseeker\* +1, Mindshard\* +1, Stillwater\* +1; daggers Dag's Dagger +3,
Terror Blade +2, Galefang\* +2, Nightsliver\* +2, Hayneedle\* +1; axes Glasshewer\* +2, Drakejaw\*
+1, Soulcrusher +1, Axe +1; great axes Great Axe +3, Headsman\* +2; gythkas Gythka +3, Gythka +2\*,
Kreenfang\* +1; polearms Linebreaker\* +2, Polearm +1, Thornwall\* +1; maces Mace +2, Blackmace +1;
quarterstaffs Quarterstaff +2, Balk's Staff +1, Parting Staff +1; club Gutterknot\* +1; pick
Deepbiter\* +1; cahulaks Ironwhirl\* +2, Cahulaks +2\*, Emberlash\* +1, Cahulaks +1\*; bows Bow +2,
Phrain's Bow +1, Dunesong\* +1; slings Sling +2, Sling +1; staff sling Windlash\* +1; chatkchas
Skycutter\* +2, Chatkcha +1; and Wake of the Ravager's kinds: two-handed swords Great Sword\* +3, Great Sword\* +2,
Bone Great Sword\* +1; lotulises Lotulis\* +2, Lotulis\* +1, Obsidian Lotulis\* +1; double spears Double Spear\* +2,
Double Spear\* +1; trikals Trikal\* +2, Trikal\* +1; javelin Javelin\* +1; darts Darts\* +1.

| Class | Magic weapons | Its kits |
|---|---|---|
| Fighter | every one but the double spears and trikals (gladiators' alone) | **Ravager:** none of the bows, slings, Windlash\*, chatkchas, Dag's Dagger, Javelin\* +1 or Darts\* +1 (thrown) |
| Gladiator | every one | **Twin-blade:** none of the two-handed ones (great axes, gythkas, polearms, quarterstaffs, two-handed swords, lotulises, double spears, trikals, bows, staff sling), but the cahulaks, a blade in each hand. **Brute:** in melee only Great Axe +3, Headsman\*, the gythkas, the polearms, the quarterstaffs and Wake of the Ravager's two-handed swords, lotulises, double spears and trikals (not the cahulaks); any missile weapon |
| Ranger | every one but the double spears and trikals (gladiators' alone) | **Seeker:** only its sphere's, bows too: air, the daggers, the cahulaks, bows, slings, Windlash\*, the chatkchas, Javelin\* +1, Darts\* +1; earth, the metal, obsidian, stone and wooden ones (wooden bows; no bone, no slings); fire, the obsidian ones alone (no bow); water, the bone and wooden ones. It has no ranger's expertise with the bow either, unless the bow is its weapon spec |
| Thief | every one but the double spears, trikals and Javelin\* +1 | **Shinobi:** only Greenbright\*, Searing Blade\*, Shadowseeker\*, Mindshard\*, Stillwater\*, Dag's Dagger, Terror Blade, Galefang\*, Nightsliver\*, Hayneedle\*, the quarterstaffs, bows, slings, Windlash\*, the chatkchas and Darts\* +1 |
| Preserver | Hornblade +1 (a bone long sword the game lets preservers use), Dag's Dagger +3, Terror Blade +2, Galefang\* +2, Nightsliver\* +2, Hayneedle\* +1, Quarterstaff +2, Balk's Staff +1, Parting Staff +1, Sling +2, Sling +1, Windlash\* +1, Darts\* +1 | **Battle Mage:** also those of its chosen weapon spec |
| Cleric of air | every dagger (Dag's Dagger +3, Terror Blade +2, Galefang\* +2, Nightsliver\* +2, Hayneedle\* +1), Bow +2, Phrain's Bow +1, Dunesong\* +1, Sling +2, Sling +1, Windlash\* +1, Skycutter\* +2, Chatkcha +1, Ironwhirl\* +2, Cahulaks +2\*, Emberlash\* +1, Cahulaks +1\*, Javelin\* +1, Darts\* +1 | **Elementalist:** its second sphere's too |
| Cleric of earth | Dragonsbane +4, El's Drinker +2, Dark Flame +2, Bloodwrath +1, Greenbright\* +2, Searing Blade\* +2, Shadowseeker\* +1, Mindshard\* +1, Dag's Dagger +3, Terror Blade +2, Galefang\* +2, Nightsliver\* +2, Glasshewer\* +2, Soulcrusher +1, Axe +1, Great Axe +3, Headsman\* +2, Linebreaker\* +2, Blackmace +1, the three quarterstaffs, Gutterknot\* +1, Deepbiter\* +1, Ironwhirl\* +2, Emberlash\* +1, Bow +2, Phrain's Bow +1, Dunesong\* +1, Skycutter\* +2, Chatkcha +1, Great Sword\* +3, Great Sword\* +2, Lotulis\* +2, Lotulis\* +1, Obsidian Lotulis\* +1, Javelin\* +1, Darts\* +1 | **Elementalist:** its second sphere's too |
| Cleric of fire | Dark Flame +2, Bloodwrath +1, Searing Blade\* +2, Mindshard\* +1, Nightsliver\* +2, Glasshewer\* +2, Blackmace +1, Emberlash\* +1, Skycutter\* +2, Chatkcha +1, Obsidian Lotulis\* +1, Javelin\* +1 (not the obsidian Terror Blade: the game's own lists keep it from fire clerics) | **Elementalist:** its second sphere's too |
| Cleric of water | Stillwater\* +1, Hayneedle\* +1, Drakejaw\* +1, Gythka +3, Gythka +2\*, Kreenfang\* +1, Polearm +1, Thornwall\* +1, Mace +2, the three quarterstaffs, Gutterknot\* +1, Cahulaks +2\*, Cahulaks +1\*, Bow +2, Phrain's Bow +1, Dunesong\* +1, Bone Great Sword\* +1, Darts\* +1 (not the bone Swiftbite, Draketooth or Hornblade: the game's own lists keep them from water clerics) | **Elementalist:** its second sphere's too |
| Druid | every one but Great Axe +3, Headsman\*, the great swords, double spears and trikals | **Grove Warden:** only those its sphere allows, as a cleric of that sphere. **Lifebinder:** only Mace +2, Blackmace +1, the three quarterstaffs, Gutterknot\* +1, the slings and Windlash\* |
| Psionicist | Searing Blade\* +2, Mindshard\* +1, Stillwater\* +1, Dag's Dagger +3, Terror Blade +2, Galefang\* +2, Nightsliver\* +2, Hayneedle\* +1, Gutterknot\* +1, Bow +2, Phrain's Bow +1, Dunesong\* +1, Skycutter\* +2, Chatkcha +1, Darts\* +1; with a fighter, gladiator, ranger or thief class, also the metal short swords Greenbright\* +2 and Shadowseeker\* +1 (the game's lists give no psionicist a metal sword), Mace +2, Blackmace +1, Sling +2 and Sling +1, its other class's lists allowing them; with a cleric class, only those its sphere allows too (the Searing Blade and Mindshard with fire or earth, Stillwater with water) | — |
| Cleric with a fighter class | its sphere's, as a cleric of that sphere, and those the game's lists keep from that sphere's clerics alone (the Terror Blade with fire; Swiftbite, Draketooth and Hornblade with water) | **Battle Dancer** (an elf cleric/fighter): only the long swords and bows, whatever its sphere: Dragonsbane +4, Swiftbite +2, El's Drinker +2, Dark Flame +2, Draketooth +1, Hornblade +1, Bloodwrath +1, Bow +2, Phrain's Bow +1, Dunesong\* +1 |

**In Wake of the Ravager** the same rules hold: the sequel's weapons are usable by the classes
Shattered Lands' weapons of the same kind and material are (the Loader gives them Shattered Lands'
lists; Agafari Sage, of a kind and material Shattered Lands hasn't, by its rule for wooden weapons),
and the kits' rules as above. Its magic weapons,
by weapon spec ([where each is](ITEMS.md#magic-weapons-in-the-sequel); the mod's marked \*): long
swords Bloodletter +4, Metal Longsword +2, Obsidian Longsword +2, El's Drinker +2, Life Stealer +2,
Metal Longsword +1, Agafari Sage +1; clubs Toothed Club +2, Beast Club +2; daggers Sandstrider +3,
Stone Dagger +2, Metal Dagger +2, Stone Dagger +1, Metal Dagger +1; short swords Short Sword\* +3
(metal), +2 (obsidian), Shadowseeker\* +1 (Ar'Anda's), Short Sword\* +1 (metal); maces Promere Hammer +3, Jasmine +3, Bone Mace +2, Bone Mace +1;
axes Metal Axe +2, +1; great axes Obsidian Great Axe +3, Great Axe\* +2 (bone), +1 (metal); picks
Pick\* +3 (metal), +2 (stone), +1 (metal); quarterstaffs Quarterstaff +3, +2, +1, Staff Paralysis
+2; polearms Bone Polearm +3, Polearm\* +2 (bone), +1 (metal); gythkas Bone Gythka +3, +1; cahulaks
Bone Cahulaks +3, Cahulaks\* +2 (obsidian), +1 (bone); chatkcha Chatchka +1; bow Bow/Accuracy +3;
sling Sling +2; staff slings Staff Sling +3, Staff Sling\* +2, +1; two-handed swords Obsidian
Twohand Sword +3, Crystal Sword +3; lotulises Stone Lotulis +2, +1; double spears Wooden Double Spear
+3, +1; trikal Wooden Trikal +2; javelins Obsidian Javelin +2, Javelin Lightning; darts Darts +1; and
the Net +1 (no weapon spec: the game's own list).

| Class | The sequel's magic weapons |
|---|---|
| Fighter | every one but the double spears and the trikal (gladiators' alone) |
| Gladiator | every one |
| Ranger | every one but the double spears and the trikal |
| Thief | every one but the double spears, the trikal and the javelins |
| Preserver | the daggers (Sandstrider, the Stone and Metal Daggers), the quarterstaffs and Staff Paralysis, Sling +2, the staff slings, Darts +1 |
| Cleric of air | the daggers, the cahulaks, Chatchka +1, Bow/Accuracy, Sling +2, the staff slings, the javelins, Darts +1 |
| Cleric of earth | the long swords, the clubs, the daggers, the short swords, Promere Hammer, Jasmine, the Metal Axes, Obsidian Great Axe +3, Great Axe\* +1, the picks, the quarterstaffs and Staff Paralysis, Polearm\* +1, Cahulaks\* +2, Chatchka +1, Bow/Accuracy, the two-handed swords, the lotulises, the javelins, Darts +1, Net +1 |
| Cleric of fire | Obsidian Longsword +2, Short Sword\* +2, Obsidian Great Axe +3, Cahulaks\* +2, Chatchka +1, the two-handed swords, the javelins |
| Cleric of water | Agafari Sage, the clubs, the Bone Maces, Great Axe\* +2, the quarterstaffs and Staff Paralysis, Bone Polearm +3, Polearm\* +2, the gythkas, Bone Cahulaks +3, Cahulaks\* +1, Bow/Accuracy, Darts +1, Net +1 |
| Druid | every one but the great axes, the two-handed swords, the double spears and the trikal |
| Psionicist | the daggers, Short Sword\* +2, the clubs, Chatchka +1, Bow/Accuracy, Darts +1; with another class, also those its other class's lists allow, as in Shattered Lands |

### Armour

Armour is worn in pieces (chest, arms, legs, a helm), each lowering AC by
its own amount, and a shield and DEX lower it more (but not against an attack
[from behind](#from-behind-and-backstabs)). **Helms give AC 1** (the switch *Helms give AC 1*, on by
default), the game's and the mod's, shown on View Character, the inventory and as `AC BONUS:1` in a
helm's box. *Without the mod:* helms count as armour but give no AC. The inventory screen's AC line counts them all; the
Loader's Characters tab shows the AC of the last attack and what made it.

### Protection

Rings and cloaks of protection give +1 AC and +1 on every
save, by AD&D's rules: two rings don't add up (the better counts, the left
hand's if they're equal); a ring gives no AC with magical armour (its saves
still count), so with a ring on, leather +1 gives the same AC as plain
leather (its +1 gained, the ring's 1 lost); a cloak does nothing with magical or metal armour or a shield
(leather, bone and plain helms are fine), and still adds to a ring. A cloak isn't armour: any class may wear one, druids too.
**Bracers of Defense** give their AC (8, 6, 5, 4 or 2), and the mod's two
**robes** their plus, only with no armour worn, and a preserver casts in
either. These are rare finds.

### Acid

Some monsters' acid or corroding touch (the Rampager's acid, the Babau's touch) can destroy worn
armour or a held weapon. Each item gets AD&D's saving throw against acid by its material: wood 8,
bone 11, stone and obsidian 5, metal 13, leather 10, cloth 12, less its plus and 1 more for a magical
power; any item uses the game's own number where that's easier, so no item is worse off (leather
armour goes from 0% to 55%). At most one piece of armour is lost to a hit. The dice log shows every
check. *Without the mod:* an item without a magical power is destroyed outright, plus or no plus.

### New items

The mod adds items the game never had, or never placed: here is what each
is, not where it is ([Items](ITEMS.md) lists that, with spoilers, for those
who want it). The magic weapons the mod adds or changes are marked \* in [magic weapons by
class](#magic-weapons-by-class). *In Wake of the Ravager:* the mod's weapons and the Bone Helm are
in its shops and on its people, two shops sell Bracers of Defense AC 8, and the sequel's own bracers are
Bracers of Defense too: its plain pair AC 9, its +1 AC 4 and its +3 AC 2 ([the mod's
gear](RAVAGER.md#the-mods-gear-in-the-sequel)); the rest come with a party taken across.

**Mundane:**

| Item | What it is |
|---|---|
| Bone, obsidian and metal short swords | 1d6; the game has no short sword |
| Bone and obsidian axes | 1d8 |
| Bone, obsidian and metal great axes | 1d10, two-handed |
| Bone and metal daggers | 1d4; the bone one is the only dagger a water cleric can use |
| Obsidian and metal maces | 1d6+1 |
| Metal pick, metal polearm, metal cahulaks | the game's, in metal |
| Obsidian cahulaks | the game's cahulaks, in obsidian: earth, fire and air clerics may use them |
| Bone Scale Arm Armor, Leg Armor and Bone Helm | the rest of the bone scale set whose chest piece the game has |
| Helm | a leather helm |
| Two-handed sword | Wake of the Ravager's: obsidian, metal or bone (the bone one a water cleric's), 1d10 (3d6 against a large target), two-handed |
| Lotulis | Wake of the Ravager's: stone, metal or obsidian (the obsidian one a fire cleric's too), 1d10 (1d12 against a large target), two-handed, two-headed ([above](#lotulis-double-spear-and-trikal)) |
| Double spear, trikal | Wake of the Ravager's, for gladiators only: wood, 1d8 and 1d10, two-handed ([above](#lotulis-double-spear-and-trikal)) |
| Javelin, darts | Wake of the Ravager's, thrown from the missile slot: javelins (obsidian or metal) 1d6, one a round; darts 1d3, two a round; a specialist throws either faster ([rates of fire](WEAPON-SPECS.md)) |

New characters with weapon specialization start with a plain weapon of their
chosen type, often one of these.

**Magic weapons** ([magic weapons by class](#magic-weapons-by-class) says who can wield them):

| Item | What it is |
|---|---|
| Greenbright | metal short sword +2 |
| Searing Blade | obsidian short sword +2 whose blade burns what it hits: 2d6 fire damage, a save for half |
| Shadowseeker | metal short sword +1: its wielder sees the invisible |
| Mindshard | obsidian short sword +1 |
| Stillwater | bone short sword +1 |
| Galefang | metal dagger +2 |
| Nightsliver | obsidian dagger +2 |
| Hayneedle | bone dagger +1 |
| Glasshewer | obsidian axe +2 |
| Drakejaw | bone axe +1 |
| Headsman | metal great axe +2 |
| Kreenfang | bone gythka +1, two-handed |
| Linebreaker | metal polearm +2 |
| Thornwall | bone polearm +1 |
| Gutterknot | club +1 (the game has no magic club) |
| Deepbiter | stone pick +1 |
| Cahulaks +1 | bone cahulaks +1 |
| Emberlash | obsidian cahulaks +1 |
| Ironwhirl | metal cahulaks +2 |
| Windlash | staff sling +1 |
| Dunesong | bow +1 |
| Skycutter | chatkcha +2 |
| Great Sword +3, Great Sword +2 | metal two-handed sword (Wake of the Ravager's kind), two-handed |
| Bone Great Sword +1 | bone two-handed sword +1: a water cleric can wield it |
| Lotulis +2, Lotulis +1 | metal lotulis +2, stone lotulis +1, two-handed, two-headed ([above](#lotulis-double-spear-and-trikal)) |
| Obsidian Lotulis +1 | obsidian lotulis +1: a fire or earth cleric can wield it |
| Double Spear +2, Double Spear +1 | wooden double spear, two-handed, two-headed; gladiators only |
| Trikal +2, Trikal +1 | wooden trikal, two-handed, a specialist's hit trips, reaches two squares; gladiators only |
| Javelin +1 | obsidian javelin +1, thrown from the missile slot |
| Darts +1 | darts +1, thrown from the missile slot, two a round |

The game's own Gythka +1 and Cahulaks +1 are a Gythka +2 and a Cahulaks +2
with the mod (the cahulaks still cast Cause Light Wounds on a hit). The game's
own Polearm +1, which it never placed, can be found now.

**Other magic items:**

| Item | What it does |
|---|---|
| Ring of Protection +1 (two), Cloak of Protection +1 | +1 AC and +1 on every save ([protection](#protection)) |
| Bracers of Defense (five pairs: AC 8, sold by Kalzith, and 6, 5, 4 and 2) | their AC with no armour worn; a preserver casts in them |
| Ashen Robe | worn on the chest by preservers, psionicists and druids, not armour: AC 1 better with no armour, +1 on saves against spells |
| Veiled Robe, a robe of the Veiled Alliance | the same, AC 2 better, +1 on every save, and a wizard spell slot more at spell levels 1, 2 and 3 |
| Inixhide | leather chest armour +1 |
| Gutterward | a wooden shield +1: AC 2 better in a hand |
| Ironbulwark | a metal shield +3, the game's only metal shield: AC 4 better in a hand |
| Warden's Chest, Arms, Legs and Helm | plate armour +1 in four pieces: the chest 4 points of AC better, the arms and legs 3 each, the helm 2 (a helm's AC 1, +1): 12 better as a set, so AC 10 becomes −2 before DEX; the chest gives Resist Fire, the helm Cloak of Bravery, while worn |
| Chitinward, Chitinward Arms and Legs | armour only a thri-kreen can wear, of no material and not armour to the class rules: +1, the chest 2 points of AC better and the arms and legs 1 each, so a thri-kreen's AC 5 becomes 1; Wake of the Ravager has a greater set, +2 (AC 5 to −2), its chest giving Free Action |
| Arrowbane | a circlet: Protection from Normal Missiles while worn; not armour |
| Girdle of Back Defense | a belt: no enemy gets the bonuses for attacking its wearer from behind, and no backstab |
| Golden Girdle of Urnst | a belt: AC 3 better against long and short swords |
| Amulet of Magic Resistance | 15% magic resistance, added to any the wearer has |
| Sunking Crown | a crown: Protection from Evil while worn; not armour |
| Cloak of Elvenkind, Boots of Elvenkind | help a thief or ranger [hide and move silently](#hiding-in-shadows); thieves and rangers only |
| Boots of Speed | in a fight, double movement and AC 2 better while the wearer can move (not Stuck, Paralyzed or Slowed); anyone may wear them |
| Tome of Understanding | read from the inventory as a scroll: +1 WIS for good (at most 25) |
| Kalzith's six scrolls | Shield, Burning Hands, Blur, Cat's Grace (with the new spells on), Lightning Bolt and Haste, sold by Kalzith: spells the game has no scroll of |
| Defilers' scrolls | a scroll of any preserver spell (the game's 69, and the new ones with the new spells on), carried by a defiler 1 time in 20 and found on its body; the arena's defiler in the champions' bout always has one, of Fogbolt, Spook or Reflected Image (of the game's own spells with the new spells off) |
| Chill, Shocking and Vampiric Arrows | made only by a [Spellarcher](#multiclass-kits) from its own spells, one a slot; they last until shot, and only a Spellarcher carries them (their item box's INFO lists the SPELLARCHERS:) |
| Fine Bow | a Spellarcher's own bow from the start: +1 to hit, not magic |

The game's own Grey's Scale arm and leg armour is AC 3 each with the mod (2
without).

![Gerakis's pack with the bone scale set: the chest, arm and leg pieces, and the Bone Helm under the pointer with its name, beside his half-giant gladiator's painting](docs/bonescale.png)

## Quality of life

What the mod adds to the game's screens, keys and look, as you meet them in play. Each change, its
switch and whether the sequel has it are listed in [Features and rules](FEATURES.md). Running the
game and the Loader's window (the dice log, the characters' sheets, the dialogue, the
[journal](README.md#the-journal-tab) and its quests) are in the README: [running
it](README.md#running-it-windows), [the Loader's window](README.md#the-loaders-window) and
[reports](README.md#crash-freeze-and-item-reports). The engine, the picture and the music device
are in the README too: [DOSBox-X or GOG's DOSBox](README.md#dosbox-x-or-gogs-dosbox).

### The combat log on the map

The [dice log](DICE-LOG.md)'s lines are shown in the game itself, in a panel over the map's lower
right, from the first start. **L** on the map hides it, and **L** again shows it, in a fight or out
of one, whenever you want to read back. It never waits for a click, and stays shown or hidden as you
left it.

- **Its look.** The Loader's colours: hits green, misses grey, damage amber, saving throws blue. The
  party's names are in their colours and the monsters' in red. The font is a small one of the
  Loader's: 7 lines where the game's own font fits 6.
- **Its top line.** In a fight, the round and who is still to act (`Round 2: Gerakis, then Cermak,
  Cilla`). Out of one, how long the game has run (`Day 47, 14:20`, the game's own clock, kept in
  saves). Between arena fights, the arena's [count of
  fights](HOW-THE-GAME-WORKS.md#the-arenas-count-of-fights) (`Arena fights: 4`), until the party has
  escaped Draj.
- **Out of fights** the lines with a roll go in too: a thief's skills, a scroll learnt, a new
  level's hit points.
- **How much it says** is the Options tab's choice (or the panel's level button):
  - *at the least*: what came of each attack and spell (`Rampager hits Defiler for 4`);
  - *in short* (the default): each roll, what it needed and the damage (`Rampager hits Defiler for
    4 (20 vs 16+)`: the d20 and the roll it needed);
  - *in detail*: every line, as in the log, with each attack's THAC0 and its parts.

  A spell that [rolls to hit](#how-spells-work) and Turn Undead read as hits and misses.
- **The panel** keeps the last 200 lines. Drag its scrollbar, click above or below the handle for a
  page, or turn the mouse wheel over it (on Windows). Scrolled back, it stays put, and a **Latest**
  chip counts the new lines: click it to follow again. Clicks on the panel are its own: the party
  doesn't walk there.
- **Its buttons**, on the top line: **L** hides it; the level (**Least**, **Short**, **Detail**; the
  Options tab follows); **-** and **+** change its size. Collapsed, it is one line, the newest; then
  seven lines; expanded, 12 lines with the filters **All**, **Party**, **Damage** (hits, damage and
  deaths) and **Saves** (saving throws and magic resistance). Its size is remembered.
- **Out of the way.** While a window, a screen, a menu or a talk is up (the save and load windows,
  the inventory, a member's END menu), the panel is put away, so it never covers them. It is back
  when the map is. A window the game opens over the map hides it until it closes. Expanded, it covers
  the game's damage numbers there.

![The combat log in short as an ambush at the slave pens' fountain is played with Tab and Enter, the party in its class outfits: Ester's dance, Lex's hit on the Templar, the Arena Guards' arrows at Seneca, Jenna hidden and striking from behind, Ester's kill and Seneca hidden, each line as it happens](docs/combat-log-live.gif)

![The combat log in detail, expanded, in round 3 of the ambush: an Arena Guard's arrow at Jenna with the d20, the roll needed and the AC it hits, the THAC0's make-up under it (THAC0 18, +2 DEX = 16), Jenna's hit points after it, then her turn: her try at hiding in shadows, d100 = 81 against 52 or less (a Stalker's, not halved indoors), seen](docs/combat-log-detail.png)

![The combat log expanded in round 3 of the ambush, in short: its small font under the All, Party, Damage and Saves filters: Seneca unable to hide with the Templar beside her, an Arena Guard's hit and miss on Jenna, her hit points after them, and her turn, when her try at hiding is seen (81 vs 52 or less)](docs/combat-log-expanded.png)

### Looking at a monster

In a fight, Look at a monster. The game's small box, under its name and level, also shows:

- its hit points and AC (`HP 15/15 AC 2`);
- its THAC0 and its alignment in two letters (`THAC0 17 AL TN`);
- its magic resistance (`LEVEL: 3 MR 30`);
- its most important defence (`NEEDS +1 WEAPON`, `IMM FIRE COLD`, `NO CRUSH`, `HALF FROM WPNS`,
  `UNDEAD`);
- then its own status lines.

Closing the box shows the rest in the game's dialogue window: the weapons it needs, the damage it's
immune to or takes half of, the spells that don't work on it and what its hits do. The AC is the one
the game last used against it; until something has attacked it, it is worked out as the game would
(armour, shield, DEX). The dice log gets the same lines (`Look: ...`). What the defences mean:
[monsters](#monsters).

![The Look box on a Zombie in the slave pens: LEVEL: 2, then HP 10/10 AC 8, THAC0 19 AL TN and IMM POISON added](docs/look-box.png)

### Names over figures

In fights and out, for the party and the monsters, in the game's lettering:

- **A spell's name** floats over its caster for a second and a half as it is cast (a weapon's spell
  on a hit too).
- **"Miss"** floats over anyone an attack misses.
- **A charge used** floats over its owner in light blue for three seconds ("Armor: 7 left",
  "Reflected Image: 2 left", "Armor ends").
- **The arrows left** float over a party archer after its shot ("Arrows: 17 left", "Stones" for a
  sling, "Out of arrows"). They show only for a missile weapon that shoots ammunition (a bow, a
  crossbow, a sling's stones), not a thrown chatkcha. An archer whose quiver runs dry in the middle
  of its shots keeps its turn, to walk, fight hand to hand or end it.

Up to four show at once. Long names are shortened ("Lesser Water Elem."). Near the top of the screen
a name goes under the figure's feet.

![Three misses in the ambush at the slave pens' fountain: "Miss" over Jenna, Ester and Lex as the Arena Guards' arrows and the Templar's blow go wide](docs/floating-names.png)

![An arena fight with Sligs: "Armor: 9 left" in light blue over Gerakis as a Slig's blow uses one of Armor's charges](docs/floating-charges.png)

### Choosing an enemy: Tab and Enter

In a fight, on a party member's turn, **Tab** chooses an enemy, the nearest first, then the next
(**Shift+Tab** goes back). A red ring on the ground marks it (the Options tab can turn the ring
off), the view scrolls to it if it is out of sight, and the log names it. **Enter** then attacks it,
as clicking on it does, walking up first when it is out of reach, even where another figure stands
in front of it. You can attack without aiming the mouse at all. What to roll to hit it: [the chance
shown before the swing](#the-chance-shown-before-the-swing).

![An arena fight, a Slig chosen with Tab and the red ring under it](docs/rings.png)

### Showing what can be used: Alt

Hold **Alt** on the map, out of a fight. A gold ring appears on the ground under everything in view
that a click does something with, and the four nearest the pointer have their names over them. Move
the pointer and the names move to what is nearest it. Let go of Alt and all of it is gone.

What gets a ring:

- **people to talk to**, their names in pale gold;
- anyone else on another side than the party's (guards with nothing to say, monsters), named in
  red: there is nothing to do with them but fight;
- **doors**, each leaf (the look pointer opens and closes them);
- **chests, bags and other containers**, and **bodies**;
- **items lying on the ground**;
- **things a script answers to**: a haystack that can be searched, a button, a lever, a fountain a
  pot can be filled at.

Plain scenery gets nothing, nor does the party, and a secret door stays secret. A thing the game has
no name for is ringed without one.

Walking and clicking work as ever while Alt is held. In a fight Alt does nothing: the ring there is
the red one under the enemy chosen with Tab, and a fight that starts while Alt is held takes the
gold rings and the names away. The marks cost some speed while they are up (a walking party is about
a sixth slower). Alt with another key is still what it was (Alt+Enter is DOSBox's full screen). If
Alt reads as held for 30 seconds on end, the marks go until it is let go, so a key left "held" by
switching windows can't leave them up.

![The slave pens' guard room with Alt held: gold rings under the bag, the chest, a door's leaf, the barred wardrobe and everyone in the room, and the names of the four nearest the pointer: Bag and Chest in pale gold, Templar and Guard in red](docs/show-usable.png)

### The map, the view and the pointer

- **Scrolling.** Press the mouse wheel on the map and move the mouse: the map moves with the
  pointer, as if dragged, in fights too. The game still scrolls when the pointer touches the
  screen's edge, and brings the view back to whoever's turn it is. Turning the wheel does nothing
  (in DOSBox-X too, where it would have walked the party, in both games). The view can't be zoomed
  in DOSBox: the game draws a 320 by 200 screen at one scale, built into its drawing code.
- **The view in fights** moves only once a walking figure has gone off the screen, to bring it back.
  *Without the mod:* it moved after a figure as soon as it came near the screen's edge, a step at a
  time, so the view drifted after every figure that walked. Out of fights the view follows the party
  as the game has it.
- **The whole party in view.** A game starts and loads with the whole party on the map, and stays so
  after a fight. **6** still gathers the party into the leader, until the next fight or load.
  *Without the mod:* the party shows as one figure, the leader, until you press **5**, and is
  gathered back after every fight and in saves made that way.
- **The pointer in scenes.** In the intro and the other scenes (the logos, the king's decree, the
  arena gate) the game's own pointer follows the mouse, and a click skips a scene as a key does, at
  once, even in a logo's long hold (as in Wake of the Ravager; a key still waits for the hold's
  end). The grey screen after the intro, where the game held for 5 seconds while the intro's song
  faded out, lasts 1 second now: a script's change of song fades over 1 second wherever it comes.
  *Without the mod:* no pointer, and only a key skips.
- **Where the pointer starts.** In the middle of the screen. It stays where you leave it from one
  screen to the next, moves as far each way, and in a window as fast as your desktop's pointer, fine
  enough to place an item where you mean. *Without the mod:* it started at the screen's right edge,
  and moved half as far up and down as across.

![The game's pointer in the SSI logo before the intro, and on the king's decree that opens a new game](docs/scene-pointer.png)

### Keys on the screens: T, S, M, U and I

- **T and Shift+T: looting.** With a body's (or a chest's) window open, **T** takes everything in it
  and **Shift+T** everything but plain weapons (no plus and no power). Each thing goes into the
  first backpack, in the party's order, with a free cell. What doesn't fit stays, and so do the
  plain weapons for Shift+T (press T to take them too). The purse jingles, and the dice log says who
  took what (`Lex takes Slavepen key, Grapes, Guava (4), Obsidian Bloodwrath +1`). *Without the
  mod:* two clicks a thing, a body at a time.
- **S: selling plain gear.** On a shop's screen, **S** offers to sell everything plain in the
  backpack of the party member on show: weapons, armour, shields and clothing with no plus and no
  magic. What the member wears or holds stays, and so do ammunition, anything of metal, magic, keys,
  scrolls, food, water, gems, quest items (the cooked vulture, say) and what the shop won't buy. The
  shop asks with its own sell box, the total on it (`I'll give you 95$`). **TAKE IT** sells the lot,
  each thing at what the shop would pay for it alone (60%: [shops](#shops)), and the screen shows
  SOLD! with the money and the backpack as they are now. **LEAVE IT** keeps everything. The shop
  stays open either way. With nothing to sell, NOTHING TO SELL shows under the figure. The dice log
  lists the sale (`Gerakis sells 9 things for 95 ceramic pieces: Wooden Club 1, Bone Axe 4, ...`).
- **M** on the map opens the overhead map, and **M** again closes it. The game's own **O**, which
  opened it and couldn't close it, does nothing on the map now: **M** is the one map key.
- **U** and **I** open the USE and inventory screens, and close them when pressed a second time.
  **U** on the inventory, or **I** on USE, switches to the other, as in the game.
- **F10** in a fight takes a move back: [moving in a fight](#moving-in-a-fight).

### Shops

The party leader's CHA lowers what shops ask, 5% at CHA 18 to 40% at 25 ([ability
scores](#ability-scores)), and shops pay **60%** of an item's price. A magical item sold goes into
the merchant's pack, to be bought back. *Without the mod:* shops asked and paid the full price, and
destroyed whatever the party sold.

### What the screens show

**The inventory screen's right-hand panel**, in the game's own lettering:

- above STR, the **THAC0** and the five **saving throws** (`PPD`, `RSW`, `PP`, `BW`, `SP`);
- each weapon's THAC0 at the end of its damage line (`T14`);
- for a character with thief levels, six **thief skills** (`PICK`, `LOCK`, `TRAP`, `SLNT`, `HIDE`,
  `CLMB`), and for a ranger its `SLNT` and `HIDE`;
- DEX's **reaction adjustment** (`REAC +4`) and **defensive adjustment** (`DEF -5`);
- the **AGE** ([ages](#ages)).

**View Character** gets the saves under the item icons, and **MOVE** and **THAC0** beside HP and PSI.
For a character of several classes, its experience line names the class that goes up next (`EXP:
87230 (90000 Pr)`).

![The inventory screen's panel in the game: THAC0 and the saves at the top, then Cilla's age; her thief skills (move silently and hide in shadows among them) beside the abilities, her DEX reaction and defensive adjustments, a sling and a long sword](docs/inventory.png)

![A ranger's panel (Gerakis made a ranger for the picture): move silently and hide in shadows, for hiding to backstab, where a thief's go](docs/inventory-ranger.png)

![The View Character screen: the saves labelled under the item icons, and MOVE and THAC0 beside HP and PSI](docs/view-character.png)

![View Character's experience line for a fighter/thief, (110000 T), and a fighter/preserver/thief, (90000 Pr)](docs/xp-next.png)

They are the numbers as they stand, worked out as the game's own attack and saving throw routines
do. They are brought up to date each time the screen is drawn (a spell that starts or ends shows the
next time the screen opens).

- **THAC0**: the classes' best (a kit's warrior THAC0 with its chosen weapon), less STR's to-hit
  adjustment (DEX's for a missile weapon), the weapon's plus or its material's penalty, its weapon
  spec's to-hit, a kit's, the two-weapon penalty for the hand, Bless and Prayer, Curse, Slow and
  Graft Weapon. That is the number at the end of each weapon's damage line. The THAC0 at the top is
  the character's base THAC0 (the classes' best, before any weapon), as on the character sheet. What
  depends on the target (from behind, a Blurred target) is left out; the dice log shows it on each
  attack.
- **Saves**: the d20 each needs, less what the game adds to every save (rings and the cloak of
  protection, Bless, Prayer, Barkskin, Spirit Armor but on PPD, the Save penalty, and on PPD CON's
  adjustment). What depends on the spell or its caster (WIS against mind spells, Protection from
  Fire...) is left out. They show between 2 and 20.
- **Thief skills**: as they stand, with no equipment penalty ([how the game works them
  out](HOW-THE-GAME-WORKS.md#how-the-game-works-out-thief-skills)), at most 95; 0 for a skill an
  effect rules out or when the thief isn't Okay; 100 for one an effect makes certain. A worn belt's
  5 and, with hiding, a cloak's and boots' 10 are included. The situation's bonus (a hard lock) is
  left out. Hear noise and read languages are left out for want of room.
- **REAC**: −6 at DEX 1 to +5 at 24-25, the number initiative uses and the [two-weapon
  rule](#two-weapons) adds. **DEF**: +5 at DEX 1 to −6 at 24-25, counted in AC already, and the
  other way round on saves against what can be dodged.
- **The next level's class**: each class is its first letter (C, D, F, G, R, T), the preserver's Pr
  and the psionicist's Ps. Two that go up at the same XP are both named (`(20000 Pr/T)`), and a class
  at its highest level never is. A character of one class, or a human, shows the line as the game
  has it.

The Loader's Characters tab shows the same THAC0 and saves. Without the Loader the game's own
numbers come back.

**The USE screen** shows, at the top of the panel under the spells, how many spells of the level on
show the selected character can still cast, and the most after resting, for the list on show:
`SPELLS LEFT`, then `WIZ` on the MAGE list or `PRI` on the CLERIC list, as `left/most` (`PRI 3/5`).
The numbers are the Characters tab's, WIS bonus included. They go down as spells are cast, and back
up after resting. A preserver in armour reads `NO SPELLS IN ARMOUR` instead ([spell
slots](#spell-slots)).

![The USE screen with K'ratchek's spell slots: a 2nd-level druid, five first-level slots](docs/use-slots.png)

**Item boxes** (right-click an item on the inventory screen):

- an item that casts a spell with charges (the wands, the Storm Ring, the necklaces) shows how many
  it has left, counting down as it's used;
- a cloak's, boots' or belt's box shows what it adds to thief skills;
- a plain weapon of a weaker material shows its to-hit penalty ("Hit -3" wood, "Hit -1" bone, "Hit
  -2" stone and obsidian; not for clubs, staves or the chatkcha, nor metal or a weapon with a plus:
  [weaker materials](#what-each-class-may-use)), and the Spellarcher's Fine Bow "Hit +1";
- a weapon shows its dice against a large target too ([size](#size)).

![The Wand of Missiles' item box in the game: 65000 coins, "Wand of Missiles", "Charges: 50"](docs/wand-charges.png)

![A Stone Dagger's item box in the game: "Stone Dagger", "1D4-1/1D3-1" (a dagger does less to a large target: creature size), "Hit -2"](docs/hit-line-box.png)

**A scroll.** Clicking a scroll's spell icon in its item box gives the result on the line under the
paper doll: YOU LEARN THE SPELL, YOU ALREADY KNOW THIS SPELL, YOU FAIL TO LEARN THE SPELL, TOO MANY
SPELLS OF THAT LEVEL, or a Shinobi's YOU CAN NOT READ THE SCROLL and THAT IS NOT A SHINOBI SPELL.
*Without the mod:* the game wrote these there too, but they never reached the screen. *In Wake of
the Ravager:* the same messages come up in the game's own message box over the inventory, for a few
seconds.

**The Effects screen** (Current Spell Effects) shows more in its lower panel and under the pointer:

- **Kits and weapon specs**: each kit (`KIT: RAVAGER`; the game's own party's features with no
  prefix, `SHADOW-WALKER`), a thief's chance to read languages (`READ LANG. 35%`: a Shinobi reads a
  scroll with it), then the weapon specs, a page at a time ([changing class](KITS.md#changing-class)
  has pictures).
- **Charges left**, with the pointer on a spell that lasts a number of uses: IMPROVED AC (4 CHARGES)
  for Armor, MIRROR IMAGES (3 CHARGES), REFLECTED IMAGE (2 CHARGES).
- **Enlarge's damage**: ENLARGED (+90% DICE) from a 9th-level caster ([how spells
  work](#how-spells-work)). The inventory's damage doesn't count it; each hit's dice log line does.
  A second Enlarge on someone enlarged adds nothing.
- **The armour spells' AC**: BARKSKIN (AC 3) from a 12th-level druid (Barkskin 6 less a quarter of
  the level, Flesh Armor 10 less the psionicist level, Magical Vestments 5, 1 better for each 3
  levels above 5). Armour already better is kept.
- **A click on a spell's icon leaves the spell on**; a psionic power still ends, as that is how a
  power is stopped. *Without the mod:* a click on an effect's icon ended it, so a stray click lost a
  spell.

*In Wake of the Ravager:* the effect's own name carries the charges (ARMOR (14 CHARGES)). An item's
power, which the game gives a stray count, shows none there either. Reflected Image's Mirror Images
take its name there too (REFLECTED IMAGE (1 CHARGE)), and the Enlarge and armour spells' lines below
are the same.

![The Effects screen for Cilla: the pointer on Armor's icon, and IMPROVED AC (10 CHARGES) at the foot; her own feature, SHADOW-WALKER, below](docs/effects-charges.png)

### Saving and loading

- **40 saves.** The save and load window holds 40, on four pages of ten, and a fifth page,
  **QUICK**, that fills itself. The **PAGE 1** to **PAGE 4** and **QUICK** buttons under EXIT, or
  **PgDn** and **PgUp**, show a page. The window opens on the page last shown (never on QUICK by
  itself). In the load window an empty page shows with **LOAD** greyed. Page 1 is the game's own
  `SAVE01.SAV` to `SAVE10.SAV` (in the game folder or GOG's `cloud_saves`). Pages 2 to 4 are
  `SAVB..`, `SAVC..` and `SAVD..`, and the QUICK page `SAVQ..`, beside them; the game started
  without the Loader doesn't see those. *Without the mod:* 10 saves.
- **Quick save: F5.** On the map, **F5** saves the game at once: no window, no name to type. The
  game stands still for a third of a second, **Quick save** floats over the leader, and the dice log
  says which (`Quick save: "Quick - Day 3, 14:20" (the QUICK page, slot 2)`).
- **Quick load: F9** opens the game's own LOAD window on those saves, the newest chosen: **Enter**
  (or LOAD) loads it.
- **Autosave.** The game saves by itself a few seconds after the party comes into another area
  (`Auto - Day 1, 16:31 - The arena`) and after a fight ends (`Auto - Day 1, 08:56 - after a
  fight`; at most one a minute, so the arena's waves don't fill the page). An autosave due during a
  quick save or quick load waits until the game is back on the map and ready. When the Loader sees
  a save loaded, it drops any autosave that was waiting.
- **The QUICK page.** Its first five rows are the quick saves and the last five the autosaves. Each
  kind fills its empty rows and then writes over its oldest, so the last five of each are kept. They
  are saves like any other, and load in the game started without the Loader's window too.
- **When nothing is saved.** Never in a fight (the game itself saves none there: F5 says so in the
  dice log), nor while a window, a talk, a screen or a menu is up; there F5 and F9 stay the game's
  keys. With less than 4 MB free on the disk no quick save or autosave is made, and the dice log
  says so. The game's own F1 (its SAVE window) and F2 (LOAD) work as always.
- **A save you want to keep** belongs on pages 1 to 4, where nothing is written over: load the
  quick save and save it there. For the same reason the QUICK page's saves are not copied to the
  Loader's [named saves](README.md#named-saves).
- **The switches.** Quick save and autosave each have a box in the Options tab's **Saves** section,
  and take effect at once. With no Loader window (the dice log run on its own, or the game started
  without the window), a change to `autosave` or `quick_save` in `settings.json` is taken within a
  second, with no restart (the dice log on its own prints a line saying so). With quick save off,
  F5 and F9 are the game's own: F5 draws the view again, and F9 breaks the camp of the game's rest
  (where the Loader leaves both to the game anyway).
- **29 characters.** The roster keeps up to 29 characters made with CREATE CHARACTERS (and those
  dropped back to it), and the ADD window scrolls through them all. They are in the game's own
  `CHARSAVE.GFF`, numbers 1 to 29. The game started without the Loader reads only 1 to 19; the
  others come back with the Loader. The game saves a new character under the highest free number, so
  the first ten after the 19th go to 20 to 29. The patched game also fixes DELETE in a scrolled
  roster, and new characters' thief skills ([bugs fixed](GAME-BUGS.md#making-and-keeping-characters)).
  *Without the mod:* 19, and a 20th is refused. *In Wake of the Ravager:* the sequel's roster holds
  40.

![The load window on page 1 (left): the game's ten saves, and the PAGE 1 (greyed) to PAGE 4 and QUICK buttons under LOAD and EXIT; and on an empty page 2 (right), with LOAD greyed](docs/save-pages.png)

### Day and night

With **Day and night** on (the Options tab's **In the game** section, on by default; it takes
effect at once):

- **Outdoors**, streets and open ground follow the game clock. Dawn and dusk bring warmer colours,
  and the night sky turns the ground blue.
- **Under a roof or in a cave**, the light switches at once to a steady, dim warmth at 18:00, and
  back to daytime colours at 06:00.
- **The leader's square sets the tint** for the whole map view. From inside a room (Uhubito's office
  in Wake of the Ravager's Tyr, say) the street seen through the doorway has the room's tint. Step
  outside and the whole view takes the street's tint.
- **Fires** and other animated colours keep their glow.
- **Carried lights.** Each party member can carry a light: a torch in hand lights 20 pixels around
  its carrier, a hooded lantern in its own square below the waist 29, and the Eternal Light Coin at
  the neck 40, in blue-white. The widest a character wears lights the map, and it moves with them.
  A held torch burns for an hour of game time, and a completed rest refills it; the lantern and the
  coin never run out. Where to find them, their fuel and the lantern square: [carried
  lights](ITEMS.md#carried-lights) (spoilers).
- **Lights in the world.** Burning wall torches, candles, braziers, glowing coals and fire
  elementals light their surroundings. An empty bracket or a cold fire ring stays dark. Some guards,
  miners and other local people carry torches or lanterns indoors and at night. A hostile bearer the
  party defeats can leave a usable light in the loot. A guard's torch follows the guard, and has an
  hour of fuel when recovered.
- **The hour changes some rules**: undead are stronger at night, a missile is worse in the dark for
  a shooter who doesn't see in it, a fire priest casts a level higher by day under the open sky, and
  a thief's hiding is halved only by day ([how spells work](#how-spells-work), [hiding in
  shadows](#hiding-in-shadows)).

With **Day and night** off, every hour is day. Both games.

### Game speed

The Options tab's **Game speed** gives DOSBox more of the computer's time than GOG's settings, and
runs it DOSBox's faster way, which costs the computer less. From the next start:

| Choice | Cycles a millisecond | |
|---|---|---|
| GOG's own | 7,000 | walking can be choppy with shadows and dust |
| Faster | 20,000 | for an older PC: fewer pictures a second with the whole party in view |
| Fastest (the default) | 35,000 | the whole party walks at full speed, nearly every picture shown |

In the game everything on the map moves a step at each tick of its clock, 96 a second. A tick that
passes while a picture is being drawn is a step lost: the more there is to draw (the whole party,
shadows and dust), the slower everyone walks ([how fast the party
walks](HOW-THE-GAME-WORKS.md#how-fast-the-party-walks)). **Steady pace** (on by default) counts the
steps lost on the map. While more are lost than the unmodded game's pictures lose, it leaves the
next picture undrawn rather than the party slowed: a quick computer sees every picture, a busy
screen fewer pictures. Fights draw every frame. At the default 35,000 cycles nearly every picture is
drawn either way. What each speed asks of the computer: [suggested system
requirements](README.md#suggested-system-requirements).

![The whole party, in its class outfits, walking east and back in the slave pens, the same clicks on both sides, at 20,000 cycles: steady pace off on the left, on on the right](docs/steady-pace.gif)

*The same save and the same clicks at 20,000 cycles, recorded at 70 frames a second and played here
at half speed, every frame kept: on the right, with steady pace, the party walks about a tenth
quicker.*

### How the party looks

The mod draws more on the game's map, always on.

**Elves and half-elves.** Elves have pointed ears, walking and fighting, beside any helm.
Half-elves have their own look (the game draws them with the human pictures), made from the game's
pictures in the colours the party's figures use. The man is built like the elf man, a little
broader, fair-haired, in a leather jerkin and green trousers. The woman is a little slimmer than the
human woman, with golden hair in a bun, a purple cloak and red boots. Anything worn is drawn over
these in its own colours. Cilla, in the game's own party, is an elf the game gives the half-elf
woman's figure: with the mod she has the elf woman's, in a new game and in one already begun (from
the next area or load). These are the figures the class outfits are drawn on: in the party they show
bare only in a class combination outside the outfits' roster, such as Cilla's, an elf with Druid
among her classes. The picture shows them bare, as drawn for the mod.

![Humans (top), elves (middle) and half-elves (bottom), men on the left and women on the right, walking: the elves with pointed ears; the half-elf man fair-haired in a leather jerkin and green trousers, the half-elf woman with her golden hair in a bun, pointed ears, a purple cloak and red boots](docs/half-elves.png)

**Class outfits.** Each party member is dressed for their class before any gear goes on. Humans
wear the outfit of their class (the mage in a plum mantle, the thief hooded, the psionicist in
teal). Dwarves, elves, half-elves, half-giants, halflings and the mul wear an outfit for their
whole class combination. Each half-elf has 48 outfits, among them the Cleric/Preserver's cream and
plum robe. The thri-kreen, and combinations outside the outfit roster (such as an elf with Druid
among her classes), keep the game's own figure. The creation screen's small figure wears the outfit
of the class (or classes) picked, and changes as the class, race or sex does. The outfits were drawn
for the mod on the game's own figures and poses: every outfit and painting, race by race, is on
[Outfits and portraits](OUTFITS.md).

![The human man and woman on sand-coloured ground in each of their eight outfits: Cleric, Druid, Fighter, Gladiator, Preserver, Psionicist, Ranger and Thief](docs/outfits/map-human.png)

**Portraits.** In the inventory, a selected character shows a full-length portrait dressed for
their classes (both games: the sequel draws the same pictures in its own colours). Both human
figures have eight outfits for the active class. The dwarf, elf, half-elf, half-giant, halfling and
mul figures have a painting for every class and multiclass their race can take; the thri-kreen has
one painting for all its builds. The creation screen's full-length picture (top left) is the same
painting, for the classes being picked. It changes as a class, the race or the sex does. With no
class picked it is Shattered Lands' own picture of the figure (the sequel shows Shattered Lands'
too), except the thri-kreen's, which keeps its one painting throughout. [Every
painting](OUTFITS.md).

**Gear on the figures.** The game draws each race and sex the same, whatever they carry. The Loader
keeps the outfit (or, outside the outfits, the artist's picture) and adds the gear, frame by frame,
walking and fighting, changing as soon as the gear does:

| Worn | Shown |
|---|---|
| **Weapons and shields** | each weapon type its shape (dagger, sword, club, mace, axe, polearm, gythka, staff, a round shield; Wake of the Ravager's kinds as the nearest: a two-handed sword a sword, a lotulis a gythka, a double spear a staff, a trikal a polearm, a javelin or darts a chatkcha) in its material's colours (wood, ivory bone, stone, obsidian, metal); worn at the belt or carried upright while walking, in the hands and swung in a fight, the shield on the arm |
| **Bows and slings** | the bow and quiver on the back (the game draws the bow when shooting), a sling or chatkcha at the hip |
| **Armour** | on a class outfit, the outfit's own chest, arm and leg regions painted in the armour's material (plate fitted to the body); outside the outfits, the character's own clothing recoloured toward its material, shade for shade: the chest piece above the waist, arm pieces at the wrists, leg pieces below the waist; on figures drawn mostly bare (the mul, the dwarf man) only straps and loincloth, so little shows |
| **Helms** | a circlet at the brow: a feather on leather, a dark stone on iron, low spikes on bone |
| **Cloaks** | on a class outfit, the outfit's own mantle or hood, or a cape fitted to it, in the cloak's colours; outside the outfits, the human woman's cloak, fitted to the wearer, under the hair; from the front it hangs behind |
| **Boots and belts** | the feet and the waist recoloured (Boots of Elvenkind in soft green) |
| **Magic** | the spells' weapons whole in the game's animated colours (Flame Blade, Shillelagh, Spiritual Hammer); any other magic weapon or shield glints along its edge, and magic armour, cloaks, helms, boots and belts have a scatter of sparks, in its icon's colour |
| **Age** | the hair greys with [age](#ages) |

A thri-kreen shows only weapons and shields. Two party members of the same race and sex each show
their own. New outfits go into room the game's picture store already has, so gear can be changed as
often as you like in one area. *Without that:* 30 to 60 changes filled the store, and figures
vanished until the next area ([the game's own limit of 300 picture
slots](GAME-BUGS.md#pictures-and-memory) is a bug mended apart). The outfits and the gear keep their
colours in every area: each area's own palette would turn the outfits' browns grey and their plums
magenta.

![The ready-made party on the slave pens' tiled floor, each dressed for their class with the gear they carry: Gerakis, the half-giant, from behind in his outfit's dark leather, his long sword upright; Cermak in the preserver's plum mantle; Cilla, an elf with Druid among her classes, and K'ratchek the thri-kreen in the game's own figures](docs/gear.png)

![Gerakis in the slave pens in magic gear, +2 leather pieces and the Searing Blade at his hip: sparks shimmer over the leather, and the blade's edge glints](docs/magic-glint.gif)

**Shadows.** Every living figure on the map (the party, the people, the monsters; not the dead, nor
items) casts a soft see-through shadow on the floor, its outline laid long toward the lower right,
as the walls' own shadows fall. They are drawn on the floor first, so a shadow never covers a figure
or a wall.

![The arena without shadows (left) and with them (right), the party in its outfits among the Sligs: each figure's outline darkened on the sand behind it, the sand's colours kept](docs/shadows.png)

**Dust.** Anyone walking on sand or dirt raises little puffs of dust behind their feet. They spread,
rise a little and fade in about a second, behind the walls and figures.

![The party walking across the slave pens' floor, four moments: puffs of dust behind them, spreading and fading](docs/dust.png)

**See-through figures.** A thief or ranger [hidden in shadows](#hiding-in-shadows) and unheard in a
fight, and anyone invisible (the Invisibility spells; among the game's foes only the psurlons), is
drawn half see-through: the floor, a wall or a shadow shows through. The hidden thief turns solid
with the attack that gives it away, or as the turn or the fight ends. An invisible enemy is drawn
solid while one of the party detects invisibility (the spell, or Shadowseeker readied: [new
items](#new-items)). *Without the mod:* the game draws the invisible like anyone else; being unseen only makes
them harder to hit (4 worse) and better at saving against a spell aimed at them, for whoever can't
detect invisibility.

![Cenna, a fighter-thief, in a fight in a temple: she hides in shadows and goes see-through, the floor showing through her; the label over a worshipper reads Backstab 2+ (95%), she backstabs him for 23 and turns solid again](docs/backstab-see-through.gif)

*A backstab from hiding, the clip from the trailer: Cenna goes see-through as she hides, and solid
with the stab that gives her away.*

**Magic items' icons.** The game makes most of its magic items' icons shine in the inventory, a shop
and on the ground, but left some still; the Loader gives those the shine of the others. The mod's
own magic items shine too, and the named weapons and shields and each tier of Bracers of Defense
have icons of their own. Which item shines in which colour: [icons and
names](ITEMS.md#icons-and-names).

**Spells on the ground.** With the new spells, the 6th-level priest spells that stay on the map have
pictures of their own: Blade Barrier's ring of circling blades and Wall of Thorns' tangle (from Wake
of the Ravager, read from your copy; without it, the game's fire wall recoloured, grey or dark
brown), Fire Seeds' burst (a fireball, a picture Shattered Lands has too), and Whirlwind's funnel of
dust, which turns as you watch.

![Whirlwind in the arena: a tall grey funnel of dust turning beside the party, its dust trailing over the sand](docs/whirlwind.gif)

### No manual check

The game's copy protection is gone. Started from the Loader, the game never asks for a word from the
manual (three wrong answers killed the party), and goes on as if it had been answered.

## Worth knowing

- **Cure poison before resting.** A character still Poisoned when time passes
  out of a fight dies (with Resting as in AD&D, a priest's Neutralize Poison left
  unspent is cast at the rest: [resting](#resting)).
- **Area spells catch the caster and the party.** Aim fireballs and clouds
  away from your own.
- **Act before you are hit if you mean to cast** ([why](#initiative)).
- **Watch the quiver.** After a party archer's shot the arrows left float over it ("Arrows: 17
  left", "Out of arrows"); one that runs dry in the middle of its shots keeps its turn, to walk,
  fight hand to hand or end it ([names over figures](#names-over-figures)).
- **Someone Out Cold takes the most a spell's dice can do,** with no save.
- **Two weapons cost to-hit** unless your DEX is high or you are a ranger,
  Twin-blade or Battle Dancer in light armour, and the off hand attacks only
  once a round.
- **A held or Out Cold foe is hit by every blow,** for normal damage.
- **A warrior's weapon specs matter:** outside them it attacks once a round
  until 7th level.
- **Multiclass preservers take off their armour to cast** (a helm counts),
  and multiclass thieves to use their thief skills (light armour is fine).
- **Thieves hide with no enemy beside them** when their turn comes; step away
  first. Daylight halves their chance, and rangers' indoors.
- **Plain wood, bone, stone and obsidian weapons can break** (clubs and
  quarterstaffs can't); magic ones never do.
- **Spell damage stops growing at caster level 10.**
- **Wait** puts a character later in the round.
- **Ready a missile weapon and a melee weapon:** the game uses whichever fits
  the target's distance.
- **The look pointer pauses the game.** While it is up, no time passes: no one
  moves, and no one comes calling. Switch back to the walk arrow to let time run.
- **The people you fight wear their armour from the start.** Without the mod
  they put it on only when they first acted in a fight, so an opening blow or
  a backstab before then met AC 10; now it meets their armour.

## Glossary

| Term | Meaning |
|---|---|
| **d20, 2d4, 1d6+1** | Dice: 2d4 is two four-sided dice added up; 1d6+1 a six-sided die plus 1. |
| **AC** | Armour class: how hard a character is to hit. Lower is better (10 is no armour; it can go below 0). |
| **THAC0** | "To hit AC 0": the d20 a character needs to hit AC 0. The roll needed against a target is THAC0 less its AC (THAC0 15 against AC 3 needs 12). Lower is better. |
| **HP** | Hit points. At 0 a character is Out Cold, at −10 dead. |
| **PSP** | Psionic strength points, spent on psionic powers. |
| **XP** | Experience points, which bring new levels. |
| **Saving throw** (save) | A d20 to escape or lessen a spell or attack, needing the number of one of five kinds: **PPD** paralysis, poison and death; **RSW** rod, staff and wand; **PP** petrification and polymorph; **BW** breath weapon; **SP** spell. |
| **MR** | Magic resistance: a monster's percentage chance to shrug off a spell outright. |
| **REAC**, **DEF** | DEX's reaction adjustment (initiative, two weapons) and defensive adjustment (AC, dodging fire, cold and electricity). |
| **Prime requisite** | The score a class depends on (a fighter's STR; a ranger has three). At creation a score is raised to the class's minimum if the die gave less. |
| **Multiclass, dual class** | Two or three classes at once (any race but human); a human's change from one class to another. |
| **Kit** | A class's speciality, chosen at creation: something gained, something given up ([Kits](#kits)). |
| **Weapon spec** | A kind of weapon a warrior trains in, whatever its material: **specialized**, **mastery** and **grand mastery** for fighters, **expertise** for rangers ([weapon specialization](#weapon-specialization-and-attacks)). |
| **Backstab**, **from behind** | A thief's attack on an unaware target, damage multiplied; an attack from behind is +2 to hit, the target's DEX and shield not counting ([from behind](#from-behind-and-backstabs)). |
| **Caster level** | The level a spell is cast at, which sets its damage and duration. |
| **Spell slot** | One spell of a level that can be cast before resting. |
| **Sphere**, **discipline** | A cleric's element (air, earth, fire, water), which sets its spells and weapons; a psionicist's field of powers. |
| **Preserver**, **defiler** | Wizards who draw magic from the land: preservers without harming it (the class you play), defilers by killing it. |
| **Under the open sky** | An outdoor map, or open ground outside a city's buildings. |
| **Ceramic pieces** | Athas's money. |
| **The Loader** | The window that starts the game with the mod and shows the dice log and the party. |
