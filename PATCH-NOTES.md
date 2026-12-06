# Obsidian Edition: Changes from the Original Game

*A Dark Sun: Shattered Lands mod · Current version 2.20.4 · What the mod adds and changes, and its main bug fixes*

Obsidian Edition is a free mod for the GOG release of Dark Sun: Shattered Lands. It shows the rolls the game keeps hidden, brings its rules closer to AD&D 2nd Edition, adds kits, weapons, magic items and people to Athas, dresses the party in what they wear, and fixes bugs left over since 1993. You start the game with the Loader, which loads the mod with your options and logs every roll as it happens. The new content and a few rules are switchable, the Loader patches program copies, and your saves stay where they are. The sequel's roster and saves are converted in place with backups.

**Download:** https://github.com/daaki85/darksun-obsidian-edition/releases/latest

*These notes describe version 2.20.4, and on GitHub any later change not yet in a release; the [changelog](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/CHANGELOG.md) says which pull request brought each one, and each version's [release notes](https://github.com/daaki85/darksun-obsidian-edition/tree/obsidian-edition/release-notes) what it changed from the one before.*

Each release also has these notes as a web page, [`patch-notes.html`](https://github.com/daaki85/darksun-obsidian-edition/releases/latest/download/patch-notes.html), with a button that copies them as Markdown for forums.

## At a Glance

- **Every hidden roll shown.** The Loader's dice log writes each attack, saving throw, check and creation roll as it happens, with the number it needed and where each bonus came from. A combat log in the game (**L**) shows the rolls on the map.
- **Rules closer to AD&D 2nd Edition.** Saving throws, weapon specialization, two weapons, thief skills, class restrictions and the class tables as the books have them; spells, psionics and monsters as the manual describes them.
- **More to choose and find.** Three kits for each class ([every kit](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html)), twenty-two new magic weapons and more new magic and plain items ([every item, and where it is](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/items.html)), and new people and an arena bout in the game's first areas.
- **The party as it is dressed.** The figures show the gear they wear, magic gear glows on them, and elves have pointed ears.
- **Quicker play.** Keys to choose a target, loot a body and sell plain gear, quick saves and autosaves, 40 save slots, a faster default speed, and no copy protection.
- **Bugs fixed.** The main fixes are under [Bug Fixes](#bug-fixes); every one, with what the game did, is in [the game's bugs, fixed](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/game-bugs.html).
- **Wake of the Ravager too.** The sequel starts from the Loader with most of the mod, and your party can go on into it ([Wake of the Ravager](#wake-of-the-ravager)).
- **Your choice.** The new content, and a few rules, have a switch in the Loader's Options; the rest is always on. Shattered Lands runs from patched copies, and saves made with the original game load; Wake of the Ravager's saves are converted for the mod, a copy of each kept (see [Your Saved Games](#your-saved-games)).

Each change is tagged. **[Fixed]** is a bug of either game, or a rule it got wrong against its own manual or AD&D: these are always on, with no switch. **[Changed]** and **[New]** are the mod's own choices. Every change is told in full in [Features and rules](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html), which the links below go to.

## In the Game's Screens

- **[New]** A combat log in the game: **L** on the map shows every roll in the Loader's colours, at one of three levels of detail, in a panel that scrolls back, shrinks to a line or filters ([the combat log](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-combat-log-in-the-game)).
- **[New]** Out of a fight, the panel's top line shows the game's time, `Day 47, 14:20`, or in the arena how many arena fights the party has had.
- **[New]** Names over figures: a spell's name over its caster, "Miss" over anyone missed, "Armor: 7 left" as a spell's charge is used, "Arrows: 17 left" over an archer ([names over figures](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#names-over-figures)).
- **[New]** **The chance to hit, before the swing**: with an enemy chosen with Tab, the dice log and the combat log's header say what the d20 must show and the chance (`needs 14+ (35%)`); rest the pointer on an enemy and the number floats over it ([the chance to hit](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-chance-to-hit-before-the-swing)).
- **[New]** **Squares in reach**: on a party member's turn a small cross marks every square one click can still walk to, counted by the game's own rules; hidden at first, **R** shows and hides them ([squares in reach](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#squares-in-reach)).
- **[New]** **Hold Alt** on the map, out of a fight: a gold ring under every door, chest, body, item and person in view that a click does something with, and the names of those nearest the pointer ([showing what can be used](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#showing-what-can-be-used-alt)).
- **[New]** The inventory screen and View Character show the base THAC0, all five saves, the THAC0 with each weapon, DEX's adjustments, a thief's skills and the age ([THAC0, saves and thief skills](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#thac0-saves-and-thief-skills)).
- **[New]** The creation screen shows the THAC0 (`THAC0: M18 R19`), changing with STR, DEX and the kit, and the starting age ([the creation screen](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-creation-screen)).
- **[New]** The USE screen shows the spell slots left at the level on show, and the most you get after resting ([spell slots](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#spell-slots-on-the-use-screen)).
- **[New]** In a fight, the Look box shows a monster's hit points, AC, THAC0, alignment, magic resistance and chief defence ([the Look box](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#what-hurts-a-monster-the-look-box)).
- **[New]** Item boxes show a wand's charges, a cloak's, boots' or belt's bonus to thief skills, and a plain weapon's material penalty (`Hit -2` for obsidian) ([charges in item boxes](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#charges-in-item-boxes)).
- **[New]** The Effects screen lists kits and weapon specs, a spell's charges left, and what Enlarge, Barkskin and the like give ([the Effects screen](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-effects-screen)).
- **[New]** Reading a scroll tells you what happened (YOU LEARN THE SPELL, YOU CAN NOT READ THE SCROLL...) where the game showed nothing ([what a scroll says](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#what-a-scroll-says)).

## Combat

- **[New]** **Weapon specialization**: a fighter specializes in one weapon spec (+1 to hit, +2 damage, 3/2 attacks), with mastery at 5th level and grand mastery at 9th; gladiators take two, then more; rangers and three kits gain expertise ([weapon specialization](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#weapon-specialization)).
- **[New]** **Twenty-two weapon specs**: six more for the weapons taken from Wake of the Ravager (two-handed sword, lotulis, double spear, trikal, javelin, darts), on a weapon window of four rows; a specialist throws the javelin and darts faster ([the twenty-two weapon specs](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/weapon-specs.html#the-twenty-two-weapon-specs)).
- **[Fixed]** Warriors attack at AD&D's plain rate outside their specializations *(was 3/2 with any weapon)*; specialists shoot missiles faster; the weapons spells make count as their weapon.
- **[Changed]** Missile weapons shoot at the books' rates (Combat & Tactics; Thri-Kreen of Athas for the chatkcha): a specialist's bow 2, 3, 4 a round by level *(was 3, 4, 5)*, staff sling 1, 3/2, 2 *(was 3/2, 2, 5/2)*, darts 4, 5, 6 *(was 3, 4, 5)*, a thri-kreen's chatkcha 3, 4, 5 *(was 5/2, 3, 7/2)*; a warrior's unchosen missile weapon keeps its own rate *(was faster from 7th level)*.
- **[Changed]** Every missile weapon throws or shoots at least once a turn *(was every other turn for darts, nets, throwing daggers and arrows in Wake of the Ravager)*, and the sequel's darts throw 2 a round as Shattered Lands' do *(was half a dart a round)*; the attack pointer's chance over a far enemy is the missile weapon's.
- **[Changed]** Every thri-kreen throws a chatkcha once more a round, AD&D's 2/1 for its own weapon *(was at the weapon's rate)*.
- **[Fixed]** Spells are saved against with the spell save *(was petrification/polymorph for almost every spell)* ([spell saves](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#spells-saved-against-with-the-spell-save)).
- **[Fixed]** Against fire, cold and electricity, DEX helps you dodge, −5 to +6 *(was a doubled d20)*: at DEX 12, a 35% chance to save against a Fireball *(was 70%)* ([DEX, not a doubled d20](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#fire-cold-and-electricity-dex-instead-of-a-doubled-d20)).

> *Developers' Notes: The doubled d20 isn't in the manual or in AD&D. It made most enemies shrug off a Fireball. Nimble targets still dodge; slow ones now burn.*

- **[Fixed]** Two weapons cost −2 and −4 to hit, less with high DEX, and the off hand attacks once a round *(was no penalty, and the full rate in each hand)*; rangers and some kits are exempt ([two weapons](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#two-weapons)).
- **[Fixed]** A blow on a held or Out Cold creature hits automatically, for normal damage *(was a roll to hit, and double damage)* ([held targets](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#held-targets)).
- **[Changed]** Helms give AC 1 *(was 0)* ([helms](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#helms-give-ac-1)).
- **[Changed]** Rings and cloaks of protection follow AD&D: two rings don't stack, and neither works with magical armour (a cloak nor with metal armour or a shield) ([rings and cloaks](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#rings-and-cloaks-of-protection)).
- **[Fixed]** Acid lets each item save by its material *(was any non-magical armour destroyed)* ([acid](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#items-saving-against-acid)).
- **[New]** Elves are +1 to hit with a bow, a long sword or a short sword, as halflings are with a sling, in both games ([races](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/player-guide.html#races)).
- **[Changed]** Half-giants can hold a two-handed weapon in one hand ([half-giants](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#half-giants-two-handed-weapons)).
- **[New]** **Creature size**: a large target takes AD&D's damage for large targets (a long sword 1d12), and Hold and Charm Person don't work on it *(the game keeps no sizes)* ([creature size](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#creature-size)).
- **[Changed]** The pick is the footman's pick, 1d6+1 (2d4 large), and the axe the battle axe, 1d10 large *(was the horseman's pick, and an axe 1d8 against any size)*.
- **[New]** **Weapon traits**: cahulaks strike once more a round and can tangle a foe ([cahulaks](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#cahulaks)); the staff sling throws stinkpots that nauseate ([stinkpots](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#staff-sling-stinkpots)) *(was a plain 1d4 shot)*.
- **[New]** **Attacks of opportunity** (Combat & Tactics): walking out of an enemy's reach, shooting beside an enemy that came up this round, or attacking bare-handed draws a free blow from it, for the party and its foes alike; R's squares in reach show red where a walk would draw one, and the count floats over the member ([attacks of opportunity](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#attacks-of-opportunity)).
- **[New]** **The gythka's piercing attack** (with Weapon traits; *Thri-Kreen of Athas*): its first swing each round is at −4 to hit, and a hit pierces the foe's hide, every attack on it against an AC 1 worse till the fight ends (never worse than AC 10), for the party and its foes alike ([gythka](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#gythka)).
- **[New]** **Polearm reach** (with Weapon traits): a polearm held alone strikes a foe two squares away, for the party and its foes alike ([polearm reach](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#polearm-reach)).
- **[New]** **The sequel's weapon traits** (with Weapon traits): the lotulis' and double spear's last swing of a round strikes a second foe beside the wielder, and a trikal hit can trip a man-sized foe, which loses its next turn; the trikal reaches two squares as a polearm does ([lotulis and double spear](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#lotulis-and-double-spear), [trikal](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#trikal)).

## Classes and Kits

- **[Changed]** Levels stop at **749,999 XP**, shared out between a character's classes, instead of 9th level, and XP stops there too *(was 9th level for every class, and XP counting on to 2,000,000,000)* ([level cap](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#level-cap-by-xp)).
- **[Changed]** Creation keeps what the die rolls: the six scores never add up to more than it gave, and hit points stay as rolled *(was any score clicked up to its most)* ([as rolled](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#scores-and-hit-points-as-rolled)).
- **[New]** **STORE** and **RECALL** on the creation screen, as in Baldur's Gate ([STORE and RECALL](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#store-and-recall-on-the-creation-screen)).
- **[Fixed]** Class restrictions hold: the game's own item lists still need only one of a character's classes, and AD&D's limits on armour, shields and weapons hold for every class, the strictest winning *(was the game's lists alone)*; thieves wear light armour, a multiclass preserver can't cast in armour; an air cleric uses daggers and cahulaks ([class restrictions](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#class-restrictions)).
- **[New]** New characters start with fuller gear: a weapon they can use, a sling, leather armour where allowed, and their kit's own weapons ([fuller starting gear](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#fuller-starting-gear)).
- **[Fixed]** Multiclass characters gain hit points as in AD&D, CON's bonus on every hit die ([multiclass hit points](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#multiclass-hit-points)).
- **[Changed]** Hit dice are rolled twice and the better kept, at creation and every level ([hit dice](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#hit-dice-the-better-of-two)).
- **[Fixed]** Experience, priests' THAC0, saving throws and spell slots follow AD&D's tables: a gladiator needs 2,250 XP for 2nd level *(was 2,000)*, a 12th-level fighter saves at 7/9/8/8/10 *(was 11/11/11/13/11 from 10th level on)*, a psionicist by Dark Sun's own table *(was a thief's)* ([class tables](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#adds-class-tables)).
- **[Fixed]** A ranger's spells last and hurt by its level minus 7 *(was its full level)* ([rangers' casting level](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#rangers-casting-level)).
- **[New]** **Ages** from the Dark Sun rules' tables: age changes the scores, a character can die of old age, and magic (Haste) ages them ([ages](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#ages-and-magical-aging)).
- **[Fixed]** CON 20 and up regenerates at AD&D's rate *(was every 5 minutes)*, and a dwarf's or halfling's poison save gets its racial bonus only ([CON](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#con-as-in-add)).
- **[Fixed]** Dual-classing from 3rd level, with every prime requisite at 15 and 17 *(was 2nd level and one score)* ([dual-classing](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#dual-classing-as-the-manual-has-it)).
- **[Fixed]** Preservers' INT sets their chance to learn a spell from a scroll and the most they know ([preservers' INT](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#preservers-int)); new preservers choose their first spells.
- **[New]** **Psionic powers picked at creation** on the game's own window *(was the same powers for every character of a discipline)* ([psionic powers](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#psionic-powers-at-creation)).

**Kits**

- **[New]** Three kits for each class and thirteen for two or three classes taken at once, 37 in all, each giving something and costing something; one kit a character ([kits](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#kits)). [The Kits page](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html) has each one's gains and costs:
- **Warriors**: the fighter's Myrmidon, Sentinel and Ravager; the gladiator's Arena Champion, Twin-blade and Brute; the ranger's Stalker, Justifier and Seeker ([fighter](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#fighter-kits), [gladiator](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#gladiator-kits), [ranger](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#ranger-kits)).
- **Priests**: the cleric's Elementalist, Healer and Crusader; the druid's Grove Warden, Lifebinder and Wanderer ([cleric](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#cleric-kits), [druid](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#druid-kits)).
- **Preservers**: the Scholar, Battle Mage and Arcanist ([preserver](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#preserver-kits)).
- **Psionicists**: the Mind Bender, Mind Warrior and Kineticist ([psionicist](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#psionicist-kits)).
- **Thieves**: the Swashbuckler, Assassin and Shinobi, a Veiled Alliance thief who casts preserver spells of its own ([thief](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#thief-kits)).
- **More than one class**, each for one race: Battle Dancer, Shadowblade, Military Scout, Wilderness Avenger, Rescuer, Ghetto Fighter, Wayfinder, Spellarcher, Titan Mind, Poisoner, Spirit Caller, Wasteland Seer and Wild Fury ([multiclass](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#multiclass-kits)).
- **[New]** The game's own party has features of its own: Gerakis fights wild, with a bone gythka (once his club) in his weapon hand and his long sword in the other, K'ratchek casts as a Wasteland Seer, Cilla hides as well in the sun, and Cermak is an Arcanist ([the game's own party](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-games-own-party)).

> *Developers' Notes: Each kit is built into the game's own code, so it works everywhere the game checks: THAC0, spell slots, hit dice, PSP costs, attacks a round and what you may hold. The Kits page has all 37, with a short description of who takes each one on Athas.*

## Magic and Psionics

- **[Fixed]** **Spells, psionics and monsters as the manual describes them**: their saves, durations, damage and effects, from Bestow Curse to Biofeedback, and monsters' poisons and drains ([as the manual describes them](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#spells-and-psionics-as-the-manual-describes-them)).
- **[Fixed]** **Psionic defence modes** as the manual has them: the game picks a party member's best defence it knows at its power score (Mental Barrier and Tower of Iron Will WIS − 2), and Intellect Fortress guards the members beside its owner *(was only a mode raised beforehand, at 1 plus half its PSP: Mind Blank and Thought Shield never helped)* ([psionic defence](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#psionic-defence-modes)).
- **[Fixed]** **Turn Undead** follows AD&D's table: turned undead flee, the strongest results destroy, and a failure can't be retried that fight *(was destroyed or nothing, as often as the priest liked)*.
- **[Fixed]** Monsters' hit dice count as their level for saving throws *(was level 0 for a monster with no class)*.
- **[Fixed]** **Spells roll to hit**: the missile spells and the touch spells cast at an enemy roll against AC, and a miss does nothing *(was every one landing)* ([spells roll to hit](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#spells-roll-to-hit)).
- **[Changed]** **Resting** heals by the priests' spells left (a ranger's cures too) and a night's natural healing *(was every member healed to full)* ([resting](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#resting-as-in-add)).
- **[Fixed]** **Enlarge** makes only the weapon's dice bigger, STR and magic added after *(was the whole damage, STR included)* ([Enlarge](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#enlarge-multiplies-the-weapons-dice-only)).
- **[New]** Six new wizard spells, each with its icon and description: Erdlu Claw, Fogbolt, Reflected Image, Spook, Friends and Cat's Grace ([new wizard spells](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#new-wizard-spells)).
- **[New]** Ten 6th-level priest spells for clerics and druids from 11th level: Heal, Harm, Restore Youth, Blade Barrier, Wall of Thorns, Sunstroke, Fire Seeds, Heartseeker, Water of Life and Whirlwind ([6th-level priest spells](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#6th-level-priest-spells)).

## Improved Thieving

- **[Fixed]** Thief skills follow AD&D's table by level, with Dark Sun's race and DEX adjustments, none above 95 *(was a 3rd-level elf with move silently 66)*; **[New]** INT adjusts read languages, −15 to +17 ([thief skills](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#thief-skills-from-adds-table)); **[New]** a thief can read old writing the story puts in the way, in both games, and every thief's Effects screen shows READ LANG. ([old writing](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#reading-old-writing)).
- **[New]** Thieves **hide in shadows and move silently** in a fight to backstab, halved in daylight (by day only, whole at night) and past the pens' guard to Merzol's hay; rangers to attack from behind *(was a backstab only on a target facing away)* ([hiding](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#hiding-in-shadows-to-backstab)).
- **[Fixed]** A **backstab** multiplies only the weapon's dice, on the round's first attack only *(was the whole damage, STR included, on two attacks)*.
- **[Fixed]** A thief's **later attacks in a round after a backstab** from hiding count as from behind only when the thief is behind the target *(was the first attack's "from behind" kept for the whole round)*.
- **[New]** **Picking pockets** with a button on the USE screen: any thief can try, and a purse holds ceramic pieces by the thief's level ([picking pockets](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#picking-pockets)).
- **[Changed]** A thief who fails a lock, or is caught at a pocket, tries that one again only after a level *(was again and again; caught, never)*.
- **[Changed]** A thief beside any square of a big creature can't hide there *(was its one square only)*.
- **[New]** A worn cloak adds 10 to hiding, boots 10 to moving silently and a belt 5 to picking pockets and locks; a soft breath sounds as a thief hides, a purse's jingle at a picked pocket.

## Items

- **[New]** Twenty-two new magic weapons, each with its own icon and most with a story from the game's item sage, from Greenbright to Skycutter ([where each is](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/items.html#every-magic-item)).
- **[Changed]** The Elven Leader's gift is a **Gythka +2** *(was +1)*; the elven caravan's buried cahulaks are **Cahulaks +2** *(was +1)*; the game's unplaced **Polearm +1** is in the world.
- **[New]** Magic armour and worn items: Bracers of Defense, the Ashen and Veiled Robes, the Warden's Plate, Inixhide, rings and a cloak of protection, Elvenkind cloak and boots, Boots of Speed, Arrowbane, the Sunking Crown, two girdles, an Amulet of Magic Resistance and two shields.
- **[New]** **The Chitinward**, armour only a thri-kreen can wear: a +1 chest, arm and leg set of chitin on the champions' Tohr-kreen that takes a thri-kreen's AC 5 to 1, and a +2 set in Wake of the Ravager ([the Chitinward](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/items.html#the-chitinward)).
- **[New]** Other magic: a Tome of Understanding, Kalzith's six scrolls, defilers' scrolls and a Spellarcher's spell arrows ([new items](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#new-items)).
- **[New]** The plain weapons the game never had, sold by merchants: short swords, axes, great axes, daggers, maces, a metal pick and polearm, metal and obsidian cahulaks; and a Spellarcher's Fine Bow, +1 to hit but not magic.
- **[New]** **Six of Wake of the Ravager's weapons** the game has none of: a two-handed sword, the lotulis, the double spear and trikal (gladiators only), the javelin and darts, sold in Teaquetzl and Kel's caravan and carried by people of the like; metal and obsidian ones, a bone great sword, and magic ones along the way, from the Double Spear +1 to the Great Sword +3 ([weapons](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/items.html#weapons)). The sequel's net isn't brought over: it does no damage, so it is no weapon spec in either game.
- **[Changed]** The game's bone scale armour set is complete, and its unplaced leather helm is worn by Kurzak and Scar.

## World

**Day and night in both games**

- Watch an open street warm at dusk and turn blue at midnight. Inside a building, the view takes the room’s warm night colours.
- Wear a hooded lantern below the waist and keep your belt. Each party member can carry a light. The Eternal Light Coin shines farthest, followed by the lantern and then the torch.
- Watch flames, fire elementals and local light bearers illuminate the map. A defeated enemy can leave a light to take.
- A completed rest refills the torches still in your hands and packs.
- Undead are stronger at night: 1 better to hit and harder to turn. In the dark, only dwarves, elves and half-elves shoot as by day; everyone else's shots are 2 worse. A fire cleric under the sun casts a level higher ([day and night](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#day-and-night)).

- **[New]** **Kalzith**, a defiler slave who scribes spell scrolls by night, with a face of his own ([Kalzith](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#kalzith)).
- **[New]** More of **Semyon**'s story, and Thornwall on the slave pens' weapon rack once he has told it ([Semyon](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#semyon)).
- **[New]** **Pehtucl's chest**, locked and trapped, holds a Cloak of Protection +1.
- **[New]** A last arena bout: with new items enabled, kill Scar in the arena and return on a later visit. Then seven champions from a distant arena come to test the new king ([the champions' bout](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-champions-bout)).
- **[New]** Legcrusher, sent for a party out by the fountain, finds the cells empty and attacks alone *(was his warning, as if they were in the cells)* ([Legcrusher](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/people.html#legcrusher-at-the-fountain)).
- **[New]** A use for the cooked vulture: share it with the pens' cook for a full rest and 100 XP each ([the vulture](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-cooked-vulture)).
- **[Fixed]** Every thri-kreen leaves a thri-kreen's body *(was a human's Dead Body)*.
- **[New]** Merchants give the leader a discount for high CHA, 5% at 18 to 40% at 25 ([CHA at shops](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-leaders-cha-at-shops)).
- **[Changed]** Merchants pay 60% of an item's price *(was all of it)*, and keep the magical items you sell, to buy back *(was destroyed)* ([buying back](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#buying-back-magical-items)).
- **[New]** Scar and his henchmen fight with cahulaks and great axes, and people who struck with their fists carry weapons and armour that suit them.

## Graphics

- **[New]** The party's figures show the weapons, shields, armour, helms and cloaks they wear, walking and fighting ([what the party wears](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#what-the-party-wears)).
- **[New]** **Class outfits**: each party member is dressed for their class before any gear goes on, the mage in a plum mantle, the thief hooded, the psionicist in teal, and every other race in an outfit for its whole class combination (thri-kreen keep the game's figure) ([class outfits](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#what-the-party-wears)).
- **[New]** **Class paintings**: the inventory's full-length picture is painted for the character's classes, for every race and every class or multiclass it can take, and the creation screen shows the same painting for the classes being picked; the small figures in the screens' party column wear the class outfits too ([class outfits](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#what-the-party-wears)).
- **[New]** Magic gear glows on the figures and twenty of the game's still magic icons shimmer, each item in its own colour: its story's, or the one Wake of the Ravager gives its own of the kind (Kreenfang and Thornwall green, Glasshewer violet, Linebreaker blue), fire only for the burning ones ([icons](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#magic-items-icons)).
- **[Changed]** **Magic items glow alike in both games**: an item both games have shines in Shattered Lands' colour in each (the sequel's Mace +2, Gythka +3 and Dragonsbane the water's blue, not fire), what the party brings across shines (it lay still), the mod's magic weapons shimmer there too, and magic items whose glint was a pixel or two shine as the rest ([icons](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#magic-items-icons)).
- **[Changed]** **Softer glows**: a magic item's glow lights at most 15% of its icon, in sparks along it, as the original games' own glows do, not the whole blade or head; Chill Arrows shine ice blue and Vampiric Arrows violet.
- **[New]** Elves have pointed ears, half-elves no longer look like humans, and hair greys with age ([elves and half-elves](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#elves-and-half-elves)).
- **[New]** Every figure casts a soft shadow, walkers kick up dust, and the hidden and invisible are drawn half see-through ([shadows](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#shadows)).
- **[New]** The 6th-level priest spells that stay on the map have pictures of their own, some from Wake of the Ravager when installed ([spells on the ground](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#spells-on-the-ground)).

## Quality of Life

- **[New]** **Tab** chooses the nearest enemy and **Enter** attacks it ([Tab and Enter](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#choosing-an-enemy-tab-enter-and-the-rings)); the mouse wheel pressed and dragged scrolls the map.
- **[New]** **T** takes everything from a body or chest, **Shift+T** all but plain weapons *(was a click and a drop each)* ([looting](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#looting-a-body-t-and-shiftt)).
- **[New]** **S** in a shop sells the plain gear in the backpack on show *(was a click each)* ([selling](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#selling-plain-gear-s)).
- **[New]** **M** opens and closes the overhead map, and the game's **O** no longer opens it *(was O, which couldn't close it)*; **U** and **I** close the USE and inventory screens.
- **[New]** **F5** saves at once, with no window, and **F9** opens the load window on those saves; the game also **saves by itself** on coming into another area and after a fight. All on a fifth page of the save window, **QUICK**, which keeps the last five of each ([quick save and autosave](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#quick-save-quick-load-and-autosave)).
- **[Changed]** **F10**, the game's key that takes a move back in a fight, gives the walk back after the last step too, and leaves a held or stuck character where it is *(was the character put back, unable to walk, a held or stuck one too)* ([F10](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#f10-takes-a-whole-move-back)).
- **[Changed]** A game starts and loads with the whole party on the map, and stays so after a fight *(was the leader alone)* ([the whole party](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-whole-party-in-view)).
- **[Changed]** In a fight the view stays put while a figure walks *(was following each one near the edge)*.
- **[Changed]** The pointer shows in the intro and scenes (a click skips one at once, the logos too), starts in the middle, keeps its place and moves at the desktop's speed ([the pointer](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-pointer-in-scenes-and-where-it-starts)).
- **[Changed]** 40 save slots on four pages *(was 10)*, each kept under its name too, and 29 stored characters *(was 19)* ([more saves](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#more-saves)).
- **[Changed]** The game runs faster than with GOG's settings, Fastest by default, and the party keeps its walking pace with the shadows and dust drawn ([game speed](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#game-speed)).
- **[Changed]** More memory to spare with the map up, for the mod's own needs: about 97 KB *(the original game: 57 KB)*, with part of the game's code and its music buffer in upper memory, so a long session is less likely to stop with "Out of memory in OEOpenGraph".
- **[New]** Crash, freeze and item reports, and a warning in the dice log before memory runs out ([reports](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/#crash-freeze-and-item-reports)).
- **[New]** The game's window at its own size, double, triple or quadruple, or full screen.
- **[New]** **The picture**: plain, scanlines, TV or hard-edged pixels at any size; and **the music** sent to any MIDI device of Windows' (a soundfont synthesizer, an MT-32 driver) ([picture and music](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#picture-and-music)).
- **[New]** **DOSBox-X as the engine**: the game in DOSBox-X in place of GOG's DOSBox 0.74 whenever there is one (it comes with the mod on Windows; on Linux and macOS choose your own on the Options tab). It gives the mod 64 KB more upper memory to work with; on Linux the whole mod runs without root, and the music can play through a soundfont file of yours. GOG's DOSBox can still be chosen ([the engine](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#the-engine-gogs-dosbox-or-dosbox-x)).
- **[Changed]** No more copy protection: the dragon asking for a word from the manual never comes ([no manual check](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#no-manual-check)).

## The Loader

- **[New]** The Loader starts the game with the mod and your options, and stays open while you play ([the Loader's window](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/#the-loaders-window)).
- **[New]** **The dice log**: every roll as it happens, with what it needed, its chance and every bonus, a fight's summary at its end, and the game's own choices ([the dice log](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/dice-log.html)).
- **[New]** **Characters**, **Spells** and **Dialogue** tabs: each member's sheet with more than the game shows, every spell's numbers, and everything said ([Characters](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/#the-characters-tab)).
- **[New]** **The Journal tab**: everything said and every reward, by day and area, kept on disk and following the save you load; and **Quests**, open and finished, read from the game's own flags ([the Journal tab](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/#the-journal-tab)).
- **[New]** **Find** in the dice log and the dialogue (Ctrl+F).
- **[New]** The Loader can run either game as **Dark Sun Recompiled**, where it is installed; the first start builds the game from your own copy, and Dark Sun Recompiled's own OBSIDIAN EDITION buttons start the game through the Loader, with your options ([other ways to start](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/#dark-sun-recompiled)).
- **[New]** **GUS patches (Dark Sun Recompiled only)** on the Options tab: a folder of Gravis UltraSound patches or a TiMidity `.cfg`, from which the recompiled program plays Shattered Lands' GUS music.
- **[New]** **Play Shattered Lands** and **Play Wake of the Ravager** at the top of the window start either game with the mod, and **Take the party to Wake of the Ravager...** carries a save's party across ([Wake of the Ravager](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html)).
- **[New]** **Options**: switches for the new content and a few rules (hit dice, half-giants' weapons, helms, kits, starting gear), the combat log's level and the red ring, all on by default, and **Restore defaults** sets them back; the rest of the mod is always on.
- **[New]** **Accessibility**: text up to 2.5 times bigger, every control from the keyboard, 4.5:1 contrast, logs as text ([accessibility](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/#accessibility)).
- **[New]** **The manual in the download**, as web pages that link to each other; the Loader's **Help** button opens it.

> *Developers' Notes: Shattered Lands rolls dice for everything and shows you almost none of it. Fireball victims kept saving and nobody knew why (the game doubles the d20 against fire). The Loader started as a way to see those numbers. Once we could see them, we started fixing them.*

## Wake of the Ravager

The sequel, started from the Loader when it is installed (GOG sells it with Shattered Lands), has most of the mod too ([what differs there](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#the-mod-in-the-sequel)); what it doesn't have yet is listed on [its page](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#not-in-the-sequel-yet). Its own bugs that the mod mends are under [Bug Fixes](#bug-fixes).

**The party and its saves**

- **[New]** **Your party goes on**: a Shattered Lands save's party comes across with every item and its effects, kits, weapon specs, spells and ages, after 3 to 12 months between the games ([taking the party](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#taking-the-party-to-wake-of-the-ravager)).
- **[Changed]** **The sequel's roster and saves are converted** for the mod at each start from the Loader, each file kept first as `NAME.42H`; converted, they load only from the Loader until turned back ([how](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#your-sequel-saves-are-converted)).

**Rules**

- **[New]** The mod's rules, screens and keys in the sequel: the dice log (it says when an effect starts and ends, PSP spent and regained, and an ability score changing) and the combat log, weapon specialization in all twenty-two specs, AD&D's thieves (a lock a thief failed stays shut to it until it gains a level), stealth and picking pockets, two weapons, Tab and Enter, looting and selling keys, STORE and RECALL, and the Loader's Dialogue and Journal tabs.
- **[Changed]** **Levels to 30th**: a level cap of **5,625,000 XP** shared between a character's classes *(was a stop at 15th)*, with AD&D's tables past the sequel's 20th; most characters of three classes reach 15th, a fighter alone 30th ([the levels](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/player-guide.html#in-wake-of-the-ravager)).
- **[New]** **Every kit whole**: their spells and powers too (casting levels, cures, the spells each knows, PSP costs, hit dice), the Shinobi's own wizard spells, the Poisoner's poison on each hand's first hit, and the Spellarcher's spell arrows made on the USE screen (with Shattered Lands installed too, for their pictures) and the Wanderer's half damage from fire and cold ([which kits work there](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/kits.html#in-wake-of-the-ravager)).
- **[New]** **Kits and weapon specs past 13th level**: a gladiator picks a weapon spec more every 4 levels past 9th, a fighter a second at 13th that goes on to grand mastery, and the kits' tables go on ([past 13th level](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/weapon-specs.html#past-13th-level)).
- **[New]** **Weapon traits** there too: the lotulis's and double spear's second foe, the trikal's trip and its reach of two squares, the gythka's piercing attack.
- **[New]** Starting gear fitted to each class and kit, a warrior's weapon a +1 of its first weapon spec, and the sequel's own party fitted to the rules.
- **[New]** The six new wizard spells, learnt and cast as in Shattered Lands, their spellbooks sold by Notaku in Tyr.
- **[New]** **The spells as Shattered Lands'**: Whirlwind and Restore Youth for priests, the 6th-level spells sorted by sphere as in Shattered Lands, Produce Fire 1d6, Water of Life passing the wounds to the caster (with the manual's spells), and a Healer cleric's Heal and Restore Youth.
- **[New]** **Thief gear** as in Shattered Lands: a worn belt adds to picking pockets and opening locks, a cloak to hiding and boots to moving silently, shown on the inventory and in the item box; the sequel's own Boots add 20 to moving silently and its Gloves +3 10 to climbing walls ([hiding in shadows](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#hiding-in-shadows-to-backstab)).
- **[New]** **THAC0 and saves as they stand** on the inventory and View Character, as in Shattered Lands: the base THAC0 at the top, and each weapon's own THAC0, with what's worn and the spells on the character, on its damage line, a thief's skills with its kit and spells, and a ranger's move silently and hide in shadows ([THAC0, saves and thief skills](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/features.html#thac0-saves-and-thief-skills)).
- **[Changed]** **The sequel's bracers are Bracers of Defense**: its plain pairs are AC 9, its Bracers +1 AC 4 and its Bracers +3 AC 2, for any class and only with no armour worn, and two shops sell an AC 8 pair *(they were leather arm armour, plain, +1 and +3, for preservers alone)* ([the mod's gear](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#the-mods-gear-in-the-sequel)).
- **[Changed]** **Helmine gives a Net +1**: freed from the air drakes' nest, she hands over one of her two with the Stalkercloak *(she kept both, the sequel's only ones, so no player ever had one)* ([the net](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/items.html#wake-of-the-ravagers-items)).
- **[Changed]** **The sequel's lost items are found**: 18 of its own items that no one gave are in a new game, with the sequel's stats, among them the Wooden Longsword +1 of INT +3 and the Stone Dagger +3 of movement +1 *(only SSI's own party transfer made them)* and the Helm +3 in the air drakes' nest ([where each is](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#the-mods-gear-in-the-sequel)).
- **[New]** **A Ring of Protection +3, a Cloak of Protection +2 and a Robe +3** in the sequel, on people the party fights; every item the mod adds there is on someone the party fights, in a shop, or in a chest or body it loots, and the Ioun Stone whose power did nothing *(movement +0)* is WIS +1, on Tantris.
- **[New]** **Names for the sequel's special items**: Agafari Sage, Sandstrider, Drakeclaw Glove, Ranger Boots, Cloud Helm, the Dusk Robe and others *(were "Longsword", "Boots", "Ring")*, and items brought from Shattered Lands keep their names.
- **[Changed]** **Materials as in Shattered Lands**: the sequel's arrows and darts are wooden, its gloves and helms leather or metal, its Crystal Sword obsidian and Promere Hammer metal *(it gave them none, so no earth or water cleric, druid or ranger could use them)*; the Chameleon Gloves a party brings are leather, worn in a hand, as in Shattered Lands *(the sequel had made them a gem)*.

- **[Changed]** **The story's timers on the game clock**, as Shattered Lands': the volcano's core 4 hours to 2 by difficulty, the escape 90 minutes to 45, the earth temple's crafts 4 hours and Romila's wait 15 minutes *(they counted passes of the scripts, so ran with the computer's speed and stopped in the menus, and were far shorter)* ([the timers](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#the-mod-in-the-sequel)).

**Look**

- **[New]** **The sequel's figures in Shattered Lands' style**: its people, the party, its creatures, the Tarrasque and its drakes redrawn to Shattered Lands' size and look, and the furniture of Tyr and the other regions lowered for Shattered Lands' steeper view; the sequel's own files are not changed ([the figures](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#shattered-lands-look-in-the-sequel)).
- **[New]** **Shattered Lands' screens and icons in the sequel**: the USE screen, the inventory, the status box, the END menu and the other shared screens in Shattered Lands' pictures, and 221 spell, psionic and button icons Shattered Lands' drawings, taken from your Shattered Lands folder; a box on the Options tab turns it off ([the screens](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#shattered-lands-look-in-the-sequel)).
- **[New]** **The party dressed as in Shattered Lands**: its class outfits on the map, in a fight, in the party column and on the creation screen, and Shattered Lands' class paintings on the inventory and the creation screen; and over the outfits the gear they wear (weapons, shields, armour, helms, cloaks, boots, belts), magic gear glinting in its colour ([the party](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#shattered-lands-look-in-the-sequel)).
- **[Changed]** **Item pictures as Shattered Lands'**: 62 of the sequel's item pictures, where Shattered Lands has the same item, are Shattered Lands' picture (taken from your Shattered Lands folder), and 11 of its own are redrawn in Shattered Lands' style ([the pictures](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#shattered-lands-look-in-the-sequel)).
- **[New]** Shadows, dust and see-through figures, as in Shattered Lands.

**Quality of life**

- **[New]** Shattered Lands' quality of life there too: 40 saves on four pages and the QUICK page, the mouse as in Shattered Lands (the pointer in the films, a click to skip them, drag scrolling, pop-ups closed by a click), the view held still in fights, the whole party in view, steady pace, talk portraits at Shattered Lands' size, and the sequel's quests on the Journal tab ([saves in the sequel](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#saves-in-the-sequel)).
- **[New]** The Effects screen's lines as in Shattered Lands: an effect's charges ("ARMOR (14 CHARGES)"), Enlarge's damage, the armour spells' AC and Reflected Image by its name.

## Bug Fixes

The main fixes; every bug of the original games the mod mends, with what the game did and which game it is in, is in [the game's bugs, fixed](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/game-bugs.html). Many were found by yuan-ti, the OpenDS project and Shattered Lands Enhanced ([credits](https://github.com/daaki85/darksun-obsidian-edition#credits)). The first five groups are Shattered Lands' bugs, and each group's heading says whether Wake of the Ravager, started from the Loader, has the fixes too ([how each was checked there](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/game-bugs.html#shattered-lands-fixes-in-the-sequel)); the last group is the sequel's own bugs.

**Spells and psionics** (both games, but Dispel Magic and Extra Hit Points: SSI mended those in the sequel)

- **[Fixed]** **Mirror Image** stopped no blow and swallowed the caster's own spells; **Armor** spent two charges a hit, and one for a friend's Bless.
- **[Fixed]** **Share Strength** stayed after the power ended; the preserver's **Dispel Magic** stopped everyone casting, your party too.
- **[Fixed]** **Cause Serious and Critical Wounds** did 2d9 and 3d9, not AD&D's 2d8+1 and 3d8+3; **Absorb Disease** gave STR as well.
- **[Fixed]** **Bless** and **Aid** left out the wrong allies; **Negative Plane Protection** and **Cloak of Bravery** never worked; **Acid Arrow** never burned on.
- **[Fixed]** Creatures that **can't save** saved anyway; **Scare** allowed no save at all; **Psionic Blast**'s imagined wounds were taken for good.
- **[Fixed]** A click on a spell's icon on the Effects screen ended it by mistake.
- **[Fixed]** **Energy Containment** shut out every spell of no damage kind, a heal or Bless as well; a spell of **several shots** (Hold Person and the like) stopped after a shot kept its slot.
- **[Fixed]** **Extra Hit Points** that renew themselves looked for their renewals in another effect's record, so they lasted too long or not long enough.
- **[Fixed]** A spell's **area** (Web, Grease, the fogs and clouds, Entangle, the walls, Insect Plague, Quicksand) was laid out with a gap at each square where a creature stood; it is laid over those squares too.

**Fights** (both games, but the people's weapons and armour, a confused member, the fire elementals, a monster's paralysing bite and the music: the sequel hasn't those bugs)

- **[Fixed]** An archer that killed with its **last arrow** lost the rest of its turn, though a shot was still due.
- **[Fixed]** The game's people put on their **weapons and armour only at their first action**: until then they were AC 10. Now from the start, and their worn items count.
- **[Fixed]** A **berserk** or **confused** party member could be left fighting for the monsters.
- **[Fixed]** A **thri-kreen**'s claws and bite crushed, so some creatures were safe from it; the **fire elementals**' resistances were the wrong way round.
- **[Fixed]** Monsters' **walls** came out a single point; an **arrow** counted as from behind by the target's facing, at any distance.
- **[Fixed]** **Random monsters** came in numbers from the wrong monster; a fight's **music** took the wrong level.
- **[Fixed]** A **halfling** never got its +1 to hit with a sling, and has it now with a sling or a staff sling (no other weapon); a monster could get a **thri-kreen's paralysing bite** by chance, and a thri-kreen monster might not.
- **[Fixed]** After a **free attack** on a creature walking away the game looked up another creature's turn; a creature **sent to someone** measured its way to the wrong square.

**Characters and items** (both games, but the backpack, which the sequel never counted; the three items named are Shattered Lands', and cross to the sequel mended)

- **[Fixed]** Items that change an **ability score** worked from the backpack; the **gladiator**'s better AC came with no armour on.
- **[Fixed]** Thief skills dropped for holding a weapon; a party roll of a thief skill always fell to the first member, not the best.
- **[Fixed]** The creation screen's **least scores** were the game's, not the manual's; the **10% more XP** for high prime requisites was never given.
- **[Fixed]** A character's **most PSP** took the wrong WIS bonus, and its tables stopped at 22.
- **[Fixed]** **DELETE** in the roster deleted the wrong character when the list was scrolled; a new character showed 0 in every thief skill.
- **[Fixed]** The **Quicksilver Glove** fought as wood, the **Great Axe +3** had no material, and the Sling +1 no icon.
- **[Fixed]** View Character's damage and a hasted or slowed character's attacks, and an archer's "can't shoot" pointer, were wrong.

**Screens and memory** (both games, but the recent spells' panel: the sequel hasn't that bug)

- **[Fixed]** In a busy area things stopped being drawn: the game's 300 picture slots are now reused.
- **[Fixed]** **CHOOSE A SPELL** set its icons off-centre above 15 spells; the Effects screen showed stray charges; magic items stood still in a **shop**.
- **[Fixed]** A **stack sold in a shop** was offered at the price of one and paid for in full: the offer is now the total. A stack priced over 65,535 was shown (and in Shattered Lands charged) at only what was left past it.
- **[Fixed]** A **talk menu** of more than one page paged on from where the last one stopped; the six recent spells' panel greyed a psionic power by the wrong number; View Character's **EXP** line lost the space after its colon.
- **[Fixed]** A **party member** following the leader could stop inside a person standing where squares meet, or inside the leader, and be drawn half into them; members now stop on a free square beside them.

**People and quests** (Shattered Lands; the sequel's own are in the next group)

- **[Fixed]** **Pehtucl's ambush** sent every guard in the pens; **Kurzak's door** could stand open and bar the way; Kurzak still called for a dead **Legcrusher**, and took a party that asked to fight off to **Pehtucl** once Mirlon had his gem.
- **[Fixed]** The **Trustee** could stop on his rounds for good; walkers in a save stood still once it was loaded.
- **[Fixed]** **Alagorn** told two items wrong, and showed an empty clothes menu.
- **[Fixed]** The **sewer grate**'s hack, a ranger's **tracking** at the Wagon Train, the **Rebel Mindhome**'s repeated award, the **messenger** and the **Draj serf** (found by yuan-ti and OpenDS).
- **[Fixed]** Lines that depend on the speaker's **race, sex or class** read the wrong record; script bugs in **Darkhold**, the **Lava Rifts** and **Linara**'s talk; 32 **typos** in the text.
- **[Fixed]** Cilla, an elf, was drawn with the half-elf woman's figure.

**Wake of the Ravager's own bugs** (the sequel started from the Loader)

- **[Fixed]** The sequel's own: a new character's **hit points** stayed one a level, its **weapon** started in the off hand, the **message box** never stayed on screen, a **worn item's spell** never ended when it came off, **saving throws** stopped at the table's last row, fighters and rangers couldn't wield its one **polearm**, and the Tyr inn's room never rested.
- **[Fixed]** The sequel's bugs players report: the fire and cold protections never halved a spell of fire or cold alone; **Detonate** never offered at a level up; **weapons that cast a spell** spent a charge each hit and vanished; a spell of several shots cast again kept its slot; the **intellect devourers** as the Monstrous Manual has them; the ranger's ambush warning, Xarax's potions, Kell's and Elovan's crafts timed apart from the mines' cart and lift, the Sorrows' worthless "Bag" now coin bags and its chests disarmed with find/remove traps, **Bloodletter** cursed as the clue book has it (its wielder's AC 4 worse while held), and pictures for the five items that had none and looked like an empty slot (the crystal rod, the Net +1, the Metal Dagger +1 and +2, Darts +1); race and sex in talk, and 75 typos ([every one](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/game-bugs.html#the-sequels-own-bugs)).
- **[Fixed]** Terrannus starts with his long sword in the weapon hand *(his shield was in it, so he swung once a round)*, in a game under way too.
- **[Fixed]** The sequel's own party starts with every spell slot *(the game began with some of them spent, though nothing had been cast)*.
- **[Fixed]** The sequel's items weigh what they do in Shattered Lands *(71 of its 102 kinds weighed nothing)*, so two heavy weapons can't be held together and pockets go by weight.
- **[Fixed]** The sequel's weapons are usable by the classes that may use Shattered Lands' weapon of the same kind and material *(19 plain kinds, Bloodletter, the Promere Hammer, Jasmine, the Crystal Sword and Agafari Sage had SSI's own lists; Bloodletter counted as armour, so no thief or druid could hold it)*.
- **[Fixed]** **Weapons keep their material and kind** when the party crosses over *(a water cleric's Bone Great Sword +1 became an obsidian sword it couldn't wield, a bone Long Sword an obsidian one, the Polearm +1 a double spear)*: every weapon of Shattered Lands' kinds and materials is in the sequel too, a bone long sword added, and the sequel's club, bow and sling are wood and leather as in Shattered Lands, so earth and water clerics may use them ([taking the party](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#taking-the-party-to-wake-of-the-ravager)).
- **[Fixed]** **Items that raise a score keep it** when the party crosses over *(Draketooth's STR, Dag's Dagger's CHA and the Helm and Belt of Might were lost)*, and a weapon in a hand counts its score as in Shattered Lands *(the sequel counted worn items only)* ([taking the party](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#taking-the-party-to-wake-of-the-ravager)).
- **[Fixed]** **The speech is heard**: the sound effect volume starts at full, so the spoken lines and sound effects play as loud as the CD music *(was half volume, far quieter than the music)*; the game menu's SOUND EFFECT VOLUME still turns them down. In Shattered Lands the effects start a notch up in DOSBox-X, as loud as in GOG's DOSBox.

## Your Saved Games

**You don't need to start a new game for these fixes.** They're in the patched game and the Loader, not in your saves, so they work from the moment you load. The fixes stop the old bugs from happening, but don't undo what they already did to a save.

**A save isn't for an older version** where a release changed what a save holds: 2.13.0, 2.13.2, 2.14.0, 2.15.0 and 2.18.0 did, so a save made with one of them or later doesn't load in the versions before it. Older saves load in newer versions as they are.

**Wake of the Ravager's saves are converted.** Each start of the sequel from the Loader makes its roster and saves hold the Loader's longer character sheet, in the sequel's folder, keeping each file first as `NAME.42H` (a later conversion of the same file replaces that copy). The sequel started by itself can't read them; to play it without the Loader, or before uninstalling, turn them back with the Loader ([how](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/ravager.html#your-sequel-saves-are-converted)).

**A new game is still the way to see all of the mod.** Kits, STORE and RECALL and fuller starting gear come with characters made with the mod, and much of the new content (Kalzith, Semyon, the vulture, the new items in the slave pens) is in the game's first areas. The game's people and chests have the new gear only in areas the save hasn't been to. A save made with the original game loads and plays with every fix and rule change, but its characters have no kits. More in the README's [saved games](https://daaki85.github.io/darksun-obsidian-edition/obsidian-edition/manual/#compatibility-with-older-saves).
