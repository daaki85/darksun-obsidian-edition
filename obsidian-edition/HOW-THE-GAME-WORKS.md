# How the game works, and the manual's rules

*Part of Obsidian Edition's documentation: the original game's own rules, for the curious. The mod's rules are in [the
player's guide](PLAYER-GUIDE.md), [Characters](CHARACTERS.md) and [Magic](MAGIC.md), and its bug fixes in [The game's
bugs, fixed](GAME-BUGS.md). [The README](README.md) is about the mod. Where each rule is in the game's code, and how the
Loader patches it: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md).*

This page tells what Shattered Lands does that its manual leaves out or gets wrong. It comes from the game's code, and
was checked in play. Several of these things were first found in the notes of
[yuan-ti](https://github.com/CalvinRodo/yuan-ti), CalvinRodo's new engine for the game.

**The mod changes some of these rules.** Where it does, a note such as "(the mod: ...)" or "with the mod" tells what your
game does instead, often with a link to the rule. The [dice log](DICE-LOG.md) shows the rolls as they happen.

**Wake of the Ravager** (the sequel) runs on the same engine and has the mod's rules, so much of this page is true there
too. But everything here was checked in Shattered Lands first. Where the sequel was checked as well, or differs, the section says so.
For what the mod changes in the sequel, see [Wake of the Ravager](RAVAGER.md).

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

Every click of the die on the creation screen, and every change of race or sex, rolls a new character:

* **Abilities.** The game rolls each score four times as 4d4 + 4 (8 to 20),
  keeps the best roll and adds the race's adjustment. Then it raises the scores that are too low. The class's prime
  requisite becomes at least 17. Every other score, CHA included, becomes at least 9 (clerics, fighters, preservers,
  thieves), 12 (druids, psionicists), 13 (gladiators) or 14 (rangers). (The mod: a score is raised only to [the class's
  minimum in the manual](CHARACTERS.md#ability-scores).)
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
* **Choices without dice.** PSP aren't rolled, and nor is a score that rises to a new class's minimum, so the dice
  log doesn't show them. The creation screen's other random numbers only choose pictures.
* **The total.** After the six scores you see their total. With [Scores and hit
  points as rolled](FEATURES.md#scores-and-hit-points-as-rolled), they can never
  add up to more than that.

Changing sex or race can make the game roll hit points twice, once with the
old scores and once with the new. The last hit point line in the dice log is the one that
counts.

## Initiative

At the start of every round each combatant's initiative is 20 + a roll of 0-9 + a DEX adjustment. Hasted adds 2, and
Slowed and Blind take 2 off each. The highest score acts first. A second roll, 0-199, decides between equal scores (the
log shows it only for those). The weapon makes no difference, because there are no weapon speeds.

| DEX | 1 | 2 | 3 | 4 | 5 | 6-15 | 16 | 17-18 | 19-20 | 21-23 | 24-25 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Initiative | −6 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 | +5 |

Choosing Wait lowers the character's score to 10, or by one if it's 10 or less already, so they act later in the round.
It doesn't end the turn: the character keeps the Move and attacks they have left.

In Wake of the Ravager some enemies surprise the party. In the first round they don't roll: each has 30 + the DEX adjustment, and wins any tie.

## Moving in a fight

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
  Unless the whole way is diagonal, the last step is a straight one, and
  you need 10 points for it. For example, a square six west and one north costs
  64 points. With 60 points, one click doesn't take you there. But you can click
  the square before it, and then the square itself.
- **What bars a square**: walls, shut doors, furniture and every figure, the
  party's too. For a diagonal step only the square you step into has to be
  free, so you can cut corners, even between two figures.
- **Enemies don't hold a walker.** You can walk past an enemy, or away from one, at no extra cost, and nobody gets a free attack at you. (The
  mod: they do: [attacks of opportunity](FEATURES.md#attacks-of-opportunity).) A click on an enemy's figure walks up to it and attacks.
- **F10 takes the move back.** On a party member's turn, F10 puts them back where the turn began, with all their
  movement points, as long as they have some movement left. After the last step it still puts them back, but they can't
  walk again. It doesn't undo attacks. An attack ends the turn, unless it kills: then F10 works as before. In the
  original game F10 also moves a member who is Paralyzed or Stuck.

With the mod, marks on the floor show the squares that one click can reach ([squares in
reach](FEATURES.md#squares-in-reach)). F10 lets the member walk again even after the last step, if they haven't attacked yet, and leaves a Paralyzed or Stuck member where they are
([F10 takes a whole move back](FEATURES.md#f10-takes-a-whole-move-back)).

## The game's keys

These are all the keys in the original game's three key tables, for the map and for a fight. What each one does is from the
manual's list of hot keys, unless the row says otherwise. Letters work the same with Shift or Caps Lock. The last column tells
what the mod changes. In the game, **Keys** in the [game menu](PLAYING-WITH-THE-MOD.md#the-game-menu-esc) shows the keys that you need on
one page.

| Key | The original game | The mod |
|---|---|---|
| **F1**, **F2**, **F3** | save, load, quit | |
| **F4** | music on and off | |
| **F5** | draws the view again (in the manual: sound effects) | quick save |
| **F6** | in Wake of the Ravager, animations on and off (a message says which). In Shattered Lands it only draws the view again | animations on and off in both games. On Dark Sun Recompiled, also whether beasts and people [move while they stand](RECOMPILED.md#figures-that-move-while-they-stand) |
| **F9** | breaks the camp of a rest | with no camp, the quick saves to load, once there are any |
| **F10** | in a fight: takes the member's move back ([moving in a fight](#moving-in-a-fight)) | takes back [the whole move](FEATURES.md#f10-takes-a-whole-move-back) |
| the arrows, **Home**, **End**, **PgUp**, **PgDn** | out of a fight: walk the leader a step, straight or diagonally | **W**, **A**, **S** and **D** walk too |
| **1** to **4** | out of a fight: that character leads | |
| **5**, **6** | show every party member while walking, or the leader alone | |
| **Space** | in a fight: ends computer control | |
| **Tab** | the game menu | in a fight, [chooses an enemy](PLAYER-GUIDE.md#how-to-end-a-turn) for **Enter** to attack |
| **Esc** | closes what is open. With nothing open it asks EXIT: SAVE GAME?, or EXIT GAME? in a fight, where the game can't save | with nothing open, the game menu |
| **A** | animations on and off | walks on the map, and does nothing in a fight |
| **C**, **U** | the Cast Spells / Use Psionics screen | **U** alone. **C** opens the calendar |
| **E** | the Effects screen | |
| **G** | in a fight: the member on Guard | |
| **H** | centres the view on the leader | |
| **I** | the inventory | |
| **N**, **P** | in a fight: the next and the previous opponent | |
| **O** | the overhead map | **M** is its key. **O** opens the world map |
| **Q** | in a fight: opens the member's END MOVE menu (GUARD, WAIT, END TURN). The manual says that it ends the turn | |
| **V** | the View Character screen | |
| **W** | in a fight: the member Waits | |
| **Y**, **N** | answer a yes or no question | |
| **Alt+X**, **Ctrl+C** | quit | |
| **S**, **T**, **M**, **?** | nothing in play. They seem to be keys for the game's developers | **S** sells plain gear in a shop, **T** takes what fits from an open body or chest, **M** is the area map |
| **J**, **K**, **L**, **R** | nothing, like **B**, **D**, **F**, **X** and **Z** | the Journal, the Keys page, the combat log, [the squares in reach](FEATURES.md#squares-in-reach) |
| **Alt+F1**, **Alt+F2**, **Alt+F4**, **=** | in the tables, but what they do isn't known | |

What the mod's keys do in full is in [Playing with the mod](PLAYING-WITH-THE-MOD.md#the-mods-keys).

*In Wake of the Ravager* the original keys are the same but for three. **F5** turns the sound effects on or off, and **T** and
**S** have uses of their own in a body's window and in a shop. With the mod, they all do what they do in Shattered Lands.

## No critical hits

The game has no critical hits or fumbles. A natural 20 on an attack always hits and a natural 1 always misses, but a hit on
a 20 rolls the same damage as any other. Only three things multiply an attack's damage:

- a [backstab](#attacks-from-behind-and-backstabs) (the mod: it multiplies only the weapon's dice);
- a [helpless target](#helpless-targets-take-double) (the mod: normal damage);
- Enlarge, which adds 10% for each caster level (the mod: [only to the weapon's
  dice](FEATURES.md#enlarge-multiplies-the-weapons-dice-only)).

## Helpless targets take double

(The mod: an attack on a helpless creature hits automatically, unless a mirror image takes the blow, and does normal damage: [held targets](FEATURES.md#held-targets).
That is the rule of AD&D 2nd Edition.)

A creature is helpless while it is **Paralyzed** (Hold Person, Hold Monster, a sand howler's gaze, Blood Flow...)
or **Out Cold**. The manual says nothing about what that means in a fight:

- Every weapon hit on it does **double damage**, after a backstab's multiplier. So a x3 backstab on a held target does x6.
  Biofeedback takes its 2 points off after that.
- It is no easier to hit. The game rolls the d20 as usual.
- It fails every saving throw without a roll, and a spell does it the most damage that its dice can do.

## The game's two weapons

(The mod: AD&D's penalties, [two weapons](PLAYER-GUIDE.md#two-weapons).)

The manual says a character with two weapons ready uses the second "at a disadvantage", unless the
character is a ranger or dextrous. In the game there is no such penalty: both weapons hit as well as a single one would.

AD&D makes two-weapon fighting harder at low DEX. The game's code uses the same numbers the wrong way round. In melee with two weapons ready, both hands
get a **bonus** of +6 at DEX 1, +4 at 2, +3 at 3, +2 at 4 and +1 at 5, and nothing from DEX 6 up. Rangers don't get it. It looks like
a plus sign where a minus should be.

The weapon that the character got first also attacks first, whichever hand it is in. So a hidden thief can lose the
backstab to the left hand's weapon, as Ar'Anda does in Wake of the Ravager with her dagger instead of Shadowseeker. (The mod:
the weapon hand attacks first in both games.)

## Weight and carrying

(Checked in both games.)

Each kind of item has a weight. The game's units seem to be tenths of a pound: a dagger weighs 10, a club 30 and a mace 100, and in
AD&D they weigh 1, 3 and 10 lb. In the original game the weight matters in three places:

- **Two heavy weapons** (over 30 each) can't be held in the two hands at once: "Cannot use two heavy
  weapons". The item box says **HEAVY** under a one-handed weapon over 30.
- **A backstab** needs a weapon of 40 or less ([below](#attacks-from-behind-and-backstabs)).
- The game never gives a monster or a townsman two heavy weapons at once.

**No load is too heavy.** Each time you put an item on a character, the game compares the load with the **maximum press** in
AD&D's STR table, and it has a warning ready, "Too heavy a load to carry". But the warning never appears, because the game's total always
comes to 0. In a test, a character with STR 1, who may carry 3 lb, took 45 lb.

**Nothing slows a loaded character** either. The manual says STR "determines how much a character can carry
without becoming encumbered and slowed in combat", and Shattered Lands' program has code for it, but the game never uses it.
Wake of the Ravager doesn't have this code at all.

**With the mod, the same item weighs the same in both games.** In the original sequel 71 of the 102 kinds of item weigh 0, its long swords, armour
and shields among them. With the mod they weigh as much as Shattered Lands', and keys, gems and rope weigh 0.1 lb. In
Shattered Lands, the leather chest armour weighs 9.6 lb instead of 75, and the whole suit 15 lb as in AD&D.
Dragonsbane is the same metal sword of 4 lb in both games, where the original sequel had an obsidian one of 3 lb. With the mod the weight also
matters to [a thief](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets): most things over 1 lb are too heavy to take from a pocket. No rule uses the weight of armour.

## Attacks from behind and backstabs

- An attack is **from behind** when the attacker stands in the square directly behind the way the target is facing.
  - At the start of each round a creature faces nowhere in particular. The first attack on it in the round turns it to face that attacker (one
    of eight directions), and it keeps facing that way for the rest of the round. Its own attacks don't turn it. So a second attacker on the far
    side, later in the same round, attacks from behind.
  - The attack gets +2 to hit, and the target loses its DEX bonus and its shield.
  - A missile can come from behind too, at any distance. (The mod: only [a hidden
    archer's](PLAYER-GUIDE.md#hiding-in-shadows) shot does, and the log calls it "unseen".)
- A **backstab** is an attack from behind by a thief, in melee, with a weapon that weighs 40 or less, as a metal long sword does.
  - It gets another +2 to hit, +4 in all.
  - On the thief's first two attacks of the round, an off-hand one too, the damage is multiplied, STR bonus included: x2 at thief levels 1-4,
    x3 at 5-8, x4 at 9-12 and x5 from 13, as in AD&D. (The mod: [the first attack's dice
    only](PLAYER-GUIDE.md#from-behind-and-backstabs).)

The table shows which weapons can backstab, the game's and the [mod's](FEATURES.md#new-items). Magic ones count like plain ones.
Missile weapons never backstab: slings, bows, a thrown chatkcha, javelins (20) and darts (5).

| Weapon | Material (weight) | Damage | Backstab |
|---|---|---|---|
| Dagger | bone, stone, obsidian, metal (10) | 1d4 | yes |
| Short sword | bone (15); obsidian, metal (30) | 1d6 | yes |
| Long sword | bone, obsidian, metal (10 to 40, metal at the limit) | 1d8 | yes |
| Club | wood (30) | 1d6 | yes |
| Quarterstaff | wood (40) | 1d6 | yes |
| Axe | bone, obsidian (30) | 1d8 | yes |
| Pick | stone, metal (40) | 1d4+1 (the mod: 1d6+1) | yes |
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

## The game's saving throws

(The mod: against a spell you roll [the spell save](FEATURES.md#spells-saved-against-with-the-spell-save). DEX
counts against fire, cold and electricity, instead of the doubled d20. Dwarves and halflings have Dark Sun's
bonus. See [the rules in your game](PLAYER-GUIDE.md#saving-throws).)

The game rolls a d20 and adds the modifiers below. The total must reach the number of the save on the character sheet. A natural
1 always fails and a natural 20 always saves.

**Which save.** Each spell says which of the five saves it uses. Almost every spell uses the third one on the sheet,
petrification/polymorph. The clouds, Poison, Slay Living and the psionic attacks use paralysis/poison/death. The game never uses
the spell save, which is the one AD&D has for spells. A 3rd-level warrior needs 13 against Psychic Crush
(paralysis) and 14 against Fireball (petrification), where the spell save would be 16.

**Fire, cold and electricity: the d20 counts double.** So saving is far easier. Where you need 14,
a normal d20 saves 35% of the time and a doubled one 70%, which is why
Fireball's victims usually get away with half damage. AD&D has no such rule, and the
game never explains it. The doubled spells are:

- fire: Burning Hands, Flaming Sphere, Fireball, Flame Arrow, Minute Meteors,
  Fire Shield, Wall of Fire (both), Focus Heat, Produce Fire, Flame Strike;
- cold: Chill Touch, Cone of Cold;
- electricity: Shocking Grasp, Lightning Bolt.

Other kinds aren't doubled: acid (Acid Arrow), crushing (Ice Storm, Magical Stone), poison
(Cloudkill), draining (Vampiric Touch, the Cause Wounds spells) and the psionic attacks.

**The target's spells and effects** change the roll:

- Blessed +1, Barkskin +1, Spirit Armor +3 (but not on
  paralysis/poison/death saves), and the Save penalty effect −1.
- Prayer: +1 if its caster is on your side, −1 if not.
- Protection from Evil +2 against an evil caster (lawful, neutral or chaotic
  evil); Protection from Fire and from Cold +3 against fire and cold spells;
  Protection from Lightning +4 against electricity.
- +4 against a spell aimed at one target (not an area) when the caster can't
  see you: either the caster is Blind, or you are Invisible and the caster can't
  detect it. Against an undead caster, Invisible to Undead counts too.

**Class, race and abilities** change it too:

- WIS, against mind-affecting spells, charms and holds, fear and illusions: −6
  at WIS 1, −4 at 2, −3 at 3, −2 at 4, −1 at 5-7, +1 at 15, +2 at 16, +3 at 17
  and +4 at 18 and up.
- CON, on paralysis/poison/death saves: −2 at CON 1, −1 at 2, +1 at 19-20, +2
  at 21-22, +3 at 23-24 and +4 at 25.
- Dwarves and halflings add +1 for every 3.5 points of CON to paralysis/poison/death, whatever the cause. Those who are fighters,
  gladiators or rangers get the same bonus on all five saves as well when they gain a level. (Dark Sun's own rule gives dwarves and
  halflings of every class this bonus, against rods, staves, wands, wizard spells and poison, in place of the usual CON adjustment. The mod:
  [CON as in AD&D](FEATURES.md#con-as-in-add).)
- Druids +2 against fire and electricity; psionicists +2 against
  mind-affecting spells and charms.
- Some spells have a modifier of their own (a monster's poison at −4).

**A few spells have rules of their own:**

- **Cloudkill**: creatures of 6th level or lower can't save against it.
- **Chaos**: only fighters, gladiators and rangers can save. (The mod: [both as the manual has them](MAGIC.md#wizard-spells).)
- **Dismissal**: the target adds its level and takes away the caster's.
- **Scare**: the spell allows no save. The code has rules for one that are never used: everyone of 6th level and up always saves, and below that
  only priests who are elves or half-elves can. (The mod: [these rules work](GAME-BUGS.md#spells-and-psionics).)

**"Can't save" works the wrong way round.** It takes 100 off the save, but the game reads a negative total wrongly
([where](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#the-saves-and-the-other-spells-and-psionics)).
A total of −85 counts as 171, so the creature **always saves**. In a test, Arena Guards who were "unable to save"
took only half of Cloudkill's damage. (The mod: "can't save" always fails, [even on a natural 20](GAME-BUGS.md#spells-and-psionics).)

**Some rules in the code never come into play:**

- Cloak of Bravery gives +4 against spells marked as fear spells, but no spell has that mark. (The mod [marks
  them](GAME-BUGS.md#spells-and-psionics).)
- AD&D's DEX adjustment for attacks that you can dodge, −5 to +6, is in the code, but no spell uses it. (The mod: it counts against fire,
  cold and electricity.)
- No item in the original game improves your saves, because it has no rings or cloaks of protection. (The mod [adds
  them](FEATURES.md#rings-and-cloaks-of-protection).)

## Monsters' defences

None of this is in the manual. Every creature has a monster kind. The kind gives it a resistance class and a set of properties.

**Every hit has damage kinds.** A spell's are fire, cold, electricity, acid, poison, draining, psionic or death. For the rest:

- A weapon is crushing, edged or pointed. It also counts as +1, +2 or +3 or better, by its own plus or its ammunition's, whichever is higher.
- A natural (unarmed) attack is crushing, whether it is a fist or a monster's claw. (The mod: some are edged, such as a party thri-kreen's claws
  and bite, [Erdlu Claw](FEATURES.md#new-wizard-spells)'s talons, and every claw and bite by or against a druid in a beast's shape.)
- A monster's own attacks count as magical by its level: (level − 2) / 2. So a 6th-level monster hits like a +2 weapon.

**A resistance class** has up to four rules. Each names some kinds of damage and the percentage of it that the creature takes.
If several rules apply, the highest percentage counts. For example, "crushing, edged and pointed: 0%" together with "+1 or
better: 100%" means that only magical weapons hurt the monster. The game's 14 classes come to these:

- only +1 (or +2) weapons hurt it, sometimes with immunity to poison and draining, or to fire;
- half damage from non-magical weapons and psionic attacks (the Rampager);
- immune to crushing weapons (the mastyrials);
- immune to crushing and pointed weapons, fire and acid, so that only edged weapons hurt it (the slimes);
- immune to fire and cold, and half damage from electricity;
- half damage from fire;
- immune to poison;
- immune to psionic attacks.

**The properties** that a kind can have:

- The creature can't be charmed or held.
- Spells left on the ground don't affect it (fogs, clouds, walls, Web, Grease).
- Grease, Web, Entangle, Solid Fog and Quicksand don't hold it.
- Its hits also use a power on the target: 2d6 cold, 2d6 or 20 acid, paralysis, poison of 10 or 30 damage, a
  deadly Poison, or disease on 1 hit in 10. The 20 acid (the Rampager's) and the Babau's corroding touch can also destroy a worn item
  ([Items saving against acid](FEATURES.md#items-saving-against-acid)). (The mod changes [some of
  them](CREATURES.md#monster-attacks-in-shattered-lands): the shadows drain STR in place of cold and paralysis.)

**Undead** (race 9 on the character sheet) take nothing from poison and
draining, and mind-affecting spells, charms and holds don't work on them.

**The people you fight**, such as Kurzak or the Arena Guards, start with their weapons and armour
in the backpack. They put them on only when they first act in a fight, and until then they have
AC 10. So their armour doesn't help against your opening attack, a backstab, or anything else in the
first round before they act. They never put on rings, cloaks, belts, boots or
amulets. (The mod: [everything is worn from the start](GAME-BUGS.md#who-turns-up-and-how).)

The dice log explains a weapon hit that does less damage than its roll, or none:
`Mastyrial takes none of the 6 damage: crushing weapons can't hurt it`.

## Spells and effects

Each of the game's spells has a record with its dice, its save and its duration. Where the game differs from AD&D, the dice log
follows the game.

**Damage.** A spell's dice grow with the caster's level, up to level 10. So Fireball and
Lightning Bolt do at most 10d6, and Burning Hands 1d3 + 2 a level. A save halves
the damage, or stops it all for spells such as Chill Touch.

**No spell misses.** The game rolls no attack for a spell: Acid Arrow, Turn
Pebble to Boulder, Magical Stone, Condense and the touch spells (Chill Touch,
Shocking Grasp, Vampiric Touch, the Cause spells, Poison) always hit, whatever
the target's AC. Its code has a place for such a roll
([where](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#spells-roll-to-hit)),
but the answer there is always "hit". (The mod: they [roll to
hit](FEATURES.md#spells-roll-to-hit) against the target's AC, as a weapon does.)

**Magic resistance** is rolled first. The game rolls a d100 against the creature's number, and a roll under it stops the spell. (The mod: [a
roll equal to it](GAME-BUGS.md#rules-it-got-wrong) does too, as in AD&D.)

**Saves** have [a section of their own](#the-games-saving-throws).

**How long.** Most spells last a number of rounds or turns that grows with the caster's level. A round is 60 game seconds. Charm, Feeblemind and a
few others last until removed. A Web holds the strong for a while only: 3 rounds with STR 18 or more, 5 with 13 to 17. Some effects last a
number of uses, called charges:

- **Stoneskin**: 1 for every 2 levels + 1d4. Any damage uses up a charge, but only blows are
  stopped: fire still gets through. A blow that also has a power, such as the Rampager's
  acid claw, uses up two charges. The same goes for Ironskin and Armor. (The mod: [only
  one](GAME-BUGS.md#effects-that-did-the-wrong-thing).)
- **Ironskin**: 1d6 blows stopped. (The mod: one for each caster level.)
- **Mirror Image**: 1 image for every 3 levels + 1d4. They don't stop weapons. Three times
  in four, an image takes a spell aimed at you alone, whoever cast it. So if you
  cast Armor on yourself, you usually lose the spell and an image. (The mod: three times in four an image takes [a
  hit or an enemy's spell](GAME-BUGS.md#spells-and-psionics), and your own side's spells always reach you.)
- **Invisibility**: one attack or hostile spell ends it. Improved Invisibility is
  timed instead, so attacking doesn't end it.
- **Minor Spell Turning**: one spell turned back. (The mod: every 1st- to 3rd-level spell, for 3 rounds a caster level.)
- **Armor**: a number of charges. Every spell or blow that reaches the wearer uses one, and its damage uses another. (The mod:
  [one for each damaging hit](GAME-BUGS.md#spells-and-psionics).)

**What effects do:**

| Effect | In the game |
|---|---|
| Blessed / Cursed | +1 / −1 to hit (Bless also +1 on saves). Each ends the other (the mod: Bless only cancels a curse out, and Remove Curse ends it) |
| Hasted / Slowed | Hasted: double movement and attacks, +2 initiative (the mod: it costs [a year of age and a system shock roll](FEATURES.md#ages-and-magical-aging)). Slowed: half movement and attacks, loses every other turn, −4 to hit, AC 4 worse, −2 initiative. Each cancels the other; Free Action and Protection from Paralysis stop Slow |
| Paralyzed | Loses its turns, can't move, fails every saving throw. Free Action and Protection from Paralysis stop it |
| Stuck (Grease, Web, Entangle, Solid Fog, Quicksand) | Can't move in a fight; Free Action stops it; some creatures are immune |
| Afraid | The computer runs it; it can't attack or cast. Undead are immune, and Cloak of Bravery stops the next fear (and ends) |
| Charmed | Joins the caster's side, run by the computer |
| Confused | Each turn a d10: 1 runs off, 2–6 does nothing, 7–9 fights for a side picked with a d2, 10 acts normally (the log shows the rolls) |
| Berserk | Fights for a side picked at random each turn; can't cast. A party member could stay on the monsters' side when this or Confused ended (the mod: they [come back](GAME-BUGS.md#sides-and-blows)) |
| No Attack (Stinking Cloud) | Can't attack or cast harmful spells |
| No spell use, Feeblemind | Can't cast spells. Feeblemind also makes INT and WIS 3, and nothing ends it (the mod: it stops psionic powers too, and Heal cures it and brings INT and WIS back) |
| Blind | AC 4 worse, −2 initiative, can't cast spells that need sight |
| Acid (Acid Arrow) | Meant to do 2d4 acid damage at the start of each round, but it never does any after the first hit (the mod: [it does](GAME-BUGS.md#spells-and-psionics)) |
| Poisoned | Fatal: a failed save against a deadly poison kills at once (1000 damage), in a fight too |
| Cloak of Fear | Whoever hits the wearer has Cause Fear cast on them, once |

Other things the game does its own way:

- **Strength** adds 1d6 to STR while it lasts, up to 24, and so does the psionic
  power Adrenalin Control. A second Strength replaces the first. (The mod: Strength adds 1d8, 1d6 or
  1d4 by class, and of the two bonuses only the bigger counts.) Being Weakened, or lending strength, never lowers STR below 3.
- **Chill Touch** takes 1 STR (Weakened) from a creature that fails its save, but
  the spell's time is 0, so the effect ends at once. (The mod: it lasts an hour.)
- **CON 20 or more** gives a hit point back every 5 minutes of game time, the same at any
  such CON. (The mod: one an hour at 20 to one every 10 minutes at 25, [as in AD&D](FEATURES.md#con-as-in-add).)
- **PSP** come back at one every 5 minutes, for every party member.
- **Enlarge** adds 10% a caster level to all of a melee hit's
  damage, STR's bonus and the weapon's plus included, rounded down. (The mod: [only the weapon's
  dice](FEATURES.md#enlarge-multiplies-the-weapons-dice-only).)
- **Shillelagh, Flame Blade and Spiritual Hammer** need an empty right hand. With a
  weapon ready the game says "Failed, weapon in hand" and nothing happens. (In Wake either hand
  will do for the first two, and Spiritual Hammer goes into the missile slot.)
- **Death spells** (Slay Living, Dismissal) do the target's HP + 10 on a failed save.
- **Summonings fail in the arena** ("Your summoning goes unanswered").
- **A spell's area catches its caster too.** Cilla's Scare made her Afraid, and her Fireball, cast at a Slig next to her, killed her.
- **A spell's caster level** is the caster's highest level in a class that shares a sphere with the spell. Each cleric, druid and ranger has one
  element. Flame Blade, Focus Heat and Flame Strike are fire spells, Blood Flow and Dehydrate water, Deflection air. Spells such as Bless,
  Barkskin or Spiritual Hammer belong to every sphere.
- **Clerics never have the common 4th and 5th-level priest spells**: Cure Serious
  and Critical Wounds, Raise Dead, Neutralize Poison, Free Action and the rest.
  They are for druids alone, and a cleric's 4th and 5th levels are only its element's
  spells. (The mod: [the Healer kit](KITS.md#healer) gives them to a water cleric.)

### Each cleric spell against the manual

This table compares what the manual says about each cleric spell (pages 68–78) with what the game
does.

- "Save" means the petrification/polymorph save, unless another one is named. (The mod: [the spell
  save](FEATURES.md#spells-saved-against-with-the-spell-save).)
- Durations are in rounds, and a turn is ten rounds.
- The dice log shows each spell's dice, its save, and each effect that begins or ends. If it shows more than that, the row lists it after "the log:".

The mod's rules are under [spell effects](MAGIC.md#wizard-spells). Kits that heal more (the Healer, Lifebinder, Rescuer) are on [the
kits page](KITS.md).

| Spell | The manual | The game |
|---|---|---|
| Bless | +1 to hit; not on anyone next to a monster; 6 rounds | +1 to hit and +1 on saves; not on anyone next to an enemy (the mod measures that from where each person stands); ends Curse (the mod: the two cancel out); 6 rounds |
| Cause Fear | flees 1d4 rounds; save | Afraid for 1 round a level on a failed save (the mod: 1d4 rounds); undead immune; Cloak of Bravery +4 (with the mod) |
| Cause Light Wounds | 1d8 | 1d8, no save |
| Cure Light Wounds | heals 1d8 | heals 1d8 |
| Curse | −1 to hit; not next to the party; 6 rounds | −1 to hit, no save; ends Bless; 6 rounds, or until Bless or Dispel Magic ends it (the mod: only Remove Curse does) |
| Entangle | moves very slowly; save for half; 1 turn a level | Stuck (can't move at all) on a failed save, for 1 round (the mod: 10 rounds) |
| Invisibility to Undead | undead ignore the warded creature; 6 rounds | until it attacks or casts at an enemy; +4 on saves against an undead caster's spells aimed at it |
| Magical Stone | three stones, 1d4 each, 2d8 against undead | three stones, 1d4 crushing each, no save; double damage to undead (2 to 8) |
| Protection from Evil | AC and saves +2 against evil; 3 rounds a level | AC −2, +2 on saves against an evil caster; 3 rounds a level |
| Remove Fear | ends fear | ends Afraid |
| Shillelagh | a magical club in hand | a Shillelagh in an empty hand (a weapon held: "Failed, weapon in hand"); 4 + 1 a level rounds |
| Aid | as Bless, and 1d8 extra HP | Blessed and 1d8 extra HP; lasts 1 round and 1 more for each level. When it ends, HP above the maximum are lost. The log: the 1d8, the effects and the HP lost |
| Barkskin | base AC 6, 1 better per 4 levels; +1 on saves | the same |
| Charm Person or Mammal | fights for the cleric; save; combat only | Charmed on a failed save |
| Dust Devil | a dust devil fights for the cleric; 2 rounds a level | summons one, 2 rounds a level (none answers in the arena) |
| Find Traps | traps found; 3 turns | Detect Traps: anyone finds traps for certain; 3 turns |
| Flame Blade | a blade of fire, 1d4+6; 4 rounds + 1 per 2 levels | a Flame Blade in an empty hand, like Shillelagh; 1d4+4 (the mod: +2 against undead) |
| Hold Person | rigid; 2 rounds a level; save | Paralyzed on a failed save, 2 rounds a level; it works only on humans, dwarves, elves, half-elves, half-giants, halflings and muls, never on a thri-kreen or a monster (they don't even roll a save) |
| Resist Fire, Resist Cold | half damage, +3 on saves; 1 round a level | +3 on saves against fire (cold) spells, and half the damage of a spell that is all fire (cold); the log: the effect, and "(halved: ...)" on the damage |
| Spiritual Hammer | a hammer that hits +1 monsters | a Spiritual Hammer in an empty hand, as Shillelagh, +1 at any level; lasts 3 rounds and 1 more for each level (the mod: +1 at levels 1-6 of the wielder's highest class, or a human's present one, +2 at 7-12 and +3 from 13th) |
| Bestow Curse | −4 on attacks and saves; save; permanent | Cursed: −1 to hit only, with no save, and gone by the target's next turn (the mod: [as the manual](MAGIC.md#what-priest-spells-do)) |
| Cause Blindness or Deafness | blind or deaf; save | Blind (AC 4 worse, −2 initiative, no spells needing sight) on a failed save, until cured |
| Cause Disease | saps STR and HP; save | Diseased on a failed save: nothing is lowered; a STR something else lowered stays down until it is cured |
| Conjure Lesser Elemental (four) | 1 turn + 1 round a level | summons one, 10 + 1 a level rounds |
| Cure Blindness or Deafness, Cure Disease | cure them | end Blind, Diseased |
| Dispel Magic | removes spells | rolls a d100 for each effect, which ends on 50 + 5 x the dispeller's level − 5 x the effect's caster level or less (more below the table); the log: each d100 |
| Magical Vestments | AC 5, 1 better per 3 levels above 5; 5 rounds a level | the same |
| Negative Plane Protection | stops one draining attack by undead | never works (the mod: a save against paralysis/poison/death stops one, and the undead takes 2d6) |
| Prayer | +1 to hit, damage and saves for friends, −1 for foes; 1 round a level | the same; the log: the effect, and the ±1 of each attack, hit and save |
| Protection from Fire | +3 on saves, half damage | as Resist Fire, lasting 1 turn a level; the log: as Resist Fire |
| Remove Curse | ends Bestow Curse; unreadies cursed items | ends no curse, but puts a lowered STR back to the score (the mod: ends Bestow Curse's and Curse's too); the log: the STR change |
| Remove Paralysis | ends paralysis and slow | ends Paralyzed and Slowed |
| Summon Insects | a cloud: 4 a round, AC 2 worse, −2 to hit | summons a creature for 1 round a level |
| Abjure | sends extraplanar creatures home | a d20 that needs 11 − the caster's level + the target's level or more sends a summoned creature away (it takes 1000 damage); the log: the d20 and the result |
| Blood Flow | heals 2d6, or stuns an enemy up to 4 rounds; save | heals its own side 2d6; anyone else is Paralyzed for 1d4 rounds, no save (the mod: a save stops it), and takes no damage; the log: the roll, or the effect |
| Cloak of Bravery | +4 on saves against fear, once | ends fear; the next fear fails and ends it; +4 against fear spells (with the mod) |
| Cloak of Fear | the first who hits it must save or flee, once | the first who hits it has Cause Fear cast on them; the log: the effect, then the Cause Fear |
| Condense | 3d6 | 3d6 crushing, no save |
| Cure Serious Wounds | heals 3–17 | heals 2d8+1 |
| Cause Serious Wounds | 3–17 | 2d9 (the mod: 2d8+1) |
| Dehydrate | 2d6 + 1 a level | the same, no save |
| Dust Cloud | blocks sight and missiles | a cloud on the ground; its record has no damage or effect |
| Focus Heat | 2d6 + 1 a level; save for half | the same, fire (the game doubles the save's d20; the mod counts DEX instead) |
| Free Action | breaks slow, hold and webs | ends Paralyzed and Slowed when cast; then can't be Paralyzed, Slowed or Stuck, 1 turn a level (the mod: also frees the Stuck when cast) |
| Neutralize Poison | ends poison | ends Poisoned |
| Poison | save or die | Poisoned on a failed save against paralysis/poison/death, and killed by it at once (1000 damage), in a fight too |
| Produce Fire | 2–5 in a 12' square | 1d6 fire, no save; burns 1 round |
| Protection from Evil 10' Radius | +2 AC and saves for the target and friends beside it | each round, Protection from Evil for that round on its side close by; 1 turn a level |
| Protection from Lightning | +4 on saves, half damage | +4 on saves against lightning spells, and half a spell's damage that is all electricity; the log: as Resist Fire |
| Cause Critical Wounds | 6–27 | 3d9 (the mod: 3d8+3) |
| Conjure Elemental (four) | 1 turn a level | summons one for 10 + 1 a level rounds |
| Cure Critical Wounds | heals 6–27 | heals 3d8+3 |
| Deflection | small missiles miss | missile attacks miss it, and breath weapons do nothing to it |
| Dispel Evil | AC −7 against summoned evil creatures, which save when hit | AC −7 against evil; no save for the creature |
| Flame Strike | 6d8; save for half | the same, fire |
| Insect Plague | 1 a round, blocks sight, no spellcasting | each round in the cloud: no spells for a round, and on a failed save 1 damage and Afraid, 2 rounds a level |
| Ironskin | immune to weapons | 1d6 blows stopped (the mod: one a caster level) |
| Quicksand | sinks and is held; 1 turn + 1 round a level | Stuck on a failed save, for 1 round (the mod: no save, for as long as it stands in the quicksand) |
| Raise Dead | by CON and how long dead; −1 CON; 1 HP | always works on the dead, except elves: −1 CON, 1 HP (the mod: [a roll by CON](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead)) |
| Slay Living | dies on a failed save, 3–17 if saved | HP + 10 damage on a failed save against paralysis/poison/death; half of 4d8 (2–16) if saved |
| Wall of Fire | fire to those passing through | 4d4 + 1 a level fire, no save |

**Dispel Magic** can't end Biofeedback, Diseased, Feeblemind, Synaptic Static, Mind Bar, Poisoned, Graft Weapon, No spell
use or Stuck. If the target has several effects of one kind, their caster levels are added. (The mod: it can't end Cursed
either, nor the mod's Friends and a stinkpot's Nauseated.)

### Turn Undead

(The mod: AD&D's table, where the undead flee or are destroyed and a failure bars another try that fight: [the
mod's turning table](MAGIC.md#turning-the-undead).)

Turn Undead is a button on a cleric's USE screen. It takes no spell slot, and druids never get it. If you
use it outside a fight, it starts one. It tries to turn each undead creature in its area, one at a time. Magic resistance is checked first, and there is no saving throw.

For each creature the game rolls a d20 and needs 10 + 3 x (column − row) or more:

- The **column** comes from the creature's hit dice. For 1 to 4 HD it is the same number. From 5 HD it is
  one more, so 5 HD is column 6. It is 13 at most.
- The **row** comes from the level of the best cleric class. For levels 1 to 10 it is the same number.
  Level 11 counts as 10, 12 as 11, and 13 or more as 12.
- If the number needed is 22, it becomes 20. If it is higher, the cleric can't succeed. If it is 1 or less, the cleric always does.

A roll that succeeds **destroys** the creature (it takes 1000 damage). Otherwise nothing happens, because in the game undead never flee.
The try ends the cleric's turn. The description in Shattered Lands says "May be used once per creature", but on the next turn the same cleric can try the same creature again.

The steps of 3 are those of AD&D's table. These things differ:

- All that AD&D's table turns or destroys is destroyed.
- 2 HD is AD&D's row for zombies and 3 HD its row for 2 HD, so both are one row easier. 5 HD is its row for ghasts, one harder.
- Level 13 counts as 14 or more, one column easier.

Most of Shattered Lands' undead have 2 HD (Zombie, Convert, Tara's Follower) or 6 HD (Shadow Guard, Shadow King, Shadow Prince, Shadow
Worker, Aposs, Cragg, Tanelyv, Tristram, Tynan). A Skull Elder has 4, and a Shadow 3 or 6. A 3rd-level cleric
needs 7 against a Zombie and 20 against one with 6 HD. Below 3rd level a cleric can't turn those at all.

The dice log shows each try by the mod's table, where the same cleric needs 10 against a Zombie:
`Seneca turns Zombie: d20 = 14, needs 10+ (priest level 3 vs 2 HD, AD&D's table) -> turned: flees 3d4 = 7
rounds (Afraid)` ([where in the code](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#turn-undead-minute-meteors-and-flame-arrow)).

## Psionics

Psionic powers go through the same code as the spells, with the same kind of records for damage, saves and
effects. So the dice log treats them like spells. Some things are their own:

- **Level.** In the original games only Flesh Armor grows with the psionicist level. With
  the mod it goes by the roll of its power check. The other powers work the same for everyone who has them, though a power of a higher
  level stands up better to Dispel Magic.
- **PSP.** A power costs its PSP to use. Kept-up powers (Inertial Barrier,
  Biofeedback, Graft Weapon...) cost more PSP at the start of each round. When the PSP run short, the
  power drops. The log shows every change in a party member's PSP
  (` K'ratchek spends 18 PSP (52 -> 34)`).
- **The power check.** Each use needs a d20 at or under the power's score. A 1 always works and a 20 always fails. A failure says "psionic
  power check fails" and costs half the power's starting PSP, rounded down (1 for both Dominations, none for Enhanced Strength). The score is an ability plus the power's own adjustment, from −1 (Lend Health) to −7 (Mind Blank).
  The ability is CON for most psychometabolism and psychokinesis, WIS for telepathy, Disintegrate and Enhanced Strength, and INT for Superior
  Invisibility, Mind Bar and Synaptic Static.
- **Synaptic Static** disturbs everyone else's powers within 90 yards, friend or foe.
  1. The user first rolls a d20 against the score of the power. Over it, the power fails: "psionics disrupted by static".
  2. Otherwise the Static's keeper rolls a d20, and disrupts the power with a roll at or under their own
     Synaptic Static score that is no lower than the user's roll. That score is 2 lower past 20 yards and 5 lower past 50.
- **Detonate** (the daggorans use it too) does 1d10, and then may destroy the most fragile thing that the target wears. Each item has a
  fragility number, and the lowest is the most fragile: a cloak has 3, a bone helm or leather chest armour 4, bone scale arm or leg armour 5.
  An item with 6 or more, such as a short sword, is never picked. Of two equal ones the game takes the first. It destroys the item on a d20
  under 15 minus the item's plus, which is 70% for a plain one. From a stack it destroys only one.
- **Psionic defence.** Four powers attack the mind: Psychic Crush, Ego Whip, Id Insinuation and Psionic Blast.
  - A character defends with WIS − 7. A defence power that was put up beforehand counts instead if it is better: its rank plus half
    its cost. Each time it is used it costs its PSP again, if the character has them.
  - A monster defends with its level if that is better.
  - The game rolls twice from 1 to the defence number. If both rolls are higher than the attacker's own roll for the power, the defender
    resists it.
  - (The mod: a party member [defends with their best defence mode](MAGIC.md#psionics), as the manual says.)
- **Mind Bar** adds 75% magic resistance against mind-affecting spells: charms, holds, Scare, Confusion, Chaos, Feeblemind and Minor Malison.
  It counts against Domination and Mass Domination too. Lower Resistance halves the total. (The mod: it takes 30% + 1% a caster level off instead.)
- **Body Weaponry** makes unarmed attacks 2d4, and **Animal Affinity** at least
  1d10. They change only the first kind of a creature's natural attacks: a thri-kreen's four
  claws, not its bite. (The mod: both cut. Body Weaponry is the broadsword that its description names, and does 1d6+1 to a large target.)
- **Monsters** use powers too: the Screamer Beetle's special attack is Psychic
  Crush (1d8, save vs paralysis/poison/death for half).

### Each power against the manual

What the game does with each power, next to the manual's text. For Inertial Barrier, Synaptic Static, Life Draining, Energy Containment and Mind Bar, this table and the section above tell what
they do with the mod. [The game's bugs](GAME-BUGS.md#rules-it-got-wrong) tells what the original does. The dice log also shows every use's power check and the PSP spent, and
the save if the power allows one.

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
| Absorb Disease | takes the target's disease to cure it | takes the disease, and gives 1d6 STR by mistake (the mod: no STR) | the effect |
| Adrenalin Control | STR + 1 to 6 | STR + 1d6, at most 24 (the mod: not added to Strength's, the bigger counts) | the 1d6 and the STR |
| Biofeedback | damage −2 and AC −1 | AC −1, and 2 off each blow and any other crushing, edged or pointed damage, leaving 0 of a blow of 2 or less (the mod: at least 1) | "AC −1", and `-2 Biofeedback` on a hit's line |
| Body Weaponry | the arm as a wood or steel weapon | unarmed attacks 2d4 (the mod: 1d6+1 on a large target) | the effect, and `1d6+1 for 2d4` on a large target's hit |
| Cell Adjustment | heals wounds, cures diseases | heals 2 HP (the mod: 1d4) and ends Diseased | the HP regained, the 1d4 and the cure |
| Displacement | attacks miss the image; AC −2 | AC −2 | the effect |
| Enhanced Strength | STR up to 24, cost twice the points | STR 24 (a higher one kept), cost (24 − STR) × 2 | the effect and the PSP |
| Flesh Armor | armour by level, no penalties | AC 10 − psionicist level at best; without psionicist levels it does nothing (the mod, for everyone: [the power check picks the AC](MAGIC.md#psionics)) | the effect with its AC, and the AC the check gave |
| Graft Weapon | +1 to hit, can't switch weapons | +1 to hit and +1 damage; stops picking pockets, locks and climbing | the effect, and both bonuses |
| Lend Health | gives HP, within both maximums | gives the target's missing HP, keeping the user at 5 or more | the HP both ways |
| Share Strength | gives STR at 2 for 1 | target + a, user − 2a (a up to 24 − its STR and (the user's STR − 3) / 2) | the effects (not the amount) |
| Domination | controls the target; combat only | Charmed for 5 rounds on a failed save vs petrification/polymorph (vs spells with [the mod's rule](FEATURES.md#spells-saved-against-with-the-spell-save)); combat only | the save and the charm |
| Mass Domination | up to 5 creatures | up to five creatures, each aimed at in turn, for one PSP cost (by the first one's level); each saves as against Domination or is Charmed for 10 rounds | each save and charm |
| Psychic Crush | up to 6 damage | psionic defence first; then 1d8, half on a save vs paralysis/poison/death (the mod: none on a save) | the defence, save and damage |
| Superior Invisibility | unseen; ends if it attacks | Invisible through 15 blows of its user's | the effect |
| Ego Whip | stunned 1d4 rounds | can't attack or cast harmful spells for 1d4 rounds; psionic defence, no save | the defence and the effect |
| Id Insinuation | paralyzed 1d4 rounds; combat only | Paralyzed 1d4 rounds; psionic defence, no save; combat only | the defence and the effect |
| Psionic Blast | believes it has lost 80% of its HP | psionic defence first; then, on a failed save vs paralysis/poison/death, the target really loses HP down to a fifth of its maximum (the mod: a party member [gets them back when the fight ends](MAGIC.md#psionics)) | the defence, save, HP lost and given back |
| Mind Bar | 75% resistance to mind spells | the same, and to Domination and Mass Domination | the resistance roll |
| Synaptic Static | no one nearby can use psionics | its keeper can't use another; anyone else within 90 yards must beat the static (above) | the contest |
| Tower of Iron Will, Intellect Fortress, Mental Barrier, Mind Blank, Thought Shield | defences against psionic attacks; Mind Blank always on, at no cost | defence modes (above), which you must put up beforehand. At rank 1 they score 4, 3, 2, 1 and 1, so Mind Blank and Thought Shield never beat the WIS − 7 that everyone has (the mod: [the best one counts by itself](FEATURES.md#psionic-defence-modes)) | the defence rolls, and the mode used |

What each power costs to use and to keep up is in [the player's guide](MAGIC.md#psionics). Domination and Mass Domination
cost 3, 8, 13 or 18 PSP by the target's level (below 6, below 11, below 16, and up).

## How the game works out thief skills

(The mod: the chance is AD&D's table by thief level, race and DEX, with no equipment penalty: [the
tables](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets).)

The original game never shows thief skills, but it rolls them for traps, and for the locks and walls that [its scripts ask
for](#where-the-game-rolls-thief-skills). (The mod shows them on [the inventory](FEATURES.md#thac0-saves-and-thief-skills), and the Loader on [its
Characters tab](LOADER.md#the-characters-tab).) They are AD&D's eight. The roll is a d100 that must come in under the skill's chance.

| | Pick pockets | Open locks | Find/remove traps | Move silently | Hide in shadows | Hear noise | Climb walls | Read languages |
|---|---|---|---|---|---|---|---|---|
| Base | 28 | 18 | 13 | 28 | 18 | 23 | 78 | −4 |
| Each thief level | +4 | +4 | +4 | +4 | +4 | +4 | +4 | +4 |
| DEX: −5 for each point below | 12 | 11 | 12 | 13 | 11 | | | |
| DEX: +5 for each point above | 16 | 15 | 17 | 16 | 16 | | | |
| DEX: −3 for each point above | 21 | 20 | 21 | 19 | 19 | | | |
| Equipment penalty | −5 | 0 | 0 | −10 | −5 | 0 | −10 | 0 |

- **Race** changes them as in AD&D. For example, a dwarf gets +10 to
  open locks, +15 to find traps, −10 to climb walls and −5 to read languages.
- **The equipment penalty** counts when the thief has anything at all in the leg armour slot, the quiver or either hand, so a thief
  holding any weapon pays it. The game doesn't look at what the item is, and ignores chest and arm armour and helmets. The manual says
  "anything other than leather-type armor". (The mod: [no such penalty](GAME-BUGS.md#thief-skills).)
- **The situation** can have a bonus or a penalty of its own, such as a hard lock's.

Only characters with thief levels have the skills. Everyone else's chance is 0. The character's condition, shown under HP on the character screen, must be
Okay: a thief who is Stunned, Out Cold, Dying and so on can't use the skills.

Some effects rule out a skill:

- Blind, Afraid, Confused, Berserk and Paralyzed stop them all, except that a
  blind thief can still hear noise.
- Slowed stops picking pockets only.
- Fire Shield stops picking pockets and hiding. Mirror Image stops hiding.
- Graft Weapon stops picking pockets, opening locks and climbing.
- Feeblemind stops reading languages.

Two effects make a skill certain: Detect Traps (anyone, thief or not,
finds traps) and Invisible (hiding in shadows). Enlarge changes the situation's penalty, if there is one: climbing gets harder and hiding easier.

## Where the game rolls thief skills

The original game has no hide or sneak command. Every roll comes from its scripts (conversations,
doors, walls...), which ask in two ways:

- **13 skill checks.** Most are made by the character who acted.
  - Find/remove traps 4 times: a hidden passage, a secret door, a loose rug, a cord on a lava-dome egg (−10 to +3).
  - Open locks 4 times: a safe, a grate and cell doors (−4 to +8).
  - Climb walls 3 times.
  - Pick pockets once: a key in a trustee's pocket.
  - Hear noise once, for the whole party: two men arguing by a wagon.
- **50 trap triggers, in 16 scripts.** A script sets off a trap or a blast at a spot on
  the map: the bound prisoners in the arena, a Drajian messenger's thrown sphere, a summoning circle, a breaking mirror... First
  the party rolls find/remove traps, with no bonus. Success avoids it, and so does
  Detect Traps on the character who set it off.

When the whole party rolls, the member with the best chance should do it. But
the game compares the chances the wrong way round, so the first party member
always rolls. (The mod: [the best does](GAME-BUGS.md#thief-skills).)

**The game never rolls move silently, hide in shadows or read languages.** The mod does:

- hide in shadows and move silently in fights ([backstabs](FEATURES.md#hiding-in-shadows-to-backstab));
- move silently when a pocket isn't picked ([Picking pockets](FEATURES.md#picking-pockets));
- read languages when a [Shinobi](KITS.md#thief-kits) reads a scroll or, in the sequel, a spellbook, when [any other thief
  from level 21](MAGIC.md#a-thiefs-illusions-in-wake) who isn't a preserver too reads a spellbook there, and when a thief reads [old
  writing](FEATURES.md#reading-old-writing): a book in Shattered Lands and two texts in the sequel.

The scripts also make 3 ability checks (a d20 under the ability): CHA twice and STR once. The Loader's developer tools list every check with the
script's text around it (spoilers:
[DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#ability-checks-in-the-scripts-conditions)).

## Resting

You can rest at a fire ring, and some events in the story give you a rest too. A rest takes 8 hours and gives back all
hit points, PSP and spell slots. (The mod: [a night's sleep and the priests' spells heal you
instead](FEATURES.md#resting-as-in-add), and a fire ring [asks first](FEATURES.md#travel-time-and-waiting).)

During a rest the party's priests look after everyone, if they are Okay themselves:

- The best cleric, from 5th level, casts Cure Disease, Remove Curse and Remove Paralysis on each party member.
- The best druid does the same, and from 7th level also casts Neutralize Poison.
- Anyone who was poisoned when the rest began still dies at its end, even after a druid's cure. (The mod: [the cure
  counts](GAME-BUGS.md#resting).)

*In Wake of the Ravager* the rest is the same, at a fire ring or in a room paid for at an inn.

## Searching junk, hay and wardrobes

When you search a junk pile, a haystack or a wardrobe, the game rolls from 0 to the number in the table, each as likely. A low roll finds nothing.

In the original game all the junk piles share one count, and so do all the haystacks and all the wardrobes. After 6 finds in junk, no
junk pile gives anything more, and the same goes for hay. Wardrobes count every search, and after 6 they are all empty. (The mod: [each
pile and each wardrobe has a count of its own](GAME-BUGS.md#in-any-area).)

| Search | Roll | Finds nothing on | What the rolls find |
|---|---|---|---|
| Junk pile | 0-14 | 0-1, or after 6 finds | 2 a scorpion that strikes and is dodged (no damage); 3 a scrap of paper ("Watch out for the..."); 4 a dead rat; 5 stale bread; 6 a piece of a grainpot; 7 a rat's bite (0-4 damage); 8 magic fruit; 9 wood for a club; 10 a drawing of a four-armed statue; 11 trinkets with a gem; 12 dung; 13 arrows; 14 magic fruit |
| Haystack | 0-10 | 0-2, or after 6 finds | 3 a bone needle; 4 a piece of a pot; 5 a rat's bite (0-4 damage); 6 a table leg for a club; 7 a soiled loincloth; 8 15 ceramic coins; 9 a bug; 10 a small gem |
| Wardrobe | 0-10 | 0-2 (after 6 searches, empty) | 3 a rat's bite (0-4 damage); 4 a piece of a pot; 5 "Gareth the scribe was here."; 6 magic fruit; 7 a falling pot (0-5 damage); 8 a small gem; 9 a falling pot that misses; 10 "Don't trust Pehtucl." |

The script also has outcomes for the rolls that find nothing, such as a scorpion's bite in junk, a mummified rat in hay and
15 coins in a wardrobe. They never happen, because its check for "nothing" comes first.

**The holes and grates of the sewer temple** are searched in the same way. The party can reach into five holes and
three grates, and about 4 searches in 10 find something. The eight share 7 finds, so some can be empty because of the others. (The mod:
each has one find.) A find is one of six, each as likely: a Dagolar
Slime that attacks (two of the six), a bite for 3 damage, heavy bones, 100 ceramic pieces or a dagger.

How it works: [DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#searching-junk-hay-and-wardrobes).

## The Bowyer's archery target

In Teaquetzl, the Bowyer keeps an archery target. His script decides each shot by the archer's DEX and the distance in squares:

- The archer must have a plain bow, the Bow +2 or Phrain's Bow in hand. With anything else the Bowyer only tells you off. (The
  mod adds its Dunesong, which the Bowyer sells.)
- From under 5 squares, every shot is a bull's eye ("could hardly miss at that
  range"), with no roll and no reward.
- Otherwise the shot rolls 0 to 20, and hits on a roll under **DEX − distance ÷
  2** (rounded down; 2 if DEX is under the distance). A roll less than 5 under
  that number hits the outer ring, less than 10 under it the inner ring, and 10
  or more under it the centre.
- For a centre from **more than 13 squares**, with the Bowyer **less than 25** from
  the archer, he gives **6 Arrows +2**, once a game.

So a centre from 14 squares needs DEX 17 or more:

| DEX | Centre from 14 squares |
|---|---|
| 21 | a roll of 4 or less, 5 chances in 21 |
| 18 | 1 or less, 2 in 21 |
| 17 | 0, 1 in 21 |

The dice log shows each shot with the distances and what it needed.

How it works: [DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#the-bowyers-archery-target).

## The arena's count of fights

*Spoilers: the table and the lines under it tell of special fights and of the game's ending.*

The game counts the party's trips into Draj's arena. The [combat log](FEATURES.md#the-combat-log-in-the-game) shows the count between fights in
the slave pens and the arena. It goes up by one each time the party walks out of the arena's gate
after being called, however many waves came that day.

Kurzak calls the party when 8 hours and 5 minutes of game time have passed since the last trip.
The clock stands still while you have the Look pointer, so he never comes if you wait with it.

The announcer greets each trip by the count:

| Count | What happens |
|---|---|
| 0-3 | A speech of its own for each of the first four trips ("Before you is a handful of gladiators...", "Behold these gladiators as they fight in melee...", "These slaves have proven their worth...", "...Let the games begin!"), then the fight. |
| 4 | Scar's challenge: "The 'King of the Pens', Scar, has become so disgusted with the survival of these scum that he has offered to kill them himself", if the game's check on Scar allows it; otherwise the everyday speech. |
| 1000 | "This day is very special. Let's have a round of applause for the one thousandth fight of our gladiators. King Tectuktitlay himself has sent gifts for these brave souls." Two weapons appear at the party's feet, with a sound: **El's Drinker +2** (a metal sword that carries a spell) and a **Bone Gythka +3**, each worth 65,000. The script then goes on as on any other day. (The mod: they come on your first visit on a [festival](PLAYING-WITH-THE-MOD.md#festivals) day from the 1000th on.) |
| 5000 | "You win! Through fighting in the arena, you have completely depopulated Athas of all monsters." No monsters come: the announcer sends the party back to the pens to heal, the crowd throws money, and the script marks the war against Draj won. Reaching the final battlefield afterwards plays the game's victory: 20,000 XP, the allies' farewells, Dragonsbane, the genie's prophecy, and "Congratulations! You have defeated the Drajian army and completed Shattered Lands. Feel free to continue playing the game." |
| Any other | "Once again, expectant spectators, you see trained warriors pitted against the hordes of creatures which dwell beyond our walls." |

(The mod: after a party member kills Scar in the arena, the next trip, from a count of 5 on, brings seven champions and a speech of its
own, if its new items are switched on: [the champions' bout](FEATURES.md#the-champions-bout).)

## How fast the party walks

The game's clock ticks 96 times a second, and at each tick everything on the map
moves a step. Then the game draws what has moved, and waits for the screen's next
refresh to show it, 70 times a second. If more ticks pass meanwhile, their steps are lost, for everybody who walks.

So the more there is to draw, the slower everyone walks. Four figures take longer than the leader alone, which
is why the manual says that collapsing the party "speeds up the game". The mod's
gear, shadows and dust take time too, and so does a computer that runs DOSBox
slowly.

(The mod: [steady pace](FEATURES.md#game-speed) keeps the party's walking speed close to the game's own, by leaving out some pictures instead of losing too
many steps.)
