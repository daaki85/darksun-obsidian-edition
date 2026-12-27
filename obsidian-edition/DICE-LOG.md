# The dice log, line by line

Open [the dice log](LOADER.md#the-dice-log) in the Loader. It works the same way in both games. **Story spoilers** follow, including rewards and encounters.

In **Readable layout**, start with the result. In `● Seneca hits Arena Guard for 11 — backstab, Bone Hayneedle +1`, Seneca did 11 damage. Read across to see the guard's health and the roll.

- `19/30 (−11)` means 19 hit points (HP) left out of 30. A coral **!** marks a party member down to a third or less.
- `d20 15 vs 4+ (85%)` means a roll of 15 on a twenty-sided die. A 4 or higher would hit. The chance was 85%.
- A solid dot marks someone in your party. A hollow dot marks a monster. **▸** marks the start of a turn.
- Blue means the result favours you. Coral means it hurts you. Misses and monsters' successful [saving throws](PLAYER-GUIDE.md#saving-throws) appear dim.
  Gold draws attention to kills and rewards.

Turn on **Show details** to see how the game worked out the result.
To read the lines as they appear in **Save...** and in reports, turn off **Readable layout**.
Events start on the left. Results start two spaces in and details four spaces in.

In the examples, X acts on Y. Follow the arrow to see what happened.

## Contents

- [Fights](#fights)
- [Spells, saves and effects](#spells-saves-and-effects)
- [Checks, thief skills and searches](#checks-thief-skills-and-searches)
- [Inventory and shops](#inventory-and-shops)
- [Hit points, kills and levels](#hit-points-kills-and-levels)
- [Character creation](#character-creation), [starting gear and kits](#starting-gear-and-kits)
- [Ages](#ages)
- [Everything else](#everything-else)
- [In Wake of the Ravager](#in-wake-of-the-ravager)

## Fights

| Line | Meaning |
|---|---|
| `Round 2: K'ratchek 32, Cermak 31, Cilla 30, Gerakis 26, Slig 26` | Highest acts first. Check Now, Still to act, Done and Down above the log. A late start can miss rolls. Details show [initiative](PLAYER-GUIDE.md#initiative), e.g. `Gerakis 26 = 20 + 6 (0-9 roll), tie broken by 38 (0-199 roll)`. |
| `Initiative: K'ratchek 32, Cermak 31, ...` | Same order with the round number unknown. |
| `Rounds 4-5 go by at once: no one in the fight can act` | Nobody could act. The next list shows who can go now. |
| `Gerakis's turn` | Gerakis acts next. |
| `X attacks Y with Long Sword +1 (1d8+1): d20 = 14, needs 12+ (45%), hits AC 1, target AC 3 -> HIT` | The sword rolls one eight-sided die plus one for damage. The attack beats the required 12. It could hit armour class (AC) 1, so AC 3 is easy enough. |
| `    THAC0 19, +1 Blessed, +2 STR, +1 weapon = 15` | THAC0 is the roll needed to hit AC zero. Bonuses lower it. Subtract the target's AC to get the roll needed. See [hitting](PLAYER-GUIDE.md#hitting). |
| `    THAC0 19 base, +4 in bonuses = 15` | Some bonuses couldn't be separated. [Weapon training](WEAPON-SPECS.md) can still appear separately. |
| `  X hits Y for 11: 1d8 = [6] +1 weapon +4 STR 18` | Brackets show the actual die. Add weapon and Strength bonuses for 11. |
| `  X hits Y for 27: 1d8 = [5] +12 STR 24 +10 backstab (the dice 5 x3 = 15)` | The [backstab](PLAYER-GUIDE.md#from-behind-and-backstabs) triples the 5. Add Strength afterwards. |
| `  X hits Bulette for 10: 1d12 = [11] -1 bone (1d12 for 1d8: a large target)` | The first die replaces the second against a [large target](FEATURES.md#creature-size). Bone costs one damage. |
| `  X hits Y for 17: 1d8 = [4] +12 STR 24 +1 Enlarge (the dice 4 x110% = 5, level 1)` | Enlarge changes the dice portion. Here it adds one. |
| `    X's cahulaks tangle Y? Save against petrification: d20 = 2, needs 19+ -> tangled: loses its next turn` | A failed save costs a turn. See [cahulaks](PLAYER-GUIDE.md#cahulaks). |
| `    X's gythka pierces Y: AC 5 till the fight ends (2 wounds)` | Use this new AC for later attacks. Wounds can add up. |
| `    X's trikal trips Y? Save against paralysis: d20 = 12, needs 13+ -> tripped: loses its next turn` | The target falls and misses a turn. |
| `    X turns the double spear's last swing from Y to Z, beside it (a specialist's second foe, 1 less damage)` | The last attack switches targets. Check the extra penalty. |
| `Y's saving throw vs a stinkpot from X (paralysis/poison/death): d20 = 7, needs 14 (35% to save) -> failed: nauseated` | A [stinkpot](PLAYER-GUIDE.md#stinkpots) can cause nausea. Watch for the duration, immunity or automatic failure while helpless. |
| `    X's stinkpot bursts on Y: undead, unaffected` | The target ignores the stinkpot. |
| `    X's stinkpot: Y is nauseated, -2 to hit for 1d3+1 = 2 + 1 = 3 rounds` | Check the penalty and duration. |
| `    Draxan (a thri-kreen of the 7th level or higher) dodges a missile: d20 = 11, needs 9+ -> dodged: no damage` | The missile would hit, but the dodge stops it. |
| `    Paralyzed: hit automatically, for normal damage (AD&D's held target)` | Ignore the attack roll. Poison can land later without a save. |
| `  Y takes 10 from Poison (10 damage) and 6 from the hit, now 9/30 HP` | Two sources of damage share one HP update. |
| `Mistra dances: d20 = 3, needs 18 or less (DEX 22 -4) -> +1 to hit, damage and AC for 15 rounds` | The kit check succeeded. Read the bonuses and how long they last. |
| `Halton fights wild: d20 = 9, needs 11 or less (CON 15 -4) -> 1 more attack a round and +3 damage, -3 to hit and AC 3 worse for the fight` | Wild Fighting succeeded. Its penalties apply on either result. |
| `Mistra dances: d20 = 20, needs 18 or less (DEX 22 -4) -> stumbles: -1 to hit, damage and AC for 3 rounds (d8 = 3)` | Failure gives penalties instead. Watch for `Mistra's dance is over`. |
| `Chosen with Tab: Guard (50 HP), needs 14+ (35%) - Enter attacks it` | Check the target, health and odds before pressing Enter. Attacking from behind can change the odds. |
| `Look: Mountain Stalker: HP 38/60, AC 4, THAC0 11, chaotic evil.` | Look reveals health, defences, attack score and alignment. |
| `Seneca walks out of Templar's reach: an attack of opportunity (1 more this round)` | Leaving reach invites a free attack. The count shows how many more the foe has. Shooting or fighting unarmed nearby can also provoke one. |
| `Seneca, on Guard, strikes Templar as it steps into reach` | Seneca used Guard to strike an approaching enemy. |
| `Squares in reach: hidden (R shows them)` | Press R to toggle the movement display. |
| `F10: Ester's move taken back (can walk again)` | Walk again from your starting square. |

Look for `from behind`, `BACKSTAB` or `unseen` to tell how the attacker struck. A natural 20 hits without extra damage, a natural 1 misses. A line like `-> miss (Cloak of Displacement)` explains an exception.

[Kit](KITS.md) names explain changes such as `+1 Healer`. An Arcanist's extra level appears in the caster level itself.

## Spells, saves and effects

| Line | Meaning |
|---|---|
| `Shocking Grasp damage: 1d8 = [5] +10 = 15 (1d8 + 1 for each caster level: 10 at caster level 20, which counts as 10)` | Add the level bonus to the die. Check for a limit. |
| `Lex's Magical Stone at Zombie: attack d20 = 9, needs 12+ (45%) (THAC0 16, +1 DEX; target AC 3) -> MISS: the spell does nothing, the 7 damage rolled lost` | Some spells need an attack roll before they can hurt anyone. |
| `  Slig takes 15 from Shocking Grasp, now 3/18 HP` | Check actual damage and HP left after saves and protection. |
| `    Blur lasts 23 rounds (caster level 20: 1 for each caster level = 20 + 3 from the dice; dice 3d1)` | Add the caster's contribution and dice to get the duration. |
| `    Stoneskin has 7 charges (caster level 9: 1 for each 2 caster levels = 4 + 3 from the dice; dice 1d4 = [3])` | Count protected hits in charges. See [Magic](MAGIC.md). |
| `    Acid Arrow burns 3 rounds more, 2d4 at the start of each (...)` | The initial hit is over. Three more rounds of damage remain. |
| `    Acid on Slig: 2d4 = [3 + 1] = 4 acid damage` | This is one of those later rolls. Other lines track remaining images and charges. |
| `    Stoneskin on Celgor: the blow stopped, one charge used, 5 left` | A charge stopped this hit. Five remain. |
| `Harm: all the target's hit points but 1d4 (...)` | The die tells you how many HP remain. |
| `    Slig is swept off its feet: loses its next turn` | Skip the next turn. |
| `  Wall of Thorns' wall instead: 8 + AC 3 = 11` | The wall uses the target’s AC to work out damage. |
| `Strength: 1d6 = 5 -> Cilla's STR +5 while it lasts (at most 24)` | The bonus stops at the limit shown. |
| `Y magic resistance 30% vs Fireball: d100 = 71 -> not resisted` | A low roll blocks the spell before the saving throw. Here the spell gets through. |
| `Chill Touch on Zombie, undead: no damage, no STR lost; Afraid 1d4 = 3 rounds instead` | Read what replaces the usual effect on this creature. |
| `    Jenna takes 14 damage: Rainbow Pattern's hold on it ends` | Damage broke the hold. |
| `Cloudkill: Guard dies (under 4 HD: no save; its level for saves 3)` | Too few hit dice for a save. |
| `Shadow drains 1 STR from Gerakis: Weakened for 2d4 = 5 turns (no save)` | The attack lowers Strength. Check how long and whether a save is possible. |
| `Djinn turns invisible (14 rounds) and makes 6 mirror images of itself` | The creature gained two effects at once. |
| `Tari's bite on Seneca: 1 in 10, and a d2 for the manual's 1 in 20: 2 -> no disease` | A second roll decided whether the bite spread disease. |
| `At rest: Seneca casts Cure Serious Wounds on Gerakis (4th-level slots: 1 left)` | A spell spent during rest. The number counts slots left at that level. |
| `Gerakis rests 8 hours: +3, +2 (CON 16) = +5, now 35/40 HP` | Read the recovery roll and Constitution bonus separately. |
| `The party traveled 4 hours.` | Time passed. Resting and waiting also get time entries. |
| `    Dispel Magic on Slig's Blessed: d100 = 60, needs 85 or less (50 + 5 x 7 - 5 x 0 (its caster's level)) -> dispelled` | Check each effect separately. A low roll removes this one. |
| `Cilla can't cast Fireball there: no line of sight` | Choose a spot the caster can see. |
| `Script: random monsters come (request 8: 32766, 1, 0)` | The story called for an encounter. Ignore the numbers in brackets. |
| `Cilla's STR 12 -> 16` | Old score on the left, new score on the right. |
| `    Abjure on Y: d20 = 14, needs 12 or more (11 - caster level 5 + its level 6) -> sent away` | A high roll sends a summoned creature away. |
| `Seneca turns Zombie: d20 = 14, needs 10+ (priest level 3 vs 2 HD, AD&D's table) -> turned: flees 3d4 = 7 rounds (Afraid)` | Compare priest level and hit dice (HD, a measure of creature strength). Undead may flee or be destroyed outright. |
| `Seneca turns Zombie: d20 = 5, needs 10+ (...) -> not turned: can't try again on it this fight` | A failed attempt rules out another try on this foe this fight. |
| `    Summoning: 1d3 = 2 picks which of its 3 creatures comes` | The roll selects a creature from the list. |
| `    Mirror Images on X: d100 = 41, 75 or less strikes an image -> an image is struck instead, the blow lost` | The roll hit a copy. The real target escaped the blow. |
| `X is confused: d10 = 4 -> does nothing` | The die decides this turn's action. |
| `Paralyzing attack: lasts 7 rounds unless saved against (2d4 = [4 + 3] = 7)` | This duration applies only if the save fails. |
| `Y's saving throw vs Fireball from X (spell): d20 = 12 +1 Blessed = 13, needs 11 (55% to save) -> saved: half damage, 19 of 38` | A [saving throw](PLAYER-GUIDE.md#saving-throws) resists an effect. Add bonuses before comparing with the number needed. |
| `Y's saving throw vs Spook from X (...): d20 = 9 -1 Spook, the caster's levels = 8, needs 16 (...) -> failed` | Caster or target level can change the roll. |
| `Guard's saving throw vs Hold Person from Seneca (...): Guard is too big for Hold Person -> unaffected` | Size protects this target. |
| `Hold Person: Champion is a thri-kreen, not a person -> unaffected (no saving throw)` | The spell affects only certain kinds of creatures. |
| `Hold Person: Templar has Free Action: can't be Paralyzed -> unaffected (no saving throw)` | Another effect already protects the target. |
| `X gives Blessed to Y, Z: +1 to hit, +1 on saves` | Both targets gain the effect. Look for `Blessed ends on Y` when one loses it. |
| `X gives Paralyzed to Y, in place of the one it had: ...` | The new effect replaced an old one. |

A natural 1 fails and a natural 20 saves when a save is allowed. Watch for `none allowed (cannot save) -> failed` or `not needed (saves automatically) -> saved`. A save can prevent damage or reduce it, as in `saved: half damage, 19 of 38`. Check the HP line for the final loss. A cloud can force another save each round without naming a caster.

## Checks, thief skills and searches

| Line | Meaning |
|---|---|
| `X DEX check: d20 = 9, needs 16 or less (DEX 16) -> success` | Roll at or below Dexterity. |
| `Daaki CHA check: 0-19 = 15, needs 16 or less (CHA 20 - 4) -> success` | This story check starts at zero. Apply the penalty to Charisma. |
| `Daaki shoots at the archery target (15 squares from the target, 8 from the Bowyer): 0-20 = 2, needs under 14 (DEX 21 - 15 / 2), the centre 4 or less -> the centre: the Bowyer's reward, 6 Arrows +2` | Check distance to the target and the Bowyer before moving. |
| `Cilla tries to open locks: d100 = 35, needs 42 or less -> success` | A hundred-sided roll makes 42 or less a 42% chance. Details show the skill bonuses. |
| `Cilla tries to climb walls: d100 = 40 -> failure (an effect stops it)` | An effect can stop a skill regardless of the roll. |
| `Zulak uses Graft Weapon: power check d20 = 14, needs 11 or less -> it fails` | A low roll activates the power. Details show how the game found the target number. |
| `Zulak uses Graft Weapon within Terrannus's Synaptic Static: d20 = 4 against 1, Terrannus's d20 = 9 against 11 (and at least 4) -> disrupted by the static` | Compare both checks to see who won the contest. |
| `    K'ratchek spends 16 PSP (52 -> 36)` | Psionic strength points (PSP) pay for using or maintaining powers. Check the balance after the arrow. |
| `    Cyrus regains 8 PSP (20 -> 28)` | Points came back. |
| `  Terrannus's psionic defence (Intellect Fortress from Gerakis, 4 PSP): d19 = 13, needs over 17 (the attacker's power check d20) -> not resisted` | The defender must beat the attacker's roll. Check who supplied the defence and paid for it. |
| `Cilla picks Tobrian's pocket: d100 = 23, needs 45 or less -> success` | The [pickpocket](FEATURES.md#picking-pockets) succeeded. |
| `  Cilla lifts Stone Dagger from Tobrian unnoticed.` | An item changed hands without an alarm. |
| `  coins: 3d4+3 (2 to 5 for each of 3 thief levels) = 11` | The dice set the number of coins. |
| `Daaki hides in shadows: d100 = 12, needs 55 or less (55, in the dark of night) -> hidden` | Darkness preserves the full hiding chance here. |
| `Taru becomes a wyvern, healed 12 HP: d6 = 4, 40% of the 30 lost (2 left today)` | The druid recovers a share of missing HP. Two changes remain today. |
| `  Daaki moves silently to get away: d100 = 12, needs 55 or less -> success` | After a failed theft, silence can prevent discovery. |
| `Cilla fast-talks Tobrian: d20 = 9, needs 10 or less (CHA 13, Tobrian's WIS 17 -3) -> talks the way out` | If caught, compare adjusted Charisma with the roll. |
| `Cilla tries to open locks: d100 = 40 -> failure (Cilla failed this lock at this thief level: another try once a level is gained)` | Try another thief or gain a thief level first. |
| `Tezral hides in shadows: d100 = 21, needs 27 or less (54, halved in daylight) -> hidden` | Daylight halved the chance before the roll. |
| `Cilla sneaks to Merzol's hay, past him: hides in shadows: d100 = 42, needs 50 or less (50, the Elven Shadow-walker: not halved in daylight) -> hidden` | The kit lets this thief keep the full chance. |
| `    X's special effect on Y: d10 = 1, works on a 1 -> it works` | An extra effect on a hit. Only one roll in ten triggers it. |
| `    X's Bone Long Sword nearly broke: 0 on 0-7, then 12 on 0-19 (needed 0)` | The second roll spared the weapon. |
| `    X's Bone Long Sword BREAKS: 0 on 0-7 and 0 on 0-19 (1 in 160 after each hit)` | Both rolls came up zero. Replace the weapon. |
| `  Rampager's acid on Gerakis's Leather Chest Armor: d20 = 12, needs 10 (AD&D's, 10 for leather; the game's: destroyed without a roll) -> safe` (or `-> CORRODED`) | The first number needed is the one that counts here. |
| `  Detonate's blast on Cilla's Bone Helm: d20 = 7, breaks it under 15 (15) -> DESTROYED` | A low roll destroys the item. |
| `Haystack searched: 0-10 = 7, an old, soiled loincloth (the party's 2nd find of 6 in hay)` | Read the find and how many searches have paid off. |

## Inventory and shops

| Line | Meaning |
|---|---|
| `Ester takes Bone Axe, Guava (4)` | The number counts copies of the item. |
| `Plain weapons left: Wooden Club` | Looting skipped ordinary weapons. |
| `No room in the backpacks for: Leather Chest Armour` | Clear pack space and try again. |
| `Into the purse: 2,350 ceramic pieces` | Coins went straight into party funds. |
| `Gerakis sells 9 things for 95 ceramic pieces: Wooden Club 1, Bone Axe 4, ...` | Check the number sold and the total payment. |

## Hit points, kills and levels

| Line | Meaning |
|---|---|
| `  Slig now 8/18 HP (-10)` | Current HP, maximum HP and change. |
| `  Gerrard regenerates 1 HP (CON 22), now 16/35 HP` | Constitution restored a point. |
| `  Rampager now 69/72 HP (-3: 3 of the 7 rolled, non-magical weapons do half)` | Resistance reduced the rolled damage. |
| `Cilla shakes off Psionic Blast's imagined wounds as the fight ends: +23 HP, now 30/38` | Temporary wounds disappear at the end of combat. |
| `Slig is killed` | Look for experience (XP) below. Some kills give none. |
| `Fight over: 3 rounds, 4 kills; the party dealt 61 damage and took 19` | Totals count actual HP lost, including spells. Check the following lines for each member. Arena waves count separately. |
| `    Seneca: 2 of 2 attacks hit, 30 dealt, 1 kill` | An individual summary counts hits, damage and kills. |
| `XP: Gerakis +67, K'ratchek +22, ... (for Slig 270)` | Each member's share of the award. |
| `XP: Dag +137 (+12 for Fighter, STR 17) (for Mountain Stalker 500)` | A high score earned extra XP for one class. Watch for XP held at the cap. |
| `Lex's XP held at the cap: 374,999, 749,999 shared by 2 classes (15 not counted)` | The last number shows XP lost to the limit. |
| `Cilla is now a 3rd level Ranger` | The named class advanced. |
| `    max HP unchanged: the game divides the hit point total by the classes, ...` | Dividing between classes can leave no visible gain. |
| `Cilla's 3rd Ranger level: hit points d10 = 2, raised to 3 for CON 21` | Read the die first, then any second roll and Constitution adjustment. |
| `Kel's saving throws worked out again: PPD 11 to 10, BW 13 to 12` | Lower targets make future saves easier. PPD covers paralysis, poison and death. BW means breath weapon. |

## Character creation

| Line | Meaning |
|---|---|
| `Character creation, DEX 9: best of four 4d4 (4, 4, 4, 4) = 4, +4, -1 dwarf = 7, raised to 9 (the Thief's minimum)` | Read the winning roll, adjustments and class minimum in order. |
| `Character creation: the six scores add up to 101` | Use the total to compare rolls quickly. |
| `Character creation, hit points 15: Fighter d10 per level: 7 + 9; Thief d6 per level: 5 + 1 = 22, / 2 classes = 11, +4 CON 16 = 15` | Add each class's dice, then follow the division and bonuses. If HP roll twice, use the last result. |
| `Character creation: RECALL puts back the stored roll, as it was rolled:` | RECALL restored a stored roll. |
| `Character creation: a name picked at random, 1d33 = 6` | The number picks a name from a list. |

### Starting gear and kits

Check [kit gains and costs](KITS.md) if a character starts with different equipment.

| Line | Meaning |
|---|---|
| `Grog starts with a plain obsidian long sword for the weapon specialization chosen, in place of the bone long sword` | The weapon matches your training. |
| `Swat starts with more gear: Short Sword (in hand), Arm Armor, Leg Armor` | Extra gear. Check which pieces went straight into use. |
| `Halton starts with a Fine Bow (+1 to hit): a Spellarcher's` | A kit supplied a special weapon. |
| `Yilballa's Chest Armor is left behind: their classes can't use it` | Class restrictions removed an item. |
| `X's Long Sword goes to the right hand, the weapon hand, and the Shield to the left` | Check the right hand for your main weapon. |
| `    X's Shield goes into the backpack: the weapon takes both hands` | The shield is still in your pack. |
| `X starts with a shield in place of the Club: an Arena Champion fights with one` | The kit traded a weapon for a shield. |
| `X's Club is left behind: a Brute fights with two-handed weapons only` | No replacement for this unusable weapon. |
| `X starts with a plain bone polearm in the backpack too: a Myrmidon's second weapon spec` | Look in the pack for the second choice. |
| `X starts with a second Long Sword in the left hand, in place of the Shield: a Battle Dancer fights with two` | A second blade replaces the shield. |
| `X starts with a second Dagger in the left hand, in place of the Shield: a Poisoner fights with two of its weapon spec` | The Poisoner gets a matching dagger. |
| `X starts with a plain bone dagger in place of the Long Sword: a Ghetto Fighter fights best with one` | The kit favours a different weapon. |

## Ages

See [aging](FEATURES.md#ages-and-magical-aging) for the risks of changing age.

| Line | Meaning |
|---|---|
| `Cyrus the Great is 21 (a human: 15 + 1d8 = 6, as the creation screen rolled); middle-aged at 40.` | Starting age and the next threshold. |
| `16 Fortuary is Gerakis's birthday: Gerakis is 60, middle-aged: STR -1, CON -1, INT +1, WIS +1.` | Read score changes when a birthday crosses a threshold. |
| `Today is 1 Dessalia, the first day of the festival.` | Watch for [festival benefits](PLAYING-WITH-THE-MOD.md#festivals). |
| `K'ratchek's system shock (Haste's aging): d100 = 89, needs 99 or less (CON 19) -> survives` | Roll at or below the limit to survive magical aging. Check the next line for years gained. |
| `Gerakis's system shock (Restore Youth): d100 = 40, needs 99 or less (CON 22) -> survives` | Growing younger can also be fatal. |
| `Restore Youth: Gerakis has no magical years to take back (27, Gerakis's true age).` | Only magical years can be reversed. |

## Everything else

| Line | Meaning |
|---|---|
| `Quick save: "Quick - 3 Dominary, 14:20" (the QUICK page, slot 2)` | Find the save on QUICK. Autosaves also name the slot. |
| `Quick save: not made, the game was busy` | Try again once the game is ready. Check the reason before relying on a save. |
| `Quick load: no quick save or autosave yet` | There is nothing on QUICK to load. |
| `Dice log attached.` | Logging has begun. |
| `Cilla's torch burns out.` | Replace the light if you still need it. |
| `Cilla takes the Ring of Protection +1 (+1 AC, +1 on saves) from the dead prisoner's body.` | Check who received the reward. |
| `Message: Long Sword is broken !` | The game's own message. |
| `Dinos cooks the vulture and the party eats with him: ... restored as after a full rest (HP, PSP and spell slots); the game gives each 100 XP` | A story event restored the party. Check for XP separately. |
| `Dreamwalker reads the scroll of Magic Missile: d100 = 37, needs 60 or less (INT 14) -> learnt` | A low roll teaches the spell. Look for a reason if learning is blocked. |
| `Xan can't learn Armor from the scroll: not one of a Shinobi's spells (the scroll is kept)` | An unsuitable spell leaves the scroll intact. |
| `Xan reads the scroll of Shield: read languages d100 = 70, needs 35 or less -> can't read it (the scroll is used up)` | The reading check consumed the scroll. |
| `The shocking arrows go back to Lex from Jenna: only a Spellarcher carries them (7)` (how many) | The arrows returned to their owner. The number counts arrows. |
| `Gerakis's chill arrows are put away in the backpack: only a Spellarcher readies them (24)` (how many) | Check the pack for arrows the wearer can't use. |
| `Daaki makes one of the chill arrows in the quiver (1 of 24 now): a 1st-level slot used; ...` | Check the stack, capacity and spell slot spent. |
| `Daaki can't weave spell arrows in armour.` | Remove armour before trying again. |
| `Gerakis specializes in the long sword and the gythka.` | Check the party's starting choices. |
| `Cermak is an Arcanist.` | A starting kit. |
| `Cilla knows Armor.` | A starting spell. |
| `Gerakis's Leg Armor is now counted as worn (it had been counted as held, and gave no AC)` | The armour now protects the wearer. |
| `Cilla's Thieves' Tools is put away in the backpack (it had been counted as held)`; `Lex's Bow is now held, ready to use (it had been counted as worn)` | An item changed position. Check the pack or equipped slot. |
| `Tamar, a Healer, knows the sphere of the cosmos's spells: Abjure, Cloak of Bravery, ...` | The list shows spells gained through a kit. |
| `Memory is running low: 23 KB spare with the map open. The game stops with "Out of memory" when it runs out: save and restart the game soon (a new start has it all back).` | Save and restart soon. See [troubleshooting](README.md#when-something-goes-wrong). |
| `Memory is in pieces: 40 KB spare with the map open, but the largest piece is 20,000 bytes, ...` | Free space is split up. Save and restart even if the total looks high. |
| `Dark Sun Recompiled's window has stopped answering (8 s). A freeze report is saved in ...` | Keep the [report](README.md#crash-freeze-and-item-reports) for diagnosis. |
| `AC of Gerakis against Wild Mul: 8 (base 10, armour -1, DEX -1, other +0)` | Turn on **Show unlabelled rolls** for this AC breakdown and the following dice, script and weapon checks. |
| `Dice: 1d8 = [3] = 3` | A die roll the log couldn't match to an event. |
| `Script roll: 0-9 = 4 (script position 1234)` | A story roll. The range starts at zero. |
| `    X's Bone Club can't break` | A weapon check with no risk of breakage. |
| `rand() = 12345  (at 1234:5678)` | An unlabelled random number. |
| `Check: d20 = 7` | An unlabelled check. |
| `(The Loader stopped one of its own writes over the game's memory: ...)` | The Loader blocked a change. Include this line in a report. |
| `Loader error in the dice log: ...; it carries on` | The log may have gaps. Report repeated errors. A burst can also cause `(12 rolls came too fast to record)`. |

An alert such as `Obsidian Dagger is gone from Ar'Anda's left hand: ... An item report is saved in ...` gives the last slot and the [report location](README.md#crash-freeze-and-item-reports). Both games can report losses.

## In Wake of the Ravager

[Wake](RAVAGER.md) adds these lines. Story events from Shattered Lands stay in that game.

| Line | Meaning |
|---|---|
| `Thy'rokh has a Grove Warden's AC: 1 better for every 3 druid levels.` | A bonus for a member of the supplied party. |
| `X starts with a gythka +1 for the weapon specialization chosen, in place of the Longsword` | Training determined the starting +1 weapon. |
| `X starts with leather armour in place of the Ring Armor: a Ravager wears light armour only` | Kit restrictions changed the starting armour. |
| `Lex brings 454 ceramic pieces from Shattered Lands (the party's money: 1,810)` | An imported member paid a share. Check the running total. |
| `Lex brings the story so far from Shattered Lands` | This member supplied the history for custom maps. |
| `Salesperson stocks 3 of the mod's new items` | An older save gained new stock. |
| `Prismatic Spray strikes Draxan: 1d8 = 5, a blue ray: turned to stone, unless it saves` | Check the colour and save for each ray. One target can get two rays. |
| `Prismatic Spray blinds Terrannus too, 2d4 rounds: 7 hit dice, under 8 (no save)` | Low hit dice can also mean blindness. |
| `    Death Spell on Int. Devourer, an intellect devourer: d100 = 12, works on 25 or less -> it works` | This creature gets a separate chance to escape Death Spell. |
| `Y's saving throw vs Mass Charm from X (...): on X's side -> unaffected` | The charm skipped an ally. |
| `    Int. Devourer can't touch Terrannus: Protection from Evil keeps an intellect devourer at bay` | Protection kept this enemy away. |
| `    Slig's saving throw vs paralysis/poison/death: d20 = 7, needs 13 with the game's adjustments` | With no spell named, you see the sheet's target. Only a natural 1 or 20 gives a definite result here. |
| `    Power Word Stun: 2d4 = [3 + 3] = 6 rounds stunned (by its target's hit points: ...)` | Current HP determine how many dice to roll. |

Other spell rolls tell you what remains. In `Heal: 1d4 = 3: healed to all but 3 of its hit points`, the target is three short of full health. In `Harm: 1d4 = 2: left with 2 hit points`, only two remain. Reincarnation can roll twice, as in `Reincarnation: 1d8 = 6 picks the new race: halfling` and `Reincarnation: 1d2 = 1 picks the sex`.
