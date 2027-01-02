# Obsidian Edition: magic

This page tells how to cast spells, who can learn which, and what each one does. It covers **Shattered Lands** and
**Wake of the Ravager**, and says where the two differ.

## Contents

- [Cast a spell](#casting-a-spell), [count your slots](#spell-slots), [rest](#resting) and [learn new spells](#learning-preserver-spells)
- [Who can resist a spell, and when it can miss](#how-spells-work)
- [Wizard spells, level by level](#wizard-spells)
- [Priest spells](#priest-spells): [who gets which](#who-gets-which-priest-spells) and [what they do](#what-priest-spells-do)
- [Turn the undead](#turning-the-undead)
- [Psionic powers](#psionics)
- [Look up an effect](#status-effects)
- [The spells that the mod adds](#the-mods-new-spells)

## Casting a spell

1. <a id="magic"></a><a id="quick-reference"></a><a id="choosing-a-spell-in-combat"></a>In a fight, wait for the turn of the person who is to cast. Then press **U** or click **USE**. Outside a fight, press **U** and click
   the person's portrait in the window.
2. Choose **MAGE** for wizard spells, **CLERIC** for priest spells or **PSIONIC** for mental powers. Click **LEVEL** until you
   see the page you want. On the PSIONIC pages that button has the name of a discipline. The game remembers your last page.
3. Point at an icon to see its name, and right-click it for a description. In Wake of the Ravager, click the description to close it.
   A spell whose icon is crossed out can't be cast now ([why](#how-spells-work)).
4. Left-click the icon to cast. What comes next depends on the spell:
   - A spell on yourself takes effect at once.
   - If the window stays open, click the portrait of the person it is for. Cure Light Wounds works like this.
   - If the map comes back, click a creature inside the ring, or put the box over the place you want. Most area spells hit friends too, and
     the caster.
   - For a spell that works by touch, stand next to the creature first.
   - In Wake of the Ravager a wall needs two clicks, one for each end.

You can look up every [wizard spell](#wizard-spells), [priest spell](#what-priest-spells-do) and [psionic power](#psionics) by name.

### Spell slots

Each spell you cast uses up one **slot** of its spell level. You don't have to prepare spells: a slot casts any spell you
know of its level. With two slots left you can cast the same spell twice. The USE window shows how many are left, and a [rest](#resting) fills them
all again. Psionic powers have no slots. They use mental energy (PSP).

In the tables below, find your level on the left and read across to your class. **4 2 1** means four slots of spell level 1,
two of level 2 and one of level 3. A dash means none. With several classes you have the slots of each. Priest spells and wizard spells are counted separately.
[Some kits](KITS.md#kits-spell-slots) have more or fewer.

This is the table for Shattered Lands. Its levels 1 to 10 are right for Wake of the Ravager too:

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

**Wisdom (WIS)** gives clerics and druids more slots, but only of spell levels that they can already cast. Rangers get none.
In Wake of the Ravager, WIS 25 also gives a slot of level 7.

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

#### Slots in Wake of the Ravager

The first table goes on like this from level 11. Each column ends at the [highest level](CHARACTERS.md#in-wake-of-the-ravager) of that class.
A druid gets no more slots after level 15, and a ranger none after 16.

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
| 21 | 9 9 9 9 8 6 2 1 | – | 5 5 5 5 5 4 4 4 2 1 | the same |
| 22 | 9 9 9 9 9 6 3 2 | – | 5 5 5 5 5 5 4 4 3 1 | the same |
| 23 | 9 9 9 9 9 7 3 2 1 | – | 5 5 5 5 5 5 5 5 3 2 | the same |
| 24 | 9 9 9 9 9 8 3 2 2 | – | 5 5 5 5 5 5 5 5 4 2 | the same |
| 25 | 9 9 9 9 9 8 4 3 2 | – | 5 5 5 5 5 5 5 5 5 2 | the same |
| 26 | 9 9 9 9 9 9 4 3 2 1 | – | – | the same |
| 27 | 9 9 9 9 9 9 5 4 2 1 | – | – | – |
| 28 | 9 9 9 9 9 9 6 4 3 1 | – | – | – |
| 29 | 9 9 9 9 9 9 7 4 3 2 | – | – | – |
| 30 | 9 9 9 9 9 9 8 4 3 3 | – | – | – |

#### A thief's illusions in Wake

In Wake of the Ravager a thief learns illusions from level 21, one at each new level. Two kinds of thieves don't follow these rules. A Shinobi has
[other spells](KITS.md#shinobi) from level 6 on, and a thief who is also a preserver only learns and casts spells as a preserver. A spellbook can teach more: you must
pass a Read Languages roll and then the [usual roll to learn a spell](#learning-preserver-spells), [as a Shinobi does](KITS.md#shinobi). If either fails, the book is used
up. A book of any other spell teaches you nothing, and you keep it. The spells are on the MAGE page. A thief's caster level for them is the thief level minus 14, so a thief of level 21 casts at
level 7.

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

- **Level 1:** Color Spray, Wall of Fog, ***Reflected Image***, ***Spook***
- **Level 2:** Invisibility, Mirror Image, Blur
- **Level 3:** Blink, Protection from Normal Missiles
- **Level 4:** Improved Invisibility, Fear, Rainbow Pattern
- **Level 5:** Summon Shadow
- **Level 6:** ***Mislead***

The three in ***bold italics*** need [the mod's new spells](#the-mods-new-spells). Without those you have nothing to cast with the slots of level 6.

### Resting

A rest brings back your spells, your mental energy and some hit points. You can rest outside a fight:

1. Right-click the ground until the pointer is an eye, the look pointer.
2. Click a **fire ring**, a ring of stones for a campfire.
3. Choose **Rest for eight hours**. Waiting until dawn or dusk is a rest too, if it takes at least eight hours.
   [A shorter wait](PLAYING-WITH-THE-MOD.md#travel-and-waiting) only passes the time.

In Wake of the Ravager you can also pay for a room at an inn and click the fire in it.

**[Cure poison](PLAYER-GUIDE.md#healing-and-poison) before you rest.** Whoever is still poisoned at the end of the rest dies. Your priests try to cure
it during the rest, but that takes a slot of level 4 for Neutralize Poison, or a druid of level 7.

This is what a rest does, in this order:

1. Your clerics, druids and rangers use the slots they have left. They cure poison first and then blindness. They cure disease
   only if you have no cleric or druid of level 5 or more, because otherwise step 4 does it at no cost.
2. Somebody with the power Cell Adjustment cures a disease that is left, if there is mental energy (PSP) for it.
3. The priests heal wounds, the worst first. The game picks the cure that fits the wound. When no priest can cast a cure any more, Cell
   Adjustment heals.
4. If you have a cleric or a druid of level 5 or more, disease, curses and paralysis are gone, at no cost. If you have a druid of level 7 or more, poison is gone too.
5. Everybody heals 3 hit points and the [bonus for CON](CHARACTERS.md#hit-points). That isn't much, so rest again if someone is badly hurt.
   Extra hit points above the normal maximum, such as those from Vampiric Touch, are gone.
6. Everyone gets back all their slots and mental energy. They also get back any STR they lost, unless they are diseased.

A priest who is charmed, paralysed, feebleminded or kept from casting can't help.

### Learning preserver spells

A preserver [picks the first spells](CHARACTERS.md#on-the-creation-screen) when you make the character, and one more at every new level.
A [Scholar](KITS.md#scholar) picks more.

You can also learn from scrolls in Shattered Lands and from spellbooks in Wake of the Ravager. So can [Shinobi](KITS.md#shinobi) and, in Wake,
[thieves from level 21](#a-thiefs-illusions-in-wake). Right-click one in the inventory and click the spell's
icon. In Wake you can't do it in a fight or while a shop is open. A scroll there casts its spell once, and teaches nothing. You can learn a spell of a higher level than you can cast yet. It waits until you reach
that level. The line below the character's picture shows what came of the try:

- **YOU FAIL TO LEARN THE SPELL:** the scroll is used up for nothing.
- **TOO MANY SPELLS OF THAT LEVEL:** you know as many spells of this level as your INT allows, and you keep the scroll. At a new level you
  can't pick a spell of a full level either.
- **YOU CAN NOT READ THE SCROLL**, or **THE BOOK** in Wake: a thief or Shinobi failed the Read Languages roll, and it is used up.
- **YOU CAN NOT LEARN THAT SPELL**, or **THAT IS NOT A SHINOBI SPELL**: the spell isn't one that this thief or Shinobi can learn. You keep the scroll.

Your intelligence (INT) sets both the chance and the number of spells:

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

**Where to find them.** Search the bodies of defilers, the enemy wizards. Most of them have a 5% chance to carry a scroll in each fight, or a
spellbook in Wake. Some people sell them too ([spoilers](ITEMS.md#the-mods-new-items)).

**Which spells first?** Magic Missile never misses, and Color Spray can stop a whole group while you are of low level. Fireball, of
level 3, is the spell to look forward to.

### How spells work

If someone can't cast, look at the slots left, at the [armour](CHARACTERS.md#what-each-class-may-use) worn, and at whether
[a hit has stopped the casting](PLAYER-GUIDE.md#initiative) this round.

**Caster level.** Many spells get stronger with the caster's level. This is your level in the class that the spell belongs to.

- A ranger's caster level is the ranger level minus 7, and at most 9. For a Seeker it is the level minus 5, and at most 11. For a Justifier it is the level minus 9, and at most 7.
- A priest of fire casts [1 level higher by day](CHARACTERS.md#cleric) under the open sky.
- An [Arcanist](KITS.md#arcanist) casts 1 level higher. A [Spirit Caller](KITS.md#spirit-caller) and a [Wasteland Seer](KITS.md#wasteland-seer) cast higher under the open sky and
  lower under a roof, and so does [K'ratchek](CHARACTERS.md#the-ready-made-party).
- The damage of a spell stops growing at caster level 10. A Fireball does 1d6 for each caster level, so 10d6 at most. ([What 10d6 means](PLAYER-GUIDE.md#glossary).)
  Only Wake's Flaming Arrow goes on growing. It has a third bolt at level 15, a fourth at 20 and a fifth at 25.
- How long a spell lasts often grows with the level too. A round is one minute, and a turn is ten rounds.

Anyone who is Out Cold or Paralyzed gets no saving throw, and takes the most damage that the dice can do.

**Some spells must hit first.** You roll against the target's [armour class](PLAYER-GUIDE.md#hitting), as with a weapon. If you miss, the spell does nothing but
still uses the slot. After a hit the target may still get a [saving throw](PLAYER-GUIDE.md#saving-throws), a roll to escape the spell or to suffer
less from it.

- **Missiles:** Acid Arrow, Turn Pebble to Boulder, Magical Stone, Condense and Minute Meteors. Your DEX counts for them. Acid Arrow uses
  the THAC0 of a fighter of your level.
- **Hostile touches:** Chill Touch, Shocking Grasp, Vampiric Touch, the Cause Wounds spells, Cause Disease and Poison. Your STR counts for them.
- **No attack roll** is needed for Magic Missile, Flame Arrow, a spell over an area or in a cone, a touch on one of your side or a psionic power
  other than Ballistic Attack. There can still be a saving throw, and a psionic power needs [a power check](#psionics).

**Some creatures are immune to a spell.** It then does nothing, and no saving throw is rolled. The dice log tells why.

- **Hold Person and Charm Person** work only on people, not on monsters, thri-kreen or [anybody large](PLAYER-GUIDE.md#size). In Shattered Lands
  you lose the slot if you cast it on one of those. In Wake of the Ravager you can't pick a thri-kreen or a monster. Charm Person or Mammal works on beasts too, even large ones.
- **Free Action and Protection from Paralysis** protect a creature from being held or slowed. **Minor Globe of Invulnerability** protects it from spells of levels 1 to 3.
- **A high WIS** protects a creature from spells on the mind. WIS 19 protects it from those of level 1, WIS 20 from those of level 2 as well, and so on. **A high INT** does the same
  against illusions.
- **A fire cleric** of level 5 or more takes no harm from fire in Shattered Lands. Poison, draining and mind spells [do nothing to the undead](PLAYER-GUIDE.md#monsters).

#### Haste and age

**Haste can kill.** It is a shock to the body, and everyone it speeds up must survive it. The chance depends on CON: 85% at 13, 88% at 14,
90% at 15, 95% at 16, 97% at 17 and 99% from 18 to 24. At 25 it is certain. A party member who survives is a year older.

Restore Youth takes back years that magic added, up to one for each level of the caster. The character must survive the same shock, or die.
If magic has added no years, nothing happens.

## Wizard spells

<a id="spell-effects"></a>Preservers learn these. In the tables "level" means your [caster level](#how-spells-work), and the damage of a spell counts it only up to 10. Words like Stuck are under
[status effects](#status-effects). The mod adds the spells in ***bold italics***.

Some spells are only in one of the two games, and have its name after them. Some names differ a little in Wake. Flame Arrow is Flaming Arrow there, for example.

The tables name the class level from which a preserver can cast the spells. A Battle Mage gets [the first slot](KITS.md#kits-spell-slots) of each level up to three levels later.

### Wizard spells of level 1

Preservers can cast these from the start.

| Spell | What it does |
|---|---|
| Armor | Gives somebody AC 6. It ends after eight hits that do damage, and one more for each level. |
| Burning Hands | Does 1d3 fire damage and 2 more per level to everyone in a short cone, or half with a save. |
| Charm Person | One person fights on your side, unless they save. It [doesn't work on monsters](#how-spells-work). |
| Chill Touch | Does 1d4 damage and takes 1 STR for an hour, unless the victim saves. Every further touch takes 1 more. It doesn't hurt the undead, but they flee for 1d4 rounds with no save. |
| Color Spray | Paralyses up to six creatures in a cone for 2d4 rounds. Only creatures above your level get a save. |
| Enlarge | The dice of somebody's melee weapon do 10% more damage for each level, rounded up. They also count as [large](PLAYER-GUIDE.md#size). It lasts five rounds per level. |
| ***Erdlu Claw*** | Gives talons to somebody who fights with bare hands or claws, for five rounds per level. They hit at +1, count as magical and do at least 1d6+1. A thri-kreen's claws gain from it, but not the bite. |
| ***Fogbolt*** | Needs a clear line to its target. If the target fails its save, it has −3 to hit for 2d4 rounds, and everybody has +2 to hit it. |
| ***Friends*** | Gives you 2d4 CHA, up to 25, for 1d4 rounds and one more per level. Let your leader cast it [before you go shopping](CHARACTERS.md#ability-scores). |
| Gaze Reflection | Turns gaze attacks back on whoever makes them, for two rounds and one more per level. |
| Grease | Whoever stands in it rolls a save each round. If it fails, they slip and are Stuck for that round. |
| Magic Missile | Shoots one missile at level 1, two at level 3, and so on up to five at level 9. Each does 1d4+1 damage. They never miss, and there is no save. |
| ***Reflected Image*** | Makes one copy of you. Half the time, a hit or an enemy's spell aimed at you alone strikes the copy instead, and the copy is gone. It and Mirror Image replace each other. |
| Shield | Gives you AC 4 and stops Magic Missile, for five rounds per level. |
| Shocking Grasp | Does 1d8 lightning damage and 1 more per level to the creature you touch, with no save. |
| ***Spook*** | Makes a living creature flee for three rounds, unless it saves. The save is 1 harder for every two levels, at most 6. |
| Wall of Fog | Raises a wall of fog that nobody can see through. |

### Wizard spells of level 2

Preservers can cast these from class level 3.

| Spell | What it does |
|---|---|
| Acid Arrow | Does 2d4 acid damage, with no save. The acid does 2d4 more each round after that, for one round and one more for every three levels. |
| Blur | Attackers have −2 to hit you, and you have +1 on saves, for three rounds and one more per level. |
| ***Cat's Grace*** | Adds 1d8 DEX to a thief, 1d4 to a priest and 1d6 to anyone else, up to 24, for an hour per level. With several classes, the best die counts. A second casting replaces the first. |
| Detect Invisibility | Lets you see invisible creatures, for five rounds per level. |
| Flaming Sphere | Does 2d4 fire damage, unless the target saves. |
| Fog Cloud | Makes a cloud that nobody can see through. |
| Glitterdust | Blinds everyone in its area for 1d4 rounds and one more per level, unless they save. It also shows invisible creatures. |
| Invisibility | Hides somebody until they attack or cast a spell that harms. Enemies have −4 to hit them. |
| Mirror Image | Makes 1d4 copies of you, and one more for every three levels. Three times in four, a hit or an enemy's spell aimed at you alone strikes a copy instead, and that copy is gone. Your friends' spells always reach you. |
| Protection from Paralysis | Nobody can hold or slow the creature you touch, for ten rounds per level. |
| Scare | Living creatures below level 6 flee for 1d4 rounds and one more per level. Of these only elf and half-elf priests get a save. |
| Stinking Cloud | Whoever is inside and fails a save [can't attack](#status-effects). The cloud lasts 1d4+1 rounds. |
| Strength | Adds 1d8 STR to a warrior, 1d4 to a wizard and 1d6 to anyone else, up to 24, for an hour per level. With several classes, the best die counts. A second casting replaces the first. |
| Web | Everyone in its area is [Stuck](#status-effects), unless they save. |

### Wizard spells of level 3

Preservers can cast these from class level 5.

| Spell | What it does |
|---|---|
| Blink | Once you have acted in a round, nobody can attack you until the next one. Lasts a round per level. |
| Dispel Magic | Tries to end each magical effect on everyone in its area, your friends too, one by one. |
| Fireball | Does 1d6 fire damage per level to everyone in its area, or half with a save. |
| Flame Arrow | Shoots one bolt for every five levels, and at least one. You choose a target for each. A bolt does 1d6 damage and 4d6 fire damage, and the target gets no save. |
| Haste | Your side has twice the movement and attacks and +2 initiative, for three rounds and one more per level. Each of them [grows a year older, and it can kill them](#haste-and-age). |
| Hold Person | Up to four people can't move for two rounds per level, unless they save. It [doesn't work on monsters](#how-spells-work). |
| Hold Undead | Holds up to three undead of your level or lower for 1d4 rounds and one more per level. Each gets a save. |
| Lightning Bolt | Does 1d6 lightning damage per level to everyone in its path, or half with a save. |
| Minor Malison | Makes the saves of the enemies in its area 1 worse, for two rounds per level. |
| Minute Meteors | Gives you five globes of fire for one target. You roll to hit for each, at +2, and each one that hits does 1d4 damage. |
| Monster Summoning I (Shattered Lands) | Calls a monster that fights for you, for two rounds and one more per level. |
| Protection from Normal Missiles | No missile or breath can harm the creature you touch, for ten rounds per level. Spells still can. |
| Slow | The enemies in its area are [Slowed](#status-effects) for three rounds and one more per level, unless they save. |
| Spirit Armor | Gives you AC 4 and +3 on saves, for two rounds per level. It doesn't help against paralysis, poison and death. |
| Vampiric Touch | Does 1d6 damage for every two levels to the creature you touch, with no save. You gain as many hit points. |

### Wizard spells of level 4

Preservers can cast these from class level 7.

| Spell | What it does |
|---|---|
| Black Tentacles (Shattered Lands) | Calls black tentacles that fight for you. |
| Charm Monster | One creature of any kind fights on your side, unless it saves. |
| Confusion | Whoever fails a save is [Confused](#status-effects) for two rounds and one more per level. The save is rolled once, when you cast the spell. |
| Fear | Everyone in a wide cone flees for a round and one more per level, unless they save. |
| Fire Shield | Halves the damage that fire and cold spells do to you, and gives you +2 on saves against both. Whoever hits you in melee takes damage too. Lasts two rounds and one more per level. |
| Ice Storm | Does 3d10 damage to everyone in its area, with no save. |
| Improved Invisibility | Works like Invisibility, but attacking doesn't end it. Lasts four rounds and one more per level. |
| Minor Globe of Invulnerability | Keeps spells of levels 1 to 3 away from you, for a round and one more per level. |
| Minor Spell Turning | Turns spells of levels 1 to 3 back on their caster, for three rounds per level. |
| Monster Summoning II (Shattered Lands) | Calls a stronger monster, for three rounds and one more per level. |
| Otiluke's Resilient Sphere (Wake) | Shuts one creature in a globe for a round per level, unless it saves. It can hardly move, and no attack gets in or out. |
| Psionic Dampener (Wake) | Keeps one creature from using psionic powers for a round per level, unless it saves. |
| Rainbow Pattern | Stays for 2d3 rounds. Everyone in it saves each turn, you too, or is paralysed for a round per level. Any damage frees them. |
| Solid Fog | Whoever is inside can't move for 1d3 rounds and one more per level. |
| Spider Strand (Wake) | One creature is Stuck for a round per level, unless it saves. |
| Stoneskin | Has 1d4 charges and one more for every two levels. Each weapon hit uses one charge and does no damage. Fire and other magic still do damage, and use up a charge too. |
| Turn Pebble to Boulder | Does 3d6+8 damage. |
| Wall of Fire | Raises a wall that does 2d6 fire damage and 1 more per level to whoever stands in it or crosses it, with no save. |
| Wall of Ice | Raises a wall that blocks the way and the view, for ten rounds per level. |

### Wizard spells of level 5

Preservers can cast these from class level 9.

| Spell | What it does |
|---|---|
| Chaos | Works like Confusion, for a round per level. Only warriors and creatures with INT below 5 or above 20 get a save. |
| Cloudkill | Kills everything below level 4 in it, each round. Creatures of level 4 or 5 die too, unless they save against poison at −2. Higher ones take 1d10, or half with a save. |
| Cone of Cold | Does 1d6 cold damage per level to everyone in a cone, or half with a save. |
| Conjure Elemental | Calls an elemental that fights for you, for ten rounds per level. |
| Dismissal | Sends a summoned creature away, unless it saves. The higher your level, the harder the save. |
| Domination | One creature fights on your side, unless it saves at −2. |
| Feeblemind | Brings INT and WIS down to 3. The victim can't cast spells, and psionic powers fail and still cost half their PSP. Heal cures it. Dispel Magic doesn't. |
| Hold Monster | Works like Hold Person on creatures of any kind, for a round per level. |
| Lower Resistance to Magic | Takes 30% off a creature's magic resistance, and 1% more per level, for ten rounds and one more per level. A second one counts only if it is stronger. The spell itself already faces the lower number. |
| Monster Summoning III (Shattered Lands) | Calls a stronger monster, for four rounds and one more per level. |
| Summon Shadow | Calls a shadow that fights for you, for a round and one more per level. |
| Wall of Force | Raises an invisible wall that nothing gets through. |
| Wall of Stone | Raises a wall of stone that blocks the way until somebody dispels it. |

![Fogbolt in flight](docs/fogbolt.png)

- **Armor, Stoneskin and the images** lose one charge for each hit, even if the hit brings a power with it, such as acid.
- **Erdlu Claw** does 1 more damage on the first blow of a round with the powers Body Weaponry or Animal Affinity.
- **Strength** and the power Adrenalin Control don't add up. Only the higher one counts.

### Wizard spells of level 6

Only Wake of the Ravager has wizard spells above level 5. Preservers can cast these from class level 12.

| Spell | What it does |
|---|---|
| Anti-Magic Shell | No spell reaches you for ten rounds per level, not even a friend's, and you can't cast any. Click its icon on the Effects screen to end it early. |
| Chain Lightning | Does 1d6 lightning damage per level to each creature in a wide area in front of you, or half with a save. |
| Death Fog | Does 1d8 each round to everyone in it, with no save. Keep your party out of it. |
| Death Spell | Kills creatures in its area, with no save. The weaker they are, the more of them die. |
| Disintegrate | Destroys one creature, unless it saves. |
| Flesh to Stone | Turns a creature to stone until the fight ends, unless it saves. An enemy of stone must still be struck down to end the fight. |
| Globe of Invulnerability | Keeps spells of levels 1 to 4 away from you, for a round per level. |
| Improved Haste | Doubles one creature's movement and attacks for a round per level, adds 4 DEX, up to 25, and lets it act first each round. Unlike Haste, it ages nobody. On someone who is slowed, all it does is end the slow. |
| Improved Slow | Slows every enemy in a wide area for a round and one more per level, unless they save. It ends Haste on them. |
| ***Mislead*** | Turns you invisible, even while you attack, and leaves a double beside you ([more](#mislead)). |
| Monster Summoning IV | Calls a monster that fights for you, for five rounds and one more per level. |
| Reincarnation | Brings a dead companion back, [perhaps as another race](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead). |
| Stone to Flesh | Frees somebody who was turned to stone. |
| Tenser's Transformation | Makes you a strong fighter for a round per level. You can't cast in that time. |

### Wizard spells of level 7

Preservers can cast these from class level 14.

| Spell | What it does |
|---|---|
| Conjure Greater Elemental | Calls a greater elemental that fights for you, for ten rounds per level. |
| Control Undead | Makes up to three undead fight for you for 3d4 rounds and one more per level, unless they save. |
| Delayed Blast Fireball | Goes off at once, in spite of its name. It does 1d6+1 fire damage per level, 10 dice at most, or half with a save. |
| Finger of Death | Kills one creature, unless it saves against death. If it saves, it takes half of 2d8 and 1 more per level. |
| Force Cage | Creatures in its area can't get away, and there is no save. It stays for sixty rounds and ten more per level. |
| Mass Invisibility | Makes your whole party invisible. Each one stays so until they attack or cast a spell that harms. |
| Monster Summoning V | Calls a stronger monster, for six rounds and one more per level. |
| Mordenkainen's Sword | Calls a sword of force that fights for you at half your level, for a round per level. |
| Power Word Stun | Stuns one creature with 90 hit points or fewer, with no save. The fewer hit points it has, the longer it lasts: 4d4, 2d4 or 1d4 rounds. |
| Prismatic Spray | Strikes each creature in its cone with one of [seven rays](#prismatic-spray-wall-and-sphere), and one creature in eight with two. |
| Spell Turning | Turns enemies' spells back on their caster, for three rounds per level. |

### Wizard spells of level 8

Preservers can cast these from class level 16.

| Spell | What it does |
|---|---|
| Bigby's Clenched Fist | Calls a giant fist that fights for you at your full level, for a round per level. |
| Incendiary Cloud | Burns for 1d2 each round for every two levels, 5d2 at most, or half with a save. Stays for 5d2 rounds. |
| ***Iron Body*** | Gives you STR 20 for a round per level. Lightning and weapons below +3 don't harm you, and fire does half damage. Wizard spells that you cast in that time fail, and still use their slots. |
| ***Laeral's Invisible Blade*** | Calls a sword that fights for you at your full level, for a round per level. |
| ***Lightning Storm*** | Does 6d12 lightning damage over a wide area, or half with a save. |
| Mass Charm | Everyone in its area fights on your side, unless they save at −2. It leaves your party alone. |
| Mind Blank | Spells on the mind, such as charms, holds and fear, fail three times in four against the creature you touch. Lasts until dispelled. |
| Monster Summoning VI | Calls a stronger monster, for seven rounds and one more per level. |
| ***Mystic Shield*** | Keeps spells of level 7 and lower away from the creature you touch, for a round per level. |
| Otiluke's Telekinetic Sphere | Shuts one creature in a globe of force for two rounds per level, unless it saves. It can't move or attack. |
| Otto's Irresistible Dance | The creature you touch dances for 1d4 rounds and one more per level, with no save. It can't attack, move, cast or use psionic powers. |
| Power Word Blind | Blinds one creature until it is cured, with no save. |
| Prismatic Wall | Hurts every enemy that crosses it, but [not your party](#prismatic-spray-wall-and-sphere). It stays for ten rounds per level. |
| Spell Immunity | Protects the creature you touch against enemies' spells, for a round per level. |
| ***Sunburst*** | Blinds everyone in its area for 2d4 rounds, unless they save. |
| ***Sunstrike*** | Does 8d8 damage to one creature, or half with a save. Protection from fire doesn't help against it. |

### Wizard spells of level 9

Preservers can cast these from class level 18.

| Spell | What it does |
|---|---|
| Bigby's Crushing Hand | Does 1d10 damage to one creature and holds it for a round per level, with no save. |
| Crystal Brittle | Turns the armour or weapon of the creature you touch to crystal. An item that fails its save is destroyed. |
| ***Immunity to Undeath*** | Gives your party and the creatures you summon +20 on saves against monsters' powers, level drain, paralysis, fear, charm and domination, for a round per level. The Effects screen calls it Undead Ward. |
| Level Drain | Takes two levels from the creature you touch, which then has −4 on its saves. A creature of level 1 dies. |
| Meteor Swarm | Throws four meteors. You aim each one. It does 10d4 fire damage where it bursts, or half with a save. |
| Monster Summoning VII | Calls the strongest monsters, for eight rounds and one more per level. |
| Mordenkainen's Disjunction | Works like Dispel Magic over a wide area, on your friends too. |
| Power Word Kill | Does 28 damage per level to one creature, 280 at most, with no save. |
| Prismatic Sphere | Works like Prismatic Wall, and also does 10d8 to everyone in it at the start of each round, with no save. That [includes your party](#prismatic-spray-wall-and-sphere). |
| ***Tempest*** | Does 20d10 damage over a wide area, or nothing with a save. |
| Time Stop | Everyone else stands still, and you act again at once for 1d3 rounds. |
| ***Volcanic Circle*** | Does 8d10 fire damage over a wide area, with no save. Keep your party out of it. |

### Wizard spells of level 10

Preservers can cast these from class level 20.

| Spell | What it does |
|---|---|
| Dome of Invulnerability | Keeps spells of levels 1 to 4 away from you, but not from friends standing close. |
| Magical Plague | Keeps everyone in its area from casting for a round per level, unless they save. |
| Wall of Ash | Kills whoever stands in it or crosses it, unless they save against death at +6. Keep your party away from it. |

#### Mislead

An enemy that can reach the double strikes at it instead of you. Nothing hurts the double and no spell or power works on it, but it can't attack. You stay invisible and the double
stays beside you for a round per level. The double takes the place of a wizard's summoned creature, so cast the spell while none is out. If you cast it
again, the time starts over and the double stays.

#### Prismatic Spray, Wall and Sphere

The colours do this, in the spray, the wall and the sphere:

| Colour | What it does |
|---|---|
| Red, orange, yellow | 20, 40 and 80 damage, or half with a save |
| Green | A poison that kills. With a save it does 20 damage in the spray, and 10 in the wall and the sphere. |
| Blue | Turns the victim to stone, unless they save |
| Indigo | Drives the victim mad, unless they save (the spray only) |
| Violet | Sends the victim away for good, unless they save (the spray only) |

Whoever falls to the spray's first ray takes no second one. Those still up with fewer than 8 hit dice are also blinded for 2 to 8 rounds. Your party recovers from the stone and the madness when the fight ends.

## Priest spells

### Who gets which priest spells

<a id="cleric-spells"></a><a id="spell-lists"></a>Clerics, druids and rangers cast priest spells. They get the common spells in the first table, and those of their element in the second. Four kits change that:

- An [Elementalist](KITS.md#elementalist) gets two elements.
- A [Healer](KITS.md#healer), a cleric of water, gets the druids' column as well, but never learns Cause Wounds, Poison and [spells like them](KITS.md#healer).
- A [Lifebinder](KITS.md#lifebinder), a druid, never learns those either.
- A [Wilderness Avenger](KITS.md#wilderness-avenger), a druid/fighter, gives up six healing spells, and Cure Light Wounds is one of them.

| Level | Every priest | Druids only |
|---|---|---|
| 1 | Bless, Cause Fear, Cause Light Wounds, Cure Light Wounds, Curse, Entangle, Invisibility to Undead, Protection from Evil, Remove Fear, Shillelagh | |
| 2 | Aid, Barkskin, Charm Person or Mammal, Find Traps, Hold Person, Spiritual Hammer | |
| 3 | Bestow Curse, Cause Blindness or Deafness, Cause Disease, Cure Blindness or Deafness, Cure Disease, Dispel Magic, Magical Vestments, Negative Plane Protection, Prayer, Remove Curse, Remove Paralysis | |
| 4 | | Abjure, Cause Serious Wounds, Cloak of Bravery, Cloak of Fear, Cure Serious Wounds, Free Action, Neutralize Poison, Poison, Protection from Evil 10' Radius |
| 5 | | Cause Critical Wounds, Cure Critical Wounds, Dispel Evil, Raise Dead, Slay Living |
| 6 | | ***Harm***, ***Heal***, ***Restore Youth*** |

**The elements' spells in Shattered Lands.** ***Bold italics*** mark what the mod adds to this game:

| Level | Air | Earth | Fire | Water |
|---|---|---|---|---|
| 1 | | Magical Stone | | |
| 2 | Dust Devil | Dust Devil | Flame Blade, Resist Cold, Resist Fire | |
| 3 | Conjure Lesser Air Elemental, Summon Insects | Conjure Lesser Earth Elemental | Conjure Lesser Fire Elemental, Protection from Fire | Conjure Lesser Water Elemental |
| 4 | Dust Cloud, Protection from Lightning | Condense, Dust Cloud | Focus Heat, Produce Fire | Blood Flow, Dehydrate |
| 5 | Conjure Air Elemental, Deflection, Insect Plague | Conjure Earth Elemental, Ironskin, Quicksand | Conjure Fire Elemental, Flame Strike, Wall of Fire | Conjure Water Elemental, Quicksand |
| 6 | ***Blade Barrier***, ***Whirlwind*** | ***Heartseeker***, ***Wall of Thorns*** | ***Fire Seeds***, ***Sunstroke*** | ***Heartseeker***, ***Water of Life*** |

#### Priest lists in Wake of the Ravager

<a id="wake-of-the-ravager"></a>Priests have the common spells above and these more:

| Level | Every priest, more | Every druid, more |
|---|---|---|
| 1 | Sanctuary |  |
| 2 | Altruism, Hesitation, Music of the Spheres, Silence 15' Radius |  |
| 3 | Plant Growth, Spike Growth, Strength of One, Summon Insects |  |
| 4 |  | Intensification of Weather, Protection from Weather |
| 5 |  | Rainbow |
| 7 | | Confusion, Creeping Doom, Energy Drain, Restore, Sunray, Symbol of Hopelessness, Symbol of Pain, Symbol of Persuasion |

**The elements' spells** are these, in place of the first game's:

| Level | Air | Earth | Fire | Water |
|---|---|---|---|---|
| 1 | | Magical Stone | | |
| 2 | Channel Stench, Dust Devil, Steal Breath | Dust Devil | Flame Blade, Resist Cold, Resist Fire | |
| 3 | Air Lens, Create Smoke | Bramblestaff, Sand Spray, Stone Shape | Create Smoke, Heat Exhaustion, Protection from Fire | Bramblestaff |
| 4 | Dust Cloud, Intensification of Weather, Protection from Lightning, Protection from Weather | Condense, Dust Cloud, Return to Earth, Thorns of Binding | Focus Heat, Magma Blade, Produce Fire, Quench Fire | Blood Flow, Dehydrate, Lungs of Water, Soothe, Thorns of Binding |
| 5 | Conjure Air Elemental, Deflection, Insect Plague, Sandstorm | Conjure Earth Elemental, Crumble, Ironskin, Quicksand, Spike Stones | Conjure Fire Elemental, Flame Strike, Wall of Fire | Conjure Water Elemental, Crumble, Quicksand |
| 6 | Blade Barrier, Whirlwind | Heartseeker, Wall of Thorns | Fire Seeds, Sunstroke | Heartseeker, Water of Life |
| 7 | Conjure Greater Air Elemental, Scirocco, Sunray | Conjure Greater Earth Elemental, Glass Storm | Conjure Greater Fire Elemental, Firestorm, Sunray | Conjure Greater Water Elemental |

<a id="wake-without-new-spells"></a>With the option **New spells** off, three spells of level 6 belong to other priests, as in the original Wake. Every druid has Blade Barrier and
Wall of Thorns, and no element does. Air priests have Sunstroke as well as fire priests.

**The highest levels**, for clerics only (a [Crusader](KITS.md#kits-spell-slots) gets them later):

| Spell level | From class level | Spells |
|---|---|---|
| 8 | 20 | Reverse Winds (every element) |
| 9 | 23 | Disruption (air), ***Mountainous Barrier*** (earth), ***Shooting Stars*** (fire), ***Storm of Vengeance*** (water) |
| 10 | 26 | Insect Host (air), ***Elemental Swarm*** (every element) |

### What priest spells do

In these tables "level" means your [caster level](#how-spells-work). Words like Charmed are under [status effects](#status-effects).

#### Levels 1 to 5

| Spell | What it does |
|---|---|
| Abjure | May send a summoned creature away. |
| Aid | Works as Bless, and gives 1d8 extra hit points. When it ends, any hit points above the normal maximum are lost. |
| Barkskin | Gives a base armour class (AC) of 6, and 1 better for every four levels. Saves are 1 better. |
| Bestow Curse | The victim is [Cursed](#status-effects) until somebody casts Remove Curse, unless they save. Dispel Magic doesn't help. |
| Bless, Curse | Bless helps your friends, as long as no enemy is close to them. Curse weakens your enemies. See [Blessed and Cursed](#status-effects). |
| Blood Flow | Heals a friend for 2d6. An enemy is paralysed for 1d4 rounds, unless they save. In Shattered Lands you click a portrait, in Wake a place on the map. |
| Cause Blindness or Deafness, Cause Disease | The target is blinded, or diseased, unless it saves. Cure Blindness or Deafness and Cure Disease help, and so can [a rest](#resting). |
| Cause Fear | A living target runs away for 1d4 rounds, unless it saves. |
| Charm Person or Mammal | The target fights for you, unless it saves. |
| Cloak of Bravery | Ends somebody's fear and keeps them from the next one. They also have +4 on saves against fear. |
| Cloak of Fear | The first enemy to hit you runs away, unless it saves. |
| Condense | Does 3d6 crushing damage. |
| Conjure Lesser Elemental, Conjure Elemental | Calls an elemental that fights for you, for ten rounds and one more for each level. In Wake, Conjure Water Elemental lasts ten rounds for each level. |
| Cure Light Wounds, Cause Light Wounds | Heals 1d8, or does as much damage. |
| Cure Serious Wounds, Cause Serious Wounds | Heals 2d8+1, or does as much damage. |
| Cure Critical Wounds, Cause Critical Wounds | Heals 3d8+3, or does as much damage. |
| Deflection | Stops missiles and breath, but not spells, for 5d3 rounds and one more for each level. Only you are protected. |
| Dehydrate | Does 2d6 damage and 1 more for each level. |
| Dispel Evil | Makes your AC 7 better: against evil creatures in Shattered Lands, and against summoned ones in Wake. |
| Dispel Magic | Tries to end each magical effect on the target, one by one. |
| Dust Cloud | Raises a screen of dust. In Wake nobody can see or shoot through it. |
| Dust Devil | Calls a small whirlwind that fights for you. |
| Entangle | Whoever fails a save can't move for ten rounds. |
| Find Traps | Lets whoever has it on them find traps, for 30 rounds. |
| Flame Strike | Does 6d8 fire damage, or half with a save. |
| Focus Heat | Does 2d6 fire damage and 1 more for each level, or half with a save. |
| Free Action | Frees somebody who is Stuck or Slowed. It ends paralysis too, but not if they are also poisoned. |
| Hold Person | A person of human size or smaller can't move for two rounds per level, unless they save. It doesn't work on thri-kreen. |
| Insect Plague | Nobody inside it can cast. Each round, whoever fails a save loses 1 HP and is afraid. |
| Invisibility to Undead | The undead don't notice you until you attack or cast at an enemy. |
| Ironskin | Stops one blow for each level. Fire and other magic still do damage, and use up a blow too. |
| Magical Stone | Gives you three stones to throw. You roll to hit with each. A hit does 1d4, and twice as much to the undead. |
| Magical Vestments | Gives AC 5, and 1 better for every three levels above 5. |
| Negative Plane Protection | Works once, against the draining touch of an undead. If you save against death, it drains nothing, and the undead takes 2d6 damage. |
| Poison, Neutralize Poison | Poison is [deadly](PLAYER-GUIDE.md#healing-and-poison) to a target that fails its save. Neutralize Poison cures it. |
| Prayer | Your side's attacks, damage and saves are 1 better, and the enemies' 1 worse. |
| Produce Fire | Does 1d6 fire damage in a small area. The fire burns for one round. |
| Protection from Evil | Makes AC and saves 2 better against evil creatures. Protection from Evil 10' Radius also does this for friends close by. |
| Protection from Lightning | Makes saves against lightning 4 better, and halves damage that is lightning alone. |
| Quicksand | Lasts 5d3 rounds. Whoever is inside is caught each round, with no save. |
| Raise Dead | Brings [a dead companion](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead) back to life, but not an elf. They come back with 1 less CON. If the roll fails, they are lost for good. |
| Remove Curse | Ends Curse and Bestow Curse. |
| Remove Fear | Ends fear. |
| Remove Paralysis | Ends slowing. It ends paralysis too, but not if they are also poisoned. |
| Resist Cold, Resist Fire, Protection from Fire | Makes saves against that element 3 better (4 against fire in Wake), and halves damage that is of that element alone. |
| Shillelagh, Flame Blade, Spiritual Hammer | Gives you [a magic weapon](#weapons-made-by-a-spell): a club, a blade of fire or a hammer. |
| Slay Living | Kills the target. If it saves against death, it takes half of 4d8 damage instead. |
| Summon Insects | In Shattered Lands a swarm fights for you for one round per level. In Wake it is a cloud that hurts those inside and stops them from casting. |
| Wall of Fire | Does 4d4 damage and 1 more for each level. |

#### Weapons made by a spell

In Shattered Lands your right hand must be empty for Shillelagh, Flame Blade and Spiritual Hammer. In Wake of the Ravager either hand will do for the first two,
and Spiritual Hammer goes into the missile slot. The weapon is gone when a druid changes shape.

- **Shillelagh** makes a club. If the club is your [weapon spec or weapon of expertise](WEAPON-SPECS.md), that counts for it.
- **Flame Blade** makes a blade that counts as a long sword. It gives light and does 2 more damage to the undead.
- **Spiritual Hammer** makes a hammer that counts as a mace. It has +1 to hit and damage, +2 from level 7 and +3 from level 13. This is
  your highest class level, not the caster level. For a human only the present class counts.

#### Level 6

Clerics and druids can cast these ten from class level 11, and a Crusader [from level 12](KITS.md#kits-spell-slots). Shattered Lands has them from the mod. Wake had eight of them already, and the mod adds Restore Youth and Whirlwind.

- **Heal** (by touch) restores all hit points, and cures disease, blindness and Feeblemind. In Wake it leaves the target 1 to 4 hit points short of
  full health.
- **Harm** (by touch) leaves the victim with 1d4 hit points and a disease. There is no save. [Healers](KITS.md#healer) and
  [Lifebinders](KITS.md#lifebinder) never learn it.
- **Restore Youth** (by touch) takes back up to one year that magic added for each caster level. [It can kill, as Haste can](#haste-and-age).
- **Blade Barrier** does 8d8 damage to everyone in it or going through it, unless they save. It hurts your party too, and
  stays for 3 rounds per caster level.
- **Whirlwind** stays in one place for a round per caster level, and nothing can be shot or cast through it. When it appears, and at the start of
  each round, everyone in it takes 2d8, or half with a save. Whoever fails the save loses a turn too. It doesn't spare your party.
- **Wall of Thorns** does 8 plus the victim's AC, with no save, so good armour helps. In Shattered Lands it always does at least 1. It hurts your party too,
  and stays for 10 rounds per caster level.
- **Heartseeker** kills one creature in Shattered Lands, unless it saves against death. Then it takes half of 4d8. In Wake it makes a magic
  arrow for your bow, which can kill the creature it hits. Healers and Lifebinders never learn it there.
- **Water of Life** (by touch) moves somebody's wounds to you, and leaves you at least 5 hit points. In Wake of the Ravager it is called Waters of
  Life.
- **Fire Seeds** is one burst of 8d8 fire in Shattered Lands, or half with a save. In Wake you throw four acorns and aim each one. Each does
  2d8, or half with a save.
- **Sunstroke** paralyses one creature for two rounds per caster level, unless it saves. The heat does 1d4 damage each round until the creature is
  free.

#### Priest spells only in Wake

| <a id="cleric-spells-only-in-wake"></a>Spell | What it does |
|---|---|
| Air Lens | Burns a target with gathered sunlight. |
| Altruism | Gives your hit points to somebody else. You keep at least 5. |
| Bramblestaff, Magma Blade, Rainbow, Stone Shape | Makes a weapon for you: a spiked staff, a hot sword, a magic bow or a weapon of stone. |
| Channel Stench, Steal Breath | Stops casting: Channel Stench in a cone, and Steal Breath for one victim. |
| Confusion | Whoever fails a save, at −2, does [something at random](#status-effects) each turn. |
| Conjure Greater Elemental | Calls a stronger elemental that fights for you. |
| Create Smoke | Blinds everyone in the smoke. |
| Creeping Doom | Sends a deadly swarm at enemies. |
| Crumble | Does 1d6 damage to an undead for every 3 caster levels, 3d6 at most. The target gets no save. |
| Energy Drain | Takes a level from whoever you touch. Each level lost makes saves 2 worse, and losing the last one kills. |
| Restore | Ends a level drain. |
| Return to Earth | Turns one undead creature to dust after three rounds, unless it saves. |
| Firestorm | Does 2d8 fire damage and 1 more for each level, or half with a save. |
| Glass Storm | Cuts and blinds those inside. |
| Heat Exhaustion | Makes attacks and saves 2 worse, with no save. |
| Hesitation | Makes an enemy act later. |
| Lungs of Water | Drowns an enemy. |
| Music of the Spheres | Keeps its victims from attacking you. |
| Plant Growth | Holds enemies among the plants. |
| Protection from Weather | Makes saves against Lightning Bolt, Cone of Cold, Chain Lightning and Incendiary Cloud 6 better. |
| Intensification of Weather | Makes its victims' saves against the same four spells 20 worse. |
| Quench Fire | Puts out ordinary fires. |
| Sanctuary | An enemy must save to choose you as its target, for two rounds and one more per level. It ends when you attack. |
| Sand Spray | Whoever fails a save takes 1d10 damage and is blind for 1d6 rounds. |
| Sandstorm | Does 2d6 damage, or half with a save. |
| Scirocco | Burns enemies with a hot wind. |
| Silence 15' Radius | Nobody inside it can cast. |
| Soothe | Gives extra hit points for a time, but −2 to hit. |
| Spike Growth, Spike Stones | Covers the ground with spikes. Keep your party off it. Spike Growth does 2d4 damage and makes whoever fails a save move a third slower. |
| Strength of One | Gives the whole party the STR of its strongest member. |
| Sunray | Blinds whoever fails a save for 1d3 rounds, and hurts the undead as well. |
| Symbol of Hopelessness | Its victims can't attack. |
| Symbol of Pain | Its victims have −4 to hit and 2 less DEX, for 20 to 200 rounds. |
| Symbol of Persuasion | Its victims fight for you, for 20 to 200 rounds. |
| Thorns of Binding | Holds its victims for ten rounds, and ten more for each level. |

#### Levels 8 to 10 in Wake

- <a id="other-high-spells-in-wake"></a>**Reverse Winds** gives every missile shot into, out of or inside its area −5 to hit, for 100 rounds per caster level. Neither side is spared.
- **Disruption** stops the enemies it reaches from casting for the rest of the fight, with no save. It spreads from the point you click, so aim at
  the middle of them.
- **Insect Host** does 5 damage each round to everyone in its area, and they can't cast in that round.
- **Mountainous Barrier** raises a wall of rock, as Wall of Stone does. Everyone standing where it rises takes 10d6 damage, or nothing with a save
  against paralysis. The rock sinks again after a day.
- **Shooting Stars** does 6d10 to everyone in a wide area, or half with a save at −4. A star then strikes each of up to four enemies there for 48
  more, with no save.
- **Storm of Vengeance** is a cloud that stays for 10 rounds and acts at the start of each. First its acid does 1d4+1 to everyone under it. The
  next round lightning strikes up to six enemies for 8d8, or half with a save. Then hail does 3d10 to everyone. After that nobody under
  it can cast, and no missile shot into or out of it hits. Aim your other spells before you call it: the storm can hide the target.
- **Elemental Swarm** calls one great elemental of the caster's element, with 100 hit points or more. It leaves when the fight ends. You can
  only have one summoned creature at a time.

## Turning the undead

<a id="adds-turning-table"></a>A cleric can drive the undead away. Click **Turn Undead** in the USE window. It uses no slot, but it takes the whole turn, and outside a
fight it starts one.

The game rolls a d20 for each undead in reach. To see what it needs, find the undead's [hit dice](PLAYER-GUIDE.md#glossary) on the left of
the table and your cleric's level at the top. At night every undead counts as one hit die more.

- **If the roll is high enough**, the undead flees for 3d4 rounds.
- **If it is too low**, this cleric can't try again on that undead in this fight. Another cleric can.
- **T** means that the undead flees without a roll, and **D** that it is destroyed. **D\*** destroys up to 2d4 more of its kind in reach as well.
- **Dashes** mean that there is no chance.

[Magic resistance](PLAYER-GUIDE.md#glossary) can protect an undead before the roll.

| Hit dice \ cleric level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10-11 | 12-13 | 14+ |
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

## Psionics

Psionics are powers of the mind, and everyone in the party has some. You [pick them when you make a character](CHARACTERS.md#on-the-creation-screen)
and [use them like spells](#casting-a-spell). Each use costs psionic strength points (PSP).
A psionicist's [proficiencies](CHARACTERS.md#proficiencies) can raise the scores, the PSP and the damage.

Every power has a score, and the game rolls a d20 for each use. The power works if the roll is no higher than the score.
A 1 always works and a 20 always fails. If it fails, you pay half the cost, rounded down. For Domination and Mass Domination
that is half of the lowest cost, so 1 PSP. For Enhanced Strength it is nothing.
The tables below give the score. "CON − 3" means your [Constitution](CHARACTERS.md#ability-scores) minus 3, so with CON 15 the power works on a roll of 12 or less.
If you pick a power that you already know, its score goes up by 1.

Some powers also cost PSP each round, until you [stop them](PLAYING-WITH-THE-MOD.md#what-the-screens-show) or run short.
You get back 1 PSP every five minutes of game time, also when you travel or wait. A [rest](#resting) gives you all of them back.

The powers come in three disciplines:

*Psychokinesis.* Mind over matter. The psionicist throws force at a foe, hurls things or tears
them apart, holds a body still, and raises a barrier against blows.

*Psychometabolism.* Mind over body. The psionicist turns flesh into armour or a weapon, grows
stronger and faster, heals wounds and disease, and draws life from others or lends it to them.

*Telepathy.* Mind against mind. The psionicist dominates foes or strikes at their minds, defends
against such attacks, and hides from sight.

The costs are the same in both games. Some [psionicist kits](KITS.md#psionicist-kits) change them.
Domination costs more against a target of a higher level, and USE shows the least it can cost.

**Psychokinesis**

| Power | Score | PSP | Per round | Effect |
|---|---|---|---|---|
| Detonate | CON − 3 | 18 | | Does 1d10 to one target. The most fragile thing the target wears may break. A plain item breaks 70% of the time. |
| Disintegrate | WIS − 4 | 40 | | Kills the target with 10,000 damage, unless it saves against death. |
| Project Force | CON − 2 | 10 | | Does 1d6 plus the target's AC, or half if it saves against breath. |
| Ballistic Attack | CON − 2 | 5 | | Does 1d6 if you hit. |
| Control Body | CON − 2 | 8 | | The target fights for you for five rounds at −6 to hit, unless it saves against paralysis. |
| Inertial Barrier | CON − 3 | 7 | 5 | [Weakens missiles, fire, acid, gas and some breath](#wizard-spells) for everyone within 3 yards. |

**Psychometabolism**

| Power | Score | PSP | Per round | Effect |
|---|---|---|---|---|
| Animal Affinity | CON − 4 | 15 | 4 | You grow claws that do at least 1d10 damage. |
| Energy Containment | CON − 2 | 10 | | For ten rounds, a save stops all damage from fire, cold and electricity. Your save's d20 counts double, and a failed save still halves the damage. |
| Life Draining | CON − 3 | 11 | | Takes 1d6 HP from a victim and heals you. If that is more than you need, you have up to 10 HP above your maximum for an hour. |
| Absorb Disease | CON − 3 | 12 | | Moves somebody's disease to you. |
| Adrenalin Control | CON − 3 | 8 | 4 | [Raises your STR](#wizard-spells). |
| Biofeedback | CON − 2 | 6 | 3 | Your AC is 1 better, and each hit does 2 less damage to you, but at least 1. |
| Body Weaponry | CON − 3 | 9 | 4 | Your bare arm does as much damage as a broadsword: 2d4, or 1d6+1 against a large foe. |
| Cell Adjustment | CON − 3 | 5 | | Heals 1d4 and cures disease. |
| Displacement | CON − 3 | 6 | 3 | Your AC is 2 better. |
| Enhanced Strength | WIS − 3 | (24 − STR) × 2 | 8 | Raises your STR to 24, unless it is higher already. |
| Flesh Armor | CON − 3 | 8 | 4 | Your skin turns into armour. It counts if it is better than the armour you wear. The table below gives its AC. |
| Graft Weapon | CON − 5 | 10 | 1 | Your weapon has +1 to hit and +1 damage. Meanwhile you can't pick pockets or locks, or climb. |
| Lend Health | CON − 1 | 4 | | Heals somebody with your own HP. You keep at least 5. |
| Share Strength | CON − 4 | 6 | 2 | Until it ends, you give up 2 STR for each point somebody else gains. You keep at least 3, and they can't pass 24. |

**Telepathy**

| Power | Score | PSP | Per round | Effect |
|---|---|---|---|---|
| Domination | WIS − 4 | 3, 8, 13 or 18 | | In a fight, charms the target for five rounds unless it saves. |
| Mass Domination | WIS − 6 | 3, 8, 13 or 18 | | Up to five targets fight for you for ten rounds. Each can save. You pay once. |
| Psychic Crush (attack) | WIS − 4 | 7 | | The target takes 1d8, unless it saves. |
| Superior Invisibility | INT − 5 | 5 | 5 | You stay invisible until you have attacked 15 times. |
| Ego Whip (attack) | WIS − 3 | 4 | | The target can't attack or cast harmful spells for 1d4 rounds. |
| Id Insinuation (attack) | WIS − 4 | 5 | | Paralyses the target for 1d4 rounds of a fight. |
| Mind Bar | INT − 2 | 6 | 4 | You have 75% more resistance to spells on the mind, and Domination and Mass Domination fail on you three times in four. Other powers get through. |
| Psionic Blast (attack) | WIS − 5 | 10 | | The target falls to one fifth of its maximum HP, unless it saves. See below. |
| Synaptic Static | INT − 4 | 15 | 10 | Any power that a friend or a foe uses within 90 yards may fail. You can't use your other powers meanwhile. |

A thri-kreen's Animal Affinity and Body Weaponry change its claws, not its bite.
The victim of Psionic Blast only imagines the damage. When the fight ends, party members who are Okay or Out Cold get the HP back.
Until then, a hit that would kill them only knocks them out. Disintegrate still kills them.

**Flesh Armor's AC** depends on the d20 that you roll to use the power. If you roll exactly your score, the AC is 1 better than in this table:

| Your roll | 1 | 2 | 3–4 | 5–6 | 7–8 | 9–10 | 11 or more |
|---|---|---|---|---|---|---|---|
| AC | 9 | 8 | 7 | 6 | 5 | 4 | 3 |

**Telepathic defences** work by themselves against the four powers marked "attack". You don't have to use them.
For each attack the game takes the best one that guards the victim and can be paid for. If two are equally good, it takes the cheaper.
Everyone has Mind Blank, which costs nothing.

| Defence | Score | PSP | Guards |
|---|---|---|---|
| Tower of Iron Will | WIS − 2 | 6 | its owner |
| Mental Barrier | WIS − 2 | 3 | its owner |
| Intellect Fortress | WIS − 3 | 4 | its owner, and the party members a square from it (its owner pays) |
| Thought Shield | WIS − 3 | 1 | its owner |
| Mind Blank | WIS − 7 | none | everyone, always on |

## Status effects

![Active spells on the Effects screen](docs/new-spells-effects.png)

| Effect | What it does |
|---|---|
| Blessed, Cursed | Bless gives +1 to hit and on saves. A curse ends it and gives −1 to hit. Curse lasts six rounds, and Bestow Curse lasts until Remove Curse. A Bless cast on somebody cursed makes up for the −1 while it lasts. |
| Hasted | You have twice the movement and attacks, and +2 initiative. [Haste can kill](#haste-and-age). |
| Slowed | You have half the movement and attacks, and lose every other turn. You have −4 to hit and −2 initiative, and your AC is 4 worse. |
| Paralyzed | You lose every turn and fail every save. Every attack on you hits. |
| Petrified (in Wake of the Ravager) | You are made of stone and lose every turn [until you are freed](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead). |
| Stuck, in a Web for example | You can't move until the spell ends or somebody casts Free Action on you. You get out of a Web after 3 rounds with STR 18 or more, and after 5 rounds with STR 13 to 17. |
| Tangled by [cahulaks](PLAYER-GUIDE.md#cahulaks) | You lose your next turn. |
| Nauseated by a [stinkpot](PLAYER-GUIDE.md#stinkpots) | You have −2 to hit. |
| Afraid | You run away, and can't attack or cast. |
| Charmed | You fight for whoever cast the spell. |
| Confused | What you do each turn is random. You may run away, do nothing, fight for either side or act as usual. |
| Berserk | Each turn it is random which side you fight for, and you can't cast. If the cause is Tenser's Transformation, you still control the character. |
| Can't attack | You can't attack or cast spells that harm. |
| Blind | Your AC is 4 worse and you have −2 initiative. You can't cast spells that need sight. |
| Acid | You take 2d4 damage each round. |
| Poisoned | You die if time passes outside a fight, in a rest for example, before you get [a cure](PLAYER-GUIDE.md#healing-and-poison). |
| Stoneskin, Mirror Image | They protect you from [a number of hits](#wizard-spells). |
| Invisible | Enemies who can't see you have −4 to hit you. Invisibility ends when you attack or cast a spell that harms. Improved Invisibility doesn't end then. |

## The mod's new spells

<a id="new-wizard-spells"></a><a id="new-wizard-spells-in-wake"></a><a id="new-priest-spells"></a>The mod adds 30 spells to the games. They are in ***bold italics*** in the tables above.

| Game | Wizard spells | Priest spells of level 6 |
|---|---|---|
| Both | Cat's Grace, Erdlu Claw, Fogbolt, Friends, Reflected Image, Spook | Restore Youth, Whirlwind |
| Shattered Lands | | Blade Barrier, Fire Seeds, Harm, Heal, Heartseeker, Sunstroke, Wall of Thorns, Water of Life, which Wake already had |
| Wake of the Ravager | Mislead (level 6), and of levels 8 and 9 Immunity to Undeath, Iron Body, Laeral's Invisible Blade, Lightning Storm, Mystic Shield, Sunburst, Sunstrike, Tempest, Volcanic Circle | and above level 6 Elemental Swarm, Mountainous Barrier, Shooting Stars, Storm of Vengeance |

**How you learn them.** Priests know their new spells as soon as they have a slot for them. Preservers and [Shinobi](KITS.md#shinobi)
[pick theirs](#learning-preserver-spells), at creation or at a new level. A preserver can also learn the six of levels 1 and 2 from a scroll in Shattered
Lands, or a spellbook in Wake. A Shinobi can learn four of them that way, but not Cat's Grace and Erdlu Claw. This is where they are (shop spoilers):

- **In Shattered Lands**, [defilers' bodies](ITEMS.md#defilers-scrolls) may hold one, and [Celgor](PEOPLE.md#celgor-in-the-slave-pens) sells Cat's Grace.
- **In Wake of the Ravager**, [Notaku in Tyr](ITEMS-RAVAGER.md#scrolls-spellbooks-bracelets-potions-and-fruit-in-the-sequel) sells a spellbook of each.

The new spells come with the **New spells** box on [the Loader's Options tab](LOADER.md#the-options-tab-at-a-glance), which is ticked at first.
