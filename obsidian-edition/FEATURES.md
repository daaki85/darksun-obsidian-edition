

# Features and rules

*Part of Obsidian Edition's documentation, from the [README](README.md). This page is the catalogue:
each change in a few lines. The [player's guide](PLAYER-GUIDE.md), [Characters](CHARACTERS.md),
[Magic](MAGIC.md) and [Playing with the mod](PLAYING-WITH-THE-MOD.md) hold the rules in full.*

Everything the mod changes and adds in Shattered Lands and Wake of the Ravager, in the order of the
Loader's **Options** tab:

- first comes What runs the game, told with [the engine](#the-engine-gogs-dosbox-or-dosbox-x);
- **In the game** is the tab's In fights section, and **Rule changes** and **More character customization** are
  its Rules and characters;
- then come New content, the DOSBox section (game speed, picture and music), Dark Sun Recompiled,
  Wake of the Ravager and Saves;
- the tab's On the map section has two switches, told beside game speed: Steady pace in its entry, Day and night after
  it, with travel, the world map and the calendar;
- last comes what is **always on**, with the game's bugs the mod mends.

The Loader's own window (the dice log, the journal and its quests, the character cards, reports) has [a page of
its own](LOADER.md).

How to read an entry:

- it names its switch by the first words of its label on the tab, or says **Always on**;
- "Rules:" or "More:" links to the player's pages that tell it in full;
- "How it works:" links to the developer pages on GitHub, for how it is made;
- it ends **Both games**, **Shattered Lands only** or **Wake of the Ravager only**. What differs in
  [Wake of the Ravager](RAVAGER.md), entry by entry, is in [one
  table](RAVAGER.md#every-feature-in-the-sequel).

**Every game switch is on by default** but Dark Sun Recompiled's Show FPS and Full log (the Loader's own **For
developers** box starts off, and **Restore defaults** leaves it); untick one and the game's own way
is back from then on, but what a saved game already has (people met, items given) stays in it. Each
one's label, default, choices and when it takes effect are in the Loader's page's [Options tab at a
glance](LOADER.md#the-options-tab-at-a-glance). The switches count in games started from the Loader or
its `.bat` files (**Play Shattered Lands (no Loader window)** uses the Options as last set). What is always on
can't be turned off, even by an older settings file that has it unticked.

## Contents

- [In the game](#in-the-game)
- [Rule changes](#rule-changes): [rules the game got wrong](#rules-the-game-got-wrong),
  [characters](#characters), [weapons and armour](#weapons-and-armour), [magic](#magic)
- [More character customization](#more-character-customization)
- [New content](#new-content): the new spells, people and items, the area editor, [the Grey Isles](#the-grey-isles) and
  [the City of Draj](#the-city-of-draj)
- [The engine: GOG's DOSBox or DOSBox-X](#the-engine-gogs-dosbox-or-dosbox-x)
- [Game speed](#game-speed)
- [Day and night](#day-and-night), [travel time and waiting](#travel-time-and-waiting), [travel by the world map](#travel-by-the-world-map), [the Merchants' Calendar](#the-merchants-calendar)
- [Picture and music](#picture-and-music)
- [Dark Sun Recompiled](#dark-sun-recompiled)
- [Wake of the Ravager](#wake-of-the-ravager)
- [Saves](#saves)
- Always on: [Expanded features](#expanded-features), [Graphics](#graphics),
  [Controls](#controls)
- [Always on](#always-on), and [the game's bugs, fixed](#the-games-bugs-fixed)

## In the game

The Options tab's **In fights** section: the combat log (always on, with its level), the red ring
(under [choosing an enemy](#choosing-an-enemy-tab-enter-and-the-rings)) and the switches below. All take
effect at once. Its **On the map** section is [day and night](#day-and-night) and [steady
pace](#game-speed). More the game's screens show, with no switch: [always on](#always-on).

### The combat log in the game

The [dice log](DICE-LOG.md)'s lines in a panel over the map; **L** hides and shows it. **Always on**;
its level (*at the least*, *in short*, *in detail*) is the tab's choice. More: [the combat log on the
map](PLAYING-WITH-THE-MOD.md#the-combat-log-on-the-map). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-combat-log-in-the-game). **Both games.**

### What hurts a monster (the Look box)

Look at a monster in a fight for its hit points, AC, THAC0, alignment, magic resistance and
defences. **Switch:** *What hurts a monster (the Look box)*. More: [looking at a
monster](PLAYING-WITH-THE-MOD.md#looking-at-a-monster). Rules: [monsters](PLAYER-GUIDE.md#monsters),
[monsters' defences](HOW-THE-GAME-WORKS.md#monsters-defences). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#what-hurts-a-monster-the-look-box). **Both games.**

### Names over figures

A spell's name over its caster, "Miss" over whoever an attack missed, a used charge over its owner
and the arrows left over a party archer. **Switch:** *Names over figures*. More: [names over
figures](PLAYING-WITH-THE-MOD.md#names-over-figures). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#names-over-figures). **Both games.**

### The chance to hit before the swing

What the d20 must show to hit an enemy, and the chance, before the swing: for one chosen with Tab, in
the dice log and the combat log's header, and over one under the pointer. **Switches:** *The chance to
hit* and *The chance to hit under the pointer*; *Attacks of opportunity before a walk* shows, over the member whose
turn it is, the [attacks of opportunity](#attacks-of-opportunity) a walk to the square under the walk arrow draws. Rules: [the chance shown before the
swing](PLAYER-GUIDE.md#the-chance-shown-before-the-swing). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-chance-to-hit-before-the-swing). **Both games.**

### Squares in reach

In a fight, **R** puts a small cross on each square the party member whose turn it is can still walk
to, a red one where the walk draws [attacks of opportunity](#attacks-of-opportunity), and R again hides them.
No switch: nothing shows until R is pressed. Rules: [moving in a fight](PLAYER-GUIDE.md#moving-in-a-fight),
[the game's](HOW-THE-GAME-WORKS.md#moving-in-a-fight). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#squares-in-reach). **Both games.**

### F10 takes a whole move back

The game's **F10** puts a member back where its turn began; now it can walk again after its last step
too. A held or stuck member stays put (always on). **Switch:** *F10 takes a whole move back*. Rules:
[moving in a fight](PLAYER-GUIDE.md#moving-in-a-fight). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#f10-takes-a-whole-move-back). **Both games.**

### Showing what can be used: Alt

Hold **Alt** on the map, out of a fight: a gold ring under everything a click does something with,
and the names of the four nearest the pointer. A click on a name is a click on its thing, so an item
somebody stands in front of can still be picked up. No switch: nothing shows until Alt is held. More:
[Alt](PLAYING-WITH-THE-MOD.md#showing-what-can-be-used-alt). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#showing-what-can-be-used-alt). **Both games.**

## Rule changes

The game's rules brought closer to AD&D's, in three groups: [characters](#characters), [weapons and
armour](#weapons-and-armour) and [magic](#magic). **Most are always on**, with no switch; four have
one in the Options tab's **Rules and characters** section: [hit dice](#hit-dice-the-better-of-two),
[half-giants' two-handed weapons](#half-giants-two-handed-weapons), [helms give AC
1](#helms-give-ac-1) and [the enemies' strongest spells](#the-enemies-strongest-spells). Untick one and the game's own
rule is back at once. (The section has three more switches: kits and fuller starting gear, under [More character
customization](#more-character-customization), and [travel time](#travel-time-and-waiting).) [How the game
works](HOW-THE-GAME-WORKS.md) has what the game does without them, and the player's guide the rules
with them.

Most put right a rule the game gets wrong ([below](#rules-the-game-got-wrong)). The rest bring in
more of AD&D, or are the mod's own choices: helms' AC, attacks of opportunity, resting, the XP level cap, hit dice, creation scores, half-giants'
weapons, elves' weapons, creature size, weapon traits (cahulaks, the gythka, stinkpots, polearm reach), rings and cloaks of
protection, and ages.

### Rules the game got wrong

**Corrects the game:** each of these rule changes puts right a rule the game gets wrong (it departs
from its own manual, from itself or from the Player's Handbook), and is one of [the game's
bugs](GAME-BUGS.md) that the mod mends. All are always on now, with no switch.

| Rule | The game | Entry |
|---|---|---|
| Saves against spells | Petrification or polymorph for almost every spell | [Spells saved against with the spell save](#spells-saved-against-with-the-spell-save) |
| Fire, cold and electricity | The save's d20 doubled (70% to save a Fireball where 35% is due), which the manual and AD&D don't have | [Fire, cold and electricity: DEX instead of a doubled d20](#fire-cold-and-electricity-dex-instead-of-a-doubled-d20) |
| Spells, psionics and monsters | Saves, times, damage and effects that part from its own manual (pp. 30-86: the bestiary, spells and psionics) | [As the manual describes them](#spells-and-psionics-as-the-manual-describes-them) |
| Turn Undead | A d20 against a number of its own, a row too easy for undead of 2 and 3 HD (hit dice) and a row too hard for 5 HD; a success destroys, there is no fleeing, and a priest may try the same undead as often as they like | [As the manual describes them](#spells-and-psionics-as-the-manual-describes-them) (it goes with the spells) |
| Missile and touch spells | Every one lands, every time | [Spells roll to hit](#spells-roll-to-hit) |
| Enlarge | Grows the whole hit, STR's bonus and magic's too, rounded down | [Enlarge](#enlarge-multiplies-the-weapons-dice-only) |
| A ranger's spells | Spell levels by its level less 7, but duration and damage by its whole level | [Rangers' casting level](#rangers-casting-level) |
| Preservers' spells | Any spell learnt from any scroll, every spell known | [Preservers' INT](#preservers-int) |
| Dual-classing | From 2nd level, one prime requisite a class | [Dual-classing](#dual-classing-as-the-manual-has-it) |
| Class restrictions | The game's item lists, one class allowing an item enough | [Class restrictions](#class-restrictions) |
| Multiclass hit points | CON's bonus once a level | [Multiclass hit points](#multiclass-hit-points) |
| Class tables | Priests' THAC0 a level early, short spell slots, a little too little XP for 2nd level, saves that stop improving | [AD&D's class tables](#adds-class-tables) |
| CON 20 and up; dwarves' and halflings' saves | A hit point back every 5 minutes at any CON; a dwarf's or halfling's CON bonus on every save of a warrior's, and again on any paralysis/poison/death save | [CON as in AD&D](#con-as-in-add) |
| Two weapons | No penalty (a small bonus at DEX 5 or less), the full rate in each hand | [Two weapons](#two-weapons) |
| Warriors' attacks | 3/2 with any weapon | [Weapon specialization](#weapon-specialization) |
| Held and Out Cold targets | A roll to hit as ever, and double damage | [Held targets](#held-targets) |
| Acid on armour | The item destroyed outright | [Items saving against acid](#items-saving-against-acid) |
| Thief skills and backstabs | Skills too high (a 3rd-level elf with move silently 66); a backstab multiplied STR's bonus too | [Thieves as in AD&D](#thief-skills-from-adds-table) |

Two more of the game's bugs are mended for good too: Cilla's figure (the game gives the elf the
half-elf woman's; see [Elves and half-elves](#elves-and-half-elves)), and a click on a spell's icon
on the Effects screen ending it ([Spells on the Effects screen](#spells-on-the-effects-screen)). **Both games.**

### Characters

#### Class restrictions

On top of the game's own item lists, each class's limits on armour, shields and weapons hold for
every class a character has, the strictest winning: a multiclass preserver casts no spells in armour,
a multiclass thief has no thief skills or backstab in armour heavier than light.

**Always on** (no switch). Rules: [what each class may use](CHARACTERS.md#what-each-class-may-use),
the kits' own limits in [Kits](KITS.md). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#class-restrictions). **Both games.**

#### Multiclass hit points

A character of several classes gets CON's bonus on every hit die, into a total shared between its
classes, as AD&D has it; the game gave it once a level.

**Always on** (no switch). Rules: [hit points](CHARACTERS.md#hit-points). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#multiclass-hit-points). **Both games.**

#### Hit dice: the better of two

Every character's hit die is rolled twice and the better kept, at creation and at every level.

**Switch:** *Hit dice: the better of two, each die rolled twice at creation and at every level
(every character)*. Rules: [hit points](CHARACTERS.md#hit-points). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#hit-dice-the-better-of-two). **Both games.**

#### Scores and hit points as rolled

On the creation screen the six scores add up to no more than the die gave (**SUM** under CHR,
`SUM:99/101`), and the hit points are as rolled. The game let a click raise any score to its most.

**Always on** (no switch). Rules: [ability scores](CHARACTERS.md#ability-scores). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#scores-and-hit-points-as-rolled). **Both games.**

#### AD&D's class tables

AD&D's tables where the game's differ: the XP for each level, priests' THAC0, priests' and
preservers' spell slots, and the saving throws, which the game stopped improving (a warrior held at
11/11/11/13/11 from 10th level) and gave a psionicist as a thief's.

**Always on** (no switch). Rules: [experience and levels](CHARACTERS.md#experience-and-levels),
[THAC0 by level](CHARACTERS.md#thac0-by-level), [saving throws](PLAYER-GUIDE.md#saving-throws),
[spell slots](MAGIC.md#spell-slots). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#adds-class-tables). **Both games.**

#### CON as in AD&D

CON 20 or more gives hit points back over time, at the Player's Handbook's rate (the game gave one
every 5 minutes). A dwarf or halfling of any class gets Dark Sun's racial bonus by CON on saves against
rods, staves and wands, wizard spells and poison, in place of CON's own adjustment (the game gave its
bonus to the wrong characters and saves).

**Always on** (no switch). Rules: [hit points](CHARACTERS.md#hit-points), [saving
throws](PLAYER-GUIDE.md#saving-throws). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#con-as-in-add). **Both games.**

#### Ages and magical aging

Each party member has an age from the Dark Sun rules' tables and a birthday on the Merchants' Calendar
(Athas's year of 375 days), and grows a year older on it; middle, old and venerable age change the
scores, the hair greys, and old age kills. **Haste** ages a year, after a system shock roll. The age
shows on the creation screen, the inventory panel and the Characters tab; the birthday and the year the
character was born on Recompiled's wide inventory and in the Characters tab. The
game keeps no ages.

**Always on** (no switch). Rules: [ages](CHARACTERS.md#ages) (the tables). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#ages-and-magical-aging). **Both games.**

#### Dual-classing as the manual has it

**DUAL** comes at **3rd level**, as the manual says (pp. 12 and 22-26), and **every** prime requisite counts
(15 for the old class, 17 for the new). The game offered it from 2nd level and checked one score.

**Always on** (no switch). Rules: [more than one class](CHARACTERS.md#more-than-one-class),
[prime requisites](CHARACTERS.md#ability-scores). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#dual-classing-as-the-manual-has-it). **Both games.**

#### Level cap by XP

Shattered Lands stops every class at 9th level, Wake of the Ravager at 15th. With the rule a class goes
up while its next level needs no more than the cap, shared between a character's classes: **749,999 XP**
in Shattered Lands, **5,625,000** and 30th level at most in [the
sequel](CHARACTERS.md#in-wake-of-the-ravager). XP stops at the cap.

**Always on** (no switch). Rules: [experience and levels](CHARACTERS.md#experience-and-levels),
[XP stops at the cap](CHARACTERS.md#xp-stops-at-the-cap). How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#level-cap-by-xp). **Both games.**

### Weapons and armour

#### Two weapons

A character with a melee weapon in each hand attacks at −2 and −4, DEX's reaction adjustment added,
and the off hand attacks once a round; the main hand swings first. The game had no penalty.

**Always on** (no switch). Rules: [two weapons](PLAYER-GUIDE.md#two-weapons); the game's, [the
game's two weapons](HOW-THE-GAME-WORKS.md#the-games-two-weapons). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#two-weapons). **Both games.**

#### Half-giants' two-handed weapons

A half-giant holds a two-handed weapon in one hand, with a shield or a light weapon in the other.

**Switch:** *Half-giants' two-handed weapons: a half-giant wields one in one hand, a shield or a
light weapon in the other*. Rules: [races](CHARACTERS.md#races), [equipment](PLAYER-GUIDE.md#equipment).
How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#half-giants-two-handed-weapons). **Both games.**

#### Elves' weapons

An elf is 1 better to hit with a bow, a long sword or a short sword, as AD&D gives the race. A
halfling's +1 with a sling or a staff sling is the game's own rule, mended: [the game's
bugs](GAME-BUGS.md#sides-and-blows).

**Always on** (no switch). Rules: [races](CHARACTERS.md#races), [hitting](PLAYER-GUIDE.md#hitting). **Both games.**

#### Weapon traits

Weapons get what AD&D's books give them and the game doesn't: the cahulaks' tangle, the gythka's
piercing attack, the staff sling's stinkpots, the polearm's reach; and Wake of the Ravager's
lotulis, double spear and trikal what the sequel's weapons guide gives them.

**Always on** (no switch).

##### Cahulaks

Two heads on a rope: one attack more a round with the off head, under the two-weapon penalties, and
a hit that does damage **tangles** a man-sized or smaller foe that fails its save: it loses its next
turn. Rules: [cahulaks](PLAYER-GUIDE.md#cahulaks). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#cahulaks). **Both games.**

##### Gythka

The first gythka swing of each round is a piercing attack, −4 to hit; a hit that does damage leaves
the foe's AC 1 worse till the fight ends. Rules: [the gythka](PLAYER-GUIDE.md#gythka). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#the-gythkas-piercing-attack). **Both games.**

##### Lotulis and double spear

Two-headed: a specialist turns the round's last swing on a second foe beside it. Rules:
[two-headed weapons and the trikal](PLAYER-GUIDE.md#lotulis-double-spear-and-trikal). **Both games.**

##### Trikal

A specialist's hit that does damage **trips** a man-sized or smaller foe that fails its save, and
the trikal reaches two squares as a [polearm](#polearm-reach) does. Rules: [two-headed weapons and the
trikal](PLAYER-GUIDE.md#lotulis-double-spear-and-trikal). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#lotulis-double-spear-and-trikal). **Both games.**

##### Staff sling stinkpots

The staff sling throws pots of burning sulphur: 1d3, and a target hit saves against poison or is
**Nauseated**, −2 to hit for 1d3+1 rounds. Rules: [stinkpots](PLAYER-GUIDE.md#stinkpots), [grand
mastery's damage](WEAPON-SPECS.md#grand-masterys-damage). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#staff-sling-stinkpots). **Both games.**

##### Polearm reach

A polearm held with no other weapon strikes at two squares as well as one, over a creature in
between, for the party and its foes alike. Rules: [polearm reach](PLAYER-GUIDE.md#polearm-reach).
How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#polearm-reach). **Both games.**

#### Creature size

Each creature has the size [the creatures' table](CREATURES.md) lists. A **large** target takes
AD&D's dice against large creatures (a long sword 1d12 for 1d8), and Hold Person and the Charm Person
spells don't take on it. A weapon's item box shows both dice (`1D8-1/1D12-1`). The pick does the
footman's pick's 1d6+1.

![A Bone Long Sword's item box: "Bone", "Long Sword", "1D8-1/1D12-1", "Hit -1"](docs/large-dice.png)

**Always on** (no switch). Rules: [equipment](PLAYER-GUIDE.md#equipment) (every weapon's dice),
[size](PLAYER-GUIDE.md#size). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#creature-size) (and where the dice come from). **Both games.**

#### Held targets

A Paralyzed or Out Cold creature is hit automatically by every blow, for normal damage, as the
Player's Handbook has it, both ways; the game rolled as ever and doubled the damage ([helpless targets
take double](HOW-THE-GAME-WORKS.md#helpless-targets-take-double)).

**Always on** (no switch). Rules: [hitting](PLAYER-GUIDE.md#hitting). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#held-targets). **Both games.**

#### Attacks of opportunity

An enemy beside a creature gets a free blow at it when it walks out of the enemy's reach, shoots
beside it, or attacks bare-handed (*Player's Option: Combat & Tactics*), for the party and its foes
alike. Casting is safe. The [squares in reach](#squares-in-reach) show where a walk draws blows. GUARD works as in
the game, beside the rule: a member on Guard strikes the first enemy that steps up to it.

**Always on** (no switch; the count a walk would draw, shown over the member before the click, has one:
*Attacks of opportunity before a walk*). Rules: [moving in a fight](PLAYER-GUIDE.md#moving-in-a-fight). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#attacks-of-opportunity). **Both games.**

#### Rings and cloaks of protection

The mod's rings and cloak of protection ([new items](#new-items)) follow AD&D's rules: two rings
don't add up, a ring gives no AC with magical armour, and a cloak does nothing with magical or metal
armour or a shield.

**Always on** (no switch). Rules: [protection](PLAYER-GUIDE.md#protection). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#rings-and-cloaks-of-protection). **Both games.**

#### Helms give AC 1

The game's helms count as armour but give AC 0; with the rule every helm gives 1.

**Switch:** *Helms give AC 1 (the game's helms give none)*. Rules: [armour](PLAYER-GUIDE.md#armour),
the helms in [Items](ITEMS.md#head). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#helms-give-ac-1). **Both games.**

#### Items saving against acid

In the game acid destroys most armour outright. Now each item gets a saving throw by its material, less
its plus, or the game's number where that's easier. In Wake of the Ravager this covers Crystal Brittle.

**Always on** (no switch). Rules: [acid](PLAYER-GUIDE.md#acid); every item's chance, [items against
acid](ITEMS.md#items-against-acid). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#items-saving-against-acid). **Both games.**

#### Wyverns in flight

Shattered Lands' wyverns moved 6, their pace on the ground. Now they move **24**, as they fly (*Monstrous Manual*,
PDF p. 369), so they can reach any member in the first round. Their sting's poison is as before: a failed saving throw
kills. It goes for Cedrilte's wyverns, the Lower Castle's and
the Curse Ruins', and in a game already begun.

**Always on** (no switch). Rules: [saving throws](PLAYER-GUIDE.md#saving-throws). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#the-monsters). **Shattered Lands**: Wake of the Ravager has none.

### Magic

#### Rangers' casting level

A ranger's spells last and do damage as cast at its level less 7, as the spell levels it may cast
already count it; the game took the whole ranger level.

**Always on** (no switch). Rules: [how spells work](MAGIC.md#how-spells-work). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#rangers-casting-level). **Both games.**

#### Preservers' INT

AD&D's table for INT holds: a chance to learn each spell from a scroll (a failed roll uses it up)
and a most of each spell level known. The game let a preserver learn any spell, and know them all.

**Always on** (no switch). Rules: [learning preserver spells](MAGIC.md#learning-preserver-spells).
How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#preservers-int). **Both games.**

#### Spells saved against with the spell save

Almost every spell is saved against with the spell save, where the game used
petrification/polymorph; poisons, death spells and psionic attacks keep paralysis/poison/death.

**Always on** (no switch). Rules: [saving throws](PLAYER-GUIDE.md#saving-throws). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#spells-saved-against-with-the-spell-save). **Both games.**

#### Fire, cold and electricity: DEX instead of a doubled d20

The game doubles the save's d20 against these spells, so most creatures shrug off a Fireball; with
the mod DEX's defensive adjustment is added instead, as AD&D does for what can be dodged.

**Always on** (no switch). Rules: [saving throws](PLAYER-GUIDE.md#saving-throws) (the table). How it
works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#fire-cold-and-electricity-dex-instead-of-a-doubled-d20). **Both games.**

#### Enlarge multiplies the weapon's dice only

Only the weapon's dice grow, 10% a caster level, rounded up, and STR and the rest are added after,
as the Player's Handbook has it; the game multiplied the whole hit.

**Always on** (no switch). Rules: [how spells work](MAGIC.md#how-spells-work). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#enlarge-multiplies-the-weapons-dice-only). **Both games.**

#### Spells and psionics as the manual describes them

Twenty-four spells and two psionic powers are set as the manual has them, a priest's **Turn Undead**
goes by AD&D's turning table, a classless monster saves by its hit dice, and seven monsters get the
powers the manual gives them.

**Always on** (no switch). Rules: [spells and psionics as the manual describes
them](MAGIC.md#spells-and-psionics-as-the-manual-describes-them) (every spell and monster it
changes, and what is left as it is), [AD&D's turning table](MAGIC.md#adds-turning-table).
How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#spells-and-psionics-as-the-manual-describes-them). **Both games.**

#### Spells roll to hit

Missile spells and touch spells on a foe roll a d20 against the target's AC as a weapon does ("as if
fired by a fighter"), and a miss does nothing; the game landed them all. Magic Missile, areas and psionic powers are left as
they are.

**Always on** (no switch). Rules: [how spells work](MAGIC.md#how-spells-work). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#spells-roll-to-hit). **Both games.**

#### The enemies' strongest spells

The games' own enemies know spells that a fault of each game kept them from ever casting. Now they cast them, and those
fights are somewhat harder. In Shattered Lands two druids get Flame Strike. In Wake of the Ravager the wizards of level 14 get Chain Lightning, the templars of level 15 Blade Barrier and Firestorm, and the Lord Warrior Chain Lightning,
Prismatic Spray, Incendiary Cloud and Meteor Swarm. [His Prismatic Spray](MAGIC.md#spell-lists) can take a member
out of the fight with one failed save. A party member under Computer Control in Wake
picks from the same spells, if it knows them.

**Switch** (at once; in Shattered Lands a caster that has already had a turn changes in its next fight): *Enemies cast their strongest spells*. Untick it for the fights as the games had them. How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#the-enemies-strongest-spells). **Both games.**

#### Resting as in AD&D

A rest no longer heals everyone in full: the priests first spend the spells they have left on the
party, the psionicists their Cell Adjustment, and then each member heals **3 hit points plus CON's
bonus**. Slots and PSP still fill.

**Always on** (no switch). Rules: [resting](MAGIC.md#resting); the game's, [how the game
rests](HOW-THE-GAME-WORKS.md#resting). How it works: [DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#resting-as-in-add). **Both games.**

## More character customization

More choices for each character. [Kits](#kits) and [fuller starting gear](#fuller-starting-gear)
have switches, in the Options tab's **Rules and characters** section; [weapon
specialization](#weapon-specialization) and [STORE and RECALL](#store-and-recall-on-the-creation-screen)
are always on. The picks every new character makes at DONE are [always on](#preservers-first-spells)
too.

### Weapon specialization

Fighters, gladiators and rangers train in chosen weapon specs, picked after DONE: with one a warrior
keeps the game's attacks a round and shoots faster, with any other weapon AD&D's plain rate.
**Always on.** Rules: [Weapon specs](WEAPON-SPECS.md). How it works:
[DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#weapon-specialization). **Both games.**

### Kits

A kit for a new character, on the creation panel's **KIT** page: three for each class, and thirteen
more, each for one race's multiclass characters (the Battle Dancer, Spellarcher, Wild Fury...), each giving
something and costing something; a human with none may take one after **DUAL**. **Switch:** *Kits*.
Rules: [Kits](KITS.md), [choosing one](KITS.md#choosing-a-kit), [changing
class](KITS.md#changing-class). How it works:
[DEVELOPMENT-KITS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-KITS.md). **Both games.**

### STORE and RECALL on the creation screen

**STORE** keeps a roll on the creation screen and **RECALL** brings it back, as in Baldur's Gate.
**Always on.** More: [on the creation screen](CHARACTERS.md#on-the-creation-screen), [ability
scores](CHARACTERS.md#ability-scores). How it works:
[DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#store-and-recall-on-the-creation-screen). **Both games.**

### Fuller starting gear

A new character also gets a weapon in hand it can use, a sling and leather armour where it may wear
it (a Battle Dancer a bow and arrows; a Stalker, Assassin or Shinobi a cloak; a thri-kreen nothing).
**Switch:** *Fuller starting gear*. Rules: [the classes](CHARACTERS.md#the-classes) (each class's
gear), [starting gear](KITS.md#starting-gear). How it works:
[DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#fuller-starting-gear). **Both games.**

### The game's own party

START GAME with no party made plays the game's own four (Gerakis, K'ratchek, Cermak and Cilla; in
the sequel [its own four](RAVAGER.md#the-sequels-own-party)), fitted to weapon specs, class restrictions, kits and fuller starting gear. **Always on** (kits and gear with
their switches). More: [the game's own party](CHARACTERS.md#the-games-own-party). How it works:
[DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#the-games-own-party). **Both games.**

## New content

*Spoilers, mild: the people and scenes are told in full, with spoilers, in [People](PEOPLE.md), and
where each item is in [Items](ITEMS.md).*

Spells, people, a quest, an arena bout and items the mod adds, in the Options tab's **New content**
section. The people, the quest, the bout and the items count from the next start, in places not yet
visited (a saved game keeps what it already has: people met, items given); the new spells and the
defilers' scrolls at once (in Wake of the Ravager the new spells from its next start).

### New wizard spells

Six wizard spells: Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image, Spook, and Friends.
**Switch:** *New spells*. Rules: [how spells work](MAGIC.md#how-spells-work) (each spell in
full, with pictures), [spell lists](MAGIC.md#spell-lists). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest). **Both games.**

### Nine high-level wizard spells (Wake of the Ravager)

Nine 8th and 9th-level wizard spells for the sequel (Lightning Storm, Sunstrike, Laeral's Invisible
Blade, Mystic Shield, Sunburst, Iron Body, Tempest, Volcanic Circle, Immunity to Undeath). **Switch:**
the same *New spells*. Rules: [spell lists](MAGIC.md#spell-lists). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest). **Wake of the Ravager only.**

### 6th-level priest spells

Ten 6th-level priest spells (Heal, Harm, Restore Youth, and each element's: Blade Barrier, Whirlwind,
Wall of Thorns, Heartseeker, Sunstroke, Fire Seeds, Water of Life), from 11th level. **Switch:** the
same *New spells* (Wake of the Ravager's own Sunstroke keeps [its fix](GAME-BUGS.md#the-sequels-own-bugs) with the box
unticked). Rules: [spell lists](MAGIC.md#spell-lists) (with pictures), [how spells
work](MAGIC.md#how-spells-work), [ages](CHARACTERS.md#ages) (Restore Youth). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest). **Both games.**

### Celgor

As a new game starts, the party watches a defiler fight a rampager. He is now a fairer match for it,
with a figure and face of his own, and if he wins, he sells scrolls in the slave pens. **Switch:**
*Celgor*. The story: [People: Celgor](PEOPLE.md#celgor) (spoilers).
How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show). **Shattered Lands only.**

### Semyon

Two prisoners are tied up in the arena, and Semyon is the one who can be saved. Once freed, he has a pen of his own in the
slave pens, and a party that breaks out with Scar takes him along. **Switch:** *Semyon*. The story: [People:
Semyon](PEOPLE.md#semyon), [what Dinos and the Trustee say](PEOPLE.md#what-dinos-and-the-trustee-say-about-them)
(spoilers). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#semyon). **Shattered Lands only.**

### The cooked vulture

Dinos cooks the arena's vulture for the party: 100 XP each and a full rest. **Switch:** *The cooked
vulture*. The scene: [People: the cooked vulture](PEOPLE.md#the-cooked-vulture) (spoilers). How it
works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#the-cooked-vulture). **Shattered Lands only.**

### Defilers' scrolls

A defiler in a fight carries a scroll of a random preserver spell one time in 20, found on its body.
**Switch:** *Defilers' scrolls*. More: [scrolls on defilers](ITEMS.md#the-mods-new-items) (which
defilers; spoilers). Rules: [learning preserver spells](MAGIC.md#learning-preserver-spells).
How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#defilers-scrolls). **Both games.**

### New items

Weapons in more materials, forty-one magic weapons, armour, rings, cloaks, bracers, robes and boots,
six of Wake of the Ravager's weapons, torches, lanterns and a glowing coin to [light the
way](ITEMS.md#carried-lights), and the [Chitinward](ITEMS.md#the-chitinward), armour only a thri-kreen can
wear, on the game's people, in its shops and chests. **Switch:**
*New items*. Rules: [new items](PLAYER-GUIDE.md#new-items) (spoiler-free), [magic weapons by
class](ITEMS.md#magic-weapons-by-class). Where each is: [Items](ITEMS.md), [the mod's new
items](ITEMS.md#the-mods-new-items), [Pehtucl's chest](ITEMS.md#pehtucls-chest) (spoilers). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#new-items). **Both games.**

### The champions' bout

With the new items: kill Scar in the arena, and once, on the party's next visit, seven champions from
a distant arena come to try the pens' new king. The bout: [People: the champions'
bout](PEOPLE.md#the-champions-bout) (spoilers). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#the-champions-bout). **Shattered Lands only.**

### New creatures in the arena

The second trip to the arena sends out a pair of silt runners beside the two muls and the two halflings. From the
sixth trip on, the arena's random fights can also bring silt runners, soldier kanks, erdlus, silt spawn, floaters
and Wall-Walkers from the Grey Isles, and from the seventeenth, giants. **Always on** (no switch). Each one's
strength: [People: the arena's new creatures](PEOPLE.md#the-arenas-new-creatures). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#our-creatures-in-the-arena). **Shattered Lands only.**

### Uses for leftover items

Four items the game sells or leaves lying about, and never asks for, have a use: the Dreaming Eye, the Sword Blank, a skull and
Degula's Tear. **Always on** (the Sword Blank's needs *New items*). Who wants each, and what comes of it: [People: uses for
leftover items](PEOPLE.md#uses-for-leftover-items) (spoilers). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#the-games-script-bugs)
("Leftover items"). **Shattered Lands only.**

### Festivals

The Merchants' Calendar's festival days (Dessalia, Assalia and Zenalia, five days each, and Highest Sun and
Lowest Sun): shops ask 10% less, and a few merchants wish the party a happy festival; in Shattered Lands'
arena the crowd throws twice the purses, and each festival of the game's first year brings two prizes,
from the arena or left in the party's hut in Teaquetzl. **Always on** (no switch). More:
[festivals](PLAYING-WITH-THE-MOD.md#festivals). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#festivals). **Both games** (the arena and the prizes:
**Shattered Lands only**).

### Make your own area

The **Area Editor** (`Area Editor.bat`) paints a new map from your own copy of the game's pictures, places
things, people and doorways, and connects it to a map in either game; the Loader builds a playable copy at the
next start. **Always on** (a tool of its own; no switch). More: [Make your own area](AREA-EDITOR.md). How it
works: [DEVELOPMENT-AREAS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-AREAS.md). **Both games.**

### The Grey Isles

SSI's dropped expansion, in four acts. A road runs east from the Elven Slavers' camp through the Far Sands
and a cliff over the silt to an old halfling tunnel. Past its lamps lie the merchants' isle, House Tsalaxa's
outpost and a ssurran village at odds with each other, and more isles beyond them. It brings new people, foes,
Journal quests, twenty of the mod's magic items, small finds in chests, crates and jars, and a hard fight that
the party can leave alone ([what it is](PEOPLE.md#the-judge-in-the-tomb), spoilers).
**Always on** (with *New items* off its finds are plainer). More: [the Grey
Isles](PLAYING-WITH-THE-MOD.md#the-grey-isles); its people, [People](PEOPLE.md#the-grey-isles-road), and its
items, [Items](ITEMS.md) (spoilers). How it works:
[DEVELOPMENT-AREAS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-AREAS.md#the-grey-isles). **Shattered Lands only.**

### The City of Draj

A last chapter, open once the game's last battle is won. The party goes back into the city it escaped from: its
market, House Tsalaxa's villa and the great pyramid. It brings four new maps, more to do in the game's own
slave pens, arena, fields, sewers and Teaquetzl, guards by day and other people by night, Journal quests, three side
stories with more than one ending each, a hard fight in the arena for whoever wants it, and new magic items, four of
them on sale in the market. Its people notice
the race and class of whoever talks to them. **Always on.**
More: [the City of Draj](PLAYING-WITH-THE-MOD.md#the-city-of-draj); its people,
[People](PEOPLE.md#the-city-of-draj), and its items, [Items](ITEMS.md) (spoilers). How it works:
[the design record](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/areas/sl/DRAJ.md). **Shattered Lands only** (its items cross into
Wake of the Ravager with the party).

## The engine: GOG's DOSBox or DOSBox-X

The game runs in [DOSBox-X](https://dosbox-x.com) (it comes with the mod on Windows; elsewhere your
own, 2025.01.01 or later) or in GOG's DOSBox 0.74; DOSBox-X gives the mod more memory, Linux without
root and music from a soundfont. **Switches** (What runs the game, from the next start): *DOSBox-X* or *DOSBox 0.74,
which comes with the game*, and **Choose the DOSBox-X program...**. More: [DOSBox-X or GOG's
DOSBox](ENGINES.md). How it works:
[DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x). **Both games.**

## Game speed

Three speeds for DOSBox (As the game ships, Faster and Fastest), and **Steady pace**, which skips a picture rather than
slow the walking party. **Switches** (from the next start): *As the game ships*, *Faster* and
*Fastest* (the default) in the DOSBox section, and *Steady pace* in On the map. More: [game speed](PLAYING-WITH-THE-MOD.md#game-speed),
[the cycles in each engine](PLAYING-WITH-THE-MOD.md#speed-presets-by-engine),
[suggested system requirements](README.md#suggested-system-requirements). How it works, with the
measurements:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#game-speed). **Both games.**

## Day and night

Outdoor colours follow the clock, rooms dim at night, and carried lights (Draj's sword Moonlight and weapons of fire
among them) and fires light the map;
the hour changes some rules too (at night undead hit better, and under the open sky every attack is
worse, 1 by moonlight and 3 by starlight, unless its attacker has infravision or its target stands in a
light; by starlight such an attacker can't shoot or throw at a creature in no light). In Shattered Lands' wilderness,
wandering foes are twice as likely at night, and the rampager comes only then. Ten of the twelve guards of
Arant's camp sleep, and in the sequel feyrs come out in Tyr's streets. Undead are harder to turn at night, and a
fire priest casts a level higher by day under the open sky. In both games elves dance, gamble
and deal after dark (the Elven Caravan, Shadow Square). **Switch:** *Day and night* (On
the map, at once; the wandering foes from the next start). More: [day and night](PLAYING-WITH-THE-MOD.md#day-and-night), [carried
lights](ITEMS.md#carried-lights). Rules: [hitting](PLAYER-GUIDE.md#hitting). How it works:
[DEVELOPMENT-GRAPHICS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights). **Both games.**

## Travel time and waiting

Going from one region to another takes hours of the game's day: 2 to 6 across Shattered Lands' desert and by the
Grey Isles' skimmer, and in Wake of the Ravager 2 between Tyr and the forest and 10 days with the caravan to the Jann.
The clock moves while the next map loads, and the combat log says how long it was. Doors, stairs, caves and cities
take no time. **Switch:** *Travel time* (Rules and characters, at once).

A fire ring asks whether to **rest for eight hours** or to **wait**: one, two or four hours, until dusk or until
dawn. A wait of eight hours or more counts as a rest; a shorter one heals nobody and brings no spell back. Always on. More: [travel and
waiting](PLAYING-WITH-THE-MOD.md#travel-and-waiting), [resting](MAGIC.md#resting). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#travel-time-and-waiting). **Both games.**

## Travel by the world map

On the game menu's **World map**, click a place the party has been to and choose **Travel**: the party goes there by the roads
it knows, the clock moves by the hours of the walk, and random foes close enough to see it stop it on the way. From open
ground only, and not in a fight or while the story holds the party. **Always on.** More: [travel by the world
map](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#travel-by-the-world-map). **Both games.**

## The Merchants' Calendar

The game's days are dated on Athas's calendar: a year of 375 days (twelve months and three festivals),
years named rather than numbered, and a birthday for each character. The date shows in the combat log's
header, the save names and the Journal; choose **Calendar** in the [game menu](#the-game-menu), or click the date in the combat log out of a
fight, to pause and see the whole year. Always on. More: [the Merchants'
Calendar](PLAYING-WITH-THE-MOD.md#the-merchants-calendar), [ages](CHARACTERS.md#ages), [festivals](#festivals). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#natural-aging). **Both games.**

## Picture and music

How DOSBox draws the picture larger (Plain, Scanlines, TV or Sharp) and where it sends the music.
**Switches** (the DOSBox section, from the next start): *Plain*, *Scanlines*, *TV* or *Sharp*; *Music
device*; and, for DOSBox-X, **Choose a soundfont file...** and **No soundfont**. More: [the
picture](ENGINES.md#the-picture), [the music device](ENGINES.md#the-music-device). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#picture-and-music). **Both games.**

## Dark Sun Recompiled

The switches only [Dark Sun Recompiled](RECOMPILED.md) reads (a separate program, still an
alpha). **Switches** (Dark Sun
Recompiled, from the next start): *Wide view*, *Smooth scrolling*, *Map zoom at the start*, *Wake of
the Ravager's map edge*, *Show FPS*, *MT-32 ROMs*, *GUS patches* and *Full log*. In its wide view the creation
board's **SPELLS**, **PSIONICS** and **WEAPONS** buttons open the game's own pick windows
before DONE ([on the creation screen](CHARACTERS.md#on-the-creation-screen)). More: [its
switches](RECOMPILED.md#its-switches-on-the-options-tab). **Both games.**

Only on Dark Sun Recompiled, beasts and people [move while they stand](RECOMPILED.md#figures-that-move-while-they-stand):
a wyvern's wings keep going, and most people breathe and look about. **A** stops it. **Both games.**

## Wake of the Ravager

The mod needs both games installed, whichever one you play ([requirements](README.md#requirements)). The
Options tab's **Wake of the Ravager** section says where the sequel was found, and
**Choose its folder...** points the Loader to it (from the next start). Its icons and pictures serve
the new priest spells and weapons. The sequel itself starts
from the Loader, with most of the mod, its saves converted, and **Take the party to Wake of the
Ravager...** carries a party across, its items, ceramic pieces and story too: [Wake of the Ravager](RAVAGER.md), [your sequel saves are
converted](RAVAGER.md#your-sequel-saves-are-converted), [taking the
party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager).

Changed in the sequel alone: [RESTART](RAVAGER.md#saves-in-the-sequel) in its save window, [story timers on
the game clock](RAVAGER.md#the-mod-in-the-sequel) with more time, [its own
party](RAVAGER.md#the-sequels-own-party) fitted to the rules, and [its
gear](RAVAGER.md#the-mods-gear-in-the-sequel): nineteen lost items and seven psionic bracelets placed, more magic weapons, the Warden's
Plate and names for its nameless magic items. **Wake of the Ravager only.**

### Shattered Lands' screens and icons in the sequel

The USE screen, the inventory, the menus and the spell and psionic icons in Shattered Lands'
pictures, taken from your Shattered Lands folder. **Switch:** *Shattered Lands' screens and icons in
Wake of the Ravager* (on, from the sequel's next start). More: [Shattered Lands' look in the
sequel](RAVAGER.md#shattered-lands-look-in-the-sequel). **Wake of the Ravager only.**

## Saves

The Options tab's **Saves** section (quick save and autosave, and the named saves), and the room the
Loader makes for more saves and characters (always on). More: [saving and
loading](PLAYING-WITH-THE-MOD.md#saving-and-loading).

### More saves

40 saves on four pages of ten, and a fifth page, **QUICK**, that fills itself. **Always on.** More:
[saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#more-saves). **Both games.**

### Quick save, quick load and autosave

On the map, **F5** saves at once, on the QUICK page. **F9** opens QUICK with the newest save there
selected, a quick save or an autosave: press **Enter** or **LOAD** to load it. The game saves by itself on coming into
another area and after a fight. **Switches** (at once): *Quick save and quick load* and *Autosave*.
More: [saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#quick-save-quick-load-and-autosave). **Both games.**

### Saves under their names

While its window is open, or a game started with no Loader window runs, the Loader copies each manual save into its **Named saves** folder under
the name you typed. When you save over a slot, the older copy is kept too, in **Earlier saves**.
**Buttons:** *Open the folder*, *Put a save in a slot...* More: [named
saves](LOADER.md#named-saves). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#more-saves)
(saves under their names). **Both games.**

### The ADD list shows the character

VIEW CHARACTER's ADD lists the saved characters by name alone. With the mod, a card beside the list
shows the one you have chosen: the inventory painting on its parchment, sex and race, classes and levels, scores, HP
and PSI. **Always on.** More: [saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-add-lists-card). **Both games.**

### More characters

The roster keeps 29 characters, where the game refuses a 20th. **Always on.** More: [saving and
loading](PLAYING-WITH-THE-MOD.md#saving-and-loading). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#more-characters). **Shattered Lands only** (the sequel's roster holds 40).

## Expanded features

New things to do in play, **always on**.

### The leader's CHA at shops

The party leader's CHA lowers what shops ask (5% at CHA 18 to 40% at 25; 10% more on a
[festival](#festivals) day, 40% the most), and shops pay **60%** of an item's price. **Always on.** Rules: [shops](PLAYING-WITH-THE-MOD.md#shops), [ability
scores](CHARACTERS.md#ability-scores). How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#the-leaders-cha-at-shops). **Both games.**

### Buying back magical items

A magical item sold goes into the merchant's pack, to be bought back. **Always on.** Rules:
[shops](PLAYING-WITH-THE-MOD.md#shops). How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#buying-back-magical-items). **Both games.**

### Shapeshift

A druid of 7th level fights as a wyvern, a mastyrial from 12th, and in Wake of the Ravager a fire drake from 17th: a green
paw on the USE screen, three changes a day, each healing some wounds. **Always on.** Rules:
[Shapeshift](PLAYER-GUIDE.md#shapeshift), [druid kits](KITS.md#druid-kits). How it works:
[DEVELOPMENT-KITS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-KITS.md#shapeshift-and-the-druid-kits). **Both games.**

### Improved thieving

Skills by the Player's Handbook's table, hiding and moving silently to backstab (rangers to attack
from behind), a cloak, boots and belt that help, and pockets to pick, all always on. Rules: [thieves'
skills and picking pockets](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets), [hiding in
shadows](PLAYER-GUIDE.md#hiding-in-shadows).

#### Thief skills from AD&D's table

A skill is AD&D's for the thief level plus the race's and DEX's adjustments, at most 95; a backstab
multiplies the weapon's dice only. **Always on.** Rules: [thieves'
skills](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets), [backstabs](PLAYER-GUIDE.md#from-behind-and-backstabs);
the game's, [thief skills](HOW-THE-GAME-WORKS.md#how-the-game-works-out-thief-skills). How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#thief-skills-from-adds-table). **Both games.**

#### Hiding in shadows to backstab

A thief with no enemy beside it hides in shadows and moves silently, for a backstab; rangers hide
too, for an attack from behind. Out of a fight the party's best sneaks past Merzol to search his hay. **Always on.** Rules: [hiding in shadows](PLAYER-GUIDE.md#hiding-in-shadows),
the kits that hide their own way in [Kits](KITS.md). How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab). **Both games.**

#### Picking pockets

A thief's **Pick Pockets** button, then a click on anyone in sight, out of a fight; the game had one
pocket to pick. A thief who fails rolls move silently to slip away unnoticed; one who fails that too talks fast ([fast-talking](PLAYER-GUIDE.md#fast-talking)) or is attacked. At night, out of the light, the thief hides in shadows
first, for +20 to the pick. **Always on.** Rules: [thieves' skills and picking
pockets](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets). How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#picking-pockets). **Both games.**

#### Reading old writing

*Spoilers.* A thief's read languages is rolled at the story's old writing that not everyone can read:
Dagolar's slime-covered book, where a cleric, druid, preserver or psionicist reads it as before, and [two
places in the sequel](RAVAGER.md#the-mod-in-the-sequel). **Always on.** Rules:
[thieves' skills](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets). How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#thief-skills-from-adds-table). **Both games.**

## Graphics

What the mod draws on the game's map, **always on**. More: [how the party
looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks). The magic items' icons and the spells on the ground are
[always on](#magic-items-icons) too.

### Elves and half-elves

Elves have pointed ears and half-elves a look of their own; Cilla is drawn as the elf she is.
**Always on.** More: [how the party looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks). How it works:
[DEVELOPMENT-GRAPHICS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#elves-and-half-elves). **Both games.**

### What the party wears

Class outfits and portraits for each party member, and the gear it carries drawn on its figure. On a
class outfit, a sling or a thrown weapon is in its hand as it attacks, not a bow.
**Always on.** More: [how the party looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks), [Outfits and
portraits](OUTFITS.md). How it works:
[DEVELOPMENT-GRAPHICS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#what-the-party-wears)
(and where the picture store can't be reached, on Dark Sun Recompiled). **Both games.**

### The people's weapons

Many of the game's people are drawn with the weapons and shields they carry. **Always on.** More: [how
the party looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#the-games-peoples-gear). **Both games.**

### Shadows

Every living figure casts a soft shadow on the floor. **Always on.** More: [how the party
looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks). How it works:
[DEVELOPMENT-GRAPHICS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#shadows). **Both games.**

### Dust

Walkers on sand or dirt raise puffs of dust. **Always on.** More: [how the party
looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks). How it works:
[DEVELOPMENT-GRAPHICS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#dust). **Both games.**

### See-through figures

A hidden thief or ranger and anyone invisible are drawn half see-through. **Always on.** More: [how
the party looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks). How it works:
[DEVELOPMENT-GRAPHICS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#see-through-figures). **Both games.**

### The sequel redrawn

Wake of the Ravager's people, monsters, the Tarrasque and its drakes redrawn at Shattered Lands' size
and in its style, and its furniture lowered to match. **Always on** in the sequel. More: [The
sequel's figures redrawn](RAVAGER.md#the-sequels-figures-redrawn). **Wake of the Ravager only.**

## Controls

The mouse and keys in the game, **always on** (the red ring's switch is in the Options tab's **In
fights** section). The keys T, S, M, U and I are [always
on](#looting-a-body-t-and-shiftt) too.

### Choosing an enemy: Tab, Enter and the rings

In a fight **Tab** chooses an enemy (**Shift+Tab** goes back) and **Enter** attacks it. **Always on**, but for
the red ring under it. **Switch:** *A red ring on the ground under the enemy chosen with Tab*, on by
default. More: [Tab and Enter](PLAYING-WITH-THE-MOD.md#choosing-an-enemy-tab-and-enter). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings). **Both games.**

### Scrolling the map

Press the mouse wheel and move the mouse to drag the map. **Always on.** More: [the map, the view and
the pointer](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#scrolling-the-map). **Both games.**

### The view in fights

The view moves only once a walking figure has gone off the screen. **Always on.** More: [the map, the
view and the pointer](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-view-in-fights). **Both games.**

### Looking round in the enemies' turns

Drag the map or scroll it at the screen's edge while an enemy acts; the view then stays where you put
it until **Space** or your party's next turn. **Always on.** More: [the map, the view and the
pointer](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#looking-round-in-the-enemies-turns). **Both games.**

### The pointer in scenes, and where it starts

A pointer and a click to skip in the game's scenes, and a pointer that starts in the middle and moves
as your desktop's. **Always on.** More: [the map, the view and the
pointer](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-pointer-in-scenes-and-where-it-starts). **Both games.**

### The whole party in view

A game starts and loads with the whole party on the map, and stays so after a fight, when
the view goes back to the leader if they are out of sight. **Always on.**
More: [the map, the view and the pointer](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer). How it
works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-whole-party-in-view). **Both games.**

### Spells on the Effects screen

A click on a spell's icon on the Effects screen no longer ends it (a psionic power still ends, and so does Wake of the Ravager's Anti-Magic Shell,
under which its caster can't cast).
**Always on.** More: [what the screens show](PLAYING-WITH-THE-MOD.md#what-the-screens-show). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#spells-on-the-effects-screen). **Both games.**

## Always on

What the mod does with no switch, in games started from the Loader or its `.bat` files: more on the
game's own screens, in its own lettering and windows; the picks at creation; its keys (T, S, M, U and
I); the magic items' icons and the spells on the ground; and the game's bugs mended. Elsewhere: the
[two-weapon](#two-weapons) penalties, the pick's [footman's dice](#creature-size) and [Legcrusher at
the fountain](GAME-BUGS.md#scripts-that-stuck-or-ran-twice).

These are always on too, each in its own entry above: [the combat
log in the game](#the-combat-log-in-the-game), most [rule changes](#rule-changes) (all but hit dice,
half-giants' two-handed weapons, helms' AC and the enemies' strongest spells), [weapon specialization](#weapon-specialization),
[STORE and RECALL](#store-and-recall-on-the-creation-screen), and all of [expanded
features](#expanded-features), [graphics](#graphics) and [controls](#controls) (the red ring keeps
its switch). So are [travel by the world map](#travel-by-the-world-map), waiting at [a fire
ring](#travel-time-and-waiting), [the Merchants' Calendar](#the-merchants-calendar), [festivals](#festivals), [the
arena's new creatures](#new-creatures-in-the-arena), [uses for leftover items](#uses-for-leftover-items), [the Grey
Isles](#the-grey-isles), [the City of Draj](#the-city-of-draj), and among the saves [more
saves](#more-saves), [the ADD list](#the-add-list-shows-the-character) and [more characters](#more-characters).

### THAC0, saves and thief skills

The inventory screen shows THAC0, the saves, thief skills, DEX's adjustments and the age; View
Character the saves, MOVE, THAC0 and the class that goes up next. More: [what the screens
show](PLAYING-WITH-THE-MOD.md#what-the-screens-show). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#thac0-saves-and-thief-skills). **Both games.**

### The creation screen

THAC0, AGE, SUM, STORE and RECALL and KITS on the creation screen, and nothing chosen for a new
character. More: [on the creation screen](CHARACTERS.md#on-the-creation-screen). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-creation-screen). **Both games.**

### Spell slots on the USE screen

The spells left of the level on show, and the most (`PRI 3/5`). More: [what the screens
show](PLAYING-WITH-THE-MOD.md#what-the-screens-show), [spell slots](MAGIC.md#spell-slots). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#spell-slots-on-the-use-screen). **Both games.**

### Charges in item boxes

An item's charges left, a worn item's thief skills and a weaker material's to-hit, in its item box.
More: [what the screens show](PLAYING-WITH-THE-MOD.md#what-the-screens-show). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#charges-in-item-boxes). **Both games.**

### The Effects screen

Kits, weapon specs, read languages, charges left, Enlarge's damage and the armour spells' AC. More:
[what the screens show](PLAYING-WITH-THE-MOD.md#what-the-screens-show). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#the-games-spells). **Both games.**

### What a scroll says

What came of a try at a scroll's spell, on the line under the paper doll. More: [what the screens
show](PLAYING-WITH-THE-MOD.md#what-the-screens-show). How it works:
[DEVELOPMENT-RULES.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-RULES.md#preservers-int). **Both games.**

### No manual check

No copy protection: the dragon who asks for a word from the manual, as the party first leaves the
warrens, doesn't come. More: [no manual check](PLAYING-WITH-THE-MOD.md#no-manual-check). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#no-manual-check). **Both games.**

### Preservers' first spells

A new preserver picks its starting spells at **DONE**, where the game handed out Grease and Magic
Missile. Rules: [on the creation screen](CHARACTERS.md#on-the-creation-screen), [the
preserver](CHARACTERS.md#preserver). How it works:
[DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#preservers-first-spells). **Both games.**

### Psionic powers at creation

Every new character picks its psionic powers at **DONE**, where the game handed out the same ones.
Rules: [on the creation screen](CHARACTERS.md#on-the-creation-screen), [the
psionicist](CHARACTERS.md#psionicist), [psionics](PLAYER-GUIDE.md#psionics). How it works:
[DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#psionic-powers-at-creation). **Both games.**

### Psionic defence modes

Against a psionic attack a party member defends with its best defence mode, at the manual's score;
the game's modes were too weak to help. **Always on.** Rules: [psionics](PLAYER-GUIDE.md#psionics).
How it works: [DEVELOPMENT-CHARACTERS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CHARACTERS.md#psionic-defence-modes). **Both games.**

### The game menu

The menu, opened with **Esc**, in three columns, PARTY, WORLD and GAME, with a name beside every button, and five new buttons:
**Journal**, **Calendar**, **Log**, **World map** and **Keys**. More: [the game
menu](PLAYING-WITH-THE-MOD.md#the-game-menu-esc). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-game-menu). **Both games.**

### Looting a body: T and Shift+T

**T** takes everything from a body or chest, **Shift+T** all but plain weapons. More: [keys on the
screens](PLAYING-WITH-THE-MOD.md#keys-on-the-screens-t-s-m-u-and-i). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#looting-a-body-t-and-shiftt). **Both games.**

### Selling plain gear: S

**S** on a shop's screen offers to sell the plain gear in a member's backpack. More: [keys on the
screens](PLAYING-WITH-THE-MOD.md#keys-on-the-screens-t-s-m-u-and-i). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#selling-plain-gear-s). **Both games.**

### M, U and I: open a screen, close it again

**M** opens and closes the overhead map, **U** and **I** the USE and inventory screens. More: [keys
on the screens](PLAYING-WITH-THE-MOD.md#keys-on-the-screens-t-s-m-u-and-i). How it works:
[DEVELOPMENT-SCREENS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#m-u-and-i-open-a-screen-close-it-again). **Both games.**

### Magic items' icons

The game's still magic items shine as the others do, and the mod's own shine in their story's
colours. More: [icons and names](ITEMS.md#icons-and-names). How it works:
[the icons](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#new-items)
and [the shine and its colours](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures). **Both games.**

### Spells on the ground

The 6th-level priest spells that stay on the map have pictures of their own (Whirlwind's funnel
turns). More: [how the party looks](PLAYING-WITH-THE-MOD.md#how-the-party-looks). How it works:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest). **Both games.**

### The game's bugs, fixed

The patched game also mends dozens of the game's own bugs, whatever the Options tab says: [The
game's bugs, fixed](GAME-BUGS.md) (some spoilers). The game's people also put on the cloak, belt,
boots, amulet and up to two rings they carry, counted as the party's are. **Both games** (most of
them: [in Wake of the Ravager](GAME-BUGS.md#in-wake-of-the-ravager)). It also brings back talks and visitors that
SSI wrote and the games never reached ([restored](GAME-BUGS.md#conversations-and-visitors-restored)).
