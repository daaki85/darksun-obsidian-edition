# Obsidian Edition: the player's guide

How **Dark Sun: Shattered Lands** plays with the Obsidian Edition mod: the rules of play (fighting,
thieves' skills, psionics and equipment), with the tables you need.

**Find what you need**

- To look up a rule of play, a thief's skill or a word: stay on this page, with [worth
  knowing](#worth-knowing) and the [glossary](#glossary) at the end.
- To make a party or level it up: [Characters](CHARACTERS.md) (the classes, kits, weapon
  specialization, experience and levels).
- To learn spells or get spell slots back: [Magic](MAGIC.md) (spell slots, how spells work, the spell
  lists, status effects and resting).
- To find a control, see [the game's keys](#the-games-keys) or [how to end a turn](#how-to-end-a-turn).
- To read the combat log or load a save: [Playing with the mod](PLAYING-WITH-THE-MOD.md)
  (what the mod adds to the screens and controls: looking at a monster, shops, day and night, game
  speed, how the party looks).

It is **spoiler-free** but for small things. It names a few people and places from after the arena, such as
the slave pens and Celgor, who sells scrolls there. It says what Celgor sells and which scrolls defilers
carry. It doesn't tell the story, solve a quest or say where any other item is.

Everything here is the mod with its **default options**, as **the Loader** (the program that starts the
game with the mod) sets them. Most rule changes are
always on; each switch, its default and when it takes effect are in the Loader's page's [Options tab at a
glance](LOADER.md#the-options-tab-at-a-glance). A *Without the mod* note says what the game does
without it, where that helps.

**Wake of the Ravager** is **the sequel** on these pages ("Ravager" by itself is a fighter's
[kit](KITS.md#ravager)). Started from the Loader, it plays by the same rules: every table here holds
there too, unless an *In Wake of the Ravager* line under it says what differs (most often the levels
past Shattered Lands' cap: [the higher levels](CHARACTERS.md#in-wake-of-the-ravager)).

These four pages hold the rules in full. See [Features and changes](FEATURES.md) for the list. The [Kits](KITS.md) and [Weapon specs](WEAPON-SPECS.md)
pages have their numbers.

The mod needs **both games** installed, whichever one you play ([requirements](README.md#requirements)).

## Contents

- [Getting started](#getting-started)
- [Playing](#playing)
  - [The game's keys](#the-games-keys)
  - [How to end a turn](#how-to-end-a-turn)
- [Fighting](#fighting)
  - [Initiative](#initiative)
  - [Moving in a fight](#moving-in-a-fight)
  - [Hitting](#hitting)
  - [Two weapons](#two-weapons)
  - [From behind, and backstabs](#from-behind-and-backstabs)
  - [The chance shown before the swing](#the-chance-shown-before-the-swing)
  - [Hiding in shadows](#hiding-in-shadows)
  - [Saving throws](#saving-throws)
  - [Falling, dying and raising the dead](#falling-dying-and-raising-the-dead)
  - [Leaving a fight](#leaving-a-fight)
  - [Difficulty](#difficulty)
  - [Monsters](#monsters)
- [Thieves' skills and picking pockets](#thieves-skills-and-picking-pockets)
  - [Fast-talking](#fast-talking)
- [Shapeshift](#shapeshift): a druid's beast shapes
- [Psionics](#psionics)
- [Equipment](#equipment)
  - [Size](#size), [Cahulaks](#cahulaks), [Gythka](#gythka), [Lotulis, double spear and trikal](#lotulis-double-spear-and-trikal),
    [Stinkpots](#stinkpots), [Polearm reach](#polearm-reach)
  - [Magic weapons by class](#magic-weapons-by-class)
  - [Armour](#armour), [Protection](#protection), [Acid](#acid)
  - [New items](#new-items)
- [Worth knowing](#worth-knowing)
- [Common questions](#common-questions)
- [Glossary](#glossary)

## Getting started

Installing and starting the game, and carrying on a saved game, are in the
[README](README.md#running-it-windows); before the first fight, skim [Worth knowing](#worth-knowing).

**Poison kills at a rest.** A character still Poisoned when time passes out of a fight dies, on a [long
way](PLAYING-WITH-THE-MOD.md#travel-and-waiting) between two regions too. Cure it
first with **Neutralize Poison**, a 4th-level spell of druids (from 7th level) and of clerics with the
[Healer](KITS.md#healer) kit; no other cleric has it ([resting](MAGIC.md#resting)).

## Playing

The pointer has three modes, changed with a right-click: **Walk**, **Attack**
and **Look**; a left-click acts. Look at someone to **Talk**, at a thing to
**Use** or **Pick Up** it, and at a monster in a fight to see its hit points,
AC and defences. Resting at a fire ring fills PSP and spell slots; the party's priests and
psionicists first cure the party with the spells and powers they have left, and each member
heals 3 hit points plus CON's bonus a night, not all of them ([resting](MAGIC.md#resting)).
The hour is on the combat log's top line. For more about the screens, see [Playing with the mod](PLAYING-WITH-THE-MOD.md).

### The game's keys

Press **Esc** on the map and choose **Keys** to see the controls in either game.

| Key | What it does |
|---|---|
| Arrows | Walk outside combat. Home, End, PgUp and PgDn move diagonally. |
| 1 to 4 | Choose who leads the party. |
| 5 or 6 | Show everyone or just the leader. |
| H | Centre the view on the leader. |
| Hold Alt | Highlight things you can use outside combat. |
| M | Open or close the area map. |
| I, V, E | Open the inventory, view a character or check active effects. |
| U or C | Choose a spell or psionic power. Press U again to close the screen. |
| L | Show or hide the combat log. |
| T or Shift+T | [Loot a body or chest](PLAYING-WITH-THE-MOD.md#keys-on-the-screens-t-s-m-u-and-i). Shift leaves plain weapons behind. |
| S | Offer to sell plain gear at a shop. |
| F1 or F2 | Save or load. You can't save in a fight. |
| F5 or F9 | [Quick save or choose a quick save to load](PLAYING-WITH-THE-MOD.md#saving-and-loading) if enabled. F9 breaks camp while resting. |
| F3, Alt+X or Ctrl+C | Quit the game. |
| F4 | Turn music on or off. |
| A or F6 | Turn animations on or off. |
| Y or N | Answer yes or no. |

### How to end a turn

Press **Q** in a fight to open **END MOVE**. Choose **END TURN** to finish.
Choose **WAIT** (**W**) to act later this round. You keep your remaining movement and attacks.
Choose **GUARD** (**G**) to finish and [strike an enemy that steps beside you](#moving-in-a-fight).

| Key | In a fight |
|---|---|
| Tab or Shift+Tab | Choose the next or previous enemy. Press Enter to attack. |
| N or P | Cycle forwards or backwards through opponents. |
| R | Show or hide the squares you can reach. |
| F10 | [Undo your move](#moving-in-a-fight). Attacks still count. |
| Space | Take control back from the computer. |

## Fighting

### Initiative

At the start of each round everyone's initiative is **20 + a 0-9 roll + DEX's
adjustment**, +2 Hasted, −2 Slowed, −2 Blind; highest acts first. The weapon
makes no difference. A second roll breaks ties.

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
    figures on). The choice is remembered for the next fight and the next start.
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

  ![Seneca's turn, her whole movement left: light crosses on the squares she can still reach, red ones where the walk would draw attacks of opportunity from the Arena Guards; the guard chosen with Tab stands in his red ring](docs/squares-in-reach.png)
- Nobody walks through anybody, allies included; corners can be cut.
- **Attacks of opportunity** (*Player's Option: Combat & Tactics*' threatened squares, for the
  party and its foes alike): an enemy beside a creature (one square, diagonals too) gets a free blow
  at it when it:
  - **walks out of the enemy's reach**, a step from a square beside it to one that isn't; walking
    past an enemy draws its blow too, once;
  - **shoots or throws** at anyone but that enemy, in the round the enemy first came beside it (a
    foe already beside the shooter when the round began strikes no more for a shot);
  - **attacks bare-handed** (no melee weapon in its hands; a thri-kreen's claws and a monster's own attacks count as armed),
    unless its target has no weapon either: each enemy beside it strikes.

  Casting a spell draws no blow, and which way the enemy faces makes no difference: it threatens every
  square round it.
  An enemy has **blows a round**: a warrior (a ranger too) or a monster 3, anyone else 1, and 1 more
  for each 5 levels (a monster's hit dice), by its best class. It strikes a creature once at most
  until its own next turn, and not while helpless, Paralyzed, Petrified or Afraid. A character's blow is one
  swing, a monster's its whole set of attacks, and it costs the striker nothing of its own turn. A
  walker or shooter felled by a blow stops there. R's crosses are red where a walk draws blows, and
  with the walk arrow on one, "2 attacks of opportunity" floats over the member (the
  Options tab's *Attacks of opportunity before a walk* turns the count off).
  The dice log says each: `Seneca walks out of Templar's reach: an attack of opportunity (1 more this round)`, then
  the blow.
- **GUARD** (the END MOVE menu, or **G**) works as in the game, beside attacks of opportunity: the
  member ends its turn on guard and strikes the first enemy that steps beside it, with its whole set
  of attacks, until its next turn. The foes do the same when they end a turn without attacking. It
  spends one of the member's blows a round, and it can't strike while helpless, Paralyzed, Petrified or
  Afraid.
  An enemy that is already beside the member when its own move begins is struck too, before its first
  step, as in the game. The dice log: `Seneca, on Guard, strikes Templar as it steps into reach`.
- **F10 takes a move back** (the game's own key): the character stands where
  its turn began, with its movement, and can walk again, after the last step
  too ([F10 takes a whole move back](FEATURES.md#f10-takes-a-whole-move-back)).
  The dice log shows it (`F10: Ester's move taken back (can walk again)`).
  *Without the mod:* once the movement is all spent F10 puts the character
  back, and the name box shows its Move again, but no click walks it that turn. An attack is never
  taken back, and after one (one that kills can leave the member its turn) F10 gives no walk. A
  character held or stuck (Paralyzed, Stuck) isn't moved by F10 at all, whatever the switch
  *(without the mod: put back on its first square, with its points, as if it could still move)*.

### Hitting

An attack hits on **d20 ≥ THAC0 − the target's AC**. A 20 always hits and a 1
always misses, but **there are no critical hits**: a 20 does ordinary damage.
To-hit changes with:

- STR in melee, DEX with missiles;
- an elf's +1 with a bow, a long sword or a short sword (`+1 elf` in the dice log), a halfling's with
  a sling or a staff sling;
- the weapon's plus, or a plain weapon's material
  ([weaker materials](CHARACTERS.md#what-each-class-may-use));
- weapon specialization;
- Bless and Prayer +1, Curse −1, Slow −4, a grafted weapon +1, a target under Blur −2;
- attacking from behind +2, a backstab +2 more;
- two weapons ([below](#two-weapons));
- the night, with Day and night on (*Player's Option: Combat & Tactics*' Limited Visibility). Under
  the open sky at night, ask two questions: does the attacker have infravision (a dwarf, elf or
  half-elf; by the Dark Sun rules humans, half-giants, halflings, muls and thri-kreen don't)? Does the
  target stand in a light (a party member's torch, lantern or coin, a burning brazier, fire or candle,
  or a light it carries itself)? A lamp the game has put out gives none. If either answer is yes, the
  dark doesn't count. If both are no:
  - by moonlight (18:00 to midnight and 03:00 to 06:00), every attack, melee or shot, claws and bites too, is **1 worse**;
  - by starlight (midnight to 03:00, Athas's moons down), every attack is **3 worse**, and the
    attacker **can't shoot or throw at all**. Clicking the target does nothing, and no chance to hit
    is shown for the shot. A creature beside it, it can still strike (at −3); a polearm's reach
    of two squares counts as a shot. The computer's foes and party members pick another target or
    walk up.

  The same rules hold for foes. Undead hit 1 better at night, indoors too ([day and
  night](PLAYING-WITH-THE-MOD.md#day-and-night)). Bring a light, or wait for the moons.

  ```
  Tezral attacks Zombie with Wooden Bow (1d8): d20 = 5, needs 6+ (75%), hits AC 9, target AC 8 -> miss
      THAC0 14, +1 DEX, -1 moonlight = 14
  ```

  (A `+` is a bonus and lowers THAC0; a `-` is a penalty and raises it.)

Damage is the weapon's dice, its plus, specialization's bonus and, in melee,
STR's bonus; at least 1.

A **held** (Paralyzed) or **Out Cold** target is hit automatically, a 1 too,
for normal damage, as in AD&D; a held party member too. A Mirror Image can still take the
blow. *Without the mod:* the
d20 was rolled as ever, and a hit did double damage.

#### Magical darkness

The [Lantern of Continual Darkness](ITEMS.md#carried-lights) darkens everything within 60 pixels of
whoever wears it, day and night (*Combat & Tactics*' total darkness). It treats everyone in it alike, friend or
foe, and infravision doesn't help:

- an attacker standing in it is **4 worse to hit**;
- a target standing in it is **4 easier to hit**, so two who fight inside it are even;
- **nobody shoots or throws into it or out of it**;
- **no backstabs**, for an attacker or a target in it.

The chance under the pointer and the dice log count all of it:

```
Thy'rokh attacks Solurnis with Bone Gythka +1 (2d4+1): d20 = 19, needs 7+ (70%), hits AC -11, target AC 1 -> HIT
    THAC0 15, +3 STR, +1 weapon, +3 mastery, -4 in magical darkness, +4 target in magical darkness = 8
```

### Two weapons

You can't wield two weapons marked **HEAVY** together. Each weighs more than 3 lb.
The total weight in your pack doesn't slow you down or limit what you can carry.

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
  heavier than 4 lb (see [Equipment](#equipment)): +4 to hit in all,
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

![Seneca's turn in round 3 of the ambush, the pointer on an Arena Guard beside the party: "11+ (50%)" floats over him](docs/hit-chance-hover.png)

| | With Tab (the dice log and the header) | Under the pointer |
|---|---|---|
| **Which weapon** | Next to the enemy, the weapon in hand (each of two, named, when their numbers differ). Farther off, Enter walks the member up to fight hand to hand and the attack pointer shoots, so both are given: `Bone Long Sword needs 14+ (35%); Short Bow needs 12+ (45%)`. They are listed in the order the game swings them (the right hand's first), and the header gives the first | One weapon, the first a click would swing. Next to the enemy, the first weapon in hand (the right hand's, if it holds one). Farther off, the pointer decides as it does for the click: the walk arrow walks the member up, so the number is the first melee weapon's; the attack pointer shoots, so it is the missile weapon's when it reaches the enemy and the quiver isn't empty. With the look pointer (the eye) there is no number: a click there only looks |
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
ending the turn or the fight's end gives them away. A soft breath sounds as one hides.

**Waiting keeps a hider hidden.** WAIT only moves the turn later in the round, and a hidden thief
stays hidden *only as long as he remains virtually motionless* (Player's Handbook, Hide in Shadows).
So the hiding, and the backstab, are still there when the turn comes round again. A foe that attacks
the waiting hider, hit or miss, or a wound from anything, ends it. There is one try to hide a round:
one who was seen or heard, or has attacked, gets no second try by waiting.

**Why a thief can't hide:**

- **An enemy is beside them** (diagonals too) as their turn comes. Step away, and they try at the start
  of their next turn. A Shadowblade tries anyway.
- **It isn't the start of their turn in a fight.** That is the only time they try, but for Merzol's
  haystack (below).
- **Armour heavier than leather, hide or silk**, for a thief with another class (or a human who
  changed class): no chance at all. A helm counts.
- **They aren't Okay**, or are Blind, Afraid, Confused, Berserk or Paralyzed.
- **Fire Shield or Mirror Image** is on them.
- **A human who left the thief or ranger class** has its skills back only once the new class's level
  passes the old one's.
- **The roll failed**, for hiding or for moving silently. Daylight, a roof (for rangers) or a lit light
  at night halves the chance, as below.

What changes the chance:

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
  lantern (not one of Continual Darkness), the Eternal Light Coin or [magic gear that gives
  light](ITEMS.md#carried-lights) halves its bearer's hiding, under a roof too (by day it makes no difference).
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

*In Wake of the Ravager:* the same, with the sequel's own places under the open sky, and two of its
own items (its Boots and Gloves +3) that help more ([which](RAVAGER.md#the-mod-in-the-sequel)).

### Saving throws

A save succeeds when **d20 + its modifiers reaches the save's number**; a 1
always fails, and a 20 always saves unless no save is allowed (as with Cloudkill, Chaos and Scare,
below). Everyone has five: paralysis, poison and
death (`PPD`), rod, staff and wand (`RSW`), petrification and polymorph
(`PP`), breath weapon (`BW`) and spell (`SP`). Each character's five numbers,
by class and level, are on the inventory screen's panel and on View Character.
They are the Player's Handbook's by class group and level, a psionicist's Dark
Sun's own (a character of several classes has the best of each; kits change some of these
tables), set at each
level up and again each time a game is loaded (so a party from before is put
right at once). No save goes below 2. A dwarf's or halfling's racial bonus is
added when it rolls (Other modifiers, below). PPD/RSW/PP/BW/SP:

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
  death, as in AD&D: the poison clouds, Poison, Slay Living and the psionic attacks. The dice log
  names the save used.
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
| CON: −2 at 1, −1 at 2, +1 at 19-20, +2 at 21-22, +3 at 23-24, +4 at 25 | paralysis, poison and death |
| Dwarves and halflings, by CON (Dark Sun's, [CON as in AD&D](FEATURES.md#con-as-in-add)): +1 at 4-6, +2 at 7-10, +3 at 11-14, +4 at 15-18, +5 at 19-21, a dwarf's +6 at 22 and up (a halfling's stays +5); CON's own adjustment is then not added | rods, staves and wands; wizard spells; poison |
| Druids +2 | fire and electricity |
| Psionicists +2 | mind-affecting spells and charms |
| Bless +1, Barkskin +1, Blur +1, Spirit Armor +3 (not PPD), Prayer ±1, a ring or cloak of protection by its plus | every save |
| Protection from Evil +2; from Fire, from Cold +3; from Lightning +4 (in Wake of the Ravager from Fire +4 too) | against the matching caster or spell |
| Fire Shield +2 | fire and cold |
| Cloak of Bravery +4 | fear |
| +4 | against a spell at you alone, when its caster can't see you |

Cloudkill kills creatures of under 4 hit dice (or levels) with no save, and those of 4 or 5 that
fail one. Only warriors, and creatures of INT 21 or more or 4 or less, save against Chaos. Against
Scare, 6th level and up always save, an elf or half-elf priest below that saves as usual, and others
can't. *Without the
mod:* no one at all could save against Scare.

### Falling, dying and raising the dead

- **Out Cold:** a character brought to 0 hit points is unconscious. Nobody bleeds to death: a cure wakes them at
  once, and when the fight ends they wake with at least 1 hit point.
- **Dead:** a blow that takes a character 10 or more below 0. A rest doesn't bring them back. **Raise Dead** does, a
  5th-level spell of druids (from 9th level) and of clerics with the [Healer](KITS.md#healer) kit; so does a healer in
  the story who restores the whole party.
- **Raise Dead** brings a character back with 1 hit point and 1 less CON for good, and however long ago they died. It
  never works on an elf.
- **XP:** a member who is Out Cold or Dead as a foe falls gets none for it ([experience and
  levels](CHARACTERS.md#experience-and-levels)).

*In Wake of the Ravager:*

- Raise Dead can fail, and a failure is final. It works 69% of the time at CON 9, 94% at 14 and always from 16. The one
  raised can't act until the party rests, or Heal or Free Action is cast on them.
- **Reincarnation**, a 6th-level wizard spell, brings back elves too, in a new race taken at random.
- A **Petrified** character is freed by a rest, Stone to Flesh, Heal, Free Action or Remove Paralysis.
- Nothing gives back a level that was drained: it has to be earned again.

### Leaving a fight

There is no flee command, and stepping on an area's exit does nothing while a fight lasts. A fight does end when no
conscious foe is both in sight and within 24 squares of anyone on your side, so a party can break away behind a wall.
Foes who find it again start a new fight.

### Difficulty

Press **Esc** and choose **Options**. The third bar is the game's own setting, **GAME DIFFICULTY**: Easy, Balanced,
Hard or Hideous. It starts at Balanced. It changes two things for every creature outside the party, allies among them:

| | Easy | Balanced | Hard | Hideous |
|---|---|---|---|---|
| To hit | −1 | 0 | +1 | +2 |
| Hit points | half | as they are | one and a half times | double |

Hit points are set when a creature first appears, so a change leaves those already on the map as they were.

*In Wake of the Ravager* the original game turns it to Hideous when a character you made in Shattered Lands joins; the mod
leaves it as you set it. A party brought over before that was mended may still be on Hideous, so check this
bar. The setting also decides how long the party has at [the volcano](RAVAGER.md#the-mod-in-the-sequel).

### Monsters

Monsters have defences of their own: some need magic weapons, some are hurt
only by edged weapons or immune to crushing ones, some shrug off fire, cold,
poison or the powers of the mind, some can't be charmed or held. **Look** at
one in a fight for its hit points, AC and chief defence (`NEEDS +1 WEAPON`), and close
the box for the rest ([looking at a monster](PLAYING-WITH-THE-MOD.md#looking-at-a-monster)). Undead take
nothing from poison or draining, and mind-affecting spells don't work on them.
A few enemy casters know spells that the games kept them from casting. With the mod they [cast
them](FEATURES.md#the-enemies-strongest-spells), unless you untick *Enemies cast their strongest spells*.

## Thieves' skills and picking pockets

A thief's skills come from the table by thief level, plus the race's and
DEX's adjustments, and for read languages INT's. A thief who isn't Okay, or is Blind, Afraid, Confused,
Berserk or Paralyzed, can't use them, though a Blind one can still hear noise. Worn gear doesn't lower the skills.
The one exception: a thief with another class, in armour heavier than leather,
hide or silk, has all skills at 0. No skill goes above 95, whatever the table
says (its 99s are 95 in play).

- You can't pick pockets while Slowed. Fire Shield prevents both picking pockets and hiding.
- Mirror Image stops you hiding. Feeblemind stops you reading old writing.
- Graft Weapon stops you picking pockets, opening locks or climbing.
- Detect Traps lets even a non-thief avoid a trap they trigger.
- Choose your best thief to try a lock. For a party check, the member with the best chance rolls automatically.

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
  **Pick Pockets** button (a purse, where a priest's Turn Undead is in Shattered Lands), then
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
    amulet, a gem, food. Keys stay, as scripts may look for them. A torch or
    a lantern can be lifted by day only, the lantern though it weighs
    2 lb: at night it is lit, and its owner would see the light go. With
    nothing else on them the thief comes away empty-handed and may try again
    by day;
  - **failure:** the thief rolls **move silently** to slip away, with the same
    chance as in a fight (worn boots and the kits count). On a success nobody
    notices, there is no fight, and the thief may try the same person again at
    once. If that fails too, the thief is caught, and tries to talk the way out
    ([fast-talking](#fast-talking), below). If it isn't believed, **that person
    attacks the party**, as
    if you had struck them: their friends join in, and the story remembers it.
    Fight or no fight, they keep a hand on their pockets until that thief
    has gained a level (another thief may try at once): the person "remembers
    Daaki, and keeps a close hand on their purse";
  - **at night** (with Day and night on, 18:00 to 06:00) people are drowsy: +10
    to the pick and to slipping away, up to 95. A thief no light falls on also **hides in shadows**
    first, indoors or out, by themselves: hidden, +20 more to the pick, and the
    message begins "From the shadows"; seen, the pick is as ever. A lantern,
    torch or coin the party carries, a lamp or a fire on the map, all count as
    light if they reach the thief.

  When nothing worth taking is left, the thief takes 2 to 5 ceramic pieces
  from the purse for each thief level (a 4th-level thief 8 to 20), and that is
  the last try on them. In Shattered Lands a cleric/thief has both buttons
  outside fights, the purse beside Turn Undead; in a fight, Turn Undead alone.
  In Wake of the Ravager a cleric/thief has Turn Undead alone and picks no
  pockets. The Trustee's
  pocket is picked in his own talk, with no hiding first and no +10 to the pick;
  fail, and the party's leader slips away or has to talk fast there too, or he attacks.

  Three weapons some of the game's people carry can be lifted whatever their
  weight ([Items](ITEMS.md#every-magic-item) says which, with spoilers): each is
  worth 200 XP to the thief once a game, given as a quest's is, with its sound
  (split among a multiclass thief's classes; sold and lifted back, it is worth
  nothing more).

  The Loader keeps who has caught a thief, or been emptied of coins, for this
  party, by the time on the game's clock: load a game saved before the try and
  the clock goes back past it, so the try is forgotten and that person can be
  tried again. The game's message window and the dice log say what happened:
  `Daaki picks Celgor's pocket: d100 = 71, needs 63 or less -> failed`,
  `Daaki moves silently to get away: d100 = 80, needs 55 or less -> failed`, then
  `Celgor catches Daaki's hand!`.
- **Read languages** is rolled when a Shinobi reads a scroll, and when a thief looks at old writing
  that not everyone can read: on a success the thief reads it as the story's own readers do. There
  is a little of it in each game ([where](FEATURES.md#reading-old-writing), spoilers). The Effects
  screen shows every thief's chance, `READ LANG. 35%` (in Dark Sun Recompiled's wide view, the
  inventory's Skills, as READ).

*Without the mod:* the game's own chances, which run much higher (a base of its
own plus 4 a level), and a penalty when a thief holds anything in either hand,
or has anything in the quiver or on the legs.

### Fast-talking

A thief caught at a purse, the pick and the move silently both failed, talks fast, as in *The Complete Thief's Handbook*
(p. 17): out comes an excuse, and a
d20 is rolled, which must be at or under the thief's **CHA**. A natural 20 always fails.
Believed, there is no fight. The listener counts too: their INT and their WIS each add to that number, or
take from it:

| Their score | INT | WIS |
|---|---|---|
| 3 or less | can't follow the talk | +5 |
| 4-5 | +3 | +3 |
| 6-8 | +1 | +1 |
| 9-12 | 0 | 0 |
| 13-15 | −1 | −1 |
| 16-17 | −2 | −3 |
| 18 | −3 | −5 |
| 19 | −5 | can't be fooled |
| 20 or more | can't be fooled | can't be fooled |

Beasts and mindless things can't follow talk either. Five kits change the
number needed: a Swashbuckler's +2, a Shadowblade's +1, a Ghetto Fighter's −3 with
guards, templars and soldiers, a Wayfinder's −2 with other dwarves, and a
Poisoner's −2 with anyone but a halfling. The dice log shows the roll:
`Daaki fast-talks Celgor: d20 = 7, needs 14 or less (CHA 14) -> talks the way out`.

## Shapeshift

From 7th level a druid can fight in the shape of a beast, and a [Shapeshifter](KITS.md#shapeshifter) from
2nd. What follows is for a druid without a kit. Each [druid kit](KITS.md#druid-kits) changes some of it: the number of
changes a day, the turn they take or how much they heal.

The druid's USE screen has a green paw, the **Shapeshift** button, where a cleric has Turn Undead. It works in
a fight, on the druid's own turn, and its name shows how many changes are left that day: `SHAPESHIFT (3 LEFT)`. In a
beast's shape the button shows a standing person, and gives the druid its own shape back.

![Left, a wounded druid's USE screen in a fight: the pointer on the green paw button, and SHAPESHIFT (3 LEFT) in the bar below. Right, the druid as a wyvern beside the party, with ssurrans around them](docs/shapeshift.png)

You see the change: the druid crouches, dust coils up, and the beast grows out of it. Changing back
shows it in reverse. On Dark Sun Recompiled the wyvern's wings
[go on beating](RECOMPILED.md#figures-that-move-while-they-stand), as here.

![A moving picture of the change: a druid in a green cloak crouches, dust coils up, the cloak opens into wings, and a wyvern hovers on beating wings. Then the wyvern becomes the druid again](docs/shapeshift-change.gif)

The druid's level picks the beast:

| Druid level | Beast | AC | Movement | Attacks a round | Its poison |
|---|---|---|---|---|---|
| 2nd, a [Shapeshifter](KITS.md#shapeshifter) only | jaguar | 6 | 15 | two claws 1d3, a bite 1d8 | |
| 7th | wyvern | 3 | 24, on the ground | a bite 2d8, a sting 1d6 | the sting: a save against poison or death |
| 12th | mastyrial | 0 | 15 | two pincers 1d10, a bite 2d6, a sting 1d6 | the sting: a save against poison or 30 damage |
| 17th, in Wake of the Ravager | fire drake | −3 | 12 | two claws 1d10+10, a bite 3d8, a tail 4d8 | |

- **A change takes the whole turn**, and so does changing back.
- **Three changes a day**, and one more in the [Wyrm Silk Robe](ITEMS.md#robes). Changing back doesn't count as one.
- **Changing heals.** The druid gets back 10 to 60% (1d6 x 10%) of the hit points it has lost, and
  again when it changes back.
- **The shape lasts until the fight ends**, or until the druid changes back. At 0 hit points it falls
  in its own shape. Dispel Magic doesn't end it.
- **The druid keeps** its own hit points, THAC0 and saving throws.
- **A beast can't** cast spells, use powers or use items (`BEASTS CAN'T`), and its weapons, armour and
  rings do nothing until it is itself again.
- **A mastyrial heals 3 hit points every round**, and crushing weapons, such as clubs and maces, do nothing to it.
- **Its gear is safe.** All of it goes into the shape with the druid, so neither acid nor Detonate can destroy
  a piece while it is a beast, and a beast's own attacks never break a weapon.
- **Spells already on the druid carry on**, such as Bless, Haste, Strength and Stoneskin. Armor and Barkskin count if
  they are better than the beast's AC. Graft Weapon counts too. Erdlu Claw, Animal Affinity and Body Weaponry improve a
  jaguar's claws; the other beasts' own attacks are better already.
- **A spell that puts a weapon in the hand ends** as the druid changes: Shillelagh, Flame Blade and
  Spiritual Hammer, and in Wake of the Ravager Bramblestaff, Heartseeker, Magma Blade and Rainbow Bow too.
- With **computer control** on, the druid doesn't change shape by itself.

The dice log shows each change: `Taru becomes a wyvern, healed 12 HP: d6 = 4, 40% of
the 30 lost (2 left today)`.

*From the books:* the *Player's Handbook* lets a druid of 7th level take an animal's shape three times a day and heals
1d6 x 10% of its wounds with it; *Earth, Air, Fire, and Water* and the *Dark Sun Rules Book* open it to
Athas's own beasts. The mastyrial heals and shrugs off crushing weapons in *Terrors Beyond Tyr*. *Without the mod:* druids don't change shape.

## Psionics

Choose a power on **USE**. The game rolls a d20 against your power score. A roll at or below that score succeeds.
A 1 succeeds and a 20 fails. A failed attempt still costs half the PSP.
Some powers cost more each round. They stop when you run out of PSP.
You can [end a power on the Effects screen](PLAYING-WITH-THE-MOD.md#what-the-screens-show).

- **Detonate** can destroy a fragile item your target wears.
- **Lend Health** leaves you at least 5 HP.
- **Mass Domination** costs PSP once for up to five targets. The first target's level sets the cost.
- **Synaptic Static** blocks your other powers and can disrupt those of nearby allies and enemies.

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

A rest restores all PSP. Between rests you recover 1 PSP every 5 minutes of game time,
in a [wait or on a long way](PLAYING-WITH-THE-MOD.md#travel-and-waiting) too.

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
| Domination | telepathy | 3, 8, 13 or 18 by the target's level (the **USE** screen gives the least) | |
| Mass Domination | telepathy | 3, 8, 13 or 18 by the target's level (the **USE** screen gives the least) | |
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
makes the arm a broadsword: unarmed blows cut for 2d4, 1d6+1 against a large
creature. Animal Affinity makes them at least 1d10. Both change a thri-kreen's
claws, not its bite. The Mind Bender, Kineticist and Titan Mind
[kits](CHARACTERS.md#kits) change some costs.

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
work](MAGIC.md#how-spells-work)). [The creatures' table](CREATURES.md) (spoilers) gives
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

The staff sling throws clay pots of burning sulphur, from AD&D's *Arms and Equipment Guide*. The
mod's are milder than the book's, whose fumes fill an area and stop a failed save from attacking:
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

Which magic weapons each class and kit can wield is a table on the items pages: [Shattered
Lands'](ITEMS.md#magic-weapons-by-class) and [Wake of the
Ravager's](ITEMS-RAVAGER.md#magic-weapons-by-class-in-the-sequel). The tables name no places, but the
rest of those pages says where every item is (spoilers). The rules behind them: [what each class may
use](CHARACTERS.md#what-each-class-may-use).

### Armour

Armour is worn in pieces (chest, arms, legs, a helm), each lowering AC by
its own amount, and a shield and DEX lower it more (but not against an attack
[from behind](#from-behind-and-backstabs)). **Helms give AC 1** (the switch *Helms give AC 1*, on by
default), the game's and the mod's, shown on View Character, the inventory and as `AC BONUS:1` in a
helm's box. *Without the mod:* helms count as armour but give no AC. The inventory screen's AC line counts them all; the
Loader's Characters tab shows the AC of the last attack and what made it.

### Protection

Rings and cloaks of protection give +1 AC and +1 on every
save (one cloak and one ring +2), by AD&D's rules: two rings don't add up (the better counts, the left
hand's if they're equal); a ring gives no AC with magical armour (its saves
still count), so with a ring on, leather +1 gives the same AC as plain
leather (its +1 gained, the ring's 1 lost); a cloak does nothing with magical or metal armour or a shield
(leather, bone and plain helms are fine), and still adds to a ring. A cloak isn't armour: any class may wear one, druids too.
**Bracers of Defense** give their AC (8, 6, 5, 4 or 2), and the mod's three
**robes** their plus, only with no armour worn, and a preserver casts in
all of them. These are rare finds.

### Acid

In Shattered Lands the Rampager's acid can destroy a piece of worn armour. In Wake of the Ravager the
spell Crystal Brittle can destroy the weapon in hand, or else a piece of armour. Each item gets AD&D's
saving throw against acid by its material: wood 8, bone 11, stone and obsidian 5, metal 13, leather 10,
cloth 12, less its plus and 1 more for a magical power; any item uses the game's own number where that's
easier, so no item is worse off (leather armour goes from 0% to 55%). At most one piece of armour is lost
to a hit. The dice log shows every check. *Without the mod:* armour without a magical power is destroyed
outright, plus or no plus, and the Babau's touch can destroy armour and weapons too (with the mod it
[poisons instead](MAGIC.md#the-monsters-as-the-manual-describes-them)).

### New items

The mod adds items the game never had, or never placed. Here is what each
is. To find them, see [Items](ITEMS.md), which has spoilers. [Magic weapons by class](#magic-weapons-by-class) has a table of who can wield which. *In Wake of the Ravager:* the mod's weapons, its lights and some
of its armour and magic clothes are in the shops and on the people, and the game's own bracers are Bracers of Defense ([the mod's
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
| Judge's Collar | a broad gold collar, worn on the neck: no magic, but worth 18,000 ceramic pieces |
| Golem's Heart | the heart of an obsidian golem: no magic of its own, but the right smith makes a weapon of it |

New characters with weapon specialization start with a plain weapon of their
chosen type, often one of these.

**Magic weapons** ([magic weapons by class](#magic-weapons-by-class) says who can wield them):

| Item | What it is |
|---|---|
| Moonlight | obsidian long sword, +2 by day and +4 with a second damage die at night (18:00 to 06:00); in its owner's hand it shines as an Eternal Light Coin does |
| Stoneheart | obsidian mace +4 |
| Smoking Mirror | obsidian dagger +3 whose hit can frighten: it casts Cause Fear |
| Last Word | quarterstaff +3 whose hit can curse: it casts Bestow Curse |
| Maca | club +2, edged with obsidian blades |
| Greenbright | metal short sword +2 |
| Searing Blade | obsidian short sword +2 whose blade burns what it hits: 2d6 fire damage, a save for half; in a hand it gives a torch's light |
| Shadowseeker | metal short sword +1 (+2 once [Elliam](PEOPLE.md#uses-for-leftover-items) has worked on it): its wielder sees the invisible |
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
| Gutterknot | club +1 (the game has no magic club of its own) |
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
| Cloak of Protection +2, Ring of Protection +2 | +2 AC and +2 on every save |
| Cloak of Arachnida | Free Action while worn, and 4 better on saves against paralysis, poison and death magic |
| Ular's Collar | DEX +3 while worn |
| Bracers of Defense (five pairs: AC 8, sold by Celgor, and 6, 5, 4 and 2) | their AC with no armour worn; a preserver casts in them |
| Ashen Robe | worn on the chest by preservers, psionicists and druids, not armour: AC 1 better with no armour, +1 on saves against spells |
| Veiled Robe, a robe of the Veiled Alliance | the same, AC 2 better, +1 on every save, and a wizard spell slot more at each of spell levels 1 to 3 you can cast |
| Wyrm Silk Robe | the same, AC 2 better, +1 on every save, Resist Fire, and for a druid one change of [shape](#shapeshift) more a day |
| Inixhide | leather chest armour +1 |
| Moonscale Chest, Arms and Legs | bone scale armour +1: the chest 3 points of AC better, the arms and legs 2 each |
| Jaguar Helm | a bone helm +2: 3 points of AC better, and Blur on its wearer while worn |
| Gutterward | a wooden shield +1: AC 2 better in a hand |
| Ironbulwark | a metal shield +3, the game's only metal shield: AC 4 better in a hand |
| Braxat Shield | a shield of shell, +2: AC 3 better in a hand, and Protection from Normal Missiles while worn |
| Warden's Chest, Arms, Legs and Helm (in Wake of the Ravager) | plate armour +1 in four pieces: the chest 4 points of AC better, the arms and legs 3 each, the helm 2 (a helm's AC 1, +1): 12 better as a set, so AC 10 becomes −2 before DEX; the chest gives Resist Fire, the helm Cloak of Bravery, while worn |
| Chitinward, Chitinward Arms and Legs | armour only a thri-kreen can wear, of no material and not armour to the class rules: each piece 1 point of AC better, as leather's, so a thri-kreen's AC 5 becomes 2; Wake of the Ravager has a greater set, +1 (AC 5 to −1), its chest giving Free Action |
| Arrowbane | a circlet: Protection from Normal Missiles while worn; not armour |
| Girdle of Back Defense | a belt: no enemy gets the bonuses for attacking its wearer from behind, and no backstab |
| Golden Girdle of Urnst | a belt: AC 3 better against long and short swords |
| Amulet of Magic Resistance | 15% magic resistance, added to any the wearer has |
| Kalkin's Necklace | 75% magic resistance against charms, holds, fear and other spells on the mind, while worn |
| Eternal Light Coin (two), Lantern of Continual Light | [a light](ITEMS.md#carried-lights) that never runs out: the coin is worn on the neck, the lantern below the waist |
| Lantern of Continual Darkness | [magical darkness](#magical-darkness) around its wearer, day and night |
| Sunking Crown | a crown: Protection from Evil while worn; not armour |
| Cloak of Displacement | the first attack on its wearer in a fight misses, whatever its roll; then AC 2 better, and +2 on every save |
| Cloak of Elvenkind, Boots of Elvenkind | help a thief or ranger [hide and move silently](#hiding-in-shadows); thieves and rangers only |
| Boots of Speed | in a fight, double movement and AC 2 better while the wearer can move (not Stuck, Paralyzed or Slowed); anyone may wear them |
| Tome of Understanding | read from the inventory as a scroll, by anyone: +1 WIS for good (at most 25) |
| Manual of Quickness in Action | read the same way: +1 DEX for good (at most 25) |
| Ring of Fire Resistance | Resist Fire while worn: +3 on saves against fire spells, half damage from them |
| Celgor's six scrolls | Shield, Burning Hands, Blur, Cat's Grace (with the new spells on), Lightning Bolt and Haste, sold by Celgor in the slave pens: spells the game has no scroll of |
| Defilers' scrolls | a scroll of any preserver spell (the game's 69, and the new ones with the new spells on), carried by a defiler 1 time in 20 and found on its body; the arena's defiler in the champions' bout always has one, of Fogbolt, Spook or Reflected Image (of the game's own spells with the new spells off) |
| Chill, Shocking and Vampiric Arrows | made only by a [Spellarcher](CHARACTERS.md#multiclass-kits) from its own spells, one a slot; they last until shot, and only a Spellarcher carries them (their item box's INFO lists the SPELLARCHERS:) |
| Fine Bow | a Spellarcher's own bow from the start: +1 to hit, not magic |

The game's own Grey's Scale arm and leg armour is +2 with the mod, AC 3 each
(scale's 1, +2), as the cluebook names it; without the mod it is AC 2 and shows no plus.

![Gerakis's pack with the bone scale set: the chest, arm and leg pieces, and the Bone Helm under the pointer with its name, beside his half-giant gladiator's painting](docs/bonescale.png)

## Worth knowing

- **Searching in Shattered Lands.** You can find six things in junk piles and six in haystacks across the game.
  Wardrobes allow six searches in total, even if you find nothing. Watch out for bites and falling pots.

- **Cure poison before resting or travelling far.** A character still Poisoned when time passes
  out of a fight dies (with Resting as in AD&D, a priest's Neutralize Poison left
  unspent is cast at the rest: [resting](MAGIC.md#resting)).
- **Area spells catch the caster and the party.** Aim fireballs and clouds
  away from your own.
- **Act before you are hit if you mean to cast** ([why](#initiative)).
- **Watch the quiver.** After a party archer's shot the arrows left float over it ("Arrows: 17
  left", "Out of arrows"); one that runs dry in the middle of its shots keeps its turn, to walk,
  fight hand to hand or end it ([names over figures](PLAYING-WITH-THE-MOD.md#names-over-figures)).
- **Someone Out Cold or Paralyzed takes the most a spell's dice can do,** with no save.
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
- **Fight at night by a light.** Under the open sky, an attack on a foe in the dark is 1 worse. From
  midnight to 03:00 it is 3 worse, and you can't shoot or throw at that foe. Dwarves, elves and half-elves
  see in the dark, and anyone can see a foe who stands in a light ([hitting](#hitting)).
- **Spell damage stops growing at caster level 10.**
- A hidden thief or ranger stays hidden while [waiting](#how-to-end-a-turn).
- **Ready a missile weapon and a melee weapon:** the game uses whichever fits
  the target's distance.
- **The look pointer pauses the game.** While it is up, no time passes: no one
  moves, and no one comes calling. Switch back to the walk arrow to let time run.
- **The people you fight wear their armour from the start.** Without the mod
  they put it on only when they first acted in a fight, so an opening blow or
  a backstab before then met AC 10; now it meets their armour.

## Common questions

| Question | Answer |
|---|---|
| Why can't my thief hide? | Most often an enemy stands beside them, or the roll failed: daylight halves the chance ([all the reasons](#hiding-in-shadows)). |
| Why did my spell fail? | A caster hit earlier in the round loses the spell ([initiative](#initiative)), and armour, a helm among it, stops a preserver's ([how spells work](MAGIC.md#how-spells-work)). |
| How do I memorize spells? | You don't: a known spell can be cast while a slot of its level is left, and a rest fills the slots ([spell slots](MAGIC.md#spell-slots)). |
| How do I get PSP back? | Rest ([resting](MAGIC.md#resting)); a little comes back as time passes ([psionics](#psionics)). |
| Which party should I start with? | One that covers the jobs: two who fight in front (a fighter, gladiator or ranger), a cleric or druid to heal, a preserver for damage, and a thief for locks and traps, alone or as one of a character's classes. A druid or a Healer matters most: no other priest cures poison or raises the dead. |
| What level do characters start at? | 3rd, or 2nd in each class of a multiclass character ([making a party](CHARACTERS.md#making-a-party)). |
| How do I reroll? | Click the die again ([ability scores](CHARACTERS.md#ability-scores)). |
| The fights are too hard, or too easy. | Change the game's [difficulty](#difficulty). |
| How do I run away? | There is no command for it, but a fight can be [left](#leaving-a-fight). |
| How do I bring back someone who died? | [Raise Dead](#falling-dying-and-raising-the-dead). |
| Do the dead share the XP? | No, and their share is lost ([experience and levels](CHARACTERS.md#experience-and-levels)). |
| Can the party split up? | No, it walks together. In a fight each moves alone. |
| Somebody stands on the item I want. How do I pick it up? | Hold **Alt** and click the item's name with the look pointer ([showing what can be used](PLAYING-WITH-THE-MOD.md#showing-what-can-be-used-alt)). |
| How do I find things lying about? | Hold **Alt** ([showing what can be used](PLAYING-WITH-THE-MOD.md#showing-what-can-be-used-alt)). |
| Must I walk everywhere? | No: click a place your party has been to on the [world map](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map). |
| Where are the game's menu and its keys? | **Esc** opens the menu, in a fight too, and its Keys button lists them ([the game menu](PLAYING-WITH-THE-MOD.md#the-game-menu-esc)). |
| What time of day is it? | It is on the combat log's top line ([the combat log](PLAYING-WITH-THE-MOD.md#the-combat-log-on-the-map)). |
| Which spells are on me? | The Effects screen lists them ([what the screens show](PLAYING-WITH-THE-MOD.md#what-the-screens-show)). |
| How do I quick save? | **F5** saves, **F9** loads ([saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading)). |
| How do I turn a change off? | On the Loader's [Options tab](LOADER.md#the-options-tab-at-a-glance), if it has a switch. Most rule changes have none. |
| Can I have the bug fixes alone? | No. For the original rules, start the game without the Loader. |
| Does a controller work? | Yes, on [Dark Sun Recompiled](RECOMPILED.md#the-program-and-the-mod) 0.3.0 or newer. In DOSBox both games need the mouse and keyboard. |

## Glossary

| Term | Meaning |
|---|---|
| **d20, 2d4, 1d6+1** | Dice: 2d4 is two four-sided dice added up; 1d6+1 a six-sided die plus 1. |
| **AC** | Armour class: how hard a character is to hit. Lower is better (10 is no armour; it can go below 0). |
| **THAC0** | "To hit AC 0": the d20 a character needs to hit AC 0. The roll needed against a target is THAC0 less its AC (THAC0 15 against AC 3 needs 12). Lower is better. |
| **HP** | Hit points. At 0 a character is Out Cold, at −10 dead. |
| **Difficulty** | The game's own setting for how hard foes hit and how many hit points they have ([difficulty](#difficulty)). |
| **PSP** | Psionic strength points, spent on psionic powers. |
| **XP** | Experience points, which bring new levels. |
| **Saving throw** (save) | A d20 to escape or lessen a spell or attack, needing the number of one of five kinds: **PPD** paralysis, poison and death; **RSW** rod, staff and wand; **PP** petrification and polymorph; **BW** breath weapon; **SP** spell. |
| **MR** | Magic resistance: a monster's percentage chance to shrug off a spell outright. |
| **REAC**, **DEF** | DEX's reaction adjustment (initiative, two weapons) and defensive adjustment (AC, dodging fire, cold and electricity). |
| **Prime requisite** | The score a class depends on (a fighter's STR; a ranger has three). At creation a score is raised to the class's minimum if the die gave less. |
| **Multiclass, dual class** | Two or three classes at once (any race but human); a human's change from one class to another. |
| **Kit** | A class's speciality, chosen at creation: something gained, something given up ([Kits](CHARACTERS.md#kits)). |
| **Weapon spec** | A kind of weapon a warrior trains in, whatever its material: **specialized**, **mastery** and **grand mastery** for fighters, **expertise** for rangers ([weapon specialization](CHARACTERS.md#weapon-specialization-and-attacks)). |
| **Backstab**, **from behind** | A thief's melee attack from behind, its weapon's dice multiplied; an attack from behind is +2 to hit, the target's DEX and shield not counting ([from behind](#from-behind-and-backstabs)). |
| **Caster level** | The level a spell is cast at, which sets its damage and duration. |
| **Spell slot** | One spell of a level that can be cast before resting. |
| **Sphere**, **discipline** | A cleric's element (air, earth, fire, water), which sets its spells and weapons; a psionicist's field of powers. |
| **Preserver**, **defiler** | Wizards who draw magic from the land: preservers without harming it (the class you play), defilers by killing it. |
| **Under the open sky** | An outdoor map, or open ground outside a city's buildings. |
| **Ceramic pieces** | Athas's money. |
| **The Loader** | The window that starts the game with the mod and shows the dice log and the party. |
