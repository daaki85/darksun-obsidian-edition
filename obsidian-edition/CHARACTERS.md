# Obsidian Edition: characters

Use these rules in **Shattered Lands** and **Wake of the Ravager** with the default settings.
Differences are marked **Wake**. The Loader starts the game with the mod.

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

For a quick start, choose **START GAME** with no characters. You'll get [four ready-made adventurers](#the-games-own-party).

To make your own, choose **CREATE CHARACTERS**. Right-click an empty slot and choose **NEW**.
You have room for one to four people. A **class** is a job. Here's one way to cover five jobs with four people.

- Put a fighter and a gladiator in front to fight up close.
- Take a druid to [heal wounds and later cure poison](PLAYER-GUIDE.md#getting-started). Choose **true neutral** for the druid's alignment. Alignment describes a character's values.
- Make a half-elf who is both a preserver (wizard) and a thief. They can cast spells and open locks.
  Leave their [armour](#what-each-class-may-use) off, even their helm, so they can cast.

You can leave everyone on **NO KIT** while you learn. If you'd like a speciality, try [these two beginner kits](KITS.md#choosing-a-first-kit).

**For each new character**

1. Pick a [race](#races). It sets which [classes](#the-classes) you can choose.
2. Choose an [alignment](#races) and a class or [classes](#more-than-one-class). Pick a [discipline](PLAYER-GUIDE.md#psionics), a group of mental powers.
   Clerics, druids and rangers also choose an element called a [sphere](#cleric).
3. Optionally, open **KITS** for a [specialisation](#kits). Roll your [scores](#ability-scores).
4. Press **DONE** and [finish your choices](#on-the-creation-screen).

In **Shattered Lands** you start at level 3, or level 2 in each class. A thief/preserver starts at thief level 3.
**Wake** starts you at level 7, or level 6 or 7 in each class. You can also [bring your party across](RAVAGER.md#taking-the-party-to-wake-of-the-ravager).

### Ability scores

- **STR** (strength) helps you hit harder and more often up close.
- **DEX** (dexterity) helps you shoot, dodge, act early, use two weapons and use thief skills. Armour class (AC) improves by 1 at 15 and by 6 at 24.
- **CON** (constitution) affects [hit points](#hit-points) and resistance to paralysis, poison and death.
- **INT** (intelligence) helps preservers [learn spells](MAGIC.md#learning-preserver-spells).
- **WIS** (wisdom) helps resist mind magic and gives priests [extra spells](MAGIC.md#spell-slots).
- **CHA** (charisma, CHR on screen) affects reactions and prices.

Click the die to reroll everything. For each score the game rolls four dice with four sides each and adds 4.
It keeps the best of four attempts, adds the race adjustment and raises low scores to the highest minimum your classes require.
**Prime requisites** are the scores that earn [extra experience](#experience-and-levels) and let humans change class.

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

Right-click a score to free points. Left-click another to spend them. SUM 99/101 means two points remain.
A higher class minimum can raise your total. **STORE** keeps your roll, including age, hit points and mental power points (PSP).
Try again and press **RECALL** to go back. Changing race, sex, classes or kit clears it.

![Store and recall a roll](docs/creation-store-recall.png)

Put someone persuasive in front. Shops give 5% off at leader CHA 18 and another 5% per point above.
[Festivals](PLAYING-WITH-THE-MOD.md#festivals) add ten percentage points. Together they stop at 40%.
**Wake** shopkeepers can offer further discounts. You sell for 60% of base price.
Only items with a plus or power and the Eternal Light Coin stay for sale at the usual discount.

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
| Halfling | −2 | +2 | −1 | | +2 | −1 | CON save bonus against poison, wizard spells and wands; +1 to hit with a sling or staff sling |
| Mul | +2 | | +1 | −1 | | −2 | |
| Thri-kreen | | +2 | | −1 | +1 | −2 | base AC 5; moves 15; four claws and a bite; paralysing bite at 5th level (below); dodge missiles at 7th level; immune to Hold Person and Charm Person |

**AC** means armour class. Lower makes you harder to hit. Infravision helps you [see in the dark](PLAYER-GUIDE.md#hitting).
A save is a [roll to resist harm](PLAYER-GUIDE.md#saving-throws).

- Check [size](PLAYER-GUIDE.md#size) for half-giants and [reviving elves](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead). In **Wake**, Bloodletter counts as a long sword.
- A thri-kreen strikes four times for 1d4 and bites for 1d4+1 each round. All five attacks cut.
  Weapons replace the claws. A chatkcha gets one extra throw. At level 5 in any class, a bite paralyses for 2d8 rounds unless the victim saves against paralysis.
  From level 7, 60% of missile hits do nothing. You can't wear cloaks, belts, boots, rings or armour except the [Chitinward](ITEMS.md#the-chitinward).

Ticks show available classes.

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

**Alignment** describes your values. Lawful characters follow rules. Chaotic characters prize freedom.
Choose good or neutral. Rangers must be good, druids true neutral. Thieves can't be lawful good.

### Ages

Rolling or changing race, sex or class gives a fresh age. DONE keeps it. The Loader assigns missing ages.
In dice rolls, 2d4 means two four-sided dice. The game secretly rolls your age at death.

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

Changes add up and last.

- Middle age brings grey streaks, −1 STR and CON, +1 INT and WIS.
- Old age brings grey hair, −2 STR and DEX, −1 CON, +1 WIS.
- Venerable characters have white hair, −1 STR, DEX and CON, +1 INT and WIS.
  Thri-kreen only lose 1 STR and DEX. They, dwarves and muls have no hair.

Check age in inventory or the Loader's Characters tab. The tab and wide inventory show birthdays.
The Loader counts [birthdays](PLAYING-WITH-THE-MOD.md#the-merchants-calendar) as time passes. It misses jumps over two days.

**Haste can kill.** Each target rolls to survive (system shock). Survivors in your party age a year.
Restore Youth removes magical years but also risks death if you have any to lose.
Survival at CON 13 through 17 is 85%, 88%, 90%, 95% and 97% respectively. At 18–24 it's 99%, at 25 it's certain.

### More than one class

Except for gladiators, non-humans can take two or three classes together (multiclass). They share experience and [hit points](#hit-points).
Check [equipment limits](#what-each-class-may-use) before choosing.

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

**Humans** can change class twice. From level 3, right-click your portrait and choose **DUAL**.
You need 15 in every current prime requisite and 17 in every new one.
Keep your alignment. Pick a group you haven't tried yet.

- Warrior (fighter, gladiator, ranger)
- Priest (cleric, druid)
- Preserver
- Psionicist
- Thief

Check [kit restrictions](KITS.md#kits-that-rule-out-classes-and-each-other). Keep your kit or choose one if you have none.
You keep your hit points. Your old class stops advancing. Its skills, saves, attack score, specialisations and kit return when your new level **exceeds** the old one.
Start at level 1 with zero experience. Change as soon as you reach your chosen level to avoid [wasting experience](#xp-stops-at-the-cap).

### On the creation screen

You start with nothing selected. Changing race clears your choices. DONE waits for a class, discipline and any required sphere.
Then finish these windows in order.

1. **CHOOSE A SPELL** (preservers). Pick four first-level spells and two up to second level. Skip the last two if multiclass.
   **Wake** gives four, three, two and one up to levels 1–4 respectively. Skip the last if multiclass.
   Humans changing to preserver pick two (four in Wake). [Scholars](KITS.md#scholar) pick one extra first-level spell per preserver level.
2. **PICK A PSIONIC POWER**. Everyone knows Mind Blank. Choose four powers from your discipline and use them at level 1.
   Psionicists choose across all three disciplines (six at level 2, ten at 3, seventeen at 7).
   EDIT keeps powers if race, classes, kit and discipline stay the same.
3. [Choose weapons](#weapon-specialization-and-attacks) if offered.

Pressing EXIT twice during spells or powers lets the game finish. You've already saved the character.
In Dark Sun Recompiled's wide view you can use SPELLS, PSIONICS and WEAPONS before DONE.
A diamond means finished. Press again to redo that group.

![Standard and wide creation screens](docs/wide-creation-sl.png)

### The game's own party

**Wake** has [its own four](RAVAGER.md#the-sequels-own-party). In **Shattered Lands**, the four keep their original powers.
Here's what they start with under the default settings.

- **Gerakis**, half-giant gladiator, specialises in the bone gythka in his right hand and long sword in his left. He gains leather chest and leg armour, a sling and Wild Fighting.
- **K'ratchek**, thri-kreen fighter/druid/psionicist, specialises in the chatkcha. Her powers and spells work like a [Wasteland Seer's](KITS.md#multiclass-kits).
- **Cermak**, human preserver, keeps his gear, spells and health. His Arcanist die applies from next level. His long sword and axe training returns with his gladiator abilities.
- **Cilla**, elf preserver/druid/thief, keeps her spells and gets Armor instead of leather. Daylight never halves her chance to hide.

![Cilla’s Armor spell](docs/default-party-armor.png)

![Gerakis’s starting weapons](docs/default-party-gerakis.png)

## The classes

Each entry starts with the die for [hit points](#hit-points), key scores and who qualifies.
[THAC0](#thac0-by-level) measures how easily you hit.

### What each class may use

One class must allow the item. Then apply the strictest limits below.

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

- Rangers keep bows unless a Seeker's sphere forbids them.
- A second class can allow armour. Even a helm blocks all preserver casting, including priest spells. Shields, robes and Bracers of Defense are safe.
- Heavy armour also prevents backstabs. Active Assassin and Shinobi kits forbid it.
- After DUAL follow your current class. When earlier training returns you can use specialised weapons again.
  Warriors paired with thieves or preservers regain armour options, as do clerics paired with thieves. Former warriors and clerics can also use heavier shields as thieves.

Right-click a weapon for its hit adjustment and damage. Wood costs 3 to hit and 2 damage, bone 1 each, stone and obsidian 2 and 1.
Exceptions include clubs, staves and weapons with a plus.
Check magic weapons in [Shattered Lands](ITEMS.md#magic-weapons-by-class) or [Wake](ITEMS-RAVAGER.md#magic-weapons-by-class-in-the-sequel).

**Starting gear** comes from your first class in this table. You leave unusable items behind.

| Class | Shattered Lands gear before extras |
|---|---|
| Fighter | Chosen weapon, shield, full leather |
| Gladiator | First weapon, club, leather arms |
| Ranger | Chosen weapon, bow, arrows, leather chest and arms |
| Cleric | Shield, leather chest and arms, club for earth or water |
| Thief | Bone long sword, sling, leather chest |
| Psionicist | Club, bow, arrows, leather chest |
| Preserver | Quarterstaff, sling |
| Druid | Club, sling |

Fuller starting gear fills gaps with a usable weapon, sling and leather where allowed. Multiclass preservers start unarmoured.
Stalkers, Assassins and Shinobi get cloaks. Thri-kreen get no extras.
Air clerics get an obsidian dagger, fire clerics an obsidian mace. Fire and earth get chatkchas. Water gets no missile weapon.
[Kit gear](KITS.md#starting-gear) varies. Wake uses its own items.

### Fighter

*d10 · STR · any race*

**How it plays.** The steadiest front-liner: any armour, any shield, any non-gladiator weapon, the
best THAC0, and it masters its weapon spec. Choose your weapon specialization with care: fighters
increase in skill with their weapon as they level.

See [fighting with two weapons](PLAYER-GUIDE.md#two-weapons). [Fighter kits](KITS.md#fighter-kits)

**Kits.**

*Myrmidon.* Drilled in a sorcerer-king's legions, where a soldier who falls out of step is left for
the kanks. Years of orders have left their minds open to any voice that commands.

*Sentinel.* Caravan guards and city-gate wardens who live behind their shields
and are lost without one, last to give ground. They trust bone and
obsidian over sorcery, and spells bite them harder for it.

*Ravager.* Raiders of the wastes who fight half-naked under the crimson sun, scarred hide hardening
with every season. They prefer to stay in melee, and have adapted to such combat.

### Gladiator

*d10 · STR · any race*

**How it plays.** The arena's finest: trained in many weapons rather than one, and they learn to
adjust their armour for better AC. A gladiator is **always a single class** (a human may still change
class).

In armour, improve AC by 1 every five gladiator levels. [Gladiator kits](KITS.md#gladiator-kits)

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

### Ranger

*d10 · STR, DEX, WIS · elf, half-elf, half-giant, halfling, human, thri-kreen · good
alignment*

**How it plays.** A warrior of the wastes: expert with the bow and their selected weapon. Rangers
can wield two weapons with no penalty in light armour. They are able to hide and move silently under
the open sky to strike from behind, and learn clerical magic later on. Any non-gladiator weapon and any armour.

See [hiding indoors and outside](PLAYER-GUIDE.md#hiding-in-shadows) and [priest spells](MAGIC.md#spell-slots). [Ranger kits](KITS.md#ranger-kits)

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

### Thief

*d6 · DEX · not half-giant or thri-kreen*

**How it plays.** Thieves are able to pick locks, disarm traps and pick pockets; in combat, thieves
will attempt to remain unnoticed to backstab their enemies. Any non-gladiator weapon but a javelin; light armour only (leather,
hide or silk) and leather shields.

See [pockets, traps and locks](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets), [backstabs](PLAYER-GUIDE.md#from-behind-and-backstabs) and [illusions in Wake](MAGIC.md#spell-slots). [Thief kits](KITS.md#thief-kits)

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

### Preserver

*d4 · INT · elf, half-elf, human*

**How it plays.** The strongest magic and the weakest body: no armour, few weapons, a d4 hit die. If
hit in a round, the preserver is [unable to cast](PLAYER-GUIDE.md#initiative) that round. Its spells are chosen at
character creation, and at every level up. Preservers may also learn new spells from scrolls found
around Athas. No armour or shield; daggers, darts, quarterstaffs, slings and staff slings.

See [learning spells](MAGIC.md#learning-preserver-spells). [Preserver kits](KITS.md#preserver-kits)

**Kits.**

*Scholar.* Keepers of forbidden lore who have spent more time in hidden libraries than learning to
hold a weapon.

*Battle Mage.* Preservers of the arena and the legions, where a spell is no use if you are dead before
you finish it. They keep casting even while bleeding.

*Arcanist.* Scholars of the Veiled Alliance who live for the Art, hoarding
spells while their bodies wither from years of study in hiding. Their spells
strike and last as a preserver's a level beyond them.

### Cleric

*d8 · WIS · any race*

**How it plays.** A priest who follows an elemental sphere (air, earth, fire or water) and is able to
wear any armour. They have greater access to their elemental sphere and minor access to the Sphere
of the Cosmos. They receive bonus spell slots based on their WIS score. Each elemental sphere has
its own limitation for the weapons the priest is able to use.

**Spheres** determine your elemental spells. The Cosmos supplies common priest spells.

*Air.* The wind and the open sky: storms of dust and of insects, missiles turned aside, blades
of wind, and the air's elementals.

*Earth.* The ground and the stone beneath it: magical stones, quicksand and walls of thorns,
skin as hard as iron, and the earth's elementals.

*Fire.* The sun and the flame: blades, walls and seeds of fire, strikes of flame from the sky,
the sun's stroke, and fire's elementals. A cleric, druid or ranger of fire draws on the sun: by day
under the open sky, its spells are cast a level higher.

*Water.* The rarest thing on Athas: water drawn out of a foe's body or given back as life, and
water's elementals.

| Sphere | May wield | Plain weapons |
|---|---|---|
| Air | missile and thrown weapons, daggers, cahulaks | daggers (any material), cahulaks, chatkcha, bow, sling, staff sling; obsidian and metal javelins; darts |
| Earth | stone, obsidian, metal, wood | obsidian and metal long swords, daggers and short swords; stone dagger; metal and obsidian maces, axes and great axes; club; stone and metal picks; quarterstaff; metal polearm; metal and obsidian cahulaks; chatkcha; bow; obsidian and metal two-handed swords; stone, obsidian and metal lotulises; obsidian and metal javelins; darts |
| Fire | obsidian | obsidian long sword, dagger, short sword, mace, axe, great axe and cahulaks; chatkcha; obsidian two-handed sword, lotulis and javelin |
| Water | bone, wood | bone long sword, dagger, short sword, mace, axe, great axe, polearm, gythka and cahulaks; club; quarterstaff; bow; bone two-handed sword; darts |

See [spells by sphere](MAGIC.md#spell-lists). [Cleric kits](KITS.md#cleric-kits)

**Kits.**

*Elementalist.* Priests who have bargained with two of the elemental lords at
once and wield both powers. Divided worship comes slowly, and their spells lag
a level behind.

*Healer.* Water priests who walk the caravan roads and city gates, tending the dying. They pray to
the cosmos as well as to water. They keep a free hand for the work and won't fill it with a weapon.

*Crusader.* Warrior priests who carry their element's anger into battle, as
deadly with a weapon as any soldier. Their prayers are fewer for it.

### Druid

*d8 · WIS, CHA · half-elf, halfling, human, mul, thri-kreen · true neutral*

**How it plays.** A priest of the land and its element: no armour, but any non-gladiator weapon save great axes and two-handed swords, the cheapest
levels in the game, and greater access to the Sphere of the Cosmos. Druids have +2 to saves against
fire and electricity. From 7th level they can [take a beast's shape](PLAYER-GUIDE.md#shapeshift) in a fight, three times a day ([the kits differ](KITS.md#druid-kits)).

See [priest spells](MAGIC.md#spell-slots). [Druid kits](KITS.md#druid-kits)

**Kits.**

*Grove Warden.* Guardians of an oasis or a hidden grove, whose skin toughens like bark the longer
they keep watch. They take up only the weapons their element allows.

*Lifebinder.* Druids devoted to the life in what defilers have left behind, mending wounds as they
would mend a dying field.

*Shapeshifter.* Druids more at home in a beast's skin than in their own. They change so often that
sometimes the beast won't let go.

### Psionicist

*d6 · CON, WIS · any race*

**How it plays.** The master of the mind's three disciplines, with a new power at each level (two at
odd levels and at 4th) paid for in PSP. +2 on saves against mind-affecting spells and charms. Light
armour or a robe; daggers, darts, bone and obsidian short swords, clubs, chatkchas and bows.

You can improve a power instead of learning one. Once you know all 34, spend every pick this way. See [psionics](PLAYER-GUIDE.md#psionics). [Psionicist kits](KITS.md#psionicist-kits)

**Kits.**

*Mind Bender.* Masters of other minds, at ease reaching into thoughts and
bending wills. Moving the world with thought alone comes harder to them.

*Mind Warrior.* Students of the Way who turned their discipline to the body,
fighting like trained soldiers with minds as sharp as their blades. Their
training leaves a little less room for the powers of the mind.

*Kineticist.* Psionicists who move the world with their minds, throwing stone
and flame with a thought. Reaching into another mind costs them more.

## Kits

A [kit](KITS.md#choosing-a-kit) trades some class abilities for others. You can have one or none.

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

Compare [multiclass kits](KITS.md#multiclass-kits).

## Weapon specialization and attacks

A weapon spec covers one kind of weapon in every material.
See [who chooses](WEAPON-SPECS.md#who-picks-what), [how to pick](WEAPON-SPECS.md#choosing-at-creation), [attacks per round](WEAPON-SPECS.md#attacks-a-round) and [later choices in Wake](WEAPON-SPECS.md#past-13th-level).

## Experience and levels

Earn experience points (XP) for deeds and kills, even kills by allies.
The party splits kill XP evenly. Anyone Out Cold, Dead or Petrified loses their share.
Levels come automatically. View Character shows the next target until you reach your limit.

New characters start with the XP for their level. The Loader adds 10% if all [prime requisites](#ability-scores) reach 16 without gear or spells.
Humans count only their current class. Average the bonuses for multiple classes.
If the bonus takes you over the threshold, you advance on the next award.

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

### XP stops at the cap

**Shattered Lands** allows 749,999 XP. Divide awards and the cap equally between simultaneous classes, rounding down.
Excess XP is lost. After DUAL subtract the XP needed for each previous class's final level from the cap.
These are the highest levels in Shattered Lands.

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

### In Wake of the Ravager

The cap rises to **5,625,000 XP**. One award can raise a class at most four levels.
View Character identifies which class advances next. See [what carries over](RAVAGER.md#taking-the-party-to-wake-of-the-ravager).

| Class | One class | Two classes | Three classes | XP for level 20 | Each further level |
|---|---|---|---|---|---|
| Cleric | 30 | 20 | 16 | 2,700,000 | +225,000 |
| Druid | 20 | 14 | 14 | 5,500,000 | – |
| Fighter | 30 | 19 | 15 | 3,000,000 | +250,000 |
| Gladiator | 26 | – | – | 3,600,000 | +300,000 |
| Preserver | 25 | 17 | 15 | 3,750,000 | +375,000 |
| Psionicist | 27 | 19 | 16 | 3,000,000 | see below |
| Ranger | 26 | 17 | 14 | 3,600,000 | +300,000 |
| Thief | 28 | 22 | 18 | 2,200,000 | see below |

XP needed from level 21 to the highest you can reach, in millions

- Psionicist — 3.3, 3.6, 4, 4.4, 4.8, 5.2, 5.6
- Thief — 2.5, 2.8, 3.15, 3.5, 3.9, 4.3, 4.75, 5.2

### Hit points

Hit points (HP) measure how much damage you can take [before falling](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead).
Hit dice determine the HP you gain per level, including starting levels. A d10 rolls 1 to 10.
By default each hit die gets two rolls. Keep the higher one.
Changing race or sex can roll your starting HP twice, first with the old scores and then with the new ones.
**Only the last total counts.** You can't edit HP directly. Changing CON updates them.

| Class | Hit die | At 10th level | Past 10th |
|---|---|---|---|
| Fighter, gladiator, ranger | d10 | +3 | +3 |
| Cleric, druid | d8 | +2 | +2 |
| Psionicist | d6 | +2 | +2 |
| Thief | d6 | d6 | +2 |
| Preserver | d4 | d4 | +1 |

- Battle Mages roll d6, Arcanists d3. Half-giants roll double. Minimum rolls are 2 at CON 20, 3 at 21–22 and 4 at 23+.
- CON 1 costs 3 HP per die, 2–3 costs 2 and 4–6 costs 1. At 15–18 add 1, 2, 3 or 4 respectively. Add 5 at 19–20, 6 at 21–23 and 7 at 24–25.
  Without a warrior class, add at most 2. Multiclass characters add the bonus to each die before dividing by the number of classes.
- Regain 1 HP per hour at CON 20. Each extra point shortens the wait by ten minutes. Partial intervals count.

### THAC0 by level

THAC0 is the roll needed to [hit armour class zero](PLAYER-GUIDE.md#hitting). Lower is better. Use your best active class.
Creation shows melee (M) with STR and ranged (R) with DEX. Inventory includes your weapon too.

| Level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Fighter, gladiator, ranger | 20 | 19 | 18 | 17 | 16 | 15 | 14 | 13 | 12 | 11 | 10 | 9 | 8 |
| Cleric, druid | 20 | 20 | 20 | 18 | 18 | 18 | 16 | 16 | 16 | 14 | 14 | 14 | 12 |
| Thief | 20 | 20 | 19 | 19 | 18 | 18 | 17 | 17 | 16 | 16 | 15 | 15 | 14 |
| Psionicist | 20 | 20 | 19 | 19 | 18 | 18 | 17 | 17 | 16 | 16 | 15 | 15 | 14 |
| Preserver | 20 | 20 | 20 | 19 | 19 | 19 | 18 | 18 | 18 | 17 | 17 | 17 | 16 |

Only **Wake** reaches these levels.

| Level | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21-30 |
|---|---|---|---|---|---|---|---|---|
| Fighter, gladiator, ranger | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 1 |
| Cleric, druid | 12 | 12 | 10 | 10 | 10 | 8 | 8 | 8 |
| Thief, psionicist | 14 | 13 | 13 | 12 | 12 | 11 | 11 | 11 |
| Preserver | 16 | 16 | 15 | 15 | 15 | 14 | 14 | 14 |
