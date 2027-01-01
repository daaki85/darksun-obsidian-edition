# Obsidian Edition: the player's guide

[Start the game](README.md#running-it-windows) and [make a party](CHARACTERS.md#making-a-party).
These rules cover **Shattered Lands** and **Wake of the Ravager** (Wake) with the [default options](LOADER.md#the-options-tab-at-a-glance).

## Contents

- [Healing and poison](#healing-and-poison), [playing](#playing), [the keys](#the-games-keys) and [ending a turn](#how-to-end-a-turn)
- [Worth knowing](#worth-knowing), [common questions](#common-questions) and [glossary](#glossary)
- [Fighting](#fighting), [hiding](#hiding-in-shadows), [saving throws](#saving-throws) and [death](#falling-dying-and-raising-the-dead)
- [Thief skills](#thieves-skills-and-picking-pockets), [shapeshifting](#shapeshift), [psionics](#psionics) and [equipment](#equipment)

## Healing and poison

**To heal a wound** outside a fight, press **U**, click the portrait of your druid or cleric, then **CLERIC**.
Use **LEVEL** to find **Cure Light Wounds** at spell level 1. Click its icon, then the portrait of whoever is hurt.
Their hit points (HP) show how much health they have now. [Other spells and mental powers](MAGIC.md#casting-a-spell) work much the same way.

**Poison kills when time passes.** Whoever is still poisoned at the end of a rest, or after a long journey, dies.
Healing the wound doesn't cure the poison. These do:

- **Neutralize Poison**, a priest spell of level 4. A druid can cast it from level 7, and so can a water cleric with the [Healer kit](KITS.md#healer).
- **A rest**, if such a priest is well enough to cast. They then cure the poison [during the night](MAGIC.md#resting).
- **In Wake**, [a fruit that holds the spell](ITEMS-RAVAGER.md#scrolls-spellbooks-bracelets-potions-and-fruit-in-the-sequel) (shop spoilers).

If you have none of these, load the save from before the fight. The poison doesn't wear off.

## Playing

Right-click on the map to switch between **Walk**, **Attack** and **Look**. Left-click to act.

- **Walk** to a spot by clicking the ground. Outside a fight the whole party follows.
  Press **1** to **4** to choose who leads. In a fight you move one person at a time.
- **Talk** to someone by choosing **Look** (the eye) and clicking the person. If a box opens, click the lips.
  Click your answer or press its number. If there are more answers than fit, click the arrow under **MORE**, or press **6** to **9** for those.
  When only one answer is left, **Space**, **Enter** or **Esc** chooses it.
  Look pauses time. Switch back to Walk when you're ready to move.
- **Pick something up** by clicking it with the eye. If it's hidden behind someone, [hold Alt and click its name](PLAYING-WITH-THE-MOD.md#showing-what-can-be-used-alt).
  If the item stays on your pointer, press **I** to open the inventory and click an empty space in the pack.
- **Open a body** by standing beside it and clicking it with the eye. If your party covers it, step aside.
  Click one item and then a party member to give it to them. For everything at once, [press T to take what fits](PLAYING-WITH-THE-MOD.md#the-mods-keys).
  If your packs are full, you can leave things in a body. It stays there, with your things in it, until you come back.
- **Put on armour** outside a fight. Press **I**, click the wearer's portrait, then click the armour in the pack.
  Click the matching place beside the figure. For example, put a breastplate in the chest slot.
  If the game refuses it, check [what that character can wear](CHARACTERS.md#what-each-class-may-use).

You can also use the eye to [inspect an enemy](PLAYING-WITH-THE-MOD.md#looking-at-a-monster).

### The game's keys

Press **Esc** on the map and choose **Keys** to see the controls in either game.

| Key | What it does |
|---|---|
| Arrows, or W, A, S, D | Walk outside combat. Home, End, PgUp and PgDn move diagonally. |
| 1 to 4 | Choose who leads the party. |
| 5 or 6 | Show everyone or just the leader. |
| H | Centre the view on the leader. |
| Hold Alt | Highlight things you can use outside combat. |
| M | Open or close the area map. |
| I, V, E | Open the inventory, view a character or check active effects. |
| U | Choose a spell or psionic power. Press U again to close the screen. |
| J, C, O, K | Open or close the Journal, the calendar, the world map or the page of the keys. |
| Esc | Open the game menu, or close the window you are in. |
| L | Show or hide the combat log. |
| T or Shift+T | [Take items from an open body or chest](PLAYING-WITH-THE-MOD.md#the-mods-keys). Shift leaves plain weapons behind. |
| S | Offer to sell plain gear at a shop. |
| F1 or F2 | Save or load. You can't save in a fight. |
| F5 or F9 | [Quick save or choose a quick save to load](PLAYING-WITH-THE-MOD.md#saving-and-loading) if enabled. While the party camps, F9 ends the rest. |
| F3, Alt+X or Ctrl+C | Quit the game. In Shattered Lands, **SAVE** there saves and quits. To save and play on, press F1. |
| F4 | Turn music on or off. |
| F6, or A in a fight | Turn animations on or off. |
| Y or N | Answer yes or no. |

### How to end a turn

On your turn, press **Tab** to choose an enemy and **Enter** to attack.
You can also click an enemy with the Attack pointer. To use magic instead, [press U](MAGIC.md#casting-a-spell).

When you have done what you want, press **Q** and choose **END TURN**.
The same window has **WAIT**, to act later this round with the movement and attacks you have left,
and **GUARD**, to end your turn and [strike an enemy that steps beside you](#moving-in-a-fight).

| Key | In a fight |
|---|---|
| Tab or Shift+Tab | Choose the next or previous enemy. Press Enter to attack. |
| N or P | Cycle forwards or backwards through opponents. |
| Q | Open END MOVE, to end your turn. |
| W or G | Wait, or guard, without opening END MOVE. |
| R | Show or hide the squares you can reach. |
| F10 | [Undo your move](#moving-in-a-fight). Attacks still count. |
| Space | Take control back from the computer. |

**To let the computer play somebody's turns**, press **U** and click the lower of the two small icons beside their portrait. It is lit while the computer
plays. **Space** takes everybody back at once.

## Worth knowing

- Four characters can do every job a party needs. See [how to make a party](CHARACTERS.md#making-a-party).
- Give everyone a missile weapon as well as a melee weapon. The game uses the one that fits the distance.
  If the arrows run out during your turn, you can still move or fight up close.
- Warriors should fight with [the weapon they chose](WEAPON-SPECS.md#attacks-a-round) when they were made. They usually attack more often with it.
- [Cast](MAGIC.md#casting-a-spell) early in the round, before [a hit stops you](#initiative). Fireballs and clouds hurt your friends and yourself too.
- At night, you hit better if [your target stands in a light](#hitting). A [thief](#hiding-in-shadows) needs some room to hide.
- In Shattered Lands, search the junk piles and the haystacks. You can find six things in each of them. You can search each wardrobe six times,
  and a search that finds nothing counts too. The game tells you how many are left. Something may bite you or fall on your head.

## Common questions

| Question | Answer |
|---|---|
| Do I memorise spells? | No. A [slot](MAGIC.md#spell-slots) casts any spell you know of its level. |
| Why can't my wizard cast? | A preserver with another class [can't cast in armour](MAGIC.md#how-spells-work), not even in a helm. |
| How do I get spells and mental energy back? | [Rest](MAGIC.md#resting) at a fire ring for eight hours. |
| How do I flee? | No key does it. Get out of the enemies' sight, and [the fight ends](#leaving-a-fight). |
| The fights are too hard. | [Set the difficulty](#difficulty) to Easy. |
| Can I bring back the dead? | Yes, with [Raise Dead](#falling-dying-and-raising-the-dead), which a druid can cast from level 9. |
| Something lies under a figure. | Hold **Alt** and [click its name](PLAYING-WITH-THE-MOD.md#showing-what-can-be-used-alt). |
| Must I walk all the way back? | No. Press **O** and [travel by the world map](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map). |
| What time is it? | The top line of the [combat log](PLAYING-WITH-THE-MOD.md#the-combat-log-on-the-map) tells the date and the hour. |
| Which spells are still working? | Press **E** for the [Effects screen](PLAYING-WITH-THE-MOD.md#what-the-screens-show). |
| Can I use a controller? | Yes, in Dark Sun Recompiled. [Here are its buttons](PLAYING-WITH-THE-MOD.md#the-controllers-buttons). |
| Can I play with just the bug fixes? | No. You can turn many things off, but [some changes always apply](FEATURES.md#always-on). |

## Glossary

| Term | Meaning |
|---|---|
| **d20, 2d4, 1d6+1** | Dice to roll: one with 20 sides, two with four sides added together, or one with six sides plus 1. |
| **AC** | Armour class: how hard somebody is to hit. Lower is better. It starts at 10 and can go below zero. |
| **Backstab** | A thief's [melee attack from behind](#from-behind-and-backstabs). Melee means fighting up close. |
| **Caster level** | The level that decides how much a spell does and how long it lasts. |
| **Ceramic pieces** | Money. |
| **Difficulty** | A [setting](#difficulty) that makes everyone outside your party weaker or stronger. |
| **Discipline** | One of the three groups of [mental powers](#psionics). |
| **Dual class** | A human who left one class for another. |
| **HD** | [Hit dice](CHARACTERS.md#hit-points), which are rolled for hit points. For a monster without a class they count as its level. |
| **HP** | Hit points: how much harm somebody can still take. |
| **Initiative** | The roll that decides [who acts first](#initiative) in a round. |
| **Kit** | A [special version of a class](KITS.md). It gives you something and costs you something. |
| **Loader** | The program that starts the game with the mod, and shows your party and the dice rolls. |
| **MR** | Magic resistance: the chance in 100 that a spell does nothing to its target. |
| **Multiclass** | A character who has two or three classes at once. |
| **Preserver, defiler** | Two kinds of wizard. A preserver's magic does the land no harm, and your wizards are all preservers. A defiler's magic kills the land. |
| **Priest** | A cleric or a druid. Rangers cast priest spells too. |
| **Prime requisite** | A class's key [ability score](CHARACTERS.md#ability-scores). |
| **PSP** | Psionic strength points, which pay for mental powers. |
| **REAC, DEF** | What your Dexterity adds to your initiative and to your defence (AC), or takes from them. |
| **Round** | One minute of a fight, in which everyone has one turn to act. |
| **Save** | A [saving throw](#saving-throws): a roll to avoid or reduce harm. |
| **Slot** | Room to cast one spell of a given level before you rest. |
| **Sphere** | The element that a priest serves: air, earth, fire or water. |
| **THAC0** | The d20 roll that hits AC 0. For any other AC, subtract it: THAC0 15 against AC 3 needs 12 or more. A lower THAC0 is better. |
| **Turn** | Your time to act in a round. When the games say that a spell lasts "a turn", they mean ten rounds. |
| **Under the open sky** | Outdoors, including open streets and roofless ruins. |
| **Weapon spec, weapon expertise** | A kind of weapon that you [choose](WEAPON-SPECS.md) and fight better with. Your class and kit decide which of the two you have. |
| **XP** | Experience points, which bring new levels. |

## Fighting

### Initiative

Initiative decides who acts first in a round. The highest number goes first.
It is 20, plus a roll from 0 to 9, plus the Dexterity (DEX) adjustment below. Haste adds 2. Slow and blindness each take 2 away.
A ranger's [Alertness](CHARACTERS.md#proficiencies) adds 2 in round 1, and [some kits](KITS.md) change it too.

If something hits you before your turn, you can't cast a spell or use a psionic power until the next round. Only a Battle Mage can still cast.

| DEX | 1 | 2 | 3 | 4 | 5 | 6-15 | 16 | 17-18 | 19-20 | 21-23 | 24-25 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Adjustment | −6 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 | +5 |

You have the same adjustment to hit when you shoot or throw.

### Moving in a fight

Each point of Move gives you 10 movement points a round. A straight step costs 10 and a diagonal one 14.
You can cut corners, but you can't walk through anybody, not even party members.

Press **R** to mark every square you can reach with a small cross. Press it again to hide them. The game remembers your choice.
A square under a rug has no cross, but you can walk there. If a click on a far cross behind a wall does nothing, click a nearer one first.

A **red** cross means that enemies get free attacks if you walk there. Point at it with Walk to see how many.
To turn that number off, use the Options tab's *Attacks of opportunity before a walk*.

![Red crosses warn of free attacks](docs/squares-in-reach.png)

**Attacks of opportunity** are these free attacks, and both sides get them. An enemy beside you, diagonally too, gets one when you

- walk out of its reach, or past it,
- shoot or throw at someone else in the round in which it first comes beside you, or
- attack an armed target with bare hands. Then every enemy beside you gets one. Claws and natural attacks count as armed.

Casting a spell gives nobody a free attack. A [hit earlier in the round](#initiative) can still stop you from casting.

A warrior can make three free attacks a round, and everyone else one. Every five levels bring one more.
A monster has three as well, and one more for every five [hit dice](#glossary). It uses all its attacks in each of them, claws and bite together.
Nobody can make two free attacks on the same victim before their next turn. If one knocks you out, your walk or shot ends there.
Nobody who is helpless, paralysed, petrified or afraid gets a free attack.

**Guard** ends your turn and uses up one of your free attacks. The first enemy that steps beside you before your next turn meets your full attack.
So does an enemy already beside you, before it takes its first step. Enemies guard too when they end a turn without attacking.

**F10** takes your walk back, even after the last step. You stand where your turn began, with all your movement.
Once you have attacked, you can't walk again this way. It can't move someone who is paralysed or stuck.

### Hitting

The game rolls a twenty-sided die (d20) for each attack. It hits if the roll is at least the attacker's [THAC0 minus the target's AC](#glossary).
A 20 hits, for normal damage, and a 1 misses. Only a Cloak of Displacement or the winds of Storm of Vengeance can make a 20 miss.
A paralysed or unconscious target is hit whatever the roll, unless a mirror image is hit instead. See [spells against helpless targets](MAGIC.md#how-spells-work).

High Strength (STR) makes you hit more often in melee, and [high DEX](#initiative) does the same when you shoot or throw. [Race and material](CHARACTERS.md#what-each-class-may-use),
the weapon's bonus, a [weapon spec](WEAPON-SPECS.md) and [active effects](MAGIC.md#status-effects) count as well.
The game rolls the weapon's dice for damage and adds the bonuses of the weapon and of a weapon spec. In melee it adds your STR too. The damage is always at least 1.

| STR | 1 | 2 | 3 | 4–5 | 6–7 | 8–15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| To hit | −5 | −3 | −3 | −2 | −1 | 0 | 0 | +1 | +2 | +3 | +3 | +4 | +4 | +5 | +6 | +7 |
| Damage | −4 | −2 | −1 | −1 | 0 | 0 | +1 | +1 | +4 | +7 | +8 | +9 | +10 | +11 | +12 | +14 |

**In the dark** both sides fight worse. Outdoors at night, an attacker needs the target to stand in a light,
such as [one you carry](ITEMS.md#carried-lights) or a fire. Without it:

- From 18:00 to 06:00 you have −1 to hit.
- From midnight to 03:00 you have −3 instead, and you can't shoot, throw or reach two squares with a polearm.

In Dark Sun Recompiled a wall or a shut door stops the light. Whoever stands behind it is in the dark, however close the fire is.

Dwarves, elves and half-elves see in the dark, so none of this touches them. **Night Vision** does the same for some thieves and rangers.
A [Shinobi, an Assassin](KITS.md#thief-kits), a [Shadowblade](KITS.md#shadowblade) and a [Stalker](KITS.md#stalker) have it every night.
Any other thief or ranger rolls a d20 when a fight starts in the dark. If the roll is no higher than their Wisdom minus 2,
their eyes adjust and they see until the fight ends. With Wisdom 15, that means 13 or less. A 20 always fails.

**Blind-fighting**, which [some classes learn](CHARACTERS.md#proficiencies), halves what the dark takes off your attacks: −1 becomes 0 and −3 becomes −1. You still can't shoot,
throw or reach two squares when it is too dark.

Undead get +1 to hit at night, even indoors.

#### Magical darkness

The [Lantern of Continual Darkness](ITEMS.md#carried-lights) darkens almost four squares around its bearer, even by day,
and nobody's eyes see through it. If you stand in it, you have −4 to hit. If your target does, it is 4 easier to hit.
If you both do, the two cancel out. With Blind-fighting, your −4 is −2. While either of you is inside, nobody can shoot, throw or backstab.

### Two weapons

A melee weapon in each hand gives you one extra attack a round, with the left hand. [Cahulaks](#cahulaks) count as two weapons.
The right hand attacks first and makes all your other attacks. Two HEAVY weapons (over 3 lb each) can't be used together,
except by [a half-giant Brute](KITS.md#brute).

The right hand has −2 to hit and the left hand −4. A good [DEX adjustment](#initiative) makes these penalties smaller, and a bad one makes them bigger.
With DEX 16, for example, they are −1 and −3. They can't turn into a bonus.
Rangers, Twin-blades and Battle Dancers have no penalty in light armour or without armour. A Justifier has no penalty in any armour.
A Ghetto Fighter with two daggers has no penalty with the right hand and −2 with the left.

### From behind, and backstabs

In each round, a target turns to face the first one who attacks it. If you attack it from the square right behind it,
you have +2 to hit, and its shield and DEX bonus don't count.

A thief's first melee attack in a round is a **backstab** if it comes from behind and the weapon weighs 4 lb or less. It has +4 to hit, and the +2 from behind is
already in that number. The roll of the weapon's dice is multiplied, and then the bonuses are added once. If a ×3 backstab rolls 5 and you have +2 damage, it does 17.
Later attacks in the round have only the usual +2 from behind, even if the first one missed.

| Thief level | 1–4 | 5–8 | 9–12 | 13+ |
|---|---|---|---|---|
| Multiplier | ×2 | ×3 | ×4 | ×5 |

An Assassin's multiplier is one higher, so it is ×3 at level 1. A Military Scout can't backstab.
A [Stalker](KITS.md#stalker), a ranger, backstabs too: ×2 from ranger level 7 and ×3 from 13. A [Rescuer](KITS.md#rescuer) has only +1 from behind.

### The chance shown before the attack

![Hover to see the roll needed and chance to hit](docs/hit-chance-hover.png)

Point at an enemy on your turn, and a number floats over it. **11+ (50%)** means that a roll of 11 or more hits, a chance of 50%.
It is the chance of the attack that a click would make. With the Walk pointer that is your melee weapon, and with Attack your bow or sling, if it can shoot now.
The Look pointer shows no number.

**Tab** shows your melee weapon's number in the top line of the combat log. The dice log then lists every weapon you hold.

- **Behind 10+ (55%)** is your chance from behind. If you have to walk first, you may see both numbers.
- **Unseen 10+ (55%)** is the shot of a hidden archer.
- **Hits** means that the enemy is helpless, so any roll hits.

The number may leave out an enemy's magic cloak or special defence until you have attacked that enemy once.

### Hiding in shadows

Thieves, rangers and [Wilderness Avengers](KITS.md#wilderness-avenger) hide by themselves. At the start of their turn in a fight, the game rolls for hiding and then for moving silently.
Only a Shadowblade can do this with an enemy in one of the eight squares around them. If both rolls succeed, you hear a soft breath and the figure turns see-through.
The next attack then counts as [one from behind](#from-behind-and-backstabs), wherever the hider stands.

An attack, the end of the turn or the end of the fight gives a hider away. After WAIT they stay hidden until they act again, unless somebody attacks or hurts them first.
There is one try a round. These things change it:

- **Daylight**: outdoors by day, a thief has only half the chance. Assassins, Military Scouts, Cilla and, in Wake, Ar'Anda keep the full chance. If you turn Day and night off, it is always day.
- **Camouflage**, which [rangers learn](CHARACTERS.md#proficiencies), can add 10 to hiding outdoors for the whole fight.
- **A roof**: a ranger has only half the chance indoors, but a Stalker keeps the full one. Rangers hide as well as a thief of their level.
  A ranger who is also a thief hides as a thief does.
- **A light**: at night, carrying a [lit light](ITEMS.md#carried-lights) halves the chance, indoors too.
- **Cloaks and boots**: a cloak adds 10 to hiding, and boots add 10 to moving silently.
  A Cloak of Elvenkind gives at least 95 outdoors and 90 indoors, by day too. Boots of Elvenkind give at least 95. A light you carry
  or a Swashbuckler's [bad luck](KITS.md#swashbuckler) can still lower these chances.
  Wake has [more items that help](RAVAGER.md#every-feature-in-the-sequel).
- **Fire Shield, Mirror Image or [armour that is too heavy](#thieves-skills-and-picking-pockets)** stop you from hiding at all.
- **An enemy beside you** stops everyone but a Shadowblade.

In Shattered Lands your best thief or ranger also tries to search Merzol's haystack unseen. Moving silently is 10 easier there at night.

### Saving throws

A saving throw is your chance to escape a spell, a poison or a similar danger, or to suffer less from it.
The game rolls a d20 and adds your adjustments. You succeed if the total reaches your save number, so a low number is good.
A 1 always fails. A 20 always succeeds, if a save is allowed at all.

Your five numbers come from your class and level. The inventory and View Character show them.
With more than one class you have the best of each. Some kits change these numbers, but no kit brings one below 2. These are the five:

1. Paralysis, poison and death (PPD)
2. Rod, staff and wand (RSW)
3. Petrification and polymorph (PP)
4. Breath weapon (BW)
5. Spell (SP)

Find your class in the first column. Priests are clerics and druids, warriors are fighters, gladiators and rangers, and wizards are preservers.

| Group | Level | PPD | RSW | PP | BW | SP |
|---|---|---|---|---|---|---|
| Priests | 1-3 | 10 | 14 | 13 | 16 | 15 |
| Priests | 4-6 | 9 | 13 | 12 | 15 | 14 |
| Priests | 7-9 | 7 | 11 | 10 | 13 | 12 |
| Priests | 10-12 | 6 | 10 | 9 | 12 | 11 |
| Priests | 13-15 | 5 | 9 | 8 | 11 | 10 |
| Priests | 16-18 | 4 | 8 | 7 | 10 | 9 |
| Priests | 19+ | 2 | 6 | 5 | 8 | 7 |
| Warriors | 1-2 | 14 | 16 | 15 | 17 | 17 |
| Warriors | 3-4 | 13 | 15 | 14 | 16 | 16 |
| Warriors | 5-6 | 11 | 13 | 12 | 13 | 14 |
| Warriors | 7-8 | 10 | 12 | 11 | 12 | 13 |
| Warriors | 9-10 | 8 | 10 | 9 | 9 | 11 |
| Warriors | 11-12 | 7 | 9 | 8 | 8 | 10 |
| Warriors | 13-14 | 5 | 7 | 6 | 5 | 8 |
| Warriors | 15-16 | 4 | 6 | 5 | 4 | 7 |
| Warriors | 17+ | 3 | 5 | 4 | 4 | 6 |
| Wizards | 1-5 | 14 | 11 | 13 | 15 | 12 |
| Wizards | 6-10 | 13 | 9 | 11 | 13 | 10 |
| Wizards | 11-15 | 11 | 7 | 9 | 11 | 8 |
| Wizards | 16-20 | 10 | 5 | 7 | 9 | 6 |
| Wizards | 21+ | 8 | 3 | 5 | 7 | 4 |
| Thieves | 1-4 | 13 | 14 | 12 | 16 | 15 |
| Thieves | 5-8 | 12 | 12 | 11 | 15 | 13 |
| Thieves | 9-12 | 11 | 10 | 10 | 14 | 11 |
| Thieves | 13-16 | 10 | 8 | 9 | 13 | 9 |
| Thieves | 17-20 | 9 | 6 | 8 | 12 | 7 |
| Thieves | 21+ | 8 | 4 | 7 | 11 | 5 |
| Psionicists | 1-4 | 13 | 15 | 10 | 16 | 15 |
| Psionicists | 5-8 | 12 | 13 | 9 | 15 | 14 |
| Psionicists | 9-12 | 11 | 11 | 8 | 13 | 12 |
| Psionicists | 13-16 | 10 | 9 | 7 | 12 | 11 |
| Psionicists | 17-20 | 9 | 7 | 6 | 11 | 9 |
| Psionicists | 21+ | 8 | 5 | 5 | 9 | 7 |

You save against most spells with SP. You save against poison clouds, Slay Living and a few others with PPD. The dice log names the save that was rolled.
Against Scare, everyone of level 6 or higher succeeds. Below that, only elf and half-elf priests may roll.
[Cloudkill](MAGIC.md#wizard-spells) allows no save below level 4. Against [Chaos](MAGIC.md#wizard-spells) only warriors, and creatures with INT below 5 or above 20, get a save.

The game adds these adjustments for you. **Dexterity** counts when you save against fire, cold, electricity or some monsters' attacks.
Your AC gets better or worse by the same number.

| DEX | 1-2 | 3 | 4 | 5 | 6 | 7-14 | 15 | 16 | 17 | 18-20 | 21-23 | 24-25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Modifier | −5 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 | +5 | +6 |

**Wisdom** counts when you save against mind spells, charms, holds, fear or illusions.

| WIS | 1 | 2 | 3 | 4 | 5–7 | 8–14 | 15 | 16 | 17 | 18+ |
|---|---|---|---|---|---|---|---|---|---|---|
| Adjustment | −6 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | +3 | +4 |

**Constitution** counts for every PPD save.

| CON | 1 | 2 | 3–18 | 19–20 | 21–22 | 23–24 | 25 |
|---|---|---|---|---|---|---|---|
| Adjustment | −2 | −1 | 0 | +1 | +2 | +3 | +4 |

**Dwarves and halflings** have a better Constitution bonus than this against poison, wizard spells, rods, staves and wands.
In Wake they have it for every PPD save that isn't against a spell.

| CON | 1–3 | 4–6 | 7–10 | 11–14 | 15–18 | 19–21 | 22+ |
|---|---|---|---|---|---|---|---|
| Dwarf | 0 | +1 | +2 | +3 | +4 | +5 | +6 |
| Halfling | 0 | +1 | +2 | +3 | +4 | +5 | +5 |

Druids have +2 against fire and electricity, and psionicists +2 against mind spells and charms.
Everyone has +4 against a spell aimed at them alone by a caster who can't see them.
Some [spells](MAGIC.md#wizard-spells), [rings and cloaks](#protection) add more.

### Falling, dying and raising the dead

A companion who falls to 0 hit points (HP) isn't dead yet. They are **Out Cold** and bleeding: they lose 1 HP each round, and at −10 they die.
The game shows 0, but a hard hit can take them well below it. The dice log tells you how far. Until they die, you can save them in two ways:

- **Heal them.** Any healing stops the bleeding and wakes them.
- **Bind their wounds.** Let someone end a turn beside them without attacking, casting or using a power.
  The companion stays Out Cold but stops bleeding, unless something hits them again.

Whoever is still alive when the fight ends wakes with at least 1 HP. The dead stay dead, even after a rest,
and [earn no experience](CHARACTERS.md#experience-and-levels).

**Raise Dead** can bring them back. A druid or a [Healer](KITS.md#healer) can [cast](MAGIC.md#casting-a-spell) it from level 9, at spell level 5.
There is no hurry, because the dead can wait until one of you learns it. It doesn't work on elves.
A healer in the story who restores the whole party can revive companions too.

The spell is a risk, because if it fails, the character is gone for good. The chance that it works depends on Constitution (CON). At CON 1 it is 30%.
Each point after that adds 5%, up to 90% at CON 13. From there each point adds 2%, up to 100% at CON 18.

If it works, they come back with 1 HP and have lost a point of Constitution for good, which can also lower their maximum HP.
They can't attack, cast or move in a fight until you rest, or cast Heal or Free Action on them.

To play by each game's original rules, turn off **Falling, dying and Raise Dead by the book** in the Loader's [options](LOADER.md#the-options-tab-at-a-glance).
Then nobody bleeds.
In Shattered Lands, Raise Dead always works. In Wake it can still fail, but less often with a Constitution of 14 or more.

**In Wake** there is also Reincarnation, a [level 6 wizard spell](MAGIC.md#wizard-spells-of-level-6). It works even on elves,
but the character comes back as a member of a random new race.
A companion who has turned to stone there recovers when you rest, or cast Stone to Flesh, Heal, Free Action or Remove Paralysis.

### Leaving a fight

You can't simply flee: there is no key for it, and the ways out of an area don't work during a fight.
But a fight ends when no conscious enemy is both in sight and within 24 squares of anyone on your side. So get behind a wall.
If the enemies find you again, a new fight begins.

### Difficulty

Choose **Esc → Options** and set **GAME DIFFICULTY**. It starts at Balanced. It changes everyone outside your party, allies too.
New hit points count only for creatures you haven't met yet.

In Wake the setting also decides [how much time you have at the volcano](RAVAGER.md#the-volcano).
A party that came over from Shattered Lands some time ago may still be on Hideous, so look at the setting.

| | Easy | Balanced | Hard | Hideous |
|---|---|---|---|---|
| To hit | −1 | 0 | +1 | +2 |
| Hit points | half | as they are | one and a half times | double |

### Monsters

[Look at a monster](PLAYING-WITH-THE-MOD.md#looking-at-a-monster) before you spend a spell on it.
Only magic weapons hurt some of them, and others take no harm from fire, cold or mind spells. Poison, draining and mind spells do nothing to the undead.
If enemy casters are too strong for you, [an option](FEATURES.md#the-enemies-strongest-spells) takes their strongest spells away.

#### Monster attacks in Shattered Lands

**Spoilers:** these creatures have special attacks. HD means [hit dice](#glossary).

- **Shadows** take no harm from cold, and only a weapon of +1 or better hurts them. Each of their hits drains 1 STR for 20 to 80 rounds, with no save.
  The losses add up, but STR never falls below 3. A Shadow does 1d4+1. A Greater Shadow (6 HD, AC 4, THAC0 15) attacks twice for 2d6.
- **Babau** have a touch that can eat away the armour you wear or the weapon in your hand.
- **Blue Slaads** can give you a disease with one hit in ten.
- **Tari** bite for 1d3. One bite in 20 carries a disease, which a save against poison avoids.
  They have 3 HD, THAC0 17 and AC 6 before their armour.
- **Styrs** breathe fire in one turn of four, for 3d6. A save halves it. Only weapons of +1 or better hurt them.
  They have 14 HD, THAC0 7, AC 0, 30% magic resistance and four attacks of 2d10.
- **Djinn** begin their first turn with Improved Invisibility for 14 rounds, and with 1d4+3 mirror images.

## Thieves' skills and picking pockets

Each skill has a percentage, which is your chance that it works. The game rolls a d100 whenever the skill is needed,
for example at a lock, a trap or a wall. The roll must be no higher than your percentage.

The percentage comes from your thief level, with the changes for race and DEX below. Reading languages uses Intelligence (INT) instead of DEX.
For a score outside a table, take the nearest one. The result is never more than 95%, even where a table has 99.
Only a spell can do better: with Find Traps on you, you always find the trap, and when you are invisible, you always hide.

- **Armour**: a thief with another class loses every skill in armour heavier than leather, hide or silk. A helmet counts too.
- **A change of class**: a human who left the thief class gets the skills back once the new class's level is higher.
- **Condition**: a thief must be Okay. Fear, confusion, berserk rage and paralysis stop every skill. A blind thief can only hear noise.
- **Chests** that the mod adds can have a trap and a lock. Let a thief look for the trap first, then pick the lock.
  A thief who fails must gain a thief level before trying that lock again, but another thief can try at once.
  Anyone else can bash the chest open, but that sets off a trap that is still in it. Your best trap finder may avoid it,
  and always does with the spell Find Traps on them.
- **Reading languages** is for old writing, and for a Shinobi with a scroll. Effects shows your chance.
- **A belt** adds 5 to opening locks and picking pockets. [Boots and cloaks](#hiding-in-shadows) help with moving silently and hiding.

**Picking pockets**

1. Outside combat, open USE and choose your thief. The thief needs an empty place in the pack.
2. Click the purse, then click someone in sight. Right-click to give up the try.

If the roll succeeds, you get one thing of up to 1 lb, such as a dagger, a ring or a gem. You never get keys, or clothes and armour that are worn.
By day you can also take a torch or a lantern, whatever it weighs. You can't take a lit one at night, because its owner would see the light go out.
[Three special weapons](ITEMS.md#the-mods-new-items) (spoilers) can be taken whatever they weigh. Each brings 200 XP, once in a game.
When there is nothing left to take, you get 2–5 ceramic pieces for each thief level. That is the last try on this person.

If the roll fails, the game rolls for moving silently. If that succeeds, nobody has noticed and you can try again at once.
If it fails too, you are caught, and your thief tries to [talk their way out of it](#fast-talking). If nobody believes the thief,
the victim and their friends attack, and the story remembers it.
A thief who was caught must gain a level before trying that person again, but another thief can try now.
Loading a save from before the try undoes all of it.

- **At night** you have +10 to pick the pocket and +10 to get away unnoticed. If no light reaches your thief, the game also rolls for hiding.
  If that succeeds, picking the pocket gets another +20.
- **Who can't pick pockets**: a cleric/thief in Wake, and anyone who is Slowed or has Fire Shield on.
- **The Trustee** (a spoiler for Shattered Lands) is different: you pick his pocket while you talk to him. Night and hiding don't help you there. If you fail, he blames your leader.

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

In Wake the table goes on to level 17 and stays there.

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

Humans, half-giants and thri-kreen have no changes.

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

### Fast-talking

A thief who is caught tries an excuse, and the game rolls a d20. The victim believes it if the roll is no higher than the thief's Charisma (CHA),
changed by the victim's own INT and Wisdom (WIS) as below. A 20 always fails, and beasts and mindless creatures don't understand at all.

| The victim's score | INT | WIS |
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

Some kits change the number too. A Swashbuckler has +2 and a Shadowblade +1. A Ghetto Fighter has −3 with guards, wardens, templars and soldiers,
a Wayfinder −2 with other dwarves, and a Poisoner −2 with anyone but halflings.

## Shapeshift

From level 7 a druid can fight in the shape of a beast. On the druid's turn in a fight, press **U** and click the green paw.
To change back, click the standing person that takes the paw's place. Your level decides which beast you become.

These are the rules for a druid without a kit. Each [druid kit](KITS.md#druid-kits) changes some of them, such as the number of changes or the healing.

![Changing shape on USE](docs/shapeshift.png)

| Druid level | Beast | AC | Movement | Attacks a round | Its poison |
|---|---|---|---|---|---|
| 2nd, a [Shapeshifter](KITS.md#shapeshifter) only | jaguar | 6 | 15 | two claws 1d3, a bite 1d8 | |
| 7th | wyvern | 3 | 24, on the ground | a bite 2d8, a sting 1d6 | the sting kills its target, unless the target saves against poison |
| 12th | mastyrial | 0 | 15 | two pincers 1d10, a bite 2d6, a sting 1d6 | the sting does 30 damage more, unless the target saves against poison |
| 17th, in Wake of the Ravager | fire drake | −3 | 12 | two claws 1d10+10, a bite 3d8, a tail 4d8 | |

- **How often**: you can become a beast three times a day, or four with a Wyrm Silk Robe. The paw's name shows how many changes are left.
  Changing back doesn't count.
- **Time**: each change takes your whole turn, and so does changing back.
- **Healing**: each change gives you back 10 to 60% (1d6 × 10%) of the hit points you have lost. Changing back does too.
- **How long**: you stay a beast until you change back, the fight ends or you fall to 0 HP. Dispel Magic can't end it.
- **What stays the same**: your hit points, THAC0 and saves.
- **What a beast can't do**: cast spells, use powers or use items.
- **Your gear** does nothing until you change back, but nothing can destroy it either. A weapon that a spell put in your hand is gone.
- **Spells on you**, such as Bless and Haste, still work. Armor and Barkskin count if they give a better AC than the beast's.
  Graft Weapon's bonuses count for the beast's attacks. Erdlu Claw, Animal Affinity and Body Weaponry help only the jaguar's claws.
- **As a mastyrial** you also heal 3 HP every round, and crushing weapons don't hurt you.

While the computer controls a druid, the druid never changes shape.

## Psionics

Psionics are powers of the mind, and everyone in the party has some. You [pick them when you make a character](CHARACTERS.md#on-the-creation-screen)
and [use them like spells](MAGIC.md#casting-a-spell). Each use costs psionic strength points (PSP).
A psionicist's [proficiencies](CHARACTERS.md#proficiencies) can raise the scores, the PSP and the damage.

Every power has a score, and the game rolls a d20 for each use. The power works if the roll is no higher than the score.
A 1 always works and a 20 always fails. If it fails, you pay half the cost.
The tables below give the score. "CON − 3" means your [Constitution](CHARACTERS.md#ability-scores) minus 3, so with CON 15 the power works on a roll of 12 or less.
If you pick a power that you already know, its score goes up by 1.

Some powers also cost PSP each round, until you [stop them](PLAYING-WITH-THE-MOD.md#what-the-screens-show) or run short.
You get back 1 PSP every five minutes of game time, also when you travel or wait. A [rest](MAGIC.md#resting) gives you all of them back.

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
| Inertial Barrier | CON − 3 | 7 | 5 | [Weakens missiles, fire, acid, gas and some breath](MAGIC.md#wizard-spells) for everyone within 3 yards. |

**Psychometabolism**

| Power | Score | PSP | Per round | Effect |
|---|---|---|---|---|
| Animal Affinity | CON − 4 | 15 | 4 | You grow claws that do at least 1d10 damage. |
| Energy Containment | CON − 2 | 10 | | For ten rounds, a save stops all damage from fire, cold and electricity. Your save's d20 counts double, and a failed save still halves the damage. |
| Life Draining | CON − 3 | 11 | | Takes 1d6 HP from a victim and heals you. If that is more than you need, you have up to 10 HP above your maximum for an hour. |
| Absorb Disease | CON − 3 | 12 | | Moves somebody's disease to you. |
| Adrenalin Control | CON − 3 | 8 | 4 | [Raises your STR](MAGIC.md#wizard-spells). |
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
| Mind Bar | INT − 2 | 6 | 4 | Three times in four, a spell or power aimed at your mind does nothing. |
| Psionic Blast (attack) | WIS − 5 | 10 | | The target falls to one fifth of its maximum HP, unless it saves. See below. |
| Synaptic Static | INT − 4 | 15 | 10 | Any power that a friend or a foe uses within 90 yards may fail. You can't use your other powers meanwhile. |

A thri-kreen's Animal Affinity and Body Weaponry change its claws, not its bite.
The victim of Psionic Blast only imagines the damage. When the fight ends, party members who are Okay or Out Cold get the HP back.
Until then, a hit that would kill them only knocks them out. Disintegrate still kills them.

**Flesh Armor's AC** depends on your class. A psionicist has AC 10 minus their psionicist level, so AC 4 at level 6. For everyone else it depends on the d20 that you
roll to use the power. If you roll exactly your score, the AC is 1 better than in this table:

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

## Equipment

After a hit, a plain weapon of wood, bone, stone or obsidian breaks one time in 160.
Clubs, quarterstaffs and magical weapons never do.
A half-giant can hold a two-handed weapon in one hand, with a shield or a light weapon in the other. Cahulaks still take both hands.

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
| Bow (two-handed) | 1d8, whatever arrows it shoots | 1d8 | no |
| Sling | 1d4 | 1d4 | no |
| Staff sling (two-handed) | 1d3, from its [stinkpot](#stinkpots) | 1d3 | no |
| Javelin | 1d6 | 1d6 | no |
| Darts | 1d3 | 1d2 | no |

### Size

Many weapons do different damage to a large target: a half-giant, a thri-kreen, a [large monster](CREATURES.md) or somebody Enlarged.
The third column above has those dice. Your damage bonuses stay the same.
Right-click a weapon to see both. The inventory and View Character show only the first, but in Dark Sun Recompiled's [wide view](RECOMPILED.md#the-inventory-and-shops-in-the-wide-view) the inventory shows both.
The club that Shillelagh makes does 1d6+1, or 2d4 to a large target. The hammer of Spiritual Hammer does 1d4+1, or 1d4 to a large target.

### Cahulaks

Cahulaks are two bladed heads on a rope, one in each hand. They follow the rules for [two weapons](#two-weapons).
A hit that does damage can tangle a target of human size or smaller. The target must save against petrification or lose its next turn.
Some [creatures](CREATURES.md), such as shadows and swarms, can't be tangled. Battle Dancers and Brutes can't use cahulaks.

### Gythka

The first attack with a gythka each round has −4 to hit.
If that attack does damage, the target's AC is 1 worse until the fight ends. You can do this again every round, but the AC never gets worse than 10.
Enemies with a gythka do the same to you.

### Lotulis, double spear and trikal

These weapons can do something extra if you are [specialized](WEAPON-SPECS.md) in them. Weapon expertise isn't enough.

- **Lotulis and double spear**: if you have two or more attacks in a round, the last one goes to a second enemy beside you, if there is one.
  The double spear does 1 less damage to that enemy, but at least 1.
- **Trikal**: a hit that does damage can trip a target of human size or smaller. The target must save against paralysis or lose its next turn.

### Stinkpots

A staff sling throws pots of burning sulphur. Whoever is hit must save against poison or be [nauseated](MAGIC.md#status-effects)
for 1d3+1 rounds. It does nothing to the undead or to anything immune to poison. Dispel Magic doesn't end it.

### Polearm reach

With a polearm or a trikal you can also attack an enemy two squares away, if you hold no other melee weapon. You can hold a shield, and have a bow in the missile slot.
It reaches two squares straight ahead, or two ahead and one to the side, but not two diagonally. It strikes over people's heads, but not through walls.
Against an enemy farther away, you shoot the bow. Enemies with polearms have the same reach.

### Magic weapons by class

There is a table for [Shattered Lands](ITEMS.md#magic-weapons-by-class) and one for [Wake](ITEMS-RAVAGER.md#magic-weapons-by-class-in-the-sequel).
The tables name no places, but the rest of those pages tells where every item is.

### Armour

[Put on your armour](#playing), then check your total armour class (AC) in the inventory. Lower is better.
Your chest, arm and leg armour count, along with your shield and Dexterity. A helm improves AC by 1.
The Loader's Characters tab explains AC on the last attack.

### Protection

- A **ring of protection** improves your AC and your saves by its plus. Of two rings only the better one counts.
  With magical armour on, the ring helps only your saves.
- A **cloak of protection** does the same, and every class can wear one. It counts together with a ring. It does nothing if you wear magical or metal armour or hold a shield.
- **[Bracers of Defense](ITEMS.md#bracers-of-defense)** and **[robes](ITEMS.md#robes)** work only without armour. Bracers set your AC and a robe improves it.
  A preserver can cast in both.

### Acid

Acid can destroy what you wear, but each hit destroys one piece of armour at most. [Here](ITEMS.md#items-against-acid) is what does it in each game.
The game rolls a d20 for the piece, which survives if the roll is at least the number for its material in the table.
Magic lowers that number: by 1 for each plus, and by 1 more if the piece has a power. A leather chest piece needs a 10, for example, and leather +1 only a 9.
If the original game had a lower number for the item, that one counts.

| Wood | Bone | Stone or obsidian | Metal | Leather | Cloth |
|---|---|---|---|---|---|
| 8 | 11 | 5 | 13 | 10 | 12 |

### New items

The lists of [plain weapons](ITEMS.md#every-mundane-weapon), [armour](ITEMS.md#every-mundane-armour-piece),
[magic items](ITEMS.md#every-magic-item), [the mod's new items](ITEMS.md#the-mods-new-items) and [the items in Wake](ITEMS-RAVAGER.md)
tell you where everything is. They give the places away.
