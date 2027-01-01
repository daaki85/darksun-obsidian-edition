# How the game works, and the manual's rules

*Part of Obsidian Edition's documentation: the original game's own rules, for the curious. The mod's rules are in [the
player's guide](PLAYER-GUIDE.md), [Characters](CHARACTERS.md) and [Magic](MAGIC.md). [The README](README.md) is about
the mod. Where in the game's code each of these is, and how the Loader patches it:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md).
The mod [needs both games](README.md#requirements).*

This page tells what the game does that its manual doesn't say. It comes from the game's code, and was checked in play.
The dice log shows each thing as it happens. **The mod's [rule changes](FEATURES.md#rule-changes) always change some of
it.** Where you read "(the mod: ...)" or "with the Loader", that is what your game does instead. The Loader is the
program that starts the game with the mod, and the copy of the game that it starts is called the patched game. Several
of these things were first found in the notes of [yuan-ti](https://github.com/CalvinRodo/yuan-ti), CalvinRodo's new
engine for the game, and then checked in the game's own code.

**Wake of the Ravager** (the sequel) runs on the same engine and has the mod's rules, so much of this page is true there
too. But everything here was found and checked in Shattered Lands. Four sections say where the sequel was checked or
differs: [the game's keys](#the-games-keys), [weight and carrying](#weight-and-carrying), [attacks from behind and
backstabs](#attacks-from-behind-and-backstabs) and [resting](#resting). The other sections are about Shattered Lands.
[Where the game rolls thief skills](#where-the-game-rolls-thief-skills), [searching junk, hay and
wardrobes](#searching-junk-hay-and-wardrobes), [the Bowyer's archery target](#the-bowyers-archery-target) and [the
arena's count of fights](#the-arenas-count-of-fights) are about places and scripts that only Shattered Lands has. For
what the mod changes in the sequel, see [Wake of the Ravager](RAVAGER.md).

## Contents

- [Character creation](#character-creation)
- [Initiative](#initiative)
- [Moving in a fight](#moving-in-a-fight)
- [The game's keys](#the-games-keys)
- [No critical hits](#no-critical-hits)
- [Helpless targets take double](#helpless-targets-take-double)
- [The game's two weapons](#the-games-two-weapons)
- [Weight and carrying](#weight-and-carrying)
- [Attacks from behind and backstabs](#attacks-from-behind-and-backstabs)
- [The game's saving throws](#the-games-saving-throws)
- [Monsters' defences](#monsters-defences)
- [Spells and effects](#spells-and-effects)
  - [Each cleric spell against the
    manual](#each-cleric-spell-against-the-manual)
  - [Turn Undead](#turn-undead)
- [Psionics](#psionics)
  - [Each power against the manual](#each-power-against-the-manual)
- [How the game works out thief skills](#how-the-game-works-out-thief-skills)
- [Where the game rolls thief skills](#where-the-game-rolls-thief-skills)
- [Resting](#resting)
- [Searching junk, hay and wardrobes](#searching-junk-hay-and-wardrobes)
- [The Bowyer's archery target](#the-bowyers-archery-target)
- [The arena's count of fights](#the-arenas-count-of-fights) (spoilers)
- [How fast the party walks](#how-fast-the-party-walks)

## Character creation

Every click of the die on the creation screen (and every change of race or sex)
rolls a new character. From the game's code, and checked against the screen:

* **Abilities.** The game rolls each score four times as 4d4 + 4 (8 to 20),
  keeps the best roll and adds the race's adjustment. Then it raises the class's prime requisite to 17 and every other score to 9
  (clerics, fighters, preservers, thieves), 12 (druids, psionicists), 13
  (gladiators) or 14 (rangers), CHA included. (With the Loader: a score is
  raised only to the class's minimum in the manual: cleric WIS 9; druid WIS
  12, CHA 15; fighter STR 9; gladiator STR 13, DEX 12, CON 15; preserver INT 9;
  psionicist CON 11, INT 12, WIS 15; ranger STR 13, DEX 13, CON 14, WIS 14;
  thief DEX 9. For a multiclass character, each score's minimum is the highest that any of the classes asks for.)
* **Race adjustments** (STR, DEX, CON, INT, WIS, CHA): dwarf +1 −1 +2 0 0 −2;
  elf 0 +2 −2 +1 −1 0; half-elf 0 +1 −1 0 0 0; half-giant +4 −5 +2 −5 −3 −3;
  halfling −2 +2 −1 0 +2 −1; mul +2 0 +1 −1 0 −2; thri-kreen 0 +2 0 −1 +1 −2.
  Humans have none.
* **Hit points.** One die for every level of every class (d8 clerics and
  druids, d10 fighters, gladiators and rangers, d4 preservers, d6 psionicists
  and thieves), doubled for half-giants. The total is divided by the number of
  classes (rounded down), and then CON's bonus is added for every level: a
  warrior's full bonus (+1 at CON 15, +2 at 16, +3 at 17, +4 at 18, +5 at
  19-20, +6 at 21-23, +7 at 24-25; −1 at 4-6, −2 at 2-3, −3 at 0-1), and at
  most +2 for levels in the other classes. There is no automatic maximum at
  first level: the first level rolls like the rest. (The mod: each die is [the better of
  two](FEATURES.md#hit-dice-the-better-of-two), and CON's bonus goes on each die [before the total is
  shared](FEATURES.md#multiclass-hit-points).)
* **Choices without dice.** Raising a score to a new class's minimum (adding
  Thief raises DEX to 9) and PSP aren't rolled, so they don't appear in the
  log. The creation screen's other random numbers only choose pictures.
* **The total.** After the six scores you see their total. With [Scores and hit
  points as rolled](FEATURES.md#scores-and-hit-points-as-rolled), they can never
  add up to more than that.

Changing sex or race can make the game roll hit points twice, once with the
old scores and once with the new: the last hit point line is the one that
counts.

## Initiative

From the game's code: at the start of every round each combatant's initiative
is 20 + a roll of 0-9 + a DEX adjustment + Hasted +2, Slowed −2 and Blind −2.
The DEX adjustment has its own table: −6 at DEX 1, −4 at 2, −3 at 3, −2 at 4,
−1 at 5, none for 6-15, +1 at 16, +2 at 17-18, +3 at 19-20, +4 at 21-23 and
+5 at 24-25. The weapon makes no difference (there are no weapon speeds). The
highest score acts first; a second roll, 0-199, decides between equal scores
(the log shows it only for those). Choosing Wait lowers the character's score
to 10 (or by one, if it's 10 or less already) so they act later in the round.
It doesn't end the turn: the character keeps the Move and attacks they have left.

In Wake of the Ravager some enemies surprise the party. In the first round they don't roll: each has 30 + the DEX adjustment, and wins any tie.

## Moving in a fight

From the game's code, and walked in the game square by square:

- **Movement points.** When a round starts, every combatant gets ten points for
  each point of Move, twice as many if Hasted and half as many if Slowed. "Move"
  in the name box shows the points left, divided by ten.
- **A step costs 10 straight and 14 diagonally**, and the fight is on a grid of
  squares 16 pixels a side. A step is taken whenever 10 points or more are
  left, whatever it costs; after a step that leaves fewer than 10 the rest is
  gone and the walk is over (the END menu opens). So a diagonal step can be
  the last one with only 10 to 13 points left.
- **The way to a click** runs straight towards it, with the diagonal steps first
  and the straight ones after. If something is in the way, the walk follows its
  edge round and is then straightened. That can cost more than the shortest way.
  In one test, a walk through a doorway two squares off the straight line cost 8
  points more than it had to, because it began with a diagonal step the wrong
  way. Unless the whole way is diagonal, the last step is a straight one, and
  you need 10 points for it. For example, a square six west and one north costs
  64 points. With 60 points, one click doesn't take you there. But you can click
  the square before it, and then the square itself.
- **What bars a square**: walls, shut doors, furniture and every figure, your
  own party's too. For a diagonal step only the square you step into has to be
  free, so you can cut corners, even between two figures.
- **Enemies don't hold a walker.** You can walk past an enemy at no extra cost and
  nothing stops you. In the original game nobody gets a free attack at someone who
  walks away. The mod adds that: [attacks of
  opportunity](FEATURES.md#attacks-of-opportunity). A click on an
  enemy's figure walks up to it and attacks.
- **F10 takes the move back**: on a party member's turn, F10 puts them back where the turn began,
  with all their movement points. This works as long as they have some movement left. After the last
  step, F10 still puts them back and the name box shows the Move again, but they can't walk (the mod:
  they can). F10 doesn't undo attacks. An attack ends the member's turn, unless it kills. In that
  case the turn goes on, and F10 puts them back as before. In the original game F10 also moves a
  member who is Paralyzed or Stuck (the mod: they stay where they are).

With the Loader, marks on the floor show the squares that one click can reach
([squares in reach](FEATURES.md#squares-in-reach)). For F10's new rules, see [F10
takes a whole move back](FEATURES.md#f10-takes-a-whole-move-back).

## The game's keys

These are all the keys that the original game uses on the map, in a fight and outside one. The
list comes from the game's three key tables. What each key does comes from the manual's list of
hot keys, unless this page says otherwise. Letters work the same with Shift or Caps Lock.

| Key | What the game does |
|---|---|
| **F6**; **A** in a fight | animations on and off (a message says which); on Dark Sun Recompiled the beasts' and people's [moving while they stand](RECOMPILED.md#figures-that-move-while-they-stand) too |
| **C**, **U** | the Cast Spells / Use Psionics screen (with the Loader, **U** alone; **C** opens the calendar) |
| **E** | the Effects screen |
| **I** | the inventory |
| **V** | the View Character screen |
| **O** | the overhead map (with the Loader, **M** is its key and **O** opens the world map) |
| **G** | in a fight: the member on Guard |
| **W** | in a fight: the member Waits |
| **Q** | in a fight: opens the member's END MOVE menu (GUARD, WAIT, END TURN); the manual says that it ends the turn |
| **N**, **P** | in a fight: the next and the previous opponent |
| **H** | centres the view on the leader |
| **1** to **4** | out of a fight: that character leads; **5** every party member shown while walking, **6** the leader alone |
| **Space** | in a fight: computer control off |
| **Tab** | the game menu (with the Loader, **Esc** opens it, and **Tab** chooses an enemy in a fight) |
| **Esc** | closes what is open. With nothing open it asks EXIT: SAVE GAME?, or EXIT GAME? in a fight, where the game can't save. With the Loader it opens the game menu instead |
| **Y**, **N** | answer a yes or no question |
| **F1**, **F2**, **F3**, **F4**, **F5** | save, load, quit, music on and off; F5 draws the view again (in the manual: sound effects) |
| **F9** | breaks the camp of a rest |
| **F10** | in a fight: takes the member's move back ([moving in a fight](#moving-in-a-fight)) |
| the arrows, **Home**, **End**, **PgUp**, **PgDn** | out of a fight: walk the leader a step, straight or diagonally |
| **Alt+X**, **Ctrl+C** | quit |
| **Alt+F1**, **Alt+F2**, **Alt+F4**, **=** | in the game's tables; what they do was not looked into |
| **S**, **T**, **M**, **?** | in the game's tables too, but they do nothing. They seem to be keys for the game's developers, and nothing in play switches them on |

The other letters (**B**, **D**, **F**, **J**, **K**, **L**, **R**, **X**, **Z**) do nothing in the
game. The mod uses **L** (the combat log), **R** (the squares in reach), **J** (the Journal) and **K** (the Keys page) on the map, and
outside a fight **W**, **A**, **S** and **D** walk there as the arrows do. It uses **T** only with a
body's window open, and **S** only in a shop. **M** (in place of **O**), **U** and **I** open and close screens, as
[the features page](FEATURES.md#always-on) tells. **Tab**, **Shift+Tab** and **Enter** choose and attack an enemy in
a fight, so the menu has moved from Tab to **Esc**. **F5** and **F9** are for quick saves.

The keys a player needs are on one page in the game: **Keys** in the [game
menu](PLAYING-WITH-THE-MOD.md#the-game-menu-esc).

*In Wake of the Ravager:* **Tab** opens the menu, **Esc** with nothing open asks the same
question and **O** opens the overhead map, as here; with the Loader **Esc** opens the menu there too. In the
original sequel, **F5** turns the sound effects on or off, and **T** and **S** already have uses of their own in a
body's window and in a shop. With the Loader, all three do what they do in Shattered Lands with the mod ([the mod
in the sequel](RAVAGER.md#the-mod-in-the-sequel)).

## No critical hits

A natural 20 on an attack always hits, and a natural 1 always misses, but
that is all the d20 does: the game has no critical hits or fumbles. Its attack
routine uses the d20 only for those two checks and the comparison with THAC0,
and never passes it to the damage routine, so a hit on a 20 rolls the same
damage as any other. Only two things multiply a blow's damage: a backstab, and a [helpless
target](#helpless-targets-take-double). (The mod: a backstab multiplies only the weapon's dice, and a helpless
target takes normal damage.) Enlarge adds 10% for each caster level (the mod: only to the weapon's dice).

## Helpless targets take double

(The mod: such a blow hits automatically, for normal damage: [held targets](FEATURES.md#held-targets).)

A creature that is **Paralyzed** (Hold Person, Hold Monster, a sand howler's gaze, Blood Flow...)
or **Out Cold** takes **double damage from every weapon blow** that hits it, and makes no saving
throw at all: it fails each one without a roll. The damage is doubled after a backstab's
multiplier, so a x3 backstab on a held target does x6. Biofeedback's 2 points come off after
that. The blow still has to hit: the game rolls the d20 as usual, and a held target is no easier
to hit. The manual says nothing about any of this. A spell does a helpless target the most damage
that its dice can do.

The mod's rule is that of AD&D 2nd Edition, and the dice log shows it under the attack (`Paralyzed: hit
automatically, for normal damage`).

## The game's two weapons

(The mod: AD&D's penalties, [two weapons](PLAYER-GUIDE.md#two-weapons).)

The manual says a character with two weapons ready uses the second "at a disadvantage", unless the
character is a ranger or dextrous. The game's code does something else. In melee with two weapons
ready, both hands get the opposite of the DEX adjustment for initiative, but never less than 0.
Rangers don't get it. So there is a **bonus** of +6 at DEX 1, +4 at 2, +3 at 3, +2 at 4 and +1 at
5, and nothing from DEX 6 up. In practice there is no off-hand penalty at all: both weapons hit as
well as a single one would. It looks like a plus sign where a minus should be, because AD&D uses
the same DEX adjustment to make two-weapon fighting *harder* at low DEX.

Which weapon strikes first? In the original game it is the one that the character got first,
whichever hand it is in. A hidden thief could then backstab with the left hand's weapon, as Ar'Anda
did in Wake of the Ravager with her dagger instead of Shadowseeker. With the mod, the weapon hand
strikes first in both games.

## Weight and carrying

From the game's code (both games: Shattered Lands and Wake of the Ravager have the same routines). Each
kind of item has a weight. The game's units seem to be tenths of a pound: a dagger weighs 10, a long
sword 30 or 40, and a mace 100. The weight matters in three places:

- **Two heavy weapons** (over 30 each) can't be held in the two hands at once: "Cannot use two heavy
  weapons". The item box says **HEAVY** under a one-handed weapon over 30.
- **A backstab** needs a weapon of 40 or less (below).
- The game never gives a monster or a townsman two heavy weapons at once.

**No load is too heavy.** The game has a warning ready, "Too heavy a load to carry", but it never
appears: the game doesn't add up the items' real weight, and its total always comes to 0. In a test,
a character's STR was set to 1, which allows 3 lb. In Shattered Lands, Cilla could still take
Gerakis's long sword, and in Wake of the Ravager a character with STR 1 took 45 lb. Each time you put
an item on a character, the game compares that total with the **maximum press** in AD&D's STR table
(by STR: 3, 10 lb; 4-5, 25;
6-7, 55; 8-9, 90; 10-11, 115; 12-13, 140; 14-15, 170; 16, 195; 17, 220; 18, 330; 19, 640; 20, 700; and
on up to 25).

**Nothing slows a loaded character** either. The manual says STR "determines how much a character can carry
without becoming encumbered and slowed in combat", and Shattered Lands' program has code that would slow a
character who carries too much, but the game never uses it. In a fight, only the character's Move counts.
Wake of the Ravager doesn't have this code at all.

**In Wake of the Ravager** the routines are all there, but SSI left 71 of its 102 item types weighing
0, so its long swords, armour and shields weighed nothing. With the Loader they weigh as Shattered
Lands' ([Wake of the Ravager](RAVAGER.md)).

**The same item weighs the same in both games.** With the Loader, Shattered Lands' leather chest armour
weighs 9.6 lb. In the original game it weighs 75 lb, five times as much as AD&D's whole suit of 15 lb,
and the sequel has no room for such a big number. Small things in the sequel, such as keys, gems and
rope, weigh 0.1 lb, as in Shattered Lands. No rule uses the weight of armour or small things, so this
changes nothing in play. Dragonsbane is the same metal sword of 4 lb in both games. In the original
sequel it was an obsidian one of 3 lb.

## Attacks from behind and backstabs

From the game's code:

- An attack is **from behind** when the attacker stands in the square directly
  behind the way the target is facing. A creature faces nowhere in particular
  at the start of each round; the first attack on it in the round turns it
  to face that attacker (one of eight directions), and it keeps facing that
  way for the rest of the round. So a second attacker on the far side, later
  in the same round, attacks from behind. (Its own attacks don't turn it.)
  It gets +2 to hit, and the target loses its DEX bonus and its shield. In the
  original game a missile could come from behind too, at any distance, even from
  an archer across the room. With the Loader, only a hidden archer's shot counts
  as from behind. The log calls it "unseen" ([hiding in
  shadows](PLAYER-GUIDE.md#hiding-in-shadows)).
- A **backstab** is an attack from behind by a thief, in melee, with a weapon
  that isn't too heavy (the game's weight value at most 40, a metal long
  sword's). It gets another +2 to hit (+4 in all), and on the thief's first
  two attacks of the round (an off-hand one too) the damage, STR bonus
  included, is multiplied: x2 at thief levels 1-4, x3 at 5-8, x4 at 9-12 and
  x5 from 13 (AD&D's table). (With the Loader: [the first attack's dice
  only](PLAYER-GUIDE.md#from-behind-and-backstabs).)

The table shows which weapons can backstab, both the game's and the
[Loader's](FEATURES.md#new-items). Magic ones count like plain ones. A weapon's
weight depends on its type and material. The game's units seem to be tenths of a
pound, because a dagger is 10, a club 30 and a mace 100, and in AD&D they weigh
1, 3 and 10 lb. So the limit is 4 lb. Missile weapons
(slings, bows, a thrown chatkcha, the javelin (20) and darts (5)) never backstab: it has to be melee.

| Weapon | Material (weight) | Damage | Backstab |
|---|---|---|---|
| Dagger | bone, stone, obsidian, metal (10) | 1d4 | yes |
| Short sword | bone (15); obsidian, metal (30) | 1d6 | yes |
| Long sword | bone, obsidian, metal (10 to 40, metal at the limit) | 1d8 | yes |
| Club | wood (30) | 1d6 | yes |
| Quarterstaff | wood (40) | 1d6 | yes |
| Axe | bone, obsidian (30) | 1d8 | yes |
| Pick | stone, metal (40) | 1d6+1 (the game: 1d4+1) | yes |
| Shillelagh, Flame Blade, Spiritual Hammer (spells) | (10, 40, 40) | 2d4, 1d4+4, 1d4+1 | yes |
| Axe | metal (70) | 1d8 | no |
| Great axe | bone (50); obsidian, metal (70) | 1d10 | no |
| Mace | bone, obsidian, metal (100) | 1d6+1 | no |
| Cahulaks | bone, obsidian, metal (120) | 1d6 | no |
| Gythka | bone (120) | 2d4 | no |
| Polearm | bone, metal (150) | 1d10 | no |
| Double spear (Wake of the Ravager's, gladiators only) | wood (60) | 1d8 | no |
| Trikal (Wake of the Ravager's, gladiators only) | wood (80) | 1d10 | no |
| Lotulis (Wake of the Ravager's) | stone, obsidian, metal (100) | 1d10 | no |
| Two-handed sword (Wake of the Ravager's great sword) | bone (110); obsidian, metal (150) | 1d10 | no |

The game's tables have three more types of weapon, but no item in the game belongs to them.

## The game's saving throws

(The mod: against a spell you roll [the spell save](FEATURES.md#spells-saved-against-with-the-spell-save). DEX
counts against fire, cold and electricity, instead of the doubled d20. Dwarves and halflings have Dark Sun's
bonus. See [the rules in your game](PLAYER-GUIDE.md#saving-throws).)

From the game's saving throw routine. Each spell says which of the five saves on the character sheet it uses. A natural
1 always fails and a natural 20 always saves (but in the patched game not where no save is possible, see below).
Otherwise the d20 with the modifiers below must reach the save's number.

**Petrification/polymorph for almost every spell.** In the game's code, almost every spell asks for the third save on
the sheet. The clouds, Poison, Slay Living and the psionic attacks ask for paralysis/poison/death. The game never uses
the spell save, which is the one AD&D has for spells:
a 3rd-level warrior needs 13 against Psychic Crush (paralysis) and 14 against
Fireball (petrification), where the spell save would be 16.

**Fire, cold and electricity: the d20 counts double.** Each spell's record has
a word of flags saying what kind of damage it does, and the saving throw code
doubles the d20 whenever the kind is fire, cold or electricity. Nothing else
is doubled: not acid (Acid Arrow), crushing (Ice Storm, Magical Stone), poison
(Cloudkill), draining (Vampiric Touch, the Cause Wounds spells) or the psionic
attacks. The doubled spells are:
- fire: Burning Hands, Flaming Sphere, Fireball, Flame Arrow, Minute Meteors,
  Fire Shield, Wall of Fire (both), Focus Heat, Produce Fire, Flame Strike;
- cold: Chill Touch, Cone of Cold;
- electricity: Shocking Grasp, Lightning Bolt.

In between a 1 and a 20 the doubled roll makes saving far easier: needing 14,
a normal d20 saves 35% of the time and a doubled one 70%, which is why
Fireball's victims usually get away with half damage. It isn't AD&D, and the
game never explains it; it may have been meant as a dodge. The mod's
[**Saving throws against spells**](FEATURES.md#spells-saved-against-with-the-spell-save)
(always on) puts the spell save back and takes the doubled d20 away.

The target's spells and effects:
- Blessed +1, Barkskin +1, Spirit Armor +3 (but not on
  paralysis/poison/death saves), and the Save penalty effect −1.
- Prayer: +1 if its caster is on your side, −1 if not.
- Protection from Evil +2 against an evil caster (lawful, neutral or chaotic
  evil); Protection from Fire and from Cold +3 against fire and cold spells;
  Protection from Lightning +4 against electricity.
- +4 against a spell aimed at one target (not an area) when the caster can't
  see you: either the caster is Blind, or you are Invisible and the caster can't
  detect it. Against an undead caster, Invisible to Undead counts too.

Class, race and abilities:
- WIS, against mind-affecting spells, charms and holds, fear and illusions: −6
  at WIS 1, −4 at 2, −3 at 3, −2 at 4, −1 at 5-7, +1 at 15, +2 at 16, +3 at 17
  and +4 at 18 and up.
- CON, on paralysis/poison/death saves: −2 at CON 1, −1 at 2, +1 at 19-20, +2
  at 21-22, +3 at 23-24 and +4 at 25. Dwarves and halflings also add +1 for
  every 3.5 points of CON to this save, whatever its cause. Dwarves and
  halflings who are fighters, gladiators or rangers, but no others, get the same
  bonus on all five saves when they gain a level. Dark Sun's own rule is
  different. It gives dwarves and halflings of every class a bonus from CON
  against rods, staves, wands, wizard spells and poison, instead of the usual
  CON adjustment (with the Loader: [CON as in AD&D](FEATURES.md#con-as-in-add)).
- Druids +2 against fire and electricity; psionicists +2 against
  mind-affecting spells and charms.
- Some spells carry a modifier of their own (a monster's poison at −4).

Spells with rules of their own: creatures of 6th level or lower can't save
against Cloudkill; against Chaos only warriors (fighters, gladiators and
rangers) can (the mod: [both as the manual has them](MAGIC.md#spell-effects)); against Dismissal the target adds its level and takes away the
caster's. "Can't save" means −100 on the save, but the game reads the total wrongly
([where](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#the-saves-and-the-other-spells-and-psionics)).
A total such as −85 counts as 171, so the creature **always saves**. In a test, Arena Guards who were "unable to save"
took only half of Cloudkill's damage. In the patched game "can't save" always fails, even on a natural 20, whatever you
set in the Options ([The game's bugs, fixed](GAME-BUGS.md#spells-and-psionics)). In the original game nobody can save
against Scare, because the spell allows no save. The code has rules for it that are never used: everyone of 6th level
and up always saves, and below that only elf or half-elf priests can. Even those couldn't have, because the code asks
for somebody who is both an elf and a half-elf. In the patched game these rules work, and priests who are elves or
half-elves can save ([The game's bugs, fixed](GAME-BUGS.md#spells-and-psionics)).

Rules in the code that never come into play: Cloak of Bravery gives +4 against spells
marked as fear spells, but no spell in the game has that mark (the patched game marks
them: see [The game's bugs, fixed](GAME-BUGS.md#spells-and-psionics)). In the same way,
AD&D's DEX adjustment for attacks that you can dodge exists in the code, −5 to +6 on
the save, but no spell uses it. The mod's [rule change](FEATURES.md#rule-changes) uses
it for fire, cold and electricity. No item in the game improves your saves. It has no
rings or cloaks of protection, so the mod adds [rings and
cloaks](FEATURES.md#new-items) of its own. The log shows their plus in saving throws as `+1 Ring of Protection` and `+1 Cloak of Protection`
([AD&D's rules for them](FEATURES.md#rings-and-cloaks-of-protection)).

## Monsters' defences

From the game's damage and fighting code; none of this is in the manual:

- Every creature has a monster kind, and each kind a resistance class and a
  set of properties, in a table the game fills when it starts.
- Every hit has damage kinds: fire, cold, electricity, acid, poison, draining,
  psionic, death, and for weapons crushing, edged or pointed, from the item's
  type; a natural (unarmed) attack is crushing, whether it is a fist or a
  monster's claw (with the Loader some are edged: a party thri-kreen's claws and bite, [Erdlu
  Claw](FEATURES.md#new-wizard-spells)'s talons, and every claw and bite by or against a druid in a beast's shape).
  A weapon's hit also counts as +1, +2 or +3 or better, by the plus of the weapon or its ammunition, whichever is
  higher. A monster's own attacks count as magical by
  its level: (level - 2) / 2, so a 6th-level monster hits like a +2 weapon.
- A resistance class has up to four rules. Each names some kinds of damage and
  the percentage of it that the creature takes. If several rules apply, the
  highest percentage counts. For example, "crushing, edged and pointed: 0%"
  together with "+1 or better: 100%" means that only magical weapons hurt the
  monster.
  The game's 14 classes come to: only +1 (or +2) weapons hurt it, sometimes
  with immunity to poison and draining, or to fire; half damage from
  non-magical weapons and psionic attacks (the Rampager); immune to crushing
  weapons (the mastyrials); immune to crushing and pointed weapons, fire and
  acid, so that only edged weapons hurt it (the slimes); immune to fire and
  cold (and half from electricity); half from fire; immune to poison; immune
  to psionic attacks.
- Properties: can't be charmed or held; unaffected by spells left on the ground
  (fogs, clouds, walls, Web, Grease); not held by Grease, Web, Entangle, Solid
  Fog or Quicksand; and hits that also cast one of the monsters' powers on the
  target: 2d6 cold, 2d6 or 20 acid, paralysis, poison of 10 or 30 damage, a
  deadly Poison, disease on 1 hit in 10. The 20 acid (the Rampager's) and a
  corroding touch (the Babau's) can also destroy a worn item (see [Items saving
  against acid](FEATURES.md#items-saving-against-acid)). With the mod's monsters as the
  manual describes them, some of these differ ([which](PLAYER-GUIDE.md#monster-attacks-in-shattered-lands)):
  the shadows drain STR in place of cold and paralysis.
- Undead (race 9 on the character sheet) take nothing from poison and
  draining, and mind-affecting spells, charms and holds don't work on them.
- The people you fight, such as Kurzak or the Arena Guards, start with their weapons and armour
  in the backpack. They put them on only when they first act in a fight. Until then they have
  AC 10, so their armour doesn't help against your opening blow, a backstab, or any blow in the
  first round before they act. After that, they fight with the weapon (in place of the first
  two natural attacks) and the armour counts. They never put on rings, cloaks, belts, boots or
  amulets. (With the Loader: [worn from the
  start](GAME-BUGS.md#who-turns-up-and-how).)

The dice log notes a weapon hit that takes less than its roll, or nothing at
all, with what the monster's defences say about it
(`Mastyrial takes none of the 6 damage: crushing weapons can't hurt it`: the
game's mastyrials take nothing from clubs and maces, only from edged and
pointed weapons).

## Spells and effects

What the log says about spells comes from the game's own spell records and
code, checked by casting each spell in a fight. Where the game differs from the
AD&D rules, the log follows the game.

**Damage.** Each spell's record gives its dice: base dice plus dice (and a flat
bonus) for each step of caster level, counted up to level 10. So Fireball and
Lightning Bolt do at most 10d6, and Burning Hands 1d3 + 2 a level. A save halves
the damage, or stops it all for spells such as Chill Touch. A helpless creature
(Out Cold or Paralyzed) gets no save and takes the most the dice can do.

**No spell misses.** The game rolls no attack for a spell: Acid Arrow, Turn
Pebble to Boulder, Magical Stone, Condense and the touch spells (Chill Touch,
Shocking Grasp, Vampiric Touch, the Cause spells, Poison) always land, whatever
the target's AC. Its code has a place for a roll to hit with the missile spells
([where](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#spells-roll-to-hit)),
but the answer there is always "hit". With the mod's [spells roll to
hit](FEATURES.md#spells-roll-to-hit) they roll against
the target's AC as a weapon does.

**Saves.** Almost every spell is saved against with petrification/polymorph,
and against fire, cold and electricity the save's d20 counts double (the mod: the spell save, and
DEX in place of the doubling): see [The game's saving throws](#the-games-saving-throws).

**How long.** A duration is (caster level × so much + dice) × a unit of time.
A round is 60 game seconds. Some effects last a number of uses instead
(charges):
- Stoneskin: 1 every 2 levels + 1d4. Any damage uses up a charge, but only blows are
  stopped: fire still gets through. A blow that also has a power, such as the Rampager's
  acid claw, uses up two charges, one for the blow and one for the power. The same goes
  for Ironskin and Armor (with the Loader, only one: [The game's bugs,
  fixed](GAME-BUGS.md#effects-that-did-the-wrong-thing)).
- Ironskin: 1d6 blows stopped (the mod: one for each caster level).
- Mirror Image: 1 every 3 levels + 1d4 images. They don't stop weapons. Three times
  in four, an image takes a spell aimed at you alone, whoever cast it. So if you
  cast Armor on yourself, you usually lose the spell and an image. (With the Loader: [each hit and each foe's
  spell](GAME-BUGS.md#spells-and-psionics).)
- Invisibility: one attack or hostile spell ends it. Improved Invisibility is
  timed instead, so attacking doesn't end it.
- Minor Spell Turning: one spell turned back (the mod: every 1st- to 3rd-level spell, for 3 rounds a caster level).
- Armor: a number of damaging hits, one charge each (with the Loader: see
  [The game's bugs, fixed](GAME-BUGS.md#spells-and-psionics)).

Charm, Feeblemind and a few others last until removed. A Web holds the strong for a while only: 3 rounds with
STR 18 or more, 5 with 13 to 17.

**What effects do**, from the game's code:

| Effect | In the game |
|---|---|
| Blessed / Cursed | +1 / −1 to hit (Bless also +1 on saves); a Curse ends Bless. Bless together with a curse cancels it out, but no longer ends it (only Remove Curse does) |
| Hasted / Slowed | Hasted: double movement and attacks, +2 initiative (in the original game it costs you nothing, because nobody has an age; with the Loader it costs [a year of age and a system shock roll](FEATURES.md#ages-and-magical-aging)). Slowed: half movement and attacks, loses every other turn, −4 to hit, AC 4 worse, −2 initiative. Each cancels the other; Free Action and Protection from Paralysis stop Slow |
| Paralyzed | Loses its turns, can't move, fails every saving throw. Free Action and Protection from Paralysis stop it |
| Stuck (Grease, Web, Entangle, Solid Fog, Quicksand) | Can't move in a fight; Free Action stops it; some creatures are immune |
| Afraid | The computer runs it; it can't attack or cast. Undead are immune, and Cloak of Bravery stops the next fear (and ends) |
| Charmed | Joins the caster's side, run by the computer |
| Confused | Each turn a d10: 1 runs off, 2–6 does nothing, 7–9 fights for a side picked with a d2, 10 acts normally (the log shows the rolls) |
| Berserk | Fights for a side picked at random each turn; can't cast. In the game a party member could be left on the monsters' side when this or Confused ended; the patched game puts it back ([bugs fixed](GAME-BUGS.md#sides-and-blows)) |
| No Attack (Stinking Cloud) | Can't attack or cast harmful spells |
| No spell use, Feeblemind | Can't cast spells. Feeblemind also makes INT and WIS 3 while it lasts, and they come back afterwards. In the original game nothing ends it. With the manual's spells it stops psionic powers too, and the mod's Heal cures it |
| Blind | AC 4 worse, −2 initiative, can't cast spells that need sight |
| Acid (Acid Arrow) | 2d4 acid damage at the start of each round while it lasts. In the original game it never burned after the first hit. In the patched game it does ([bugs fixed](GAME-BUGS.md#spells-and-psionics)) |
| Poisoned | Fatal: a failed save against a deadly poison kills at once (1000 damage), in a fight too |
| Cloak of Fear | Whoever hits the wearer has Cause Fear cast on them, once |

Other things the game does its own way:
- Strength adds 1d6 to STR while it lasts, up to 24, and so does the psionic
  power Adrenalin Control. With the manual's spells, Strength adds 1d8, 1d6 or
  1d4 depending on the class, and of the two bonuses only the bigger counts.
  Being Weakened, or lending strength, lowers STR, but never below 3. A second
  Strength replaces the first.
- Chill Touch takes 1 STR (Weakened) from a creature that fails its save, but
  the spell's time is 0, so the effect ends at once (with the manual's spells,
  an hour).
- CON 20 or more gives a hit point back every 5 minutes of game time, at any
  such CON (AD&D: one an hour at 20 to one every 10 minutes at 25; with the
  Loader: [CON as in AD&D](FEATURES.md#con-as-in-add)). Every party member
  gets a psionic strength point back every 5 minutes.
- Enlarge adds 10% a level of its caster to the whole of a melee hit's
  damage, STR's bonus and the weapon's plus included, rounded down (with the
  Loader: [only the weapon's dice](FEATURES.md#enlarge-multiplies-the-weapons-dice-only)).
- Shillelagh, Flame Blade and Spiritual Hammer need an empty hand: with a
  weapon ready the game says "Failed, weapon in hand" and nothing happens.
- Death spells (Slay Living, Dismissal) do the target's HP + 10 on a failed
  save.
- In the arena, summonings fail ("Your summoning goes unanswered").
- A spell's caster level is the caster's highest level in a class that shares
  a sphere with the spell. Priests have one element each (cleric, druid and
  ranger classes come in air, earth, fire and water): Flame Blade, Focus Heat
  and Flame Strike are fire spells, Blood Flow and Dehydrate water, Deflection
  air, while spells such as Bless, Barkskin or Spiritual Hammer belong to
  every sphere. Cast by a priest of another element, an elemental spell counts
  caster level 0. The game shows each priest only their element's spells, so
  this only happens if a character somehow has the others.
- Clerics never have the common 4th and 5th-level priest spells: Cure Serious
  and Critical Wounds, Raise Dead, Neutralize Poison, Free Action and the rest
  are marked for druids alone (a cleric's 4th and 5th levels are its element's
  spells only). The mod's Healer kit gives them to a water cleric.

The spell's area catches its caster too. Cilla's Scare made her Afraid, and her
Fireball, cast at a Slig next to her, killed her.

### Each cleric spell against the manual

This table compares what the manual says about each cleric spell (pages 68–78) with what the game
does. "Save" means the petrification/polymorph save, unless another one is named (with the [rule
change](FEATURES.md#spells-saved-against-with-the-spell-save) it is the spell save). Durations are
in rounds, and a turn is ten rounds. The dice log shows each spell as it works: its dice for damage
or healing, the save, and each effect that begins or ends. If the log shows more than that, the row
lists it after "the log:".

For the mod's rules see [spell effects](MAGIC.md#spell-effects) and [psionic powers](PLAYER-GUIDE.md#psionics).

| Spell | The manual | The game |
|---|---|---|
| Bless | +1 to hit; not on anyone next to a monster; 6 rounds | +1 to hit and +1 on saves; not on anyone next to an enemy (the patched game measures that from where each person stands); together with Curse, the two cancel out (in the original game Bless ended the curse); 6 rounds |
| Cause Fear | flees 1d4 rounds; save | Afraid for 1 round a level on a failed save (the mod: 1d4 rounds); undead immune; Cloak of Bravery +4 (with the patched game) |
| Cause Light Wounds | 1d8 | 1d8, no save |
| Cure Light Wounds | heals 1d8 | heals 1d8 |
| Curse | −1 to hit; not next to the party; 6 rounds | −1 to hit, no save; ends Bless; 6 rounds, or until Remove Curse ends it (Dispel Magic doesn't) |
| Entangle | moves very slowly; save for half; 1 turn a level | Stuck (can't move at all) on a failed save, for 1 round (with the Loader 10 rounds, the book's turn) |
| Invisibility to Undead | undead ignore the warded creature; 6 rounds | until it attacks or casts at an enemy; +4 on saves against an undead caster's spells aimed at it |
| Magical Stone | three stones, 1d4 each, 2d8 against undead | three stones, 1d4 crushing each, no save; in both games a stone does double damage to undead (2 to 8, like the 2d4 in the *Player's Handbook*), and the dice log says "(doubled: Magical Stone against an undead)" |
| Protection from Evil | AC and saves +2 against evil; 3 rounds a level | AC −2, +2 on saves against an evil caster; 3 rounds a level |
| Remove Fear | ends fear | ends Afraid |
| Shillelagh | a magical club in hand | a Shillelagh in an empty hand (a weapon held: "Failed, weapon in hand"); 4 + 1 a level rounds |
| Aid | as Bless, and 1d8 extra HP | Blessed and 1d8 extra HP; lasts 1 round and 1 more for each level. When it ends, HP above the maximum are lost. The log: the 1d8, the effects and the HP lost |
| Barkskin | base AC 6, 1 better per 4 levels; +1 on saves | the same |
| Charm Person or Mammal | fights for the cleric; save; combat only | Charmed on a failed save |
| Dust Devil | a dust devil fights for the cleric; 2 rounds a level | summons one, 2 rounds a level (none answers in the arena) |
| Find Traps | traps found; 3 turns | Detect Traps: anyone finds traps for certain; 3 turns |
| Flame Blade | a blade of fire, 1d4+6; 4 rounds + 1 per 2 levels | a Flame Blade in an empty hand, like Shillelagh; 1d4+4, as in the AD&D book, but no bonus against undead (with the Loader +2, as in the book) |
| Hold Person | rigid; 2 rounds a level; save | Paralyzed on a failed save, 2 rounds a level; it works only on humans, dwarves, elves, half-elves, half-giants, halflings and muls, never on a thri-kreen or a monster (they don't even roll a save) |
| Resist Fire, Resist Cold | half damage, +3 on saves; 1 round a level | +3 on saves against fire (cold) spells, and half the damage of a spell that is all fire (cold); the log: the effect, and "(halved: ...)" on the damage |
| Spiritual Hammer | a hammer that hits +1 monsters | a Spiritual Hammer in an empty hand, as Shillelagh, +1 at any level; lasts 3 rounds and 1 more for each level (with the Loader +1 at caster levels 1-6, +2 at 7-12 and +3 from 13th, as in the Player's Handbook) |
| Bestow Curse | −4 on attacks and saves; save; permanent | Cursed: −1 to hit only, with no save, and gone by the target's next turn (its record gave it 0 rounds, seen in DOSBox); Dispel Magic or Bless ended it. The mod's: [as the manual](MAGIC.md#cleric-spells); the log: the save, the effect and its end |
| Cause Blindness or Deafness | blind or deaf; save | Blind (AC 4 worse, −2 initiative, no spells needing sight) on a failed save, until cured |
| Cause Disease | saps STR and HP; save | Diseased on a failed save: nothing is lowered; a STR something else lowered stays down until it is cured |
| Conjure Lesser Elemental (four) | 1 turn + 1 round a level | summons one, 10 + 1 a level rounds |
| Cure Blindness or Deafness, Cure Disease | cure them | end Blind, Diseased |
| Dispel Magic | removes spells | rolls a d100 for each effect. The effect ends on a roll of no more than 50 + 5 x the dispeller's level − 5 x the effect's caster level. (If the target has several effects of one kind, their levels are added.) It can't end Biofeedback, Diseased, Feeblemind, Synaptic Static, Mind Bar, Poisoned, Graft Weapon, No spell use or Stuck, nor the mod's Friends and a stinkpot's Nauseated. With the manual's spells it can't end Cursed either: only Remove Curse does. The log: each d100 |
| Magical Vestments | AC 5, 1 better per 3 levels above 5; 5 rounds a level | the same |
| Negative Plane Protection | stops one draining attack by undead | the game's own never worked; the patched game: a save against paralysis/poison/death stops one, and the undead takes 2d6 |
| Prayer | +1 to hit, damage and saves for friends, −1 for foes; 1 round a level | the same; the log: the effect, and the ±1 of each attack, hit and save |
| Protection from Fire | +3 on saves, half damage | as Resist Fire, lasting 1 turn a level; the log: as Resist Fire |
| Remove Curse | ends Bestow Curse; unreadies cursed items | ends Cursed (Bestow Curse's or Curse's), and puts a lowered STR back to the score (the game's own ended no curse); the log: the curse's end and the STR change |
| Remove Paralysis | ends paralysis and slow | ends Paralyzed and Slowed |
| Summon Insects | a cloud: 4 a round, AC 2 worse, −2 to hit | summons a creature for 1 round a level |
| Abjure | sends extraplanar creatures home | rolls a d20, and needs 11 − the caster's level + the target's level or more. If it succeeds, a summoned creature is sent away (it takes 1000 damage). The log: the d20 and the result |
| Blood Flow | heals 2d6, or stuns an enemy up to 4 rounds; save | heals its own side 2d6; anyone else is Paralyzed for 1d4 rounds, no save (the mod: a save stops it), and takes no damage; the log: the roll, or the effect |
| Cloak of Bravery | +4 on saves against fear, once | ends fear; the next fear fails and ends it; +4 against fear spells (with the patched game) |
| Cloak of Fear | the first who hits it must save or flee, once | the first who hits it has Cause Fear cast on them; the log: the effect, then the Cause Fear |
| Condense | 3d6 | 3d6 crushing, no save |
| Cure Serious Wounds | heals 3–17 | heals 2d8+1 |
| Cause Serious Wounds | 3–17 | 2d9 in the game; 2d8+1 with the patched game |
| Dehydrate | 2d6 + 1 a level | the same, no save |
| Dust Cloud | blocks sight and missiles | a cloud on the ground; its record has no damage or effect |
| Focus Heat | 2d6 + 1 a level; save for half | the same, fire (the game doubles the save's d20; the mod counts DEX instead) |
| Free Action | breaks slow, hold and webs | ends Paralyzed and Slowed when cast; then can't be Paralyzed, Slowed or Stuck, 1 turn a level (the mod: also frees the Stuck when cast) |
| Neutralize Poison | ends poison | ends Poisoned |
| Poison | save or die | Poisoned on a failed save against paralysis/poison/death, and killed by it at once (1000 damage), in a fight too |
| Produce Fire | 2–5 in a 12' square | 1d6 fire, no save; burns 1 round |
| Protection from Evil 10' Radius | +2 AC and saves for the target and friends beside it | each round, Protection from Evil for that round on its side close by; 1 turn a level |
| Protection from Lightning | +4 on saves, half damage | +4 on saves against lightning spells, and half a spell's damage that is all electricity; the log: as Resist Fire |
| Cause Critical Wounds | 6–27 | 3d9 in the game; 3d8+3 with the patched game |
| Conjure Elemental (four) | 1 turn a level | summons one for 10 + 1 a level rounds |
| Cure Critical Wounds | heals 6–27 | heals 3d8+3 |
| Deflection | small missiles miss | missile attacks miss it, and breath weapons do nothing to it |
| Dispel Evil | AC −7 against summoned evil creatures, which save when hit | AC −7 against evil; no save for the creature |
| Flame Strike | 6d8; save for half | the same, fire |
| Insect Plague | 1 a round, blocks sight, no spellcasting | each round in the cloud: no spells for a round, and on a failed save 1 damage and Afraid, 2 rounds a level (seen in DOSBox) |
| Ironskin | immune to weapons | 1d6 blows stopped (the mod: one a caster level) |
| Quicksand | sinks and is held; 1 turn + 1 round a level | Stuck on a failed save, for 1 round (the mod: no save, for as long as it stands in the quicksand) |
| Raise Dead | by CON and how long dead; −1 CON; 1 HP | always works on the dead, except elves: −1 CON, 1 HP (the mod: [a roll by CON](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead)) |
| Slay Living | dies on a failed save, 3–17 if saved | HP + 10 damage on a failed save against paralysis/poison/death; half of 4d8 (2–16) if saved, as the Loader's description now says |
| Wall of Fire | fire to those passing through | 4d4 + 1 a level fire, no save |

Kits that heal more (the Healer, Lifebinder, Rescuer) are on [the kits page](KITS.md).

### Turn Undead

(The mod: AD&D's table, where the undead flee or are destroyed and a failure bars another try that fight: [the
mod's turning table](MAGIC.md#adds-turning-table).)

A cleric's Turn Undead is a button on the USE screen (the spell 190, or 306 in Wake of the Ravager), not a spell: it takes no slot.
Only clerics have the button, and druids never get it. It tries to turn each undead creature in its area, one at a time.
You can also use it outside a fight, but then it starts one. For each the game rolls a d20 and needs
10 + 3 x (column - row) or more:

- The column comes from the creature's hit dice. For 1 to 4 HD it is the same number. From 5 HD it is
  one more, so 5 HD is column 6. It is 13 at most.
- The row comes from the level of the best cleric class. For levels 1 to 10 it is the same number.
  Level 11 counts as 10, 12 as 11, and 13 or more as 12.
- If the number needed is 22, it becomes 20. If it is higher, the priest can't succeed. If it is 1 or less, the priest always does.

If the roll succeeds, the creature is **destroyed** (it takes 1000 damage). If not, nothing happens:
undead never flee, and the game doesn't remember the try. It ends the cleric's turn, but on the next
turn the same cleric can try again, on the same creature too. The description says "May be used once
per creature", but the game doesn't keep to that. Magic resistance is
checked first; there is no saving throw.

Against [AD&D's turning table](MAGIC.md#adds-turning-table) (2nd edition), the steps of 3 are the same, but:

- AD&D has a row between 1 and 2 HD (zombies) and one between 5 and 6 HD (ghasts). The game's 2 HD uses
  the zombie row and its 3 HD AD&D's 2 HD row (both one easier than AD&D's 2 and 3-4 HD rows), and its
  5 HD the ghast row (one harder than AD&D's 5 HD row); 1, 4 and 6-11 HD are AD&D's rows.
- AD&D's T (turned: the undead flee) and D (destroyed) are all destroyed in the game, and D* (2d4 more
  of the kind destroyed) is one.
- AD&D's levels 12-13 share a column; the game gives level 13 the 14+ one (one easier).

The game's undead (their sheets in the game's data): Zombie, Convert and Tara's Follower 2 HD, Shadow 3 or
6, Skull Elder 4, Shadow Guard, Shadow King, Shadow Prince, Shadow Worker, Aposs, Cragg, Tanelyv,
Tristram and Tynan 6. A 3rd-level cleric needs 7 against a Zombie and a 20 against the 6 HD ones (a 1st or 2nd
level cleric can't turn those at all).

The dice log shows each try. It goes by the mod's table, where the same cleric needs 10 against a Zombie:
`Seneca turns Zombie: d20 = 14, needs 10+ (priest level 3 vs 2 HD, AD&D's table) -> turned: flees 3d4 = 7
rounds (Afraid)` ([where in the code](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#turn-undead-minute-meteors-and-flame-arrow)).

## Psionics

Psionic powers are numbered after the spells (Detonate 138 to Thought Shield
171) and go through the same code: the same records for damage, saves and
effects, so the log treats them like spells and names them. Some things are
their own:

- **Level.** Only Flesh Armor grows with the psionicist level. The other
  powers work the same for everyone who has them, though a power of a higher
  level stands up better to Dispel Magic. Somebody without psionicist levels
  gets the Flesh Armor their power check rolls.
- **PSP.** A power costs its PSP to use. Kept-up powers (Inertial Barrier,
  Biofeedback, Graft Weapon...) cost more PSP at the start of each round, and
  the game puts them on again for another round; when the PSP runs short, the
  power drops. The log shows every change in a party member's PSP
  (` K'ratchek spends 18 PSP (52 -> 34)`).
- **The power check.** Each use rolls a d20 that must come up at or under the
  power's score: the ability the power uses (CON for most psychometabolism and
  psychokinesis, WIS for telepathy, Disintegrate and Enhanced Strength, INT for Superior
  Invisibility, Mind Bar and Synaptic Static) plus the power's adjustment, from
  −1 (Lend Health) to −7 (Mind Blank). A 1 always works and a 20 always fails;
  a failure says "psionic power check fails" and costs half the PSP. The game
  also keeps a number for each power a character knows, and adds anything
  above 1 to the score, but no code was found that raises it. Within 90
  yards of someone else's **Synaptic Static**, friend or foe, the user first
  rolls a d20 against the score of the power: over it, "psionics disrupted by
  static". Otherwise the Static's keeper rolls a d20 at or under their own
  Synaptic Static score, and no lower than the user's, to disrupt it. That score
  is 2 lower past 20 yards and 5 lower past 50 (*The Complete Psionics
  Handbook*, p. 91). The log shows each of these rolls.
- **Detonate** (the daggorans use it too): besides 1d10 from the blast, it picks
  the most fragile item that the target wears. Each item has a fragility number,
  and the lowest is the most fragile: a cloak has 3, a bone helm or leather
  chest armour 4, and bone scale arm or leg armour 5. An item with 6 or more,
  such as a short sword, is never picked. Of two equal ones it takes the first.
  The game rolls a d20 and destroys the item on a roll under 15 minus its plus,
  which is 70% for a plain item. From a stack it destroys only one. The log
  shows the check.
- **Psionic defence.** Four powers attack the mind: Psychic Crush, Ego Whip, Id
  Insinuation and Psionic Blast. A character defends with WIS − 7. If they put
  up a defence power beforehand, it stays up at no cost each round, and they can
  defend with that power's rank plus half its cost, if it is better. Each time,
  they pay its cost again, if they can. A monster defends with its level if that
  is better. The game then rolls twice from 1 to the defence number. If both
  rolls are higher than the attacker's own roll for the power, the defender
  resists it. **With the Loader**, a party member defends
  with its best defence mode, as the manual says ([psionics](PLAYER-GUIDE.md#psionics)).
- **Mind Bar** adds 75% magic resistance against mind-affecting spells:
  charms, holds, Scare, Confusion, Chaos, Feeblemind, Minor Malison, and
  against Domination and Mass Domination. The log's
  magic resistance line counts it, and Lower Resistance halving the result
  (with the manual's spells: 30% + 1% a caster level off instead).
- **Magic resistance** is a d100 against the creature's number. The games stop the spell on a roll
  under it. **With the Loader** a roll equal to it stops the spell too, as in AD&D.
- **Body Weaponry** makes unarmed attacks 2d4; **Animal Affinity** at least
  1d10. Only the first of a creature's natural attacks: a thri-kreen's four
  claws, not its bite. **With the Loader**, Body Weaponry's arm is the
  broadsword its description names (the *Arms and Equipment Guide*'s 2d4,
  1d6+1 against a large creature, slashing): its blows cut, and do 1d6+1 to a
  large target; Animal Affinity's claws cut too.
- Monsters use them too: the Screamer Beetle's special attack is Psychic
  Crush (1d8, save vs paralysis/poison/death for half).

### Each power against the manual

What the game's code does with each power, next to the manual's text. Every use
also logs the power check and the PSP spent; for a power that allows a save, the log shows that too.

| Power | The manual | The game | The log |
|---|---|---|---|
| Detonate | 1d10 to everyone within 10'; may turn an item to ash | 1d10 to the target only, no save; then destroys its worn item that breaks most easily on a d20 under 15 less its plus (above) | the blast's damage and the item check |
| Disintegrate | save vs death or turned to ash | save vs paralysis/poison/death (the same save) or 10,000 damage | the save and the damage |
| Project Force | 1d6 plus the target's AC | 1d6 plus the target's AC, DEX and shield counted (less against a good AC), half on a save vs breath weapon | the 1d6, the save, the damage with the AC in it and the HP lost |
| Ballistic Attack | 1d6 on a successful hit | 1d6 on a successful roll to hit | the roll to hit and the damage |
| Control Body | the target fights for you at −6 to hit | on a failed save vs paralysis/poison/death it joins your side for 5 rounds, under the computer's control, at −6 to hit | the save, the charm and the −6 |
| Inertial Barrier | halves damage from breath, missiles, gas, acid, ice storms | missiles, Ballistic Attack, fire, acid, gas and some breath lose a roll of their own damage dice, without pluses. It guards everyone within 3 yards of its user. It doesn't stop Magic Missile, Project Force, plain heat or cold, light or a gaze | the dice taken off |
| Animal Affinity | claws, 1d10 | unarmed attacks at least 1d10 | the effect |
| Energy Containment | no damage from electricity, cold, fire, heat, sound | for 10 rounds, a save against fire, cold or electricity rolls a doubled d20: no damage if it's made, half if it fails | the save and the damage |
| Life Draining | drains up to 6 HP as extra HP for an hour | 1d6 damage. It heals the user first, and the rest is extra HP for an hour, up to 10 above full health | the drain roll and the HP |
| Absorb Disease | takes the target's disease to cure it | takes the disease (the mod's fix: the game also gave 1d6 STR) | the effect |
| Adrenalin Control | STR + 1 to 6 | STR + 1d6, at most 24 (with the manual's spells not added to Strength's: the bigger counts) | the 1d6 and the STR |
| Biofeedback | damage −2 and AC −1 | AC −1, and 2 off each blow and any other crushing, edged or pointed damage, leaving 0 of a blow of 2 or less (with the manual's spells at least 1) | "AC −1", and `-2 Biofeedback` on a hit's line |
| Body Weaponry | the arm as a wood or steel weapon | unarmed attacks 2d4 (with the Loader cutting, 1d6+1 on a large target: a broadsword) | the effect, and `1d6+1 for 2d4` on a large target's hit |
| Cell Adjustment | heals wounds, cures diseases | heals 2 HP (with the manual's spells 1d4); its record cures disease (Diseased removed) | the HP regained; with the manual's spells the 1d4 and the cure |
| Displacement | attacks miss the image; AC −2 | AC −2 | the effect |
| Enhanced Strength | STR up to 24, cost twice the points | STR 24 (a higher one kept), cost (24 − STR) × 2 | the effect and the PSP |
| Flesh Armor | armour by level, no penalties | AC 10 − psionicist level at best; without psionicist levels it did nothing, and now the power check picks it by the book: 1 AC 9, 2 AC 8, 3-4 AC 7, 5-6 AC 6, 7-8 AC 5, 9-10 AC 4, 11+ AC 3, and 1 better on the power score itself | the effect with its AC, and the AC the check gave |
| Graft Weapon | +1 to hit, can't switch weapons | +1 to hit and +1 damage; stops picking pockets, locks and climbing | the effect, and both bonuses |
| Lend Health | gives HP, within both maximums | gives the target's missing HP, keeping the user at 5 or more | the HP both ways |
| Share Strength | gives STR at 2 for 1 | target + a, user − 2a (a up to 24 − its STR and (the user's STR − 3) / 2) | the effects (not the amount) |
| Domination | controls the target; combat only | Charmed for 5 rounds on a failed save vs petrification/polymorph (vs spells with [the mod's rule](FEATURES.md#spells-saved-against-with-the-spell-save)); combat only | the save and the charm |
| Mass Domination | up to 5 creatures | up to five creatures, each aimed at in turn, for one PSP cost (by the first one's level); each saves as against Domination or is Charmed for 10 rounds | each save and charm |
| Psychic Crush | up to 6 damage | 1d8, half on a save vs paralysis/poison/death (with the Loader a save takes it all, as the Complete Psionics Handbook); psionic defence first | the defence, save and damage |
| Superior Invisibility | unseen; ends if it attacks | Invisible through 15 blows of its user's | the effect |
| Ego Whip | stunned 1d4 rounds | can't attack or cast harmful spells for 1d4 rounds; psionic defence, no save | the defence and the effect |
| Id Insinuation | paralyzed 1d4 rounds; combat only | Paralyzed 1d4 rounds; psionic defence, no save; combat only | the defence and the effect |
| Psionic Blast | believes it has lost 80% of its HP | psionic defence first; then, on a failed save vs paralysis/poison/death, the target really loses HP down to a fifth of its maximum. With the Loader, a party member gets the HP back when the fight ends, and wakes if unconscious. Until then, a blow that would kill them only knocks them out | the defence, save, HP lost and given back |
| Mind Bar | 75% resistance to mind spells | the same, and to Domination and Mass Domination | the resistance roll |
| Synaptic Static | no one nearby can use psionics | its keeper can't use another; anyone else within 90 yards must beat the static (above) | the contest |
| Tower of Iron Will, Intellect Fortress, Mental Barrier, Mind Blank, Thought Shield | defences against psionic attacks; Mind Blank always on, at no cost | defence modes (above), which you must put up beforehand. At rank 1 they score 4, 3, 2, 1 and 1, so Mind Blank and Thought Shield never beat the WIS − 7 that everyone has. With the Loader, the game picks the best one by its power score, and Intellect Fortress also guards the party members beside its owner ([features](FEATURES.md#psionic-defence-modes)) | the defence rolls, and the mode used |

What each power costs to use and to keep up is in the game's own table, given
in full in the [Player's Guide](PLAYER-GUIDE.md#psionics). Three are worked out
as they're used: Enhanced Strength (24 less the target's STR) × 2, and
Domination and Mass Domination 3, 8, 13 or 18 by the target's level (below 6,
below 11, below 16, and up). Defence modes cost nothing to keep up.

## How the game works out thief skills

(The mod: the chance is AD&D's table by thief level, race and DEX, with no equipment penalty: [the
tables](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets).)

Without the mod the game never shows thief skills (the mod shows them on [the
inventory screen's panel](FEATURES.md#thac0-saves-and-thief-skills) and the Loader's Characters
tab), but it rolls them: for traps, and for the
locks, walls and so on its scripts ask for (see
[Where the game rolls thief skills](#where-the-game-rolls-thief-skills)). The
game gives the skills no names; its eight are AD&D's in AD&D's order (pick
pockets, open locks, find/remove traps, move silently, hide in shadows, hear
noise, climb walls, read languages), which the checks below fit. The roll is a
d100 that must come in under the skill's chance. The game's code works the
chance out as:
- a base for each skill, in that order (28, 18, 13, 28, 18, 23, 78, −4),
- plus 4 for each thief level,
- plus a racial adjustment. These are AD&D's, for example a dwarf gets +10 to
  open locks, +15 to find traps, −10 to climb walls and −5 to read languages.
- plus DEX: −5 for each point below 12, 11, 12, 13 or 11 (the first five
  skills); +5 for each point above 16, 15, 17, 16 or 16; and −3 for each point
  above 21, 20, 21, 19 or 19, so very high DEX gains less,
- minus an equipment penalty (5, 0, 0, 10, 5, 0, 10, 0) when the thief has
  anything at all in the leg armour slot, the quiver or either hand. That is
  the game's own check: it doesn't look at what the item is (leather or metal)
  and ignores chest and arm armour and helmets, so a thief holding any weapon
  pays it. (The manual's "anything other than leather-type armor" is AD&D's
  rule, not what the code does.) (With the Loader: [no equipment
  penalty](GAME-BUGS.md#thief-skills).)
- plus the situation's bonus or penalty (a hard lock, say).

Only characters with thief levels have the skills; everyone else's chance is
0. The character's condition must be Okay (the status the character screen
shows under HP): a thief who is Stunned, Out Cold, Dying and so on can't use
the skills. A character not yet played (New, before the game starts) counts as
Okay with the mod, so a party's thief skills show while it is made (see
[More characters](FEATURES.md#more-characters)).

Some effects rule out a skill:
- Blind, Afraid, Confused, Berserk and Paralyzed stop them all, except that a
  blind thief can still hear noise.
- Slowed stops picking pockets only.
- Fire Shield stops picking pockets and hiding; Mirror Image stops hiding.
- Graft Weapon stops picking pockets, opening locks and climbing.
- Feeblemind stops reading languages.
- Enlarge scales the situation's bonus or penalty, not the skill: for hiding
  it's divided by (100 + 10 × Enlarge's level)%, for climbing multiplied by it.
  With no bonus or penalty it changes nothing; with a penalty, climbing gets
  harder.

Two effects make a skill certain instead: Detect Traps (anyone, thief or not,
finds traps) and Invisible (hiding in shadows).

These effects work on the situation's bonus: ruling a skill out takes 1000 off
it, so the roll can't succeed, and making it certain adds 1000. (The code has
one more rule: somebody who wears one particular item on their legs would always
move silently and never hear noise. Because of a mistake in the code, it never
applies.)

## Where the game rolls thief skills

There is no hide or sneak command, and nothing in the game's code rolls a thief
skill on its own: every roll comes from the game's scripts (conversations,
doors, walls...), which ask in two ways. These are all of them:
- **13 skill checks**: find/remove traps 4 times (a hidden passage, a secret
  door, a loose rug, a cord on a lava-dome egg; bonuses −10 to +3), open locks
  4 times (a safe, a grate and cell doors; −4 to +8), climb walls 3 times, and
  pick pockets and hear noise once each (a key in a trustee's pocket; two men
  arguing by a wagon, a check for the whole party). Most are made by the
  character who acted.
- **50 trap triggers, in 16 scripts.** A script sets off an object at a spot on
  the map (a trap, or a blast: the bound prisoners in the arena, a Drajian
  messenger's thrown sphere, a summoning circle, a breaking mirror...). First
  the party's best at find/remove traps rolls, with no bonus; success, or
  Detect Traps on the character who set it off, avoids it. This is the roll the
  arena prisoner makes.

When the whole party rolls, the member with the best chance should do it. But
the game compares the chances the wrong way round, so the first party member
always rolls (with the Loader: [the best](GAME-BUGS.md#thief-skills)). (The game also has a script command that lets
each member try in turn, but no script uses it.)

**The game never rolls move silently, hide in shadows or read languages**, so on
their own they make no difference, nor does the equipment penalty on them. The
Loader rolls them: move silently when a pocket isn't picked ([Picking
pockets](FEATURES.md#picking-pockets)), hide in shadows and move silently in
fights ([backstabs](FEATURES.md#hiding-in-shadows-to-backstab)), and read
languages when a [Shinobi](KITS.md#thief-kits) reads a scroll and in three
places its scripts add, where a thief reads [old writing](FEATURES.md#reading-old-writing)
with the game's own skill check. The scripts also
make 3 ability checks (a d20 under the ability): CHA twice and STR once.

The Loader's developer tools list them all with the script's text around each (spoilers:
[DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#ability-checks-in-the-scripts-conditions)).

(The Loader's [Characters tab](LOADER.md#the-characters-tab) shows each
thief's chances as they stand.)

## Resting

You can rest at a fire ring, and some events in the story give you a rest too. A rest takes 8 hours and gives back all
hit points, PSP and spell slots. (With the mod's [Resting as in AD&D](FEATURES.md#resting-as-in-add), the priests'
spells and a night's sleep heal you instead, and a fire ring [asks first](FEATURES.md#travel-time-and-waiting).) During
a rest the party's priests look after everyone, if they are Okay themselves. The best cleric, if of 5th level or more,
casts Cure Disease, Remove Curse (which ends a curse, with the manual's spells) and Remove Paralysis on each party
member. The best druid does the same, and from 7th level also casts Neutralize Poison on each (found by CalvinRodo's
yuan-ti). Anyone still poisoned when the rest ends dies. The game looked at who
was poisoned before those cures, so a 7th-level druid's cure saved no one; the
mod casts the cures first ([the fix](GAME-BUGS.md#resting)).

*In Wake of the Ravager:* the same rest, at a fire ring or in a room paid for at an inn (the room
works as a fire ring: [its fix](GAME-BUGS.md#in-wake-of-the-ravager)).

## Searching junk, hay and wardrobes

Junk piles, haystacks and wardrobes are searched by one of the game's scripts,
each with a roll of its own: 0 to N, each number as likely. A low roll finds
nothing. A junk pile or a haystack stops giving anything once the party has found 6
things in it. A wardrobe counts every search, and after 6 it is empty.

Each pile and each wardrobe has a count for itself. In the original game all the haystacks
shared one count, and so did the junk piles and the wardrobes: 6 finds in one haystack left
every other haystack with nothing. In a game saved before this change, every pile starts again.

| Search | Roll | Finds nothing on | What the rolls find |
|---|---|---|---|
| Junk pile | 0-14 | 0-1, or after 6 finds in this pile | 2 a scorpion that strikes and is dodged (no damage); 3 a scrap of paper ("Watch out for the..."); 4 a dead rat; 5 stale bread; 6 a piece of a grainpot; 7 a rat's bite (0-4 damage); 8 magic fruit; 9 wood for a club; 10 a drawing of a four-armed statue; 11 trinkets with a gem; 12 dung; 13 arrows; 14 magic fruit |
| Haystack | 0-10 | 0-2, or after 6 finds in this haystack | 3 a bone needle; 4 a piece of a pot; 5 a rat's bite (0-4 damage); 6 a table leg for a club; 7 a soiled loincloth; 8 15 ceramic coins; 9 a bug; 10 a small gem |
| Wardrobe | 0-10 | 0-2 (after 6 searches, empty) | 3 a rat's bite (0-4 damage); 4 a piece of a pot; 5 "Gareth the scribe was here."; 6 magic fruit; 7 a falling pot (0-5 damage); 8 a small gem; 9 a falling pot that misses; 10 "Don't trust Pehtucl." |

The script also has outcomes for the rolls that find nothing: in junk a
scorpion's bite (0-4 damage) on 0 and a rodent on 1, in hay dung, a skull and a
mummified rat, in a wardrobe a butterfly, a spider and 15 coins. Its "nothing"
check comes first, so they never happen: the only scorpion a junk pile gives is
the one dodged on 2, which does no harm.

**The holes and grates of the sewer temple** are searched in the same way. The party can reach into eight of them: five
holes and three grates. About 4 searches in 10 find something, and each hole or grate has one find. In the original game the eight
shared 7 finds, so some could be empty because of the others. A find is one of six, each as likely: a Dagolar
Slime that attacks (two of the six), a bite for 3 damage, heavy bones, 100 ceramic pieces or a dagger.

How it works: [DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#searching-junk-hay-and-wardrobes).

## The Bowyer's archery target

In Teaquetzl, the Bowyer keeps an archery target, and his script decides each
shot at it. The distance is the game's, in squares from the archer to the
target, and the archer's DEX does the rest:

- From under 5 squares, every shot is a bull's eye ("could hardly miss at that
  range"), with no roll and no reward.
- Otherwise the shot rolls 0 to 20 and hits on a roll under **DEX − distance ÷
  2** (rounded down; 2 if DEX is under the distance). A roll less than 5 under
  that number hits the outer ring, less than 10 under it the inner ring, and 10
  or more under it the centre.
- The centre from **more than 13 squares**, with the Bowyer **within 25** of
  the archer, has him give **6 Arrows +2**, once a game. From 13 squares or
  closer, the centre is only "the bull's eye".
- The archer must have a bow in hand, one of the three the script names: the
  plain bow, the Bow +2 or Phrain's Bow (the mod adds its Dunesong, which the
  Bowyer sells). With anything else the Bowyer only tells you off.

So a centre from 14 squares needs DEX 17 or more: at DEX 21 you need a roll of 4
or less (5 chances in 21), at DEX 18 a 1 or less (2 in 21), and at DEX 17 a 0 (1
in 21). Each shot is in
the dice log with the distances and what it needed.

How it works: [DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#the-bowyers-archery-target).

## The arena's count of fights

*Spoilers: the table and the lines under it tell of special fights and of the game's ending.*

The game counts the party's trips into Draj's arena (the Loader's [combat
log](FEATURES.md#the-combat-log-in-the-game) shows the count between fights in
the slave pens and the arena). It goes up by one each time the party walks out of the arena's gate
after being called, however many waves came that day; extra waves don't count.
Kurzak calls the party when 8 hours and 5 minutes of game time have passed since the last trip.
The clock stands still while you have the Look pointer, so he never comes if you wait by the fire
with it.

The announcer greets each trip by the count:

| Count | What happens |
|---|---|
| 0-3 | A speech of its own for each of the first four trips ("Before you is a handful of gladiators...", "Behold these gladiators as they fight in melee...", "These slaves have proven their worth...", "...Let the games begin!"), then the fight. |
| 4 | Scar's challenge: "The 'King of the Pens', Scar, has become so disgusted with the survival of these scum that he has offered to kill them himself", if the game's check on Scar allows it; otherwise the everyday speech. |
| 1000 | "This day is very special. Let's have a round of applause for the one thousandth fight of our gladiators. King Tectuktitlay himself has sent gifts for these brave souls." Two weapons appear at the party's feet, with a sound: **El's Drinker +2** (a metal sword that carries a spell) and a **Bone Gythka +3**, each worth 65,000. The script then goes on as on any other day. (With the mod the king promises them for the city's next festival, and they come on the first festival-day visit from the 1000th on: [festivals](PLAYING-WITH-THE-MOD.md#festivals).) |
| 5000 | "You win! Through fighting in the arena, you have completely depopulated Athas of all monsters." No monsters come: the announcer sends the party back to the pens to heal, the crowd throws money, and the script marks the war against Draj won. Reaching the final battlefield afterwards plays the game's victory: 20,000 XP, the allies' farewells, Dragonsbane, the genie's prophecy, and "Congratulations! You have defeated the Drajian army and completed Shattered Lands. Feel free to continue playing the game." |
| Any other | "Once again, expectant spectators, you see trained warriors pitted against the hordes of creatures which dwell beyond our walls." |

With the Loader's new items on, the first trip after a party member kills Scar
in the arena (the count at 5 or more) is different. It brings a speech of its own
and seven champions instead ([the champions' bout](FEATURES.md#the-champions-bout)).

## How fast the party walks

The game's own clock ticks 96 times a second, and at each tick everything on the map
moves a step. Then the game draws what has moved, and waits for the screen's next
refresh to show it (70 times a second). If more ticks pass while a picture is being
drawn and shown, those steps are lost, for everybody who walks. The more there is to
draw, the more steps are lost. Four figures take longer than the leader alone, which
is why the manual says that collapsing the party "speeds up the game". The mod's
gear, shadows and dust take time too, and so does a computer that runs DOSBox
slowly. Even the original game loses a step or so for each picture it shows.

The Loader's [steady pace](FEATURES.md#game-speed) keeps the party's walking
speed close to the game's own. It leaves out some pictures instead of losing too
many steps. Its section has the measured pictures a second and walking speeds,
with it and without it.
