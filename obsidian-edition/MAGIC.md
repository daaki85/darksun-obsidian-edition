# Obsidian Edition: magic

This page tells how to cast spells, who can learn which, and what they do. It covers **Shattered Lands** and
**Wake of the Ravager**, and says where the two differ.

## Contents

- [Cast a spell](#magic) or [learn one](#learning-preserver-spells)
- [Count your slots](#spell-slots) and [rest](#resting)
- [Find a spell by class and level](#spell-lists)
- [Aim and resist spells](#how-spells-work), [turn undead](#adds-turning-table) or [check an effect](#status-effects)
- [See the spells that the mod adds](#the-mods-new-spells)
- [Spell effects](#spell-effects), [cleric spells](#cleric-spells) and [psionic powers](PLAYER-GUIDE.md#psionics)

## Magic

1. In a fight, wait for the turn of the person who is to cast. Then press **U** or click **USE**. Outside a fight, press **U** and click
   the person's portrait in the window.
2. Choose **MAGE** for wizard spells, **CLERIC** for priest spells or **PSIONIC** for mental powers. Click **LEVEL** until you
   see the page you want. The game remembers your last page.
3. Point at an icon to see its name, and right-click it for a description. In Wake of the Ravager, click the description to close it.
   A spell whose icon is crossed out can't be cast now ([why](#how-spells-work)).
4. Left-click the icon to cast. What comes next depends on the spell:
   - A spell on yourself takes effect at once.
   - If the window stays open, click the portrait of the person it is for. Cure Light Wounds works like this.
   - If the map comes back, click a creature inside the ring, or put the box over the place you want. Most area spells hit friends too, and
     the caster.
   - For a spell that works by touch, stand next to the creature first.
   - In Wake of the Ravager a wall needs two clicks, one for each end.

Look up [cleric spells](#cleric-spells) or [psionic powers](PLAYER-GUIDE.md#psionics) by name.

### Spell slots

Each spell you cast uses up one **slot** of its spell level. You don't have to prepare spells: a slot casts any spell you
know of its level. With two slots left you can cast the same spell twice. The USE window shows how many are left, and a [rest](#resting) fills them
all again. Psionic powers have no slots. They use mental energy (PSP).

In the tables below, find the level of your class on the left and read across to your class. **4 2 1** means four slots of spell level 1,
two of level 2 and one of level 3, and a dash means none. With several classes you have the slots of each. Priest spells and wizard spells are counted separately.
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

In Wake of the Ravager it goes on like this from level 11. Each column ends at the [highest level](CHARACTERS.md#in-wake-of-the-ravager) of that class.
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

**A thief in Wake of the Ravager** learns illusions from level 21, one at each new level. Spellbooks teach more, if the thief can read them,
[as with a Shinobi](KITS.md#shinobi). The spells are on the MAGE page. A thief's caster level for them is the thief level minus 14, so a thief of level 21 casts at
level 7. A thief who is also a preserver uses the preserver level instead.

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

- **Level 1:** Color Spray, Wall of Fog, Reflected Image, Spook
- **Level 2:** Invisibility, Mirror Image, Blur
- **Level 3:** Blink, Protection from Normal Missiles
- **Level 4:** Improved Invisibility, Fear, Rainbow Pattern
- **Level 5:** Summon Shadow
- **Level 6:** Mislead

A [Shinobi](KITS.md#shinobi) also learns Mass Invisibility, of level 7.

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

### Learning preserver spells

A preserver [picks the first spells](CHARACTERS.md#on-the-creation-screen) when you make the character, and one more at every new level.
A [Scholar](KITS.md#scholar) picks more.

You can also learn from scrolls in Shattered Lands and from spellbooks in Wake of the Ravager. Right-click one in the inventory and click the spell's
icon. In Wake you can't do it in a fight or while a shop is open. A scroll there casts its spell once, and teaches nothing. You can learn a spell of a higher level than you can cast yet. It waits until you reach
that level. The line below the character's picture shows what came of the try:

- **YOU FAIL TO LEARN THE SPELL:** the scroll is used up for nothing.
- **TOO MANY SPELLS OF THAT LEVEL:** you know as many spells of this level as your INT allows, and you keep the scroll. At a new level you
  can't pick a spell of a full level either.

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

Search the bodies of defilers, the enemy wizards. In each fight, every one of them has a 5% chance to carry such a scroll. In Wake of the Ravager it
is a spellbook.

### How spells work

If someone can't cast, look at the slots left, at the [armour](CHARACTERS.md#what-each-class-may-use) worn, and at whether
[a hit has stopped the casting](PLAYER-GUIDE.md#initiative) this round.

**Caster level.** Many spells get stronger with the caster's level. This is your level in the class that the spell belongs to.

- A ranger's caster level is the ranger level minus 7, and at most 9. For a Seeker it is the level minus 5, and at most 11. For a Justifier it is the level minus 9, and at most 7.
- A priest of fire casts [1 level higher by day](CHARACTERS.md#cleric) under the open sky.
- A Fireball or a Lightning Bolt does 1d6 for each caster level, 10d6 at most. ([What 10d6 means](PLAYER-GUIDE.md#glossary).)
- How long a spell lasts often grows with the level too. A round is one minute.

Anyone who is Out Cold or Paralyzed gets no saving throw, and takes the most damage that the dice can do.

**Some spells must hit first.** You roll against the target's [armour class](PLAYER-GUIDE.md#hitting), as with a weapon. If you miss, the spell does nothing but
still uses the slot. After a hit the target may still get a [saving throw](PLAYER-GUIDE.md#saving-throws), a roll to escape the spell or to suffer
less from it.

- **Missiles:** Acid Arrow, Turn Pebble to Boulder, Magical Stone, Condense and Minute Meteors. Your DEX counts for them. Acid Arrow uses
  the THAC0 of a fighter of your level. Minute Meteors are five globes. You roll to hit for each of them, at +2, and each one that hits does 1d4 damage.
- **Hostile touches:** Chill Touch, Shocking Grasp, Vampiric Touch, the Cause Wounds spells, Cause Disease and Poison. Your STR counts for them.
- **No attack roll** is needed for Magic Missile, Flame Arrow, a spell over an area or in a cone, a touch on one of your side or a psionic power
  other than Ballistic Attack. There can still be a saving throw, and a psionic power needs [a power check](PLAYER-GUIDE.md#psionics).

**Some creatures are immune to a spell.** It then does nothing, and no saving throw is rolled. The dice log tells why.

- **Hold Person and Charm Person** work only on people, not on monsters, thri-kreen or [anybody large](PLAYER-GUIDE.md#size). In Shattered Lands
  you lose the slot if you cast it on one of those. In Wake of the Ravager you can't pick a thri-kreen or a monster. Charm Person or Mammal works on beasts too, even large ones.
- **Free Action and Protection from Paralysis** protect a creature from being held or slowed. **Minor Globe of Invulnerability** protects it from spells of levels 1 to 3.
- **A high WIS** protects a creature from spells on the mind. WIS 19 protects it from those of level 1, WIS 20 from those of level 2 as well, and so on. **A high INT** does the same
  against illusions.
- **A fire cleric** of level 5 or more takes no harm from fire in Shattered Lands. Poison, draining and mind spells [do nothing to the undead](PLAYER-GUIDE.md#monsters).

### Spell effects

#### Quick reference

Here are some wizard spells in short. There are tables for [cleric spells](#cleric-spells) and [psionic powers](PLAYER-GUIDE.md#psionics) too.

| Spell | What happens |
|---|---|
| Flaming Sphere | Does 2d4 fire damage, unless the target saves. |
| Solid Fog | Whoever is inside can't move for 1d3 rounds and one more for each caster level. |
| Minor Spell Turning | Turns spells of levels 1 to 3 back on their caster, for three rounds per caster level. |
| Turn Pebble to Boulder | Does 3d6+8 damage. |
| Stinking Cloud | Whoever is inside and fails a save [can't attack](#status-effects). The cloud lasts 1d4+1 rounds. |
| Confusion | Whoever fails a save is [Confused](#status-effects). The save is rolled once, when you cast the spell. |
| Chaos | Works like Confusion, but only warriors and creatures with INT below 5 or above 20 get a save. |
| Color Spray | Paralyses up to six creatures in a cone for 2d4 rounds. Only creatures above your level get a save. |
| Hold Undead | Holds up to three undead of your level or lower. Each gets a save. |
| Grease | Whoever stands in it rolls a save each round. If it fails, they slip and are Stuck for that round. |
| Flame Arrow | Shoots one bolt for every five caster levels, and at least one. You choose a target for each. A bolt does 1d6 damage and 4d6 fire damage, and the target gets no save. |
| Fire Shield | Halves the damage that fire and cold spells do to you, and gives you +2 on saves against both. Whoever hits you in melee takes damage too. |
| Blur | Attackers have −2 to hit you, and you have +1 on saves. |
| Shield | Gives you AC 4 and stops Magic Missile. |

#### Choosing a spell in combat

A monster's level, for these spells, is its [hit dice (HD)](PLAYER-GUIDE.md#glossary).

**Against many**

- **Cloudkill** works when it appears and again each round. It kills everything below level 4. Creatures of level 4 or 5 die too, unless they save against
  poison at −2. Higher ones take 1d10, or half with a save.
- **Rainbow Pattern** stays for 2d3 rounds. Everyone in it saves each turn, you too, or is paralysed for a round per caster level. Any damage
  frees them.

**Against one enemy**

- **Chill Touch** takes 1 STR for an hour, unless the victim saves. Every further touch takes 1 more. It doesn't hurt the undead, but they flee for
  1d4 rounds with no save.
- **Feeblemind** brings INT and WIS down to 3. The victim can't cast spells, and psionic powers fail and still cost half their PSP. Heal cures it.
  Dispel Magic doesn't.
- **Lower Resistance** takes 30% off a creature's magic resistance, and 1% more for each caster level. A second one counts only if it is stronger.

**Protecting the party**

- **Mirror Image** makes copies of the caster. Three times in four, a hit or an enemy's spell aimed at the caster alone hits a copy instead, and
  that copy is gone. The copies last until they are hit or dispelled. Your friends' spells always reach the caster. The mod's
  [Reflected Image](#new-wizard-spells) is a weaker spell of this kind, and the two replace each other.
- **Stoneskin** has 1d4 charges and one more for every two caster levels. Each weapon hit uses one charge and does no damage to you. Fire and other magic still
  do damage, and use up a charge too.
- **Armor** loses one charge for each hit that does damage. If a hit brings a power with it, such as acid, the two together use one charge. That goes for
  Stoneskin, Ironskin and the images too.
- **Protection from Normal Missiles** stops missiles and breath, but not spells. You cast it by touch, and it lasts ten rounds per caster level.
  **Deflection** does the same for the caster alone, for 5d3 rounds and one more for each caster level.
- **Inertial Barrier**, a psionic power, weakens missiles, fire, acid, gas and some breath weapons for everyone within 3 yards of you, as long as
  you keep it up. The game rolls the damage dice a second time and takes that roll off, so an arrow that does 1d6 does 1d6 less.

**For better scores**

- **Strength** adds 1d8 STR to a warrior, 1d4 to a wizard and 1d6 to anyone else, up to 24. Somebody with several classes gets the best of
  their dice. A second casting replaces the first. The power Adrenalin Control adds 1d6 STR, and with both on you only the higher one counts. The mod's new [Cat's Grace](#new-wizard-spells) works the same way for DEX: 1d8 for a thief, 1d4 for a priest and 1d6
  for anyone else. Friends adds 2d4 CHA.

**For a weapon in the hand**

These three need an empty hand, and end when a druid changes shape.

- **Shillelagh** makes a club. If the club is your [weapon spec or weapon of expertise](WEAPON-SPECS.md), that counts for it.
- **Flame Blade** makes a blade that counts as a long sword. It gives light and does 2 more damage to the undead.
- **Spiritual Hammer** makes a hammer that counts as a mace. It has +1 to hit and damage, +2 from caster level 7 and +3 from level 13.

#### AD&D's turning table

A cleric can drive the undead away. **Turn Undead** is a button in the USE window. It uses no slot, but it takes the whole turn, and outside a
fight it starts one. The game rolls a d20 for each undead in reach, after its magic resistance. The table shows the number that the roll must
reach, by the undead's hit dice (one more at night) and the cleric's level.

If the roll is high enough, the undead flees for 3d4 rounds. If it isn't, this cleric can't try it again in this fight, but another cleric can.
**T** means that the undead flees without a roll, and **D** that it is destroyed. **D\*** destroys up to 2d4 more of its kind in reach as well. Dashes
mean that there is no chance.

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

### Spell lists

The lists hold every spell, both those from the original games and those that the mod adds. [The mod's new spells](#the-mods-new-spells) also have a separate list.

**Preservers, the wizards, in Shattered Lands:**

| Level | Spells |
|---|---|
| 1 | Armor, Burning Hands, Charm Person, Chill Touch, Color Spray, Enlarge, Erdlu Claw, Fogbolt, Friends, Gaze Reflection, Grease, Magic Missile, Reflected Image, Shield, Shocking Grasp, Spook, Wall of Fog |
| 2 | Acid Arrow, Blur, Cat's Grace, Detect Invisibility, Flaming Sphere, Fog Cloud, Glitterdust, Invisibility, Mirror Image, Protection from Paralysis, Scare, Stinking Cloud, Strength, Web |
| 3 | Blink, Dispel Magic, Fireball, Flame Arrow, Haste, Hold Person, Hold Undead, Lightning Bolt, Minor Malison, Minute Meteors, Monster Summoning I, Protection from Normal Missiles, Slow, Spirit Armor, Vampiric Touch |
| 4 | Black Tentacles, Charm Monster, Confusion, Fear, Fire Shield, Ice Storm, Improved Invisibility, Minor Globe of Invulnerability, Minor Spell Turning, Monster Summoning II, Rainbow Pattern, Solid Fog, Stoneskin, Turn Pebble to Boulder, Wall of Fire, Wall of Ice |
| 5 | Chaos, Cloudkill, Cone of Cold, Conjure Elemental, Dismissal, Domination, Feeblemind, Hold Monster, Lower Resistance to Magic, Monster Summoning III, Summon Shadow, Wall of Force, Wall of Stone |

**Priests** are the clerics, druids and rangers. They get the common spells in the first table, and those of their element in the second. An
Elementalist gets two elements. A cleric with the [Healer](KITS.md#healer) kit gets the druids' column as well. A Healer and a
[Lifebinder](KITS.md#lifebinder) never learn [Cause Wounds, Poison and spells like them](KITS.md#healer). [What the spells do](#cleric-spells) is further down.

| Level | Every priest | Druids only |
|---|---|---|
| 1 | Bless, Cause Fear, Cause Light Wounds, Cure Light Wounds, Curse, Entangle, Invisibility to Undead, Protection from Evil, Remove Fear, Shillelagh | |
| 2 | Aid, Barkskin, Charm Person or Mammal, Find Traps, Hold Person, Spiritual Hammer | |
| 3 | Bestow Curse, Cause Blindness or Deafness, Cause Disease, Cure Blindness or Deafness, Cure Disease, Dispel Magic, Magical Vestments, Negative Plane Protection, Prayer, Remove Curse, Remove Paralysis | |
| 4 | | Abjure, Cause Serious Wounds, Cloak of Bravery, Cloak of Fear, Cure Serious Wounds, Free Action, Neutralize Poison, Poison, Protection from Evil 10' Radius |
| 5 | | Cause Critical Wounds, Cure Critical Wounds, Dispel Evil, Raise Dead, Slay Living |
| 6 | | Harm, Heal, Restore Youth |

**The elements' spells in Shattered Lands:**

| Level | Air | Earth | Fire | Water |
|---|---|---|---|---|
| 1 | | Magical Stone | | |
| 2 | Dust Devil | Dust Devil | Flame Blade, Resist Cold, Resist Fire | |
| 3 | Conjure Lesser Air Elemental, Summon Insects | Conjure Lesser Earth Elemental | Conjure Lesser Fire Elemental, Protection from Fire | Conjure Lesser Water Elemental |
| 4 | Dust Cloud, Protection from Lightning | Condense, Dust Cloud | Focus Heat, Produce Fire | Blood Flow, Dehydrate |
| 5 | Conjure Air Elemental, Deflection, Insect Plague | Conjure Earth Elemental, Ironskin, Quicksand | Conjure Fire Elemental, Flame Strike, Wall of Fire | Conjure Water Elemental, Quicksand |
| 6 | Blade Barrier, Whirlwind | Heartseeker, Wall of Thorns | Fire Seeds, Sunstroke | Heartseeker, Water of Life |

#### Wake of the Ravager

Some names differ a little in Wake of the Ravager. Flame Arrow is Flaming Arrow there, for example.

**Preservers** have the spells of the list above, without Monster Summoning I to III and Black Tentacles. At level 4 they also have Otiluke's
Resilient Sphere, Psionic Dampener and Spider Strand. Above level 5 they have these:

| Level | Spells |
|---|---|
| 6 | Anti-Magic Shell, Chain Lightning, Death Fog, Death Spell, Disintegrate, Flesh to Stone, Globe of Invulnerability, Improved Haste, Improved Slow, Mislead, Monster Summoning IV, Reincarnation, Stone to Flesh, Tenser's Transformation |
| 7 | Conjure Greater Elemental, Control Undead, Delayed Blast Fireball, Finger of Death, Force Cage, Mass Invisibility, Monster Summoning V, Mordenkainen's Sword, Power Word Stun, Prismatic Spray, Spell Turning |
| 8 | Bigby's Clenched Fist, Incendiary Cloud, Iron Body, Laeral's Invisible Blade, Lightning Storm, Mass Charm, Mind Blank, Monster Summoning VI, Mystic Shield, Otiluke's Telekinetic Sphere, Otto's Irresistible Dance, Power Word Blind, Prismatic Wall, Spell Immunity, Sunburst, Sunstrike |
| 9 | Bigby's Crushing Hand, Crystal Brittle, Immunity to Undeath, Level Drain, Meteor Swarm, Monster Summoning VII, Mordenkainen's Disjunction, Power Word Kill, Prismatic Sphere, Tempest, Time Stop, Volcanic Circle |

**Priests** have the common spells above and these more. The page on the second game tells [what the mod changes there](RAVAGER.md#every-feature-in-the-sequel).

| Level | Every priest, more | Druids only, more |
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

**The highest levels**, from class level 20:

| Level | Spells |
|---|---|
| Preserver 10th | Dome of Invulnerability, Magical Plague, Wall of Ash |
| Cleric 8th | Reverse Winds (every element) |
| Cleric 9th | Disruption (air), Mountainous Barrier (earth), Shooting Stars (fire), Storm of Vengeance (water) |
| Cleric 10th | Insect Host (air), Elemental Swarm (every element) |

#### Other high spells in Wake

**Spells of levels 6 to 9**

- **Improved Haste** doubles one creature's movement and attacks for a round per caster level, and lets it act first each round. It also adds
  4 DEX, up to 25. Unlike Haste, it doesn't age anybody. On someone who is slowed, all it does is end the slow.
- **Flesh to Stone** turns a creature to stone until the fight ends, unless it saves. An enemy of stone must still be struck down to end the fight.
  **Stone to Flesh** sets somebody free.
- **Prismatic Spray** strikes each creature in its cone with one of seven rays, and one creature in eight with two. Red, orange and yellow do 20, 40
  and 80 damage, or half with a save. Green kills, or does 20 with a save. A save stops the other three: blue turns the victim to stone, indigo
  drives it mad, and violet sends it away for good. Creatures below 8 hit dice are blinded for 2 to 8 rounds as well. Your party recovers
  from the stone and the madness when the fight ends.
- **Mass Charm** doesn't affect your side.
- **Bigby's Clenched Fist** is a giant fist that fights for you at your full level.
- **Control Undead** makes up to three undead fight for you, unless they save. It lasts 3d4 rounds and one more for each caster level.
- **Death Fog** does 1d8 each round to everyone in it, with no save. Keep your party out of it.
- **Delayed Blast Fireball** goes off at once, in spite of its name. It does 1d6+1 for each caster level, 10 dice at most, or half with a save.
- **Incendiary Cloud** burns for 1d2 each round for every two caster levels, 5d2 at most, or half with a save.
- **Prismatic Wall** hurts every enemy that crosses it, but not your party. It does 20, 40 and 80 damage. Then comes a poison that kills, or does
  10 with a save, and last the enemy may turn to stone. There is a save against each.
- **Prismatic Sphere** works like the wall, and also does 10d8 to everyone in it at the start of each round, with no save. That includes your party.
- **Level Drain** takes two levels from a creature, which then has −4 on its saves. A creature of level 1 dies.
- **Mordenkainen's Disjunction** dispels magic on everyone in a wide area, your friends too.

**Spells of levels 8 to 10 from class level 20**

- **Dome of Invulnerability** keeps spells of levels 1 to 4 away from the caster, but not from friends standing close.
- **Magical Plague** stops everyone in its area from casting for a round per caster level, unless they save.
- **Wall of Ash** kills whoever stands in it or crosses it, unless they save against death at +6. Keep your party away from it.
- **Reverse Winds** gives every missile shot into, out of or inside its area −5 to hit, for 100 rounds per caster level. Neither side is spared.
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
- **Rift** is for monsters only. It gives the undead nine times their hit points as extra health.

### The mod's new spells

The mod adds 30 spells to the games. All of them are in this table:

| Spell | Level | Who learns it | Game |
|---|---|---|---|
| [Erdlu Claw](#new-wizard-spells) | wizard 1 | preservers | both |
| [Fogbolt](#new-wizard-spells) | wizard 1 | preservers, Shinobi | both |
| [Friends](#new-wizard-spells) | wizard 1 | preservers, Shinobi | both |
| [Reflected Image](#new-wizard-spells) | wizard 1 | preservers, Shinobi, and thieves in Wake | both |
| [Spook](#new-wizard-spells) | wizard 1 | preservers, Shinobi, and thieves in Wake | both |
| [Cat's Grace](#new-wizard-spells) | wizard 2 | preservers | both |
| [Mislead](#new-wizard-spells-in-wake) | wizard 6 | preservers, Shinobi, thieves | Wake of the Ravager |
| [Iron Body](#new-wizard-spells-in-wake) | wizard 8 | preservers | Wake of the Ravager |
| [Laeral's Invisible Blade](#new-wizard-spells-in-wake) | wizard 8 | preservers | Wake of the Ravager |
| [Lightning Storm](#new-wizard-spells-in-wake) | wizard 8 | preservers | Wake of the Ravager |
| [Mystic Shield](#new-wizard-spells-in-wake) | wizard 8 | preservers | Wake of the Ravager |
| [Sunburst](#new-wizard-spells-in-wake) | wizard 8 | preservers | Wake of the Ravager |
| [Sunstrike](#new-wizard-spells-in-wake) | wizard 8 | preservers | Wake of the Ravager |
| [Immunity to Undeath](#new-wizard-spells-in-wake) | wizard 9 | preservers | Wake of the Ravager |
| [Tempest](#new-wizard-spells-in-wake) | wizard 9 | preservers | Wake of the Ravager |
| [Volcanic Circle](#new-wizard-spells-in-wake) | wizard 9 | preservers | Wake of the Ravager |
| [Harm](#new-priest-spells) | priest 6 | druids | new in Shattered Lands |
| [Heal](#new-priest-spells) | priest 6 | druids, Healers | new in Shattered Lands |
| [Restore Youth](#new-priest-spells) | priest 6 | druids, Healers | both |
| [Blade Barrier](#new-priest-spells) | priest 6 | clerics and druids of air | new in Shattered Lands |
| [Whirlwind](#new-priest-spells) | priest 6 | clerics and druids of air | both |
| [Wall of Thorns](#new-priest-spells) | priest 6 | clerics and druids of earth | new in Shattered Lands |
| [Heartseeker](#new-priest-spells) | priest 6 | clerics and druids of earth or water | new in Shattered Lands |
| [Water of Life](#new-priest-spells) | priest 6 | clerics and druids of water | new in Shattered Lands |
| [Fire Seeds](#new-priest-spells) | priest 6 | clerics and druids of fire | new in Shattered Lands |
| [Sunstroke](#new-priest-spells) | priest 6 | clerics and druids of fire | new in Shattered Lands |
| [Mountainous Barrier](#other-high-spells-in-wake) | priest 9 | clerics of earth | Wake of the Ravager |
| [Shooting Stars](#other-high-spells-in-wake) | priest 9 | clerics of fire | Wake of the Ravager |
| [Storm of Vengeance](#other-high-spells-in-wake) | priest 9 | clerics of water | Wake of the Ravager |
| [Elemental Swarm](#other-high-spells-in-wake) | priest 10 | every cleric | Wake of the Ravager |

The eight that are new in Shattered Lands were already in the original Wake of the Ravager.

**When you can cast them.** You need a [slot](#spell-slots) of the spell's level. With [some kits](KITS.md#kits-spell-slots) it comes later:

| Spell level | Preserver | Cleric, druid | Shinobi | Thief, in Wake |
|---|---|---|---|---|
| 1 | from level 1 | | from level 6 | from level 21 |
| 2 | from level 3 | | | |
| 6 | from level 12, in Wake | from level 11 | from level 23, in Wake | from level 27 |
| 8 | from level 16, in Wake | | | |
| 9 | from level 18, in Wake | cleric from level 23, in Wake | | |
| 10 | | cleric from level 26, in Wake | | |

**How you learn them.** Priests know their new spells as soon as they have a slot for them. Preservers and Shinobi
[pick theirs](#learning-preserver-spells), at creation or at a new level. A thief in Wake learns [one at each level](#spell-slots) from 21.
You can also learn the first six in the table from a scroll in Shattered Lands, or a spellbook in Wake (story spoilers):

- **In Shattered Lands**, [defilers' bodies](ITEMS.md#the-mods-new-items) may hold one, and [Celgor](PEOPLE.md#celgor-in-the-slave-pens) sells Cat's Grace.
- **In Wake of the Ravager**, [Notaku in Tyr](ITEMS-RAVAGER.md#scrolls-spellbooks-bracelets-potions-and-fruit-in-the-sequel) sells a spellbook of each.

The new spells come with the **New spells** box on [the Loader's Options tab](LOADER.md#the-options-tab-at-a-glance), which is ticked at first.

#### New wizard spells

![Wizard spells on USE](docs/new-spells.png)

![More wizard spells on USE](docs/new-spells-2.png)

- **Erdlu Claw** gives talons to somebody who fights with bare hands or claws, for five rounds per caster level. They hit at +1, count as magical
  and do at least 1d6+1. A thri-kreen's claws gain from it, but not the bite. With the powers Body Weaponry and Animal Affinity, the first blow of a
  round does 1 more damage.
- **Fogbolt** needs a clear line to its target. If the target fails its save, it has −3 to hit for 2d4 rounds, and everybody has +2 to hit it.
- **Friends** gives the caster 2d4 CHA, up to 25, for 1d4 rounds and one more per caster level. Your leader can cast it
  [before you go shopping](CHARACTERS.md#ability-scores).
- **Reflected Image** makes one copy of the caster. Half the time, a hit or an enemy's spell aimed at the caster alone strikes the copy instead, and
  the copy is gone. It and [Mirror Image](#choosing-a-spell-in-combat) replace each other.
- **Spook** makes a living creature flee for three rounds. Its save is 1 harder for every two caster levels, at most 6.
- **Cat's Grace** adds 1d8 DEX to a thief, 1d4 to a priest and 1d6 to anyone else, up to 24. It lasts an hour per caster level. With several
  classes, the best die counts, and a second casting replaces the first.

![Fogbolt in flight](docs/fogbolt.png)

#### New wizard spells in Wake

No scroll or spellbook teaches these ten. You pick them at a new level.

- **Mislead** (level 6) turns the caster invisible, even while attacking, and leaves a double beside them. An enemy that can reach the double
  strikes at it instead of the caster. Nothing hurts the double and no spell or power works on it, but it can't attack. Both last
  a round per caster level. The double takes the place of a wizard's summoned creature, so cast the spell while none is out. Cast
  again, the spell starts over and the double stays.
- **Iron Body** (level 8) gives you STR 20 for a round per caster level. Lightning and weapons below +3 don't harm you, and fire does half damage.
  The wizard spells that you cast in that time fail, and still use their slots.
- **Laeral's Invisible Blade** (level 8) is a sword that fights for you at your full wizard level. Mordenkainen's Sword does it at half that level.
- **Lightning Storm** (level 8) does 6d12 damage by lightning over a wide area, or half with a save.
- **Mystic Shield** (level 8, by touch) keeps spells of level 7 and lower away, for a round per caster level.
- **Sunburst** (level 8) blinds everyone in its area for 2d4 rounds, unless they save.
- **Sunstrike** (level 8) does 8d8 to one creature, or half with a save. Protection from fire doesn't help against it.
- **Immunity to Undeath** (level 9) gives your party and the creatures you summon +20 to saves against monsters' powers, level drain, paralysis,
  fear, charm and domination. The Effects screen calls it Undead Ward.
- **Tempest** (level 9) does 20d10 over a wide area, or nothing with a save.
- **Volcanic Circle** (level 9) does 8d10 by fire, with no save. Keep your party out of it.

#### New priest spells

![Sixth-level priest spell descriptions](docs/new-priest-spells.png)

These ten are of level 6. Except for Heal, they work alike in both games. The four [above level 6](#other-high-spells-in-wake) stand with Wake's other high spells.

- **Heal** (by touch) restores all hit points, and cures disease and blindness. In Shattered Lands it cures Feeblemind too. In Wake it leaves the
  target 1 to 4 hit points short of full health.
- **Harm** (by touch) leaves the victim with 1d4 hit points and a disease. There is no save. [Healers](KITS.md#healer) and
  [Lifebinders](KITS.md#lifebinder) never learn it.
- **Restore Youth** (by touch) takes back up to one year that magic added for each caster level. [It can kill, as Haste can](CHARACTERS.md#ages).
- **Blade Barrier** does 8d8 damage to everyone in it or going through it, unless they save. It hurts your party too, and
  stays for 3 rounds per caster level.
- **Whirlwind** stays in one place for a round per caster level, and nothing can be shot or cast through it. When it appears, and at the start of
  each round, everyone in it takes 2d8, or half with a save. Whoever fails the save loses a turn too. It doesn't spare your party.
- **Wall of Thorns** does 8 plus the victim's AC, with no save, so good armour helps. It hurts your party too,
  and stays for 10 rounds per caster level.
- **Heartseeker** kills one creature, unless it saves against death. Then it takes half of 4d8. In Wake of the Ravager, Healers and Lifebinders
  never learn it.
- **Water of Life** (by touch) moves somebody's wounds to you, and leaves you at least 5 hit points. In Wake of the Ravager it is called Waters of
  Life.
- **Fire Seeds** is one burst of 8d8 fire, or half with a save.
- **Sunstroke** paralyses one creature for two rounds per caster level, unless it saves. The heat does 1d4 damage each round until the creature is
  free.

### Cleric spells

In this table "level" means your caster level. The [spell lists](#spell-lists) tell who gets which spells.
The spells of [level 6](#new-priest-spells) and of [levels 8 to 10](#other-high-spells-in-wake) stand above. Words like Charmed are under [status effects](#status-effects).

| Spell | What it does in both games unless marked |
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
| Deflection | [Stops missiles and breath](#choosing-a-spell-in-combat). |
| Dehydrate | Does 2d6 damage and 1 more for each level. |
| Dispel Evil | Makes your AC 7 better: against evil creatures in Shattered Lands, and against summoned ones in Wake. |
| Dispel Magic | Tries to end each magical effect on the target, one by one. |
| Dust Cloud | Raises a screen of dust. In Wake nobody can see or shoot through it. |
| Dust Devil | Calls a small whirlwind that fights for you. |
| Entangle | Whoever fails a save can't move for ten rounds. |
| Find Traps | Lets whoever has it on them find traps, for three turns. |
| Flame Strike | Does 6d8 fire damage, or half with a save. |
| Focus Heat | Does 2d6 fire damage and 1 more for each level, or half with a save. |
| Free Action | Frees somebody who is Stuck or Slowed. It ends paralysis too, but not if they are also poisoned. |
| Hold Person | A person of human size or smaller can't move for two rounds per level, unless they save. It doesn't work on thri-kreen. |
| Insect Plague | Nobody inside it can cast. Each round, whoever fails a save loses 1 HP and is afraid. |
| Invisibility to Undead | The undead don't notice you until you attack or cast at an enemy. |
| Ironskin | Stops one blow for each level. |
| Magical Stone | Makes three stones for you to throw. |
| Magical Vestments | Gives AC 5, and 1 better for every three levels above 5. |
| Negative Plane Protection | Works once, against the draining touch of an undead. If you save against death, it drains nothing, and the undead takes 2d6 damage. |
| Poison, Neutralize Poison | Poison is [deadly](PLAYER-GUIDE.md#healing-and-poison) to a target that fails its save. Neutralize Poison cures it. |
| Prayer | Your side's attacks, damage and saves are 1 better, and the enemies' 1 worse. |
| Produce Fire | Does 1d6 fire damage in a small area. The fire burns for one round in Shattered Lands, and for one round per level in Wake. |
| Protection from Evil | Makes AC and saves 2 better against evil creatures. Protection from Evil 10' Radius also does this for friends close by. |
| Protection from Lightning | Makes saves against lightning 4 better, and halves damage that is lightning alone. |
| Quicksand | Lasts 5d3 rounds. Whoever is inside is caught each round, with no save. |
| Raise Dead | Brings [a dead companion](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead) back to life, but not an elf. They come back with 1 less CON. If the roll fails, they are lost for good. |
| Remove Curse | Ends Curse and Bestow Curse. |
| Remove Fear | Ends fear. |
| Remove Paralysis | Ends paralysis and slowing. |
| Resist Cold, Resist Fire, Protection from Fire | Makes saves against that element 3 better (4 against fire in Wake), and halves damage that is of that element alone. |
| Shillelagh, Flame Blade, Spiritual Hammer | [Puts a magic weapon](#choosing-a-spell-in-combat) in an empty hand: a club, a blade of fire or a hammer. |
| Slay Living | Kills the target. If it saves against death, it takes half of 4d8 damage instead. |
| Summon Insects | In Shattered Lands a swarm fights for you for one round per level. In Wake it is a cloud that hurts those inside and stops them from casting. |
| Wall of Fire | Does 4d4 damage and 1 more for each level. |

#### Cleric spells only in Wake

| Spell | What it does |
|---|---|
| Air Lens | Burns a target with gathered sunlight. |
| Altruism | Gives your hit points to somebody else. You keep at least 5. |
| Bramblestaff, Magma Blade, Rainbow, Stone Shape | Makes a weapon for you: a spiked staff, a hot sword, a magic bow or a weapon of stone. |
| Channel Stench, Steal Breath | Stops casting: Channel Stench in a cone, and Steal Breath for one victim. |
| Confusion | Whoever fails a save, at −2, does [something at random](#status-effects) each turn. |
| Conjure Greater Elemental | Calls a stronger elemental to fight for you. |
| Create Smoke | Blinds everyone in the smoke. |
| Creeping Doom | Sends a deadly swarm at enemies. |
| Crumble | Does 1d6 damage to an undead for every 3 caster levels, 3d6 at most. The target gets no save. |
| Energy Drain | Takes a level from whoever you touch. Each level lost makes saves 2 worse, and losing the last one kills. |
| Restore | Ends a level drain. |
| Return to Earth | Turns one undead creature to dust after three rounds, unless it saves. |
| Firestorm | Does 2d8 fire damage and 1 more for each level. |
| Glass Storm | Cuts and blinds those inside. |
| Heat Exhaustion | Makes attacks and saves 2 worse, with no save. |
| Hesitation | Makes an enemy act later. |
| Lungs of Water | Drowns an enemy. |
| Music of the Spheres | Keeps its victims from attacking you. |
| Plant Growth | Holds enemies among the plants. |
| Protection from Weather | Makes saves against magical weather 6 better. |
| Intensification of Weather | Makes its victims suffer more from magical weather. |
| Quench Fire | Puts out ordinary fires. |
| Sanctuary | Enemies leave you alone until you attack. |
| Sand Spray | Whoever fails a save takes 1d10 damage and is blind for 1d6 rounds. |
| Sandstorm | Does 2d6 damage, or half with a save. |
| Scirocco | Burns enemies with a hot wind. |
| Silence 15' Radius | Nobody inside it can cast. |
| Soothe | Gives extra hit points for a time, but −2 to hit. |
| Spike Growth, Spike Stones | Covers the ground with spikes. Keep your party off it. Spike Growth does 2d4 damage and makes whoever fails a save move a third slower. |
| Strength of One | Gives the whole group the Strength of its strongest member. |
| Sunray | Blinds whoever fails a save for 1d3 rounds, and hurts the undead as well. |
| Symbol of Hopelessness | Its victims can't attack. |
| Symbol of Pain | Its victims have −4 to hit and 2 less Dexterity, for 2d10 turns. |
| Symbol of Persuasion | Its victims fight for you, for 2d10 turns. |
| Thorns of Binding | Holds its victims for ten rounds, and ten more for each level. |

### Status effects

![Active spells on the Effects screen](docs/new-spells-effects.png)

| Effect | What it does |
|---|---|
| Blessed, Cursed | Bless gives +1 to hit and on saves. A curse ends it and gives −1 to hit, until Remove Curse. A Bless cast on somebody cursed makes up for the −1 while it lasts. |
| Hasted | You have twice the movement and attacks, and +2 initiative. [Haste can kill](CHARACTERS.md#ages). |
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
| Stoneskin, Mirror Image | They protect you from [a number of hits](#choosing-a-spell-in-combat). |
| Invisible | Enemies who can't see you have −4 to hit you. Invisibility ends when you attack or cast a spell that harms. Improved Invisibility doesn't end then. |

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

1. Your clerics, druids and rangers use the slots they have left. They cure poison first, then blindness and then disease.
2. Somebody with the power Cell Adjustment cures a disease that is left, if there is mental energy (PSP) for it.
3. The priests heal wounds, the worst first. The game picks the cure that fits the wound. When no priest has a slot left, Cell Adjustment
   heals.
4. If you have a cleric or a druid of level 5 or more, disease, curses and paralysis are gone, at no cost. If you have a druid of level 7 or more, poison is gone too.
5. Everybody heals 3 hit points and the [bonus for CON](CHARACTERS.md#hit-points). That isn't much, so rest again if someone is badly hurt.
   Extra hit points above the normal maximum, such as those from Vampiric Touch, are gone.
6. Everyone gets back all their slots and mental energy. They also get back any STR they lost, unless they are diseased.

A priest who is charmed, paralysed, feebleminded or kept from casting can't help.
