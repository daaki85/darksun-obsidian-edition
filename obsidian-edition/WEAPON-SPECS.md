# Weapon specs

*Part of Obsidian Edition's documentation, from the [README](README.md) and [Features and
rules](FEATURES.md#weapon-specialization): weapon specialization in full, who picks which weapon spec and when, the
attacks a round, and grand mastery's dice. The [kits](KITS.md) that pick a weapon spec of their own have their other
rules on their page. The mod [needs both games](README.md#requirements).*

A **weapon spec** is a weapon type a character trains in, whatever its material: a fighter who picks
long sword is trained with every long sword, bone, obsidian or steel. With the mod (always on),
fighters, gladiators and rangers pick weapon specs, as in AD&D, and a few kits pick one too. *Without
the mod:* every warrior has 3/2 attacks a round in melee (three every two rounds; 2 a round from 7th
level) with any weapon, and no other bonus; missile weapons shoot at the weapon's own rate for
everyone.

How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#weapon-specialization).

## Contents

- [The twenty-two weapon specs](#the-twenty-two-weapon-specs)
- [Who picks what](#who-picks-what)
- [Attacks a round](#attacks-a-round)
- [Grand mastery's damage](#grand-masterys-damage)
- [Choosing at creation](#choosing-at-creation)
- [Starting weapons](#starting-weapons)
- [At a level gained](#at-a-level-gained)
- [Changing class](#changing-class)
- [Where it shows](#where-it-shows)
- [In Wake of the Ravager](#in-wake-of-the-ravager)
  - [Past 13th level](#past-13th-level)

## The twenty-two weapon specs

The weapon window shows the weapon specs a character can choose, six to a row, in this order: long sword, club, dagger, short sword, mace,
axe; great axe, pick, quarterstaff, polearm, gythka, cahulaks; chatkcha, bow, sling, staff sling,
two-handed sword, lotulis; double spear, trikal, javelin, darts. The last six are Wake of the
Ravager's kinds (the sequel's), which the mod brings into Shattered Lands ([new items](FEATURES.md#new-items)):
the double spear and the trikal are for gladiators only, as in the sequel (hidden for a fighter or
ranger). The net is no weapon spec in either game, as it does no damage: Shattered Lands has none, and Wake of the
Ravager's counts as no kind (below). The lotulis, double spear and
trikal have [traits](PLAYER-GUIDE.md#lotulis-double-spear-and-trikal) of their own for a specialist. They take in
the game's weapons of every material and its named ones (Bloodwrath, Swiftbite and the like are
long swords; [the items by weapon spec](ITEMS.md#by-weapon-spec)); gloves are none. The weapons
spells make count for specialization as their AD&D weapon: the Flame Blade a long sword (AD&D's
scimitar, which Athas hasn't), Shillelagh a club, Spiritual Hammer a mace (the war hammer's
nearest). Class and kit restrictions leave them as the game has them: anyone who can cast the
spell can hold its weapon.

## Who picks what

| Who | Picks | With a weapon of its chosen weapon spec |
|---|---|---|
| **Fighter** (one class or more) | 1 weapon spec | specialized: +1 to hit, +2 damage; **mastery** from 5th fighter level: +3 to hit, +3 damage; **grand mastery** from 9th: the same, the damage die the next greater die size ([below](#grand-masterys-damage)), and one more attack a round. **In Wake of the Ravager a fighter can start a second weapon spec at 13th fighter level**: specialized in it at once, mastery at 17th, grand mastery at 21st, as the first went ([Past 13th level](#past-13th-level)) |
| **Gladiator** | 2 weapon specs at creation, a 3rd at 6th level and a 4th at 9th (in Wake of the Ravager one more every 4 levels on: [Past 13th level](#past-13th-level)) | specialized in each: +1 to hit, +2 damage |
| **Ranger** (one class or more) | **the bow from the start**, and 1 weapon spec (any but the bow) | expertise: a specialist's attacks a round in melee (3/2, 2 from 7th level, 5/2 from 13th) and a specialist's rate of fire with a missile weapon ([Attacks a round](#attacks-a-round)), no other bonus |
| [Seeker](KITS.md#seeker) (ranger) | 1 of its sphere's weapon specs, the bow among them where the sphere allows one; no bow otherwise | expertise, as a ranger's |
| [Justifier](KITS.md#justifier) (ranger) | the bow and 1, as a ranger | its chosen weapon spec **specialized**: +1 to hit, +2 damage (SPECIALIZED IN on the Effects screen); the bow at a ranger's expertise unless it is the chosen one |
| [Myrmidon](KITS.md#myrmidon) (fighter) | 1 as any fighter (not the polearm), and **the polearm** as its second, given | both specialized, on to mastery at 5th and grand mastery at 9th |
| [Battle Mage](KITS.md#battle-mage) (preserver) | 1 of long sword, club, dagger, short sword, mace, axe, pick | expertise, by its preserver level, and a warrior's THAC0 ([the kits' warrior's THAC0](KITS.md#a-warriors-thac0)); it may use that spec's weapons as well as a preserver's own |
| [Crusader](KITS.md#crusader) (cleric), [Mind Warrior](KITS.md#mind-warrior) (psionicist) | 1 melee weapon spec its class can use (a thri-kreen Mind Warrior the chatkcha too) | expertise, by its cleric or psionicist level, and a warrior's THAC0 |
| [Swashbuckler](KITS.md#swashbuckler) (thief) | its **weapon of choice**: long sword, dagger or short sword | a warrior's THAC0 alone, no specialization's bonus or extra attacks (the window says **PICK A WEAPON OF CHOICE** and **WEAPON OF CHOICE**, not SPECIALIZE IN) |
| [Spellarcher](KITS.md#spellarcher) (fighter/preserver) | the bow, and only the bow: never a second weapon spec, at any level (not at 13th in Wake of the Ravager either) | specialized, as a fighter's |
| [Poisoner](KITS.md#poisoner) (fighter/thief) | the dagger or the short sword only | specialized, as a fighter's |
| [Brute](KITS.md#brute) (gladiator) | as a gladiator, but no missile weapon | specialized, as a gladiator's |

**Every ranger but a Seeker starts with expertise in the bow**, on top of the weapon spec it
chooses. A warrior with another class chooses only the weapon specs that class lets it use
([Choosing at creation](#choosing-at-creation)). A Seeker's sphere limits are
[on the Kits page](KITS.md#sphere-weapon-limits).

## Attacks a round

The game already gives every fighter, gladiator and ranger the specialist's attacks in melee (3/2 a
round, 2 from 7th level, 5/2 from 13th). With the mod, a warrior fighting with a weapon outside its
chosen weapon specs gets AD&D's plain rate, half an attack less; with a chosen weapon spec it keeps
the game's rate (a grand master one more).

Missile weapons have a rate of fire of their own in the game, the same for everyone (a bow 2 a
round, a sling, staff sling or chatkcha 1). With the mod, fighters and gladiators shoot faster
with a chosen weapon spec, and rangers with theirs and every bow, at the specialist's rates of
*Player's Option: Combat & Tactics* (the bow, sling, staff sling, javelin and darts) and *Thri-Kreen of
Athas* (the chatkcha, a thri-kreen's own and anyone else's). A warrior's other missile weapons keep
the weapon's own rate, as in AD&D. Mastery's and grand mastery's bonuses to hit and damage count for
missiles too, and a grand master shoots once more a round (C&T).

Every missile weapon throws or shoots **at least once a turn**, in both games. Wake of the Ravager
rates its own darts (and its nets and throwing daggers) at half a throw a round, and the game threw
them only every other round: a click in the round between spent the turn and threw nothing. Its
darts (Darts and Darts +1) now throw 2 a round, as Shattered Lands' darts do (AD&D's darts are faster
still; Combat & Tactics puts no missile either game has under one a round).

By skill and level: a warrior's level is the highest of its fighter, gladiator and ranger levels;
the Battle Mage, Crusader and Mind Warrior go by their own class's level. The rates step up at 7th
level and, for the last time, at 13th: from 13th to 30th nothing more changes with level. Only Wake
of the Ravager reaches the last column: Shattered Lands' [XP cap](FEATURES.md#level-cap-by-xp)
stops a warrior at 10th and a Battle Mage, Crusader or Mind Warrior at 11th. 3/2 means one attack
one round and two the next; — means none at that level.

| With the weapon | Level 1–6 | Level 7–12 | Level 13+ |
|---|---|---|---|
| **In melee** | | | |
| anyone who isn't a warrior (clerics, druids, preservers, psionicists, thieves) | 1 | 1 | 1 |
| a warrior, a weapon spec it hasn't chosen | 1 | 3/2 | 2 |
| a chosen weapon spec: specialized (a fighter's, a gladiator's, a Justifier's), mastery, or a ranger's expertise | 3/2 | 2 | 5/2 |
| grand mastery (a fighter's, from 9th level) | — | 3 | 7/2 |
| a Battle Mage, Crusader or Mind Warrior, its chosen weapon spec (expertise, by its own class's level) | 3/2 | 2 | 5/2 |
| a Battle Mage, Crusader or Mind Warrior, any other weapon | 1 | 1 | 1 |
| **With a bow** | | | |
| anyone who isn't a warrior (a Battle Mage, Crusader or Mind Warrior too) | 2 | 2 | 2 |
| a warrior, a weapon spec it hasn't chosen | 2 | 2 | 2 |
| a chosen weapon spec: specialized, mastery, or a ranger's expertise (a ranger's with every bow, a Seeker's only by choosing it) | 2 | 3 | 4 |
| grand mastery (a fighter's, from 9th level) | — | 4 | 5 |
| **With darts** | | | |
| anyone who isn't a warrior (a Battle Mage, Crusader or Mind Warrior too) | 2 | 2 | 2 |
| a warrior, a weapon spec it hasn't chosen | 2 | 2 | 2 |
| a chosen weapon spec: specialized, mastery, or a ranger's expertise | 4 | 5 | 6 |
| grand mastery (a fighter's, from 9th level) | — | 6 | 7 |
| **With a sling, javelin or chatkcha (not a thri-kreen's)** | | | |
| anyone who isn't a warrior (a Battle Mage, Crusader or Mind Warrior too) | 1 | 1 | 1 |
| a warrior, a weapon spec it hasn't chosen | 1 | 1 | 1 |
| a chosen weapon spec: specialized, mastery, or a ranger's expertise | 3/2 | 2 | 5/2 |
| grand mastery (a fighter's, from 9th level) | — | 3 | 7/2 |
| **With a staff sling** | | | |
| anyone who isn't a warrior (a Battle Mage, Crusader or Mind Warrior too) | 1 | 1 | 1 |
| a warrior, a weapon spec it hasn't chosen | 1 | 1 | 1 |
| a chosen weapon spec: specialized, mastery, or a ranger's expertise | 1 | 3/2 | 2 |
| grand mastery (a fighter's, from 9th level) | — | 5/2 | 3 |
| **With a chatkcha, by a thri-kreen** | | | |
| anyone who isn't a warrior (a Battle Mage, Crusader or Mind Warrior too) | 2 | 2 | 2 |
| a warrior, a weapon spec it hasn't chosen | 2 | 2 | 2 |
| a chosen weapon spec: specialized, mastery, or a ranger's expertise | 3 | 4 | 5 |
| grand mastery (a fighter's, from 9th level) | — | 5 | 6 |
| a thri-kreen Mind Warrior, the chatkcha as its chosen weapon spec (by its fighter, gladiator or ranger level, if any) | 3 | 4 | 5 |

- The rates are the specialist's table of *Player's Option: Combat & Tactics* (its "thrown dart" row for
  Wake of the Ravager's darts, the javelin's and sling's alike) and *Thri-Kreen of Athas*' Table 3.1 for the
  chatkcha: any thri-kreen throws 2 a round, AD&D's 2/1 for its own weapon. The bow's and staff sling's
  first column is the weapon's own rate: C&T gives a specialist no more shots there, only its +1 to hit and
  the damage.
- With [two weapons](PLAYER-GUIDE.md#two-weapons), the off hand attacks once a round whatever the
  rate.
- Past **13th level** (Wake of the Ravager's higher levels) one thing still moves a rate, and it
  is skill, not level: a fighter's second weapon spec, picked at 13th, reaches grand mastery at
  21st and has grand mastery's rate from then ([Past 13th level](#past-13th-level)).
- In a fight **Haste** doubles all of these and **Slow** halves them, rounded down (and a slowed
  character loses every other turn); the game's DAM lines and the Characters tab show them so.

## Grand mastery's damage

A fighter's grand mastery (9th level, its chosen weapon spec) makes the weapon's damage dice the
next greater die size, against every target, as Player's Option: Combat & Tactics has it: d2,
d3, d4, d6, d8, d10, d12, d20, each die of the weapon (a gythka's 2d4 2d6). Against a large
target the step is made on the weapon's large dice ([creature size](FEATURES.md#creature-size)). The table gives each weapon spec's plain weapon's
dice (the game's own, or the mod's for the kinds the game has none of); a weapon's plus, a
weak material's penalty, STR and mastery's +3 damage add as ever.

| Weapon spec | Man-sized or smaller | Large | Grand mastery, man-sized or smaller | Grand mastery, large |
|---|---|---|---|---|
| long sword | 1d8 | 1d12 | 1d10 | 1d20 |
| club | 1d6 | 1d3 | 1d8 | 1d4 |
| dagger | 1d4 | 1d3 | 1d6 | 1d4 |
| short sword | 1d6 | 1d8 | 1d8 | 1d10 |
| mace | 1d6+1 | 1d6 | 1d8+1 | 1d8 |
| axe | 1d8 | 1d10 | 1d10 | 1d12 |
| great axe | 1d10 | 2d8 | 1d12 | 2d10 |
| pick | 1d6+1 | 2d4 | 1d8+1 | 2d6 |
| quarterstaff | 1d6 | 1d6 | 1d8 | 1d8 |
| polearm | 1d10 | 2d6 | 1d12 | 2d8 |
| gythka | 2d4 | 1d10 | 2d6 | 1d12 |
| cahulaks | 1d6 | 1d6 | 1d8 | 1d8 |
| chatkcha | 1d6+2 | 1d4+2 | 1d8+2 | 1d6+2 |
| bow | 1d8 | 1d8 | 1d10 | 1d10 |
| sling | 1d4 | 1d4 | 1d6 | 1d6 |
| staff sling | 1d3 | 1d3 | 1d4 | 1d4 |
| two-handed sword | 1d10 | 3d6 | 1d12 | 3d8 |
| lotulis | 1d10 | 1d12 | 1d12 | 1d20 |
| double spear | 1d8 | 1d8 | 1d10 | 1d10 |
| trikal | 1d10 | 1d10 | 1d12 | 1d12 |
| javelin | 1d6 | 1d6 | 1d8 | 1d8 |
| darts | 1d3 | 1d2 | 1d4 | 1d3 |

A bow's, sling's or staff sling's dice are the weapon's own, as the game rolls them for a shot (a
bow 1d8 with the game's arrows); missile weapons have no large dice of their own. The staff sling's
are its stinkpot's, 1d3 ([weapon traits](FEATURES.md#weapon-traits)), 1d4 under grand mastery. The dice log shows
the step on each hit: `(d10 for d8: grand mastery)`, and against a large target `(1d20 for 1d8: a
large target, grand mastery)`.

## Choosing at creation

Press **DONE** on the character creation screen and a warrior (and a Battle Mage, Crusader, Mind
Warrior or Swashbuckler) picks its weapon specs on the weapon window, the one a level gained
brings up ([below](#at-a-level-gained)), as a preserver picks its spells on CHOOSE A SPELL:
[who picks what](#who-picks-what) says how many. A preserver warrior picks its spells first. A
multiclass warrior can choose only the weapon specs its other class lets it use: those of which
the game (or the Loader) has a weapon the character may use, in any material. The window skips the rest.
In Dark Sun Recompiled's wide view, the creation screen's **WEAPONS** button opens the same window
before DONE, and DONE then asks only for the picks left (both games).

| A warrior (fighter, gladiator or ranger)… | Weapon specs it can choose | Starts with |
|---|---|---|
| …of one class, or with thief, preserver or druid | a gladiator all twenty-two; a fighter or ranger all but the double spear and trikal (a ranger not the bow either; a Seeker its sphere's, the bow among them where the sphere allows) | the game's bone long sword |
| …with psionicist (small weapons) | club, dagger, short sword, mace, chatkcha, bow, sling, darts | a wooden club |
| …with air cleric (missile and thrown weapons, daggers, cahulaks) | dagger, cahulaks, chatkcha, bow, sling, staff sling, javelin, darts | an obsidian dagger |
| …with earth cleric (stone, obsidian, metal, wood) | long sword, club, dagger, short sword, mace, axe, great axe, pick, quarterstaff, polearm, cahulaks, chatkcha, bow, two-handed sword, lotulis, javelin, darts (a gladiator the double spear and trikal too; the polearm in the mod's metal, the cahulaks in its obsidian or metal) | an obsidian long sword |
| …with fire cleric (obsidian) | long sword, dagger, short sword, mace, axe, great axe, cahulaks (the mod's obsidian), chatkcha, two-handed sword, lotulis (the mod's obsidian), javelin | an obsidian long sword |
| …with water cleric (bone, wood) | long sword, club, dagger, short sword, mace, axe, great axe, quarterstaff, polearm, gythka, cahulaks, bow, two-handed sword (the mod's bone), darts (a gladiator the double spear and trikal too) | the game's bone long sword |

(The starting weapon is for the weapon spec picked first; [Starting weapons](#starting-weapons) has
the rest. A ranger but a Seeker never has the bow to choose: its expertise with the bow comes
anyway.)

**EXIT** leaves picks unmade, and the Loader picks them (a Myrmidon's second is the polearm
whatever is picked): the kit's weapon (a Ghetto Fighter's or Poisoner's dagger, a Battle Dancer's
long sword), a thri-kreen's chatkcha, else the long sword (a gladiator's second the club), each
only if it may be chosen, else the first that may (a Mind Warrior's the club). EXIT can't go
back to the creation screen: DONE has made the character by then. The window comes after a preserver's
spells and every character's psionic powers ([Psionic powers at creation](FEATURES.md#psionic-powers-at-creation)).

**EDIT** on a party member keeps its weapon specs while its classes and kit stay the same; another
class or kit asks for them again after DONE ([Choosing a kit](KITS.md#choosing-a-kit)).

![After DONE on the creation screen for a human gladiator: the weapon window over it, a picture of each of the twenty-two weapon specs over the window's crossed swords, PICK A WEAPON SPECIALTY, the new character's name, and the picks left (2) beside EXIT; the gladiator's painting at the top left](docs/creation-weapons.png)

## Starting weapons

A new character starts the game with a plain weapon of its first weapon spec in place of the bone
long sword the game gives warriors, in a material it may use, and the log notes it (`Grog starts
with a plain obsidian long sword for the weapon specialization chosen, in place of the bone long
sword`). A kit with a weapon spec of its own starts with a plain weapon of it too, a Seeker's in a
material its sphere allows
([Starting gear](KITS.md#starting-gear)).

| Weapon spec | Starting weapon | For a cleric's or Seeker's sphere that can't use it |
|---|---|---|
| long sword | the game's bone long sword | obsidian (fire, earth) |
| club, quarterstaff, bow | wooden (a bow with 20 arrows) | — |
| dagger, chatkcha | obsidian | a dagger: bone, the mod's (water) |
| short sword | bone, the mod's | obsidian (fire, earth) |
| mace, polearm, gythka, cahulaks | bone | a mace: obsidian, the game's plain Mace type with a picture of the mod's; a polearm: metal, the mod's (earth); cahulaks: obsidian, the mod's (earth, fire) |
| axe | bone, the mod's | obsidian (fire, earth) |
| great axe | bone, the mod's | obsidian (fire, earth) |
| pick | stone | — |
| sling, staff sling | leather | — |
| two-handed sword | obsidian | bone, the mod's (water) |
| javelin | obsidian | — |
| lotulis | stone | obsidian, the mod's (fire) |
| double spear, trikal, darts | wooden | — |

A two-handed weapon held in the hands puts the game's starting shield in the backpack (not a
half-giant's, with [its rule](FEATURES.md#half-giants-two-handed-weapons)). A bow or staff sling
goes in the missile slot instead, and the shield stays, as the game asks nothing of the hands for
it. The weapon is made once: a long sword handed to the character later stays one.

## At a level gained

A warrior with fewer weapon specs than it is due (a gladiator reaching 6th or 9th, or any warrior
from a game begun before the rule) picks the rest the way a psionicist picks a new power: in the
game's own pop-up, made bigger: a picture of each weapon spec it can choose, six to a row, and after
each pick the rest move up to close the gap, as spells do on CHOOSE A SPELL. The pointer on a slot names it under them (**SPECIALIZE IN**
/ **POLEARM**, or **EXPERT IN** where the pick would be expertise: a ranger's, a Battle Mage's, a
Crusader's or Mind Warrior's; **WEAPON OF CHOICE** for a Swashbuckler's, which gives no skill but a
warrior's THAC0, pictured with [the kit](KITS.md#swashbuckler); as CHOOSE A SPELL names a spell), and lights the slot if it can be
picked; off the slots the title comes back. The picks left are beside **EXIT** (which asks, as for
powers, whether to leave with picks unmade: they're offered again at the next level).

![The weapon window of a fighter (left) and of a fighter/air cleric (right): only the weapon specs each can choose, the pointer on the bow's, lit, and SPECIALIZE IN / BOW under them, and the number of picks left beside EXIT](docs/weapon-picker-options.png)

## Changing class

A human who becomes a fighter, gladiator or ranger (or a Battle Mage, Crusader, Mind Warrior or
Swashbuckler) with **DUAL** then picks the weapon specs it is due on the same window as at a level
up (**PICK A WEAPON SPECIALTY**, **PICK A WEAPON OF EXPERTISE** for a ranger, Battle Mage,
Crusader or Mind Warrior, or **PICK A WEAPON OF CHOICE** for a Swashbuckler), less any it has already.

A human who dual-classes keeps what it earned as a fighter, gladiator or ranger: its weapon specs,
and the weapons it chose, whatever the new class (or a kit) allows, count again once the new
class's level passes the old. Till then they are asleep, as the class is. A kit's weapon spec
sleeps and wakes with the kit ([Changing class](KITS.md#changing-class)).

## Where it shows

The **Effects** screen lists the selected character's weapon specs under its effects
("SPECIALIZED IN", "MASTER OF", "GRAND MASTER OF", "EXPERT IN"). View Character's DAM line and the
inventory screen's weapon lines count it (a staff sling specialist's `1.5x1D3+2`, its stinkpots'
1d3). The Characters tab lists them (**Weapons: long sword (grand mastery)**) and gives the attacks
a round with each weapon ready, a missile weapon's its own (**Attacks: 3/2 a round with Long Sword,
1 with Axe, 2 with Bow**). The dice log names it on each attack (`+1 specialized`, `+3 grand
mastery`, `(d10 for d8: grand mastery)`; against a large target `(1d20 for 1d8: a large target,
grand mastery)`). Both lists end with a ranger's bow, which every ranger but a Seeker is an expert
with, chosen or not; and View Character, as the game has it, gives a character's melee rate
whatever weapon is ready.

![The Effects screen: Gerakis made a 9th-level fighter for the picture, WILD FIGHTING, GRAND MASTER OF LONG SWORD and SPECIALIZED IN GYTHKA](docs/effects-weapons.png)

## In Wake of the Ravager

**A party taken across** ([Taking the party to Wake of the
Ravager](RAVAGER.md#taking-the-party-to-wake-of-the-ravager)) keeps its weapon specs, and they work in
the sequel's fights as in Shattered Lands: the to-hit and damage, mastery and grand mastery, the
attacks a round and the rates of fire, and the kits' parts (a Battle Mage's or Crusader's expertise, a
Justifier's, a Myrmidon's second kind).

**A new character made in the sequel** picks its weapon specs as in Shattered Lands. After DONE (and
its first spells and psionic powers), a fighter, gladiator or ranger (or a Battle Mage, Crusader, Mind
Warrior or Swashbuckler) gets the weapon window, in the sequel's own colours and with its own weapons'
pictures, and picks what it is due. The sequel's new characters start at 6th or 7th level (a
gladiator at 7th), so a gladiator picks three. At creation, **EXIT fills the picks left** with the defaults (the kit's weapon
first). EDIT asks only for picks still due; another race, class or kit asks for them all again.

**At a level up**, the same window asks for the picks the level brings, as in Shattered Lands (a
gladiator's 6th and 9th, and the picks past 13th below), and so does [DUAL](#changing-class). There
**EXIT leaves the picks for the next level** instead. A human who has changed class gets back the
weapons they specialized in once the new class's level passes the old.

A new fighter starts with
its +1 long sword in the right hand and its shield in the left (the sequel's own gear had them the other
way round, so a long sword specialist swung once a round until the player swapped them). As in Shattered
Lands, the starting weapon is made the first pick's kind, but a **+1** one, as the sequel starts its warriors
with magic weapons: the weapon in hand becomes the pick's +1 weapon (a ranger's plain long sword too), a
two-handed one sends the shield (or a gladiator's second sword) to the backpack, and a bow, sling, staff
sling, javelin, darts or chatkcha pick goes to the missile slot (a bow with +1 arrows; a missile weapon already there, a ranger's bow or a
thri-kreen's chatkcha, goes to the backpack), the weapon in hand staying. A thri-kreen whose first pick is
its own gythka or chatkcha keeps its own. The +1 weapons are the sequel's own where it has one (long sword, dagger, mace, axe, quarterstaff,
gythka, chatkcha, sling, lotulis, double spear, darts), else the mod's new ones (short sword, great axe,
pick, polearm, cahulaks, staff sling); the club, two-handed sword, trikal and javelin, which have no +1 in
either, are the sequel's plain one with a +1, and the bow is the plain bow with +1 arrows.

**New items** on the Options tab controls which weapons the Loader can give at creation.
With it on, the Loader can also make a plain weapon of another material +1. A Mind Warrior
gets a bone short sword and a water Crusader a bone axe if they pick those weapons.
With **New items** switched off, the Loader still tries the sequel's own weapons of the chosen
kind. If none fits, the character keeps the starting weapon instead. This happens with both
picks above. The weapon spec itself stays on the sheet.

An earth Seeker starts with obsidian whenever the chosen kind has an obsidian version available.
For a long sword, earth and fire Seekers get obsidian, a water Seeker wood. An air Seeker
can pick a dagger or cahulaks, among other weapons, but no long sword. A fire cleric's weapons
are obsidian and a water cleric's are bone or wood.

The sequel knows all twenty-two: a lotulis specialist from Shattered
Lands is a lotulis specialist there, with the sequel's own Lotulis. Its weapons take these weapon
specs (the six that came from the sequel by its own weapons of them; the rest by name and dice):

| Weapon spec | The sequel's weapons |
|---|---|
| two-handed sword | Twohand Sword, Crystal sword (both two-handed 1d10) |
| lotulis | Lotulis |
| double spear | Double Spear |
| trikal | Trikal |
| javelin | Javelin (a specialist's rate of fire: 3/2 a round, 2 from 7th level, 5/2 from 13th) |
| darts | both Darts (a specialist's rate of fire: 4 a round, 5 from 7th level, 6 from 13th) |
| long sword | the Longswords, Flameblade, Magma blade |
| the other fourteen | the sequel's weapons of that name (its Chatchka the chatkcha; it has no short sword of its own) |

The mod's own weapons that go across with the party (its short swords, metal axes and the like) keep
the weapon spec they have in Shattered Lands.

A few of the sequel's weapons have no weapon spec of their own and count as the nearest one for
specialization alone:

| The sequel's weapon | Counts as |
|---|---|
| Bloodletter | long sword |
| Promere hammer, Jasmine, Spirit hammer | mace |
| Shillelagh | club |
| Rainbow (the spell's bow) | bow |

The Net and the Rock count as none: the Net does no damage (the Net +1 is thrown for its +1 and the Hold
Person its hit casts), and a thrown Rock, 1d4, is none of the twenty-two kinds. The lotulis's, double spear's and trikal's own
[traits](PLAYER-GUIDE.md#lotulis-double-spear-and-trikal) come to the sequel too, on its own Lotulis, Double Spear
and Trikal: a lotulis or double spear specialist's last swing of a round of two goes to a second foe
beside it (the double spear's for 1 less damage), a trikal specialist's hit trips a man-sized target
that fails a save against paralysis, and the trikal reaches two squares as a polearm does.

**The double spear swings as a melee weapon.** The sequel gives its Double Spear a range of 2 squares,
and the game takes a swing from 2 squares as a shot: one attack a round whatever the warrior's rate,
DEX's bonus to hit in place of STR's, no STR on the damage, and the weapon lines showed it as a missile
weapon. Under Computer Control a double spear specialist swung from 2 squares, once a round. The mod
gives it a range of 1, as Shattered Lands' double spear has: it swings beside its foe at the warrior's
rate, with the specialist's bonuses and its second foe.

The sequel's own party has weapon specs of its own, given once by the Loader: Gerakis the long sword,
the gythka and the trikal, Thy'rokh the gythka, Terrannus the long sword ([the sequel's own
party](RAVAGER.md#the-sequels-own-party)).

### Past 13th level

The sequel's higher levels (a single class to 20th and on to 30th under its XP cap) bring more
weapon specs:

- A **gladiator** picks one more every 4 levels past 9th: a 5th at 13th, a 6th at 17th, a 7th at
  21st and an 8th at 25th, specialized in each as in the first four.
- A **fighter** can start a **second** weapon spec at 13th fighter level: it picks one on the weapon
  window, specialized in it at once, mastery at 17th and grand mastery at 21st (its first goes on as
  before). A **Myrmidon**, whose polearm is its second, picks a **third** at 13th, on the same steps.
  A **Spellarcher** picks none: the bow stays its only weapon spec at every level.
- The window at a level up offers them as at 6th and 9th; EXIT leaves them for the next level.
