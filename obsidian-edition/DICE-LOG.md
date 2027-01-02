# The dice log, line by line

Open [the dice log](LOADER.md#the-dice-log) in the Loader. It works the same way in both games. **Story spoilers** follow, including rewards and encounters.

In **Readable layout**, each line starts with the result. `● Gerakis hits Arena Guard for 11 — Long Sword` means that Gerakis hit the guard with a long sword and did 11 damage. Read across to see the guard's health and the roll.

- `19/30 (−11)` means 19 hit points (HP) left out of 30. A coral **!** marks a party member down to a third or less.
- `d20 15 vs 4+ (85%)` means a roll of 15 on a twenty-sided die. A 4 or higher would hit. The chance was 85%.
- A solid dot marks someone in your party. A hollow dot marks a monster. **▸** marks the start of a turn.
- Blue means the result favours you. Coral means it hurts you. Misses and monsters' successful [saving throws](PLAYER-GUIDE.md#saving-throws) appear dim.
  Gold draws attention to kills and rewards.

Turn on **Show details** to see how the game worked out the result.
To read the lines as they appear in **Save...** and in reports, turn off **Readable layout**.
Events start on the left. Results start two spaces in and details four spaces in.
With **Show details** off you don't see those details. At the end of a fight, each member's part is one of them.

The tables below explain the lines as they stand without **Readable layout**. In the examples, X acts on Y. What comes after an arrow is the result.

## Contents

- [Lines to act on](#lines-to-act-on)
- [Fights](#fights)
- [Spells, saves and effects](#spells-saves-and-effects)
- [Checks, thief skills and searches](#checks-thief-skills-and-searches)
- [Inventory and shops](#inventory-and-shops)
- [Hit points, kills and levels](#hit-points-kills-and-levels)
- [Character creation](#character-creation), [starting gear and kits](#starting-gear-and-kits)
- [Ages](#ages)
- [Falling and raising the dead](#falling-and-raising-the-dead)
- [Everything else](#everything-else)
- [In Wake of the Ravager](#in-wake-of-the-ravager)

## Lines to act on

| Line | What to do |
|---|---|
| `Memory is running low: 23 KB spare with the map open. When it runs out, the game stops with "Out of memory". Save and restart the game soon, and all of it is free again.` | Save and restart soon. See [troubleshooting](SAVES.md#troubleshooting). |
| `Memory is in pieces: 40 KB spare with the map open, but the largest piece is 20,000 bytes. ...` | There is enough memory, but only in small pieces. Save and restart soon. |
| `Dark Sun Recompiled's window has stopped answering (8 s). A freeze report is saved in ...` | The game has frozen. Please [send the report](SAVES.md#crash-freeze-and-item-reports). |
| `(The Loader blocked a faulty change to the game's memory: ...)` | The Loader refused to make an unsafe change. Please put this line in a report. |
| `Loader error in the dice log: ...; it carries on` | The log may have a gap here. Please report it if it comes back. `(12 rolls came too fast to record)` is a gap too. |

If an item vanishes in either game, the log can warn you: `Obsidian Dagger is gone from Ar'Anda's left hand: ... An item report is saved in ...`. The line names the item's last place and the file. Please [send us the report](SAVES.md#crash-freeze-and-item-reports).
If most of your items vanish at once, the Loader can take it for a loaded game and say nothing. Please tell us about that too.

## Fights

| Line | Meaning |
|---|---|
| `Round 2: K'ratchek 32, Cermak 31, Cilla 30, Gerakis 26, Slig 26` | A new round, and the order everybody acts in, highest first. Above the log, the same names stand under Now, Still to act, Done and Down. The details show each [initiative](PLAYER-GUIDE.md#initiative), such as `Gerakis 26 = 20 + 6 (0-9 roll), tie broken by 38 (0-199 roll)`. If logging begins in the middle of a fight, some rolls are missing. When the log doesn't know the round, the line begins with `Initiative:`. |
| `    Skel. Warrior 30 = 30 for surprise, no roll` | In Wake of the Ravager, enemies who surprise the party don't roll in the first round. Each has 30 plus its DEX adjustment, and wins ties. |
| `Rounds 4-5 go by at once: no one in the fight can act` | Nobody could act, so the game played these rounds at once. The next list shows the order now. |
| `X attacks Y with Long Sword +1 (1d8+1): d20 = 14, needs 12+ (45%), hits AC 1, target AC 3 -> HIT` | The sword does one eight-sided die plus 1. The roll of 14 is more than the 12 needed, so it hits. It would have hit even armour class (AC) 1, which is harder than the target's 3. |
| `    THAC0 19, +1 Blessed, +2 STR, +1 weapon = 15` | How the attacker got to a THAC0 of 15, the roll needed to hit AC 0. Every bonus lowers it. Take the target's AC off it, and you have the roll needed here. See [hitting](PLAYER-GUIDE.md#hitting). |
| `    THAC0 12, +3 DEX, +2 Strong Draw = 7. Strong Draw: d20 = 5, needs 10 or less (STR 18 - 8) -> +2 to hit and +4 damage` | The same for an arrow of a ranger with [Strong Draw](CHARACTERS.md#proficiencies), and the check it was shot with. |
| `    THAC0 19 base, +4 in bonuses = 15` | The same, when the log can't tell the bonuses apart. The bonus of [a weapon spec](WEAPON-SPECS.md) is still shown apart. |
| `  X hits Y for 11: 1d8 = [6] +1 weapon +4 STR 18` | The brackets show what the die rolled. The bonuses of the weapon and of Strength bring the 6 up to 11. |
| `  X hits Y for 27: 1d8 = [5] +12 STR 24 +10 backstab (the dice 5 x3 = 15)` | The [backstab](PLAYER-GUIDE.md#from-behind-and-backstabs) multiplies the roll of 5 by three, and that makes 15. The 12 of Strength are added after that. |
| `  X hits Bulette for 10: 1d12 = [11] -1 bone (1d12 instead of 1d8: a large target)` | Against a [large target](PLAYER-GUIDE.md#size) this weapon rolls a twelve-sided die, not its usual eight-sided one. Bone does 1 less damage. |
| `  X hits Y for 17: 1d8 = [4] +12 STR 24 +1 Enlarge (the dice 4 x110% = 5, level 1)` | Enlarge adds only to the roll of the dice. Here it adds 1. |
| `    X's cahulaks tangle Y? Save against petrification: d20 = 2, needs 19+ -> tangled: loses its next turn` | A failed save costs a turn. See [cahulaks](PLAYER-GUIDE.md#cahulaks). |
| `    X's gythka makes Y's AC worse: AC 5 until the fight ends (2 hits so far)` | Y is easier to hit for the rest of the fight. Each such hit makes the AC 1 worse. |
| `    X's trikal trips Y? Save against paralysis: d20 = 12, needs 13+ -> tripped: loses its next turn` | The target falls and misses a turn. |
| `    X's last attack with the lotulis goes to Z, beside Y (weapon spec: the last attack goes to a second enemy)` | The round's last attack goes to a second enemy beside the first. |
| `    X makes an extra attack with the double spear on Z, beside Y (weapon spec: for 1 less damage)` | One more attack this round, on a second enemy. It does 1 less damage. |
| `    X twirls the double spear: Y is at -1 to hit and damage this round and the next` | The first attack with a double spear on an intelligent enemy. Its attacks name `the double spear's twirl` while it lasts. |
| `    THAC0 ... . AC 5, 1 better as Y parries with the lotulis = 4` | Y is specialized in the lotulis, so a melee attack meets a better AC. A Swashbuckler who chose the dagger parries with it the same way. |
| `Y's saving throw vs a stinkpot from X (paralysis/poison/death): d20 = 7, needs 14 (35% to save) -> failed: nauseated` | Whoever is hit by a [stinkpot](PLAYER-GUIDE.md#stinkpots) is nauseated, unless they save or are immune. A helpless target gets no save. |
| `    X's stinkpot bursts on Y: undead, unaffected` | Undead and creatures immune to poison are never nauseated, but the pot's damage counts. |
| `    X's stinkpot: Y is nauseated, -2 to hit for 1d3+1 = 2 + 1 = 3 rounds` | Y's attacks are 2 worse for three rounds. |
| `    K'ratchek (a thri-kreen of the 7th level or higher) tries to dodge a missile: d20 = 11, needs 9+ -> dodged: no damage` | The missile would have hit. Thri-kreen of level 7 or higher dodge one on a 9 or more. |
| `    Paralyzed: the attack hits automatically, for normal damage (AD&D's rule for a held target)` | The target can't move, so the attack hits whatever the roll, unless a mirror image takes the blow. The target gets no save against poison either, and the poison's damage can come a little later. |
| `  Y takes 10 from Poison (10 damage) and 6 from the hit, now 9/30 HP` | The poison and the blow both did damage, and one line tells what is left. |
| `Mistra dances: d20 = 3, needs 18 or less (DEX 22 -4) -> +1 to hit and damage, AC 1 better for 15 rounds` | The dance worked. The line shows its bonuses and how long they last. |
| `Halton fights wild: d20 = 9, needs 11 or less (CON 15 -4) -> 1 more melee attack a round and +3 damage, -3 to hit and AC 3 worse (10 at worst) for the fight` | Wild Fighting worked. Its penalties come whether it works or not. |
| `Mistra dances: d20 = 20, needs 18 or less (DEX 22 -4) -> stumbles: -1 to hit and damage, AC 1 worse for 3 rounds (d8 = 3)` | The dance failed, and it brings penalties instead. `Mistra's dance is over` comes when they end. |
| `Chosen with Tab: Guard (50 HP), needs 14+ (35%) - Enter attacks it` | The enemy you chose, its hit points and your chance to hit it. [Enter attacks it](PLAYING-WITH-THE-MOD.md#choosing-an-enemy-tab-and-enter). The chance can be better from behind, or for an arrow with [Strong Draw](CHARACTERS.md#proficiencies). |
| `Look: Mountain Stalker: HP 38/60, AC 4, THAC0 11, chaotic evil.` | What the eye shows of a monster in a fight: health, defence, attack score and alignment. |
| `Seneca walks out of Templar's reach: an attack of opportunity (1 more this round)` | Seneca walked away from an enemy, and the enemy strikes for free. It can do that once more this round. [Shooting at someone else or fighting bare-handed](PLAYER-GUIDE.md#moving-in-a-fight) beside an enemy can bring one too. |
| `Seneca, on Guard, strikes Templar as it steps into reach` | Seneca was on Guard and strikes the first enemy who steps close. |
| `Squares in reach: hidden (R shows them)` | **R** shows or hides the squares you can reach. |
| `F10: Ester's move taken back (can walk again)` | The move is undone, and Ester can walk again from where the turn began. |

`from behind`, `BACKSTAB` and `unseen` tell how the attacker struck. A roll of 20 hits, without extra damage, and a 1 misses. For an exception the line gives the reason, as in `-> miss (Cloak of Displacement)` or `-> HIT (Paralyzed)`.

A bonus from a [kit](KITS.md) has the kit's name, such as `+1 Healer`. An Arcanist's extra level is already in the caster level.

## Spells, saves and effects

| Line | Meaning |
|---|---|
| `Shocking Grasp damage: 1d8 = [5] +10 = 15 (1d8 + 1 for each caster level: 10 at caster level 20, which counts as 10)` | The die, plus 1 for each of the caster's levels. The damage stops growing at level 10. |
| `Lex's Magical Stone at Zombie: attack d20 = 9, needs 12+ (45%) (THAC0 16, +1 DEX; target AC 3) -> MISS: the spell does nothing and the 3 damage rolled is lost` | This spell needs an attack roll. It missed, so the damage rolled before it is lost. |
| `  Slig takes 15 from Shocking Grasp, now 3/18 HP` | What the spell really did, after saves and protection, and the HP left. |
| `    Blur lasts 23 rounds (caster level 20: 1 for each caster level = 20 + 3 from the dice; dice 3d1)` | How long the effect lasts: one round for each of the caster's levels, and 3 more. |
| `    Stoneskin has 7 charges (caster level 9: 1 for each 2 caster levels = 4 + 3 from the dice; dice 1d4 = [3])` | Some effects last for a number of uses, not for a time. This one can stop seven blows, but fire and other magic use up charges too. See [Magic](MAGIC.md#wizard-spells). |
| `    Acid Arrow burns 3 rounds more, 2d4 at the start of each (...)` | The first hit is over, and three more rounds of acid follow. |
| `    Acid on Slig: 2d4 = [3 + 1] = 4 acid damage` | One of those later rounds. Lines like it tell how many images or charges are left of other spells. |
| `    Stoneskin on Celgor: the blow stopped, one charge used, 5 left` | A charge stopped this hit. Five remain. |
| `Harm: leaves the target only 1d4 hit points (...)` | The spell leaves the target with as many HP as the die shows. |
| `    Slig is swept off its feet: loses its next turn` | Slig failed its save against Whirlwind and loses its next turn. |
| `  Wall of Thorns' damage goes by AC, not by the dice: 8 + AC 3 = 11` | The damage goes by the target's AC here, not by the dice. |
| `Y magic resistance 30% vs Fireball: d100 = 71 -> not resisted` | A 30 or less would have stopped the spell. This one gets through, and the saving throw comes next. |
| `Chill Touch on Zombie, undead: no damage, no STR lost; Afraid 1d4 = 3 rounds instead` | Some creatures feel a spell differently. The line shows what happens instead. |
| `    Jenna takes 14 damage: Rainbow Pattern's hold on it ends` | Damage broke the hold. |
| `Cloudkill: Guard dies (under 4 HD: no save; it counts as level 3 for saves)` | Creatures with fewer than 4 hit dice get no save. |
| `Shadow drains 1 STR from Gerakis: Weakened for 2d4 = 5 turns (no save)` | The shadow's touch takes a point of Strength for five turns. There is no save. |
| `Djinn turns invisible (14 rounds) and makes 6 mirror images of itself` | The creature gained two effects at once. |
| `Tari's bite on Seneca, second roll for the disease: d2 = 2, works on a 1 -> no disease` | A tari's bite can bring a disease one time in twenty, so the game rolls twice. The second roll spared Seneca. |
| `At rest: Seneca casts Cure Serious Wounds on Gerakis (4th-level slots: 1 left)` | A spell cast before the party sleeps, and how many of that level are left. |
| `Gerakis rests 8 hours: +3, +2 (CON 16) = +5, now 35/40 HP` | The hit points that sleep gives back. The second number is for a high Constitution. |
| `The party traveled 4 hours.` | The time a journey took. Resting and waiting have lines like it. |
| `    Dispel Magic on Slig's Blessed: d100 = 60, needs 85 or less (50 + 5 x caster level 7) -> dispelled` | The spell tries each effect on the target separately. This roll was low enough to end it. |
| `Cilla can't cast Fireball there: no line of sight` | The game refused the spot, and this is why. Choose one that Cilla can see. |
| `Script: random monsters come (request 8: 32766, 1, 0)` | The story called for an encounter. The numbers in brackets are only for reports. Such lines show only with **Show unlabeled rolls** on. |
| `Cilla's STR 12 -> 16` | The score before and after. |
| `    Abjure on Y: d20 = 14, needs 12 or more (11 - caster level 5 + its level 6) -> sent away` | The roll was high enough, so the summoned creature is sent away. Creatures that nobody summoned stay. |
| `Seneca turns Zombie: d20 = 14, needs 10+ (priest level 3 vs 2 HD, AD&D's table) -> turned: flees 3d4 = 7 rounds (Afraid)` | The roll needed goes by the priest's level and the undead's hit dice (HD, a measure of a creature's strength). Turned undead flee, and weak ones can be destroyed. |
| `Seneca turns Zombie: d20 = 5, needs 10+ (...) -> not turned: can't try again on it this fight` | Seneca can't try again on this enemy in this fight. |
| `    Summoning: 1d3 = 2 picks which of its 3 creatures comes` | The roll selects a creature from the list. |
| `    Mirror Images on X: d100 = 41, 75 or less strikes an image -> an image is struck instead and the blow is lost` | The roll hit a copy. The real target escaped the blow. |
| `X is confused: d10 = 4 -> does nothing` | The die decides what X does this turn. |
| `Paralyzing attack: lasts 7 rounds unless saved against (2d4 = [4 + 3] = 7)` | How long the effect will last if the target fails its save. |
| `Y's saving throw vs Fireball from X (spell): d20 = 12 +1 Blessed = 13, needs 11 (55% to save) -> saved: half damage, 19 of 38` | A [saving throw](PLAYER-GUIDE.md#saving-throws) to resist an effect. With the bonus, the roll reaches the number needed, so Y takes half the damage. |
| `Y's saving throw vs Spook from X (...): d20 = 9 -1 Spook (the caster's levels) = 8, needs 16 (...) -> failed` | Spook is harder to resist when a strong caster uses it. |
| `Guard's saving throw vs Hold Person from Seneca (...): Guard is too big for Hold Person -> unaffected` | Hold Person doesn't work on large people. |
| `Hold Person: Champion is a thri-kreen, not a person -> unaffected (no saving throw)` | Hold Person works only on people, and thri-kreen don't count as people here. |
| `Hold Person: Templar has Free Action: can't be Paralyzed -> unaffected (no saving throw)` | Something else already protects the target. |
| `X gives Blessed to Y, Z: +1 to hit, +1 on saves` | Both get the effect. `Blessed ends on Y` comes when it's over. |
| `X gives Paralyzed to Y, in place of the one it had: ...` | The new effect takes the old one's place. |

On a save, a 1 always fails and a 20 always works. But sometimes no save is allowed, and then even a 20 fails: `none allowed (cannot save) -> failed`. Some targets don't need to roll: `not needed (saves automatically) -> saved`. A save can stop the damage or halve it, as in `saved: half damage, 19 of 38`. The HP line shows what was really lost. A cloud asks for another save each round, and its line names no caster.

## Checks, thief skills and searches

| Line | Meaning |
|---|---|
| `X DEX check: d20 = 9, needs 16 or less (DEX 16) -> success` | The roll must be no higher than the score. A 20 always fails. |
| `Daaki CHA check: 0-19 = 15, needs 16 or less (CHA 20 - 4) -> success` | A check in the story. This one takes 4 off Charisma, and its roll starts at 0. |
| `Daaki shoots at the archery target (15 squares from the target, 8 from the Bowyer): 0-20 = 2, needs under 14 (DEX 21 - 15 / 2), or 4 or less for the centre -> the centre: the Bowyer's reward, 6 Arrows +2` | A shot into the centre earns the Bowyer's reward, once a game. Stand more than 13 squares from the target and less than 25 from the Bowyer. |
| `Cilla tries to open locks: d100 = 35, needs 42 or less -> success` | A roll of 42 or less opens the lock, so the chance is 42%. **Show details** explains where the 42 comes from. |
| `Cilla tries to climb walls: d100 = 40 -> failure (an effect stops it)` | An effect on Cilla rules the skill out, whatever the roll. |
| `Zulak uses Graft Weapon: power check d20 = 14, needs 11 or less -> it fails` | The power works on an 11 or less. A failure still costs half the points. The details show where the number comes from. |
| `Zulak uses Graft Weapon within Terrannus's Synaptic Static: d20 = 4, needs 11 or less; Terrannus's d20 = 9, needs 4 or more, but no more than 12 -> disrupted by the static` | Synaptic Static disturbs other people's powers. Both sides roll, and here the static won. |
| `Inertial Barrier around Zulak: 1d6 = [4] = 4 off the damage` | The game rolls the attacker's damage dice a second time, and the barrier takes that roll off the damage. |
| `    K'ratchek spends 16 PSP (52 -> 36)` | Powers cost psionic strength points (PSP). The brackets show the points before and after. |
| `    Flesh Armor gives AC 6 by the roll` | A roll of 5 gave AC 6. If your armour is better, you keep its AC. |
| `  Terrannus's psionic defense (Intellect Fortress from Gerakis, 4 PSP): d19 = 13, needs over 17 (the attacker's power check d20) -> not resisted` | The defender's roll must be higher than the attacker's. Here it wasn't. Gerakis lent the defence and paid 4 PSP for it. |
| `Cilla picks Tobrian's pocket: d100 = 23, needs 45 or less -> success` | The [theft](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets) succeeded. |
| `  Cilla lifts Stone Dagger from Tobrian unnoticed.` | What the thief took. Nobody noticed. |
| `  ceramic pieces: 3d4+3 (2 to 5 for each of 3 thief levels) = 11` | The coins in the purse. A thief of a higher level finds more. |
| `Daaki hides in shadows: d100 = 12, needs 55 or less (55, in the dark of night) -> hidden` | In the dark a thief has the full chance to hide. |
| `Jenna's species enemy: Lizards and serpents. +4 to hit them from now on.` | The ranger picked a [species enemy](CHARACTERS.md#species-enemies). `+4 species enemy` then stands among the bonuses of Jenna's attacks on them. |
| `Jenna uses Night Vision: d20 = 9, needs 12 or less (WIS 14 - 2) -> sees in the dark this fight` | A thief's or a ranger's eyes adjusted as a fight started at night. The [dark](PLAYER-GUIDE.md#hitting) doesn't hinder Jenna until the fight ends. |
| `Darok has learned Identify Weakness.` | A new level brought a [proficiency](CHARACTERS.md#proficiencies). |
| `Darok uses Identify Weakness: d20 = 7, needs 12 or less (WIS 14 - 2) -> double damage and -4 to hit in round 1` | A proficiency's check as a fight starts. `x2 Identify Weakness` then stands on the damage lines of the first round. `-> fails` means that it does nothing in this fight. |
| `Zombie's save against paralysis: d20 = 3, needs 12+ -> failed, enraged this fight: 2 worse to hit, AC 1 worse, +1 damage` | A gladiator taunted Zombie, and it lost its temper. |
| `Cilla uses Tumbling: d20 = 9, needs 17 or less (DEX 17) -> AC 4 better against Zombie's attack` | A thief who hasn't acted yet has an AC 4 better against the first melee attack of the round. The attack can still hit. |
| `Cilla uses Close-quarter Fighting: d20 = 9, needs 17 or less (DEX 17) -> +2 to hit this fight with fists and piercing or bludgeoning melee weapons` | A thief's check as a fight starts indoors or underground. `+2 Close-quarter Fighting` then stands among the bonuses of Cilla's attacks. |
| `    Juggling: d20 = 9, needs 15 or less (DEX 17 - 2) -> caught, no damage` | A dart, chatkcha, thrown dagger, sling stone or staff sling pot would have hit the thief. The attack's line above it ends in `miss (Juggling)`. |
| `Jenna uses Tend Wounds: d20 = 3, needs 12 or less (WIS 14 - 2) -> heals 3d3 each: Lex +9, Wulf +2` | A Seeker or a Rescuer treats the party after a fight. |
| `Sirrus uses Harness Subconscious: d20 = 9, needs 13 or less (WIS 14 - 1) -> wakes with 60 PSP, 10 more than a rest gives` | A psionicist's check after a rest. Meditative Focus has a separate check at the same time. If it succeeds, a bonus such as `+ 1 Meditative Focus` stands in the line of a power's score. |
| `Sirrus uses Power Manipulation: d20 = 6, needs 12 or less (INT 16 - 4) -> 3 more damage dice for 5 more PSP` | A psionicist's power worked, and this check gave it more damage dice. |
| `Taru becomes a wyvern, healed 12 HP: d6 = 4, 40% of the 30 lost (2 left today)` | The druid changes shape and gets back 40% of the lost HP. Two changes are left today. |
| `  Daaki moves silently to get away: d100 = 12, needs 55 or less -> success` | The theft failed, but nobody noticed. Daaki may try again. |
| `Cilla fast-talks Tobrian: d20 = 9, needs 10 or less (CHA 13, Tobrian's WIS 17 -3) -> talks their way out of it` | A caught thief tries to talk their way out of trouble. The roll must be no higher than the thief's Charisma, which the listener's INT and WIS and the thief's kit [can raise or lower](PLAYER-GUIDE.md#fast-talking). |
| `Cilla tries to open locks: d100 = 40 -> failure (Cilla already failed this lock, and can try again after gaining a thief level)` | Let another thief try, or come back after Cilla's next thief level. |
| `Tezral hides in shadows: d100 = 21, needs 27 or less (54, halved in daylight) -> hidden` | Daylight halved the chance before the roll. |
| `Cilla sneaks past Merzol to his hay, hiding in shadows: d100 = 42, needs 50 or less (50, not halved in daylight for the Elven Shadow-walker) -> hidden` | Cilla, the thief of [the ready-made party](CHARACTERS.md#the-ready-made-party), keeps her full chance to hide in daylight. |
| `    X's special effect on Y: d10 = 1, works on a 1 -> it works` | An extra effect of the hit, such as a disease. It works one time in ten. A second roll or a saving throw can still stop some effects. |
| `    X's Bone Long Sword nearly broke: rolled 0 on 0-7, then 12 on 0-19 (two 0s break it)` | The second roll spared the weapon. |
| `    X's Bone Long Sword BREAKS: rolled 0 on 0-7, then 0 on 0-19 (1 in 160 after each hit)` | Both rolls came up zero. Replace the weapon. |
| `  Rampager's acid on Gerakis's Leather Chest Armor: d20 = 12, needs 10 (AD&D's rule: 10 for leather; the game's rule: destroyed without a roll) -> safe` (or `-> CORRODED`) | A 10 or more saves the armour. Without the mod's rule the game would destroy it with no roll. |
| `  Detonate's blast on Cilla's Bone Helm: d20 = 7, breaks it under 15 (15) -> DESTROYED` | A roll under 15 destroys the item. |
| `Dag searches the haystack: 0-10 = 10, a small gem (the party's 2nd find of 6 in this haystack)` | The party's second find, of six in this haystack. The gem lies on the ground until you pick it up. |
| `Dag bashes the safe: d100 = 15, needs 15 or less -> opens` | Strength helps to break open the safe in Gedron. In Wake the safe always holds, so nothing is rolled. |

## Inventory and shops

| Line | Meaning |
|---|---|
| `Ester takes Bone Axe, Guava (4)` | What Ester took from the body. The number is how many. |
| `Dag receives Gem` | Dag got it in a talk or from a search, also when somebody else did the talking. |
| `Plain weapons left: Wooden Club` | **Shift+T** left the ordinary weapons behind. |
| `No room in the backpacks for: Leather Chest Armour` | These didn't fit. Make room and try again. |
| `Into the purse: 2,350 ceramic pieces` | Coins go straight to the party's money. |
| `Gerakis sells 9 things for 95 ceramic pieces: Wooden Club 1, Bone Axe 9, ...` | What was sold, piece by piece, and the total price. A line with `buys` tells what was bought. |

## Hit points, kills and levels

| Line | Meaning |
|---|---|
| `  Slig now 8/18 HP (-10)` | Current HP, maximum HP and change. |
| `  Gerrard regenerates 1 HP (CON 22), now 16/35 HP` | A high Constitution gave Gerrard a point back. |
| `  Ulf regenerates 8 HP (CON 20), now 72/76 HP` | The same after a rest or a journey: all the hours' points at once. |
| `  Mastyrial regenerates 3 HP, now 13/60 HP` | A mastyrial heals 3 HP twice a round. A druid in its shape heals 3 HP once a round. |
| `  Rampager now 69/72 HP (-3: 3 of the 7 rolled, non-magical weapons do half)` | Something about the monster stopped part of the damage. The line gives the reason. |
| `Cilla shakes off Psionic Blast's imagined wounds as the fight ends: +23 HP, now 30/38` | The wounds from Psionic Blast were only imagined, and end with the fight. |
| `Khamarr's 4 extra HP from Aid are gone, now 48/48 HP` | Aid has ended, and Khamarr lost the hit points above the normal maximum. |
| `Slig is killed` | The XP come on a line below. Some kills give none. |
| `Fight over: 3 rounds, 4 kills; the party dealt 61 damage and took 19` | What the whole fight came to, spells too. Only hit points that were really lost count, and only foes count as kills. Lines such as `Seneca: 2 of 2 attacks hit, 30 dealt, 1 kill` tell each member's part. In the arena every wave has a summary. |
| `Fight lost, with the whole party down: 2 rounds, 1 kill; the party dealt 12 damage and took 88` | The same for a fight the party lost. |
| `XP for Slig (worth 270):` | The kills the XP is for, and what they are worth. `Slig x2 (worth 540)` is two of them. For a quest or a find the line is `XP gained:`. |
| `  Gerakis +67 XP` | The member's share of the experience points. Members who get nothing have no line. |
| `  Dag +137 XP (+12 bonus: Fighter, STR 17)` | 12 of the 137 are the bonus for a high score, which goes to one of Dag's classes. The combat log in the game shows only `Dag +137 (+12 bonus)`, or `Dag +137` when it is set to **Least**. |
| `  Mirch +105 XP (+5 bonus, Fighter: STR 18)` | Mirch is a Fighter/Thief, and only the Fighter earned the bonus. The combat log names the class at its Detail setting. The 105 goes into Mirch's one XP total, which the two classes share. |
| `Lex's XP held at the cap: 374,999 (749,999 shared by 2 classes); 15 not counted` | Lex has reached the most XP that count. The last number is what was lost. |
| `Dag changes class from Gladiator to Preserver (1st level)` | Dag learns the new class from its 1st level on. |
| `    max HP unchanged: the game divides the hit point total by the classes, ...` | Hit points are shared between the classes, so a low roll can leave no gain. |
| `Jenna's 3rd Ranger level: hit points d10 = 2, raised to 3 for CON 21` | The die for the new level came up 2, and a Constitution of 21 makes it at least a 3. |
| `Kel's saving throws worked out again: PPD 11 to 10, BW 13 to 12` | Kel now needs lower rolls, so saves succeed more often. PPD is the save against paralysis, poison and death, and BW the one against breath weapons. |

## Character creation

| Line | Meaning |
|---|---|
| `Character creation, DEX 9: best of four 4d4 (4, 4, 4, 4) = 4, +4, -1 dwarf = 7, raised to 9 (the Thief's minimum)` | How a score was made: the best of four rolls, the game's +4, the race's change and the class's minimum. |
| `Character creation: the six scores add up to 101` | The total, to compare one roll with another. |
| `Character creation, hit points 15: Fighter d10 per level: 7 + 9; Thief d6 per level: 5 + 1 = 22, +2 CON 16 on each of 4 dice = 30, / 2 classes = 15` | The dice of every class with Constitution's bonus on each, divided by the number of classes. |
| `Character creation: RECALL puts back the stored roll, as it was rolled:` | RECALL restored a stored roll. |
| `Character creation: a name picked at random, 1d33 = 6` | The game picked a name from its list. |

### Starting gear and kits

If a character starts with other equipment than you expected, the reason is often [the kit](KITS.md).

| Line | Meaning |
|---|---|
| `Grog starts with a plain obsidian long sword for the weapon spec chosen, in place of the bone long sword` | The first weapon is of the kind you [chose](WEAPON-SPECS.md) for this character. The line says `weapon expertise` for a ranger who isn't a [Justifier](KITS.md#justifier), and `weapon of choice` for a [Swashbuckler](KITS.md#swashbuckler). |
| `Swat starts with more gear: Short Sword (in hand), Arm Armor, Leg Armor` | Extra starting gear, and what Swat already holds. |
| `Halton starts with a Fine Bow (+1 to hit): a Spellarcher's` | This weapon comes from the kit. |
| `Yilballa's Chest Armor is left behind: their classes can't use it` | Yilballa's classes can't use it, so it is taken away. |
| `X's Long Sword goes to the right hand, the weapon hand, and the Shield to the left` | The right hand holds the main weapon. |
| `    X's Shield goes into the backpack: the weapon takes both hands` | The weapon needs both hands, so the shield is in the pack. |
| `X starts with a shield in place of the Club: an Arena Champion fights with one` | The kit traded a weapon for a shield. |
| `X's Club is left behind: a Brute fights with two-handed weapons only` | The kit can't use this weapon, and nothing takes its place. |
| `X starts with a plain bone polearm in the backpack too: a Myrmidon's second weapon spec` | A Myrmidon has two weapon specs. The weapon for the second one is in the pack. |
| `X starts with a second Long Sword in the left hand, in place of the Shield: a Battle Dancer fights with two` | A second blade replaces the shield. |
| `X starts with a second Dagger in the left hand, in place of the Shield: a Poisoner fights with two of the weapon it specializes in` | The Poisoner gets a matching dagger. |
| `X starts with a plain bone dagger in place of the Long Sword: a Ghetto Fighter fights best with one` | This kit fights best with another weapon. |

## Ages

See [aging](FEATURES.md#ages-and-magical-aging) for the risks of changing age.

| Line | Meaning |
|---|---|
| `Cyrus the Great is 21 (a human: 15 + 6 from 1d8, as the creation screen rolled); middle-aged at 40.` | The age a new character starts with, and the age that changes the scores next. |
| `16 Fortuary is Gerakis's birthday: Gerakis is 60, middle-aged: STR -1, CON -1, INT +1, WIS +1.` | This birthday brought Gerakis to a new age, which changes the scores. |
| `Today is 1 Dessalia, the first day of the festival.` | A festival has begun. See [what festivals bring](PLAYING-WITH-THE-MOD.md#festivals). |
| `K'ratchek's system shock (Haste's aging): d100 = 89, needs 99 or less (CON 19) -> survives` | Haste ages its target, and the shock can kill. A roll of 99 or less survives. The next line shows the years. |
| `Gerakis's system shock (Restore Youth): d100 = 40, needs 99 or less (CON 22) -> survives` | Growing younger can kill in the same way. |
| `Restore Youth: Gerakis has no magical years to take back (27, Gerakis's true age).` | The spell takes back only years that magic added. |

## Falling and raising the dead

See [falling, dying and raising the dead](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead) for the rules.

| Line | Meaning |
|---|---|
| `Jenna falls Out Cold, bleeding at -3 HP (dies at -10)` | Jenna is Out Cold with 3 points below 0. She loses 1 more each round, so without help she dies in seven rounds. |
| `Jenna takes 4 more damage, bleeding at -8 HP` | Something hit Jenna while she was down, which costs her points too. |
| `Jenna takes 30 more damage, now at -33 HP` | What hit Jenna while she was down killed her, for example the poison of the same sting. |
| `Lex binds Jenna's wounds: Jenna stays at -8` | Lex had a turn after Jenna fell, didn't attack, cast or use a power, and was beside her when the round ended. That stops the bleeding, but she is still Out Cold. |
| `Raising Cenna from the dead: d100 = 88, needs 98 or less (CON 17) -> survives` | Raise Dead worked, because the roll was 98 or less. On a 99 or 100 the line would have been `Cenna is gone for good`, and nothing could bring Cenna back. |
| `Cenna is raised with 1 less CON and 3 hit points less at full health, and can't act until a rest, Heal or Free Action` | This is what coming back costs. |
| `Cenna can't attack until a rest, Heal or Free Action` | Cenna was raised from the dead and is still too weak. `Cenna can act again` tells you when that is over. |

## Everything else

| Line | Meaning |
|---|---|
| `Quick save: "Quick - 3 Dominary, 14:20" (the QUICK page, slot 2)` | Your save, and its place on the QUICK page. Autosaves have a line like it. |
| `Quick save: not made, because the game was busy` | There is no new save. Wait a moment and press F5 again. Other lines like it give other reasons. |
| `Quick load: no quick save or autosave yet` | There is nothing on QUICK to load. |
| `Cilla's torch burns out.` | The light is gone. Take another if you need it. |
| `Cilla takes the Ring of Protection +1 (+1 AC, +1 on saves) from the dead prisoner's body.` | The ring is in Cilla's backpack now. The line says what it does once you put it on, but [magical armour and a second ring](PLAYER-GUIDE.md#protection) can change that. |
| `Message: Long Sword is broken !` | A message that the game shows. |
| `Dreamwalker reads the scroll of Magic Missile: d100 = 37, needs 60 or less (INT 14) -> learnt` | A roll of 60 or less learns the spell. When a spell can't be learned at all, the line gives the reason. |
| `Xan can't learn Armor from the scroll: not one of a Shinobi's spells (the scroll is kept)` | The spell isn't one for Xan's kit. The scroll stays. |
| `Zed can't learn Shield from the scroll: not one of a thief's spells (the scroll is kept)` | In Wake, a thief from level 21 without the Shinobi kit can learn only [illusions](MAGIC.md#a-thiefs-illusions-in-wake), unless the thief is a preserver too. The spellbook stays. |
| `Xan reads the scroll of Shield: read languages d100 = 70, needs 35 or less -> can't read it (the scroll is used up)` | Xan failed to read it, and the scroll is gone. |
| `The shocking arrows go back to Lex from Jenna: only a Spellarcher carries them (7 arrows)` | Only a Spellarcher can shoot these arrows, so they go back to Lex, who had room for them. The number is how many arrows went back. |
| `Gerakis's chill arrows are put away in the backpack: only a Spellarcher readies them (24 arrows)` | Only a Spellarcher can use these arrows, so they are in the pack now. |
| `Daaki adds one to the chill arrows in the quiver (1 of 24 now): a 1st-level slot used; ...` | A Spellarcher made an arrow. The line shows how many are in the stack and which slot it cost. |
| `Daaki can't weave spell arrows in armour.` | Take the armour off first. |
| `Gerakis specializes in the long sword and the double spear.` | The ready-made party gets the mod's weapon specs, gear and kits. This line tells one of those changes. `Cermak is an Arcanist.` and `Cilla knows Armor.` are two more. |
| `Gerakis's Leg Armor is now counted as worn (it had been counted as held, and gave no AC)` | An older version of the mod had stored it wrongly. Now it protects Gerakis. |
| `Tamar, a Healer, knows the spells of the sphere of the cosmos: Abjure, Cloak of Bravery, ...` | The spells that the kit adds to an older character. |
| `AC of Gerakis against Wild Mul: 8 (base 10, armor -1, DEX -1, other +0)` | How the game worked out this AC. This line shows only with **Show unlabeled rolls** on, and so do the ones below it, apart from those that start with `Dice:`. |
| `Dice: 1d8 = [3] = 3` | Dice that the log couldn't match to anything. |
| `Script roll: 0-9 = 4 (script position 1234)` | A roll in the story. It starts at 0. |
| `    X's Bone Club can't break` | Clubs and quarterstaffs never break. |
| `Check: d20 = 7`; `rand() = 12345  (at 1234:5678)` | A check and a random number that the log couldn't match to anything. |

## In Wake of the Ravager

These lines come only in [Wake of the Ravager](RAVAGER.md). The ones about Shattered Lands' story don't come there.

| Line | Meaning |
|---|---|
| `Thy'rokh has a Grove Warden's AC: 1 better for every 3 druid levels.` | A kit's bonus for one of the ready-made party. |
| `X starts with a gythka +1 for the weapon spec chosen, in place of the Longsword` | The first weapon is of the kind you [chose](WEAPON-SPECS.md) for this character. In Wake it is a +1, but a bow is a plain one that comes with +1 arrows. |
| `X starts with leather armour in place of the Ring Armor: a Ravager wears light armour only` | The kit can't wear the usual armour, so X gets another. |
| `Lex brings 454 ceramic pieces from Shattered Lands (the party's money: 1,810)` | Lex came from Shattered Lands with a share of the party's money. The brackets show the total. |
| `Lex brings the story so far from Shattered Lands` | The new game now remembers what the party did in Shattered Lands. |
| `Salesperson stocks 3 of the mod's new items` | This save is older than the mod's items, so the seller gets some now. |
| `Prismatic Spray strikes Draxan: 1d8 = 5, a blue ray: turned to stone, unless it saves` | The colour of the ray that hits, and what it does. One target in eight is hit by two rays, but whoever falls to the first takes no second one. |
| `Prismatic Spray blinds Terrannus too, 2d4 rounds: 7 hit dice, under 8 (no save)` | The spray also blinds creatures with fewer than 8 hit dice, if they are still up after the rays. |
| `    Death Spell on Int. Devourer, an intellect devourer: d100 = 12, works on 25 or less -> it works` | The spell kills an intellect devourer only one time in four. |
| `Y's saving throw vs Mass Charm from X (...): on X's side -> unaffected` | The spell leaves the caster's side alone. |
| `    Int. Devourer can't touch Terrannus: Protection from Evil keeps an intellect devourer at bay` | The protection stops the creature's blow. |
| `    Draxan's saving throw vs paralysis/poison/death: d20 = 7, needs 13 with the game's adjustments` | The log can't tell what this save is against. It shows the number on the sheet, so only a 1 or a 20 is certain. |
| `    Power Word Stun: 2d4 = [3 + 3] = 6 rounds stunned (by its target's hit points: ...)` | The fewer hit points the target has, the longer it is stunned. |

Heal and Harm roll for what is left. After `Heal: 1d4 = 3: healed to all but 3 of its hit points`, the target is 3 short of full health. After `Harm: 1d4 = 2: left with 2 hit points`, it has 2. Reincarnation can roll twice, as in `Reincarnation: 1d8 = 6 picks the new race: halfling` and `Reincarnation: 1d2 = 1 picks the sex`.
