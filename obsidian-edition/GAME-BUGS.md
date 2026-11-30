# The game's bugs, fixed

*Part of Obsidian Edition's documentation, from [Features and rules](FEATURES.md#the-games-bugs-fixed).
**Spoilers:** some of these name places and people from later in the game, most of them under
[People and quests](#people-and-quests).*

The patched game mends these whatever the Options tab says. The rules the game got wrong are
[further down](#rules-it-got-wrong). The script bugs are mended in the
Loader's copy of the game's scripts; many were found by yuan-ti and the OpenDS project
([credits](https://github.com/daaki85/darksun-obsidian-edition#credits)). Nine of the program's own bugs were found from the list that
[Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced),
Arkana-Mechanika-Studios' rewrite of the game, keeps of the bugs it reproduces on purpose
([which, and how each was checked](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/enhanced-kept-bugs-2026-11-29.md));
their rows say so. How the fixes work:
[DEVELOPMENT-CONTENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md) (the script bugs, the spells, worn items), the
memory fixes in [DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#room-and-memory), and the rows' own links.

Wake of the Ravager runs on the same engine, and the Loader's copy of it has most of these fixes too.
Every row says which game it is for: the tables of Shattered Lands' bugs in their last column, **In Wake
of the Ravager** ([what its words mean](#shattered-lands-fixes-in-the-sequel)); the table of [the sequel's
own bugs](#the-sequels-own-bugs), at the end, in its last column, **In Shattered Lands**.

No new game is needed: the fixes are in the patched game, not in a save, so they work from the moment a
game is loaded. What a bug already did stays in the save ([your saved games](README.md#compatibility-with-older-saves)).

## Contents

- [Spells and psionics](#spells-and-psionics)
  - [Wrong numbers](#wrong-numbers)
  - [Saving throws](#saving-throws)
  - [Effects that did the wrong thing](#effects-that-did-the-wrong-thing)
- [Fights](#fights)
  - [Sides and blows](#sides-and-blows)
  - [Who turns up, and how](#who-turns-up-and-how)
  - [Resting](#resting)
- [Characters and items](#characters-and-items)
  - [Making and keeping characters](#making-and-keeping-characters)
  - [Thief skills](#thief-skills)
  - [Items](#items)
- [Screens and memory](#screens-and-memory)
  - [Numbers and pointers on screen](#numbers-and-pointers-on-screen)
  - [Pictures and memory](#pictures-and-memory)
- [People and quests](#people-and-quests)
  - [Scripts that stuck, or ran twice](#scripts-that-stuck-or-ran-twice)
  - [Who is talking: class, race and sex](#who-is-talking-class-race-and-sex)
- [Rules it got wrong](#rules-it-got-wrong)
- [In Wake of the Ravager](#in-wake-of-the-ravager)
  - [Shattered Lands' fixes in the sequel](#shattered-lands-fixes-in-the-sequel)
  - [The sequel's own bugs](#the-sequels-own-bugs)

## Spells and psionics

### Wrong numbers

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **Cause Serious and Critical Wounds** | 2d9 and 3d9 (the Cure spells heal AD&D's 2d8+1 and 3d8+3) | 2d8+1 and 3d8+3 | Fixed |
| **Slay Living**'s description | Said a creature that saves takes 3 to 17 | Says 2 to 16 (half of 4d8), what the game does | Fixed (the sequel's record is the same: the Loader's copy reads 2 to 16; not yet seen on screen) |
| A character's **most PSP** (worked out at each level-up check, for every party member) | The WIS bonus read from the creation screen's record, not the character's (in play, any number at all), and the bonus tables too short, so INT 22 gave nothing, INT 23 to 25 20 to 24 too many, WIS 23 to 25 none at all, CON 23 to 25 0 to 2 | Each from the character's own score: CON and INT the score less 15, WIS twice it less 10, on to 25 (found by yuan-ti). The most only ever rises, so a character's may go up once, the next time it's worked out | Fixed (played: at the ambush's level ups each member's own WIS counted, not the creation screen's) |

### Saving throws

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **Negative Plane Protection** | Saved as against Vampiric Touch, which allows no save, so it never stopped anything | A save against paralysis, poison and death, as AD&D's against death magic: saved, the undead's touch is stopped and it takes 2d6 | Fixed (the save as against paralysis, poison and death; held by an emulated test; no undead's touch met in play yet) |
| **Scare**'s save | No one saved, of any level (a 7th-level fighter was Scared): its record allowed no save, so the save code's rules for it never ran; and those asked for an elf or half-elf priest as one creature of both races | 6th level and up always save, as the game's code means; below 6th level creatures can't save (whatever the Options: the fix below makes "can't save" fail), but an elf or half-elf priest saves as usual | Fixed, and an elf or half-elf priest saves as usual (played: an elf druid of 3rd level saved) |
| **"Can't save"** (Chaos for all but warriors, Cloudkill on the weak, Scare below 6th level, Color Spray with the manual's spells) | The saving throw compared its total with the number needed unsigned, so the −100 for "can't save" made a total such as −85, read as 171: the creature always saved | "Can't save" fails, even on a natural 20 (the game took a natural 20 as a save before adding anything; the patched game adds the modifiers first: [the game's saving throws](HOW-THE-GAME-WORKS.md#the-games-saving-throws)) | Fixed (played), and a natural 20 no longer saves against it: the modifiers are added first, as in Shattered Lands |
| **Saves that stop improving** | Each save improved by a step a level, but never by more than the table's last row, AD&D's best save taken as the most it could improve by: a warrior stayed at 11/11/11/13/11 from 10th level, and no save of any class went below 8 | The Player's Handbook's saves by class group and level ([the table](PLAYER-GUIDE.md#saving-throws)): a 12th-level fighter 7/9/8/8/10, a 17th 3/5/4/4/6, and none under 2 (with CON's bonus a high-level dwarf or halfling warrior's would go under 0). A loaded party's saves are worked out again at once, so a game saved before the fix needs no level up | Fixed: the sequel held its saves at the table's last row, a bug of its own (below); none under 2, and worked out again at a load, as in Shattered Lands |
| **A psionicist's saves** | A thief's: the game puts psionicists and thieves in one group, at the best level of either | Dark Sun's psionicists' table (a 9th-level psionicist 11/11/8/13/12, where a thief has 11/10/10/14/11); a psionicist/thief the better of its two classes' for each save | Fixed: Dark Sun's psionicists' table in both games |
| **Cloak of Bravery** | Its +4 on saves against fear asked for a mark no spell had, so it never applied | +4 against Scare, Fear, Cause Fear and Insect Plague (and a Cloak of Fear's), and the new [Spook](FEATURES.md#new-wizard-spells) | Fixed |

### Effects that did the wrong thing

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **Mirror Image** (and Reflected Image) | The images stopped no weapon blow, and took a spell for one creature three times in four whoever cast it: Armor cast on oneself was lost, an image with it | Each hit, and each foe's spell for one creature, strikes an image three times in four (Reflected Image's half the time); your own side's spells always get through ([how long it lasts](HOW-THE-GAME-WORKS.md#spells-and-effects)) | Fixed (played), and Reflected Image's half the time with the sequel's [new spells](RAVAGER.md#the-mods-gear-in-the-sequel) |
| **Armor** | A charge used each time any spell or blow landed on the wearer, as well as for the damage: two for each hit, and one for a friend's Bless | One charge for each damaging hit | Fixed (played) |
| **Share Strength** (any maintained power on someone else) | Ended, it stayed on the one who got it, and could end another of the psionicist's own effects instead | It ends on everyone it was on | Fixed |
| **Dispel Magic** (the preserver's) | Also laid "No spell use" on everyone it caught, your own party too, which Dispel Magic can't remove | Only dispels, as the cleric's always did | Not needed: SSI mended it in the sequel itself |
| **Absorb Disease** (the psionic power) | Also gave the psionicist 1d6 STR, as Strength does, and the STR alone when there was no disease to take | Takes the disease only | Fixed (played: the disease taken and no STR; with the fix left out, a cast with no disease gave STR +3) |
| **Bless** and **Aid** | Left out those of the caster's side with an enemy beside them, but measured it from the wrong place, so the wrong ones were left out | Measured from where each stands | Fixed (played: Bless in the Draxans' ambush left out the two in melee and blessed the other two) |
| **Acid Arrow** | After the hit its acid never burned again: its time was a timer that only ended it, and nothing spent it a round at a time | 2d4 acid at the start of each round it lasts (a round for each started minute of its time: four for an 11th-level caster) | Fixed (the burns played) |
| **Psionic Blast** on a party member | Its imagined wounds (down to a fifth of its hit points) were real and stayed | Given back as the fight ends; until then a blow that would kill it knocks it out instead, and one knocked out wakes with them (the dice log says so; [how](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#worn-items-the-gladiators-armour-and-psionic-blast)) | Fixed (played) |
| **Walls** cast by monsters | The computer aimed both ends of a wall at the same spot, so its walls were a single point | Across the line of fire, four cells long | Fixed (played: under Computer Control a Wall of Fire several cells across) |
| **Energy Containment** | Shut out every spell with no kind of damage as well as fire, cold, electricity and magic: a Cure Wounds, Bless or Haste on the psionicist did nothing | Stops damage of those four kinds only; other spells land as usual | Fixed (played: Ar'anda under her own Energy Control healed 27 by Heal; with the fix left out the Heal gave nothing) |
| **Spells of several shots** (Hold Person, Charm Person and the like) | A right-click to stop after the first shot spent nothing: the slot stayed for another cast | The slot is spent once a shot was cast (no shot taken, the cancel still costs nothing) | Fixed (played with a control in both games: Hold Person, one shot, a right-click, a slot spent) |
| **Extra Hit Points** that renew themselves | As each period ran out, the effect looked for its renewals in the wrong record: another creature's effect, or nothing, so it lasted too long or not long enough | Reads its own record (found by Shattered Lands Enhanced) | Not needed: the sequel reads its own |
| **Area spells over creatures** (Grease, Web, the fogs and clouds, Entangle, the walls, Insect Plague, Quicksand and the like) | The area was laid out with a gap at every square where a creature stood: the game meant to let a creature's square through and only stop at walls and things, but its test never passed | Laid over creatures' squares too, so a creature standing in the area is in it (found by Shattered Lands Enhanced) | Fixed |

## Fights

### Sides and blows

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| A **berserk** or **confused** party member | Could end it fighting for the monsters' side: their side is rolled each turn, and only a charm's end put it back | Back on their own side when it ends | Confused: not needed (the sequel gives the side back as Confused ends). Berserk: fixed there too (the sequel's end had no case for it; played: a Draxan made berserk by Charm Mammal had its own side kept and given back as it ended; a party member's side, changed while she was berserk, back as her Berserk ran out) |
| **Missiles from behind** | An arrow or a sling stone counted as from behind by the target's facing, at any distance: +2 to hit, and the target's DEX and shield lost, for a whole room's width (a ranger's three arrows each) | Only melee is from behind by the target's facing; a missile counts so only as a hidden archer's shot, "unseen" ([hiding in shadows](FEATURES.md#hiding-in-shadows-to-backstab)) | Fixed (played: melee, and an arrow at a turned back not from behind; with the fix left out, +2 to hit) |
| An archer whose **quiver runs dry** | A shot was cut to the arrows left, and that cut-down count of shots made counted as the whole round's: an archer who killed its target with its last arrow, a shot still due, lost the rest of its turn, where a kill lets anyone go on (walk, ready more arrows, strike again) | A party member's turn goes on after such a kill as after any other; a shot is still made only with an arrow | Fixed (played: Gerakis with one arrow shot a thief dead and kept his turn to walk on) |
| A **thri-kreen's claws and bite** | Crushing, as the game makes every unarmed attack, so a creature crushing weapons can't hurt (a mastyrial) was safe from them | Edged: they cut, for a thri-kreen in the party ([Erdlu Claw](FEATURES.md#new-wizard-spells)'s talons too) | Fixed (played: Thy'rokh's bite in the ambush) |
| **F10** on a party member **held or stuck** (Paralyzed, Stuck) | The game's own key put the member back on the square its turn began on, with its points, as if it could still move | Does nothing for such a member: it stays where it is (always on, whatever [F10's switch](FEATURES.md#f10-takes-a-whole-move-back)) | Fixed (a member Paralyzed, or under Cannot Move, stays where it stands) |
| The **fire elementals** | The resistances the wrong way round: the fire elemental hurt by +1 weapons, the lesser one only by +2 and by fire | The fire elemental needs +2 weapons and the lesser one +1, as the clue book has them, and neither takes anything from fire | Not needed as such: the sequel's monsters have resistances of their own |
| A **free attack** (an enemy beside a creature that walks away from it strikes it as it goes) | Afterwards the game asked whether the striker had actions left, to take its free attack away, and whether the one walking could go on. But it looked up another creature's turn wherever a creature's place in the fight's list differs from its number on the map, as every foe's does | Asks about the two creatures themselves (found by [Shattered Lands Enhanced](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/enhanced-kept-bugs-2026-11-29.md)). Rare: only a creature the computer runs that ends its turn beside someone with its attack unused can strike so | Fixed |
| A **halfling with a sling or a thrown weapon** | Never got AD&D's +1 to hit. The game's test asked for a distance no attack is made at, looked for the weapon in a way that never finds one, and then gave it for any weapon, a bow too | +1 to hit with a sling or a thrown weapon, not a bow (found by [Shattered Lands Enhanced](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/enhanced-kept-bugs-2026-11-29.md)) | Fixed: the sequel had the weapon test right, but the same distance and search |
| A **thri-kreen's paralysing bite** | Read the biter's race only for a party member or other person: for a monster it read a leftover number, so a monster could get a thri-kreen's bite by chance, and a thri-kreen monster might not | The race is read for every biter (found by Shattered Lands Enhanced) | Not needed: the sequel reads the race itself |

### Who turns up, and how

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| The game's **people's weapons and armour** | Carried in their packs until each one's first action in a fight: until then AC 10, armour unworn, no weapon in the Look box; anyone hit before acting (an opening blow, a backstab, the first round) met no armour | Worn and in hand as they come on the map, as the game puts them on: the best weapon in the main hand, a shield or a second weapon in the other, a bow and its arrows, armour and a helm. Each counts by the same rules as the party's (and what else the mod puts on them: [the people's other gear](FEATURES.md#the-games-bugs-fixed)) | Not needed: the sequel puts them on as they come |
| **Random monsters** (a vanishing body, a survivor's warning) | How many came was worked out from the wrong monster's strength: the next one on the region's list | Worked out from the monster that comes: 1 to 6, fewer of the strong ones | Fixed |
| A creature **sent to someone** (to fetch, follow or attack them) | Measured how far it had to go to the wrong square: both numbers taken from where the other stood north to south, so one more than 24 squares off that way could skip its walk, or go on when it should have waited | Measured to where the other stands (found by Shattered Lands Enhanced) | Fixed |
| A fight's **music** | An attack that starts a fight asks for the music level the region gives its creature, but read it with the wrong step, so every creature but the region's first got another's level | The creature's own level (found by yuan-ti) | Not needed: the sequel's program has neither the routine nor its faulty read (both searched for); its music is the CD's |

### Resting

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **Resting while poisoned** with a druid of 7th level or more | The druid's free Neutralize Poison at the rest was cast after the rest had already looked at who was poisoned, so the poisoned member died anyway (and a disease cured at a rest gave STR back only at the next) | The free cures come first: a 7th-level druid's cure saves the poisoned member, and STR comes back the rest a disease is cured ([resting](HOW-THE-GAME-WORKS.md#resting)) | Fixed (played) |

## Characters and items

### Making and keeping characters

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **DELETE** in the roster | Deleted the character in the row clicked counting from the top of the list, not from the top of what was shown, so with the list scrolled down another character was deleted | Deletes the one chosen ([how](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#more-characters)) | Fixed (played: with 11 characters and the list scrolled, the one chosen deleted; with the fix left out, the one above it) |
| The **creation screen's least scores** | The class's prime requisite raised to 17 and every other score to 9 to 14, against the manual: a fighter's STR never below 17, a thief's CHA never below 9, while a druid's CHA, a ranger's STR and DEX and a psionicist's CON had no minimum of their own | The manual's: each class's, and a multiclass character the highest of its classes' ([the minimums, class by class](HOW-THE-GAME-WORKS.md#character-creation)) | Fixed (played: a 7th-level fighter's STR down to 15, its least 9 where the game held 17) |
| **XP for high prime requisites** | None, though the manual promises 10% more XP to a class whose prime requisites are all 16 or more | 10% more of every award for each such class, divided by a multiclass character's classes (one XP for them all); a human's class followed now. The Loader adds it as each award comes, so it needs the Loader following the game ([Experience and levels](PLAYER-GUIDE.md#experience-and-levels)) | Fixed |

### Thief skills

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| A **New** character's thief skills | A character made with CREATE CHARACTERS is New until the game starts, when the game makes it Okay; the game's tests for Okay left New out, so a New thief's skills all showed 0 on the inventory screen | The patched game and the Loader count New as Okay wherever they test for Okay; the status under the portrait still reads New, and the game still makes New characters Okay when it starts | Fixed: 23 of Shattered Lands' 24 tests (the 24th's code isn't in the sequel) |
| **Thief skills**' equipment penalty | Taken for anything in the hands, quiver or leg slot (a weapon held cost 5 to 10 points), never for the armour worn | None, in the game the Loader patches ([how the game works out thief skills](HOW-THE-GAME-WORKS.md#how-the-game-works-out-thief-skills)) | Fixed |
| A thief skill rolled **for the whole party** (a trap going off, hearing the men by the wagon) | Meant for the member with the best chance, but the pick compared the wrong way round, so the first party member always rolled | The member with the best chance rolls ([where the game rolls them](HOW-THE-GAME-WORKS.md#where-the-game-rolls-thief-skills)) | Fixed |

### Items

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| Items that raise or lower an **ability score** | Changed the score wherever they were, the backpack too, so one carried did as much as one worn | Only while worn ([how](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#worn-items-the-gladiators-armour-and-psionic-blast)) | Not needed for the pack: the sequel counts only items worn (played: a WIS item in the pack gave nothing, worn it gave +2). But it left out a **weapon in a hand**, which Shattered Lands counts: fixed there too (played: a longsword of INT +3 in the right hand took INT 18 to 21, a dagger of CHA +1 in the left CHA 18 to 19) |
| The **gladiator's armour optimisation** (AC 1 better for each 5 gladiator levels) | Given with no armour on, where Dark Sun gives it to armour worn | Only with armour on (arms, legs, head or chest; not a shield, bracers or a robe) | Fixed (played: Gerakis with his armour in the pack got none) |
| **Alagorn's stories** of the Quicksilver Glove and the Helm of Contemplation | Told of what neither does: gauntlets that graft a weapon to the hand, and a shield of thought against all psionic attacks | The glove's name as the game has it and what it does (Detonate on every hit); the helm as Gaze Reflection ([Alagorn's stories](ITEMS.md#alagorns-stories)) | Shattered Lands' alone |
| The game's **Sling +1** | A blank icon (its picture is missing from the game's data) | The Sling's, with a glow | Shattered Lands' item: it crosses with [the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) mended |
| The game's **Great Axe +3** (the Army Commander's) | Its type had no material, as a ring's: its name showed none, and no sphere's cleric could wield it | Metal, as its icon's grey and teal head and its weight have it: "Metal Great Axe +3" | Shattered Lands' item: it crosses with [the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) mended |
| The game's **Quicksilver Glove** | Its type had no material, which the game read as wood: it fought at -3 to hit and -2 damage | Leather, as the Chameleon Gloves are: "Leather Quicksilver Glove", 1D6+2 | Shattered Lands' item: it crosses with [the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) mended |
| The game's **leather chest armour** | Weighed 75 lb, five times AD&D's whole suit of leather (no rule reads it, so nothing played differently) | 9.6 lb, as in Wake of the Ravager | Not needed: the sequel's weighs 9.6 lb |
| The **air cleric's daggers** | None: no dagger in the game listed the air cleric among those who may use it, though its sphere allows daggers | Every dagger lists it ([how](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#new-items)) | Fixed |

## Screens and memory

### Numbers and pointers on screen

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **View Character's DAM line** with a wooden, bone, stone or obsidian weapon | One or two more than the attack does: it left out the weaker material's damage (2 for wood, 1 for the others, on a weapon with no plus), which the inventory's line and the attack take off | The same as the inventory's and the attack's | Fixed |
| The **DAM lines** of a **hasted** or **slowed** character (the inventory screen, View Character) | The attacks a round as if neither: a fight's attack doubles them for Haste and halves them for Slow, but the lines never did, and the inventory's showed half an attack a round (Slow's) as one | Twice, or half, as the attack has them (`3x1D8+13` hasted, `0.5x1D8+6` slowed), as on the Loader's Characters tab | Fixed, by the sequel's own rule: Slowed or Impeded half, Hasted twice, Slowed first where both (played: a gythka's 1.5x line 3x Hasted, 0.5x Slowed) |
| **What a scroll says** on the inventory screen | YOU LEARN THE SPELL, YOU CAN NOT READ THE SCROLL and the rest were written to the line under the paper doll but never reached the screen | Shown there, until the pointer is on something else ([what a scroll says](FEATURES.md#what-a-scroll-says)) | Fixed, with the sequel's own message box (below) |
| An archer's **pointer** after a shot | Showed "can't shoot" once any shot of the round was made (one that killed its target, say), though the click still shot the shots left | Shows "can't" only once every shot of the round is made | Fixed (played: the bow still offered after a first arrow killed, with shots left) |
| A magic item's power on the **Effects screen** (Shadowseeker's Detect Invisibility) | Said "(15 CHARGES)": the game adds an item's power as it does a permanent effect, leaving a stray value in the charges byte, and showed charges unless the spell's own time was permanent | Charges show only for a spell that lasts a number of uses or a timed effect, as Armor's | Fixed, with the charges lines (played: Armor's "(14 CHARGES)", Inertial Barrier's stray 15 not shown) |
| A **click on a spell's icon** on the Effects screen | Ended the spell, as it ends a psionic power: a stray click lost a spell | Leaves a spell on; a psionic power still ends, as that is how a power is stopped ([spells on the Effects screen](FEATURES.md#spells-on-the-effects-screen)) | Fixed (played) |
| **CHOOSE A SPELL**'s icons with more than 15 spells on offer (the game's own 4th level has 16; with the new spells the 1st has 18) | The 16th to 18th went in a seventh column on the right while the matching one on the left stayed empty, so the grid sat right of centre | Six to a row, filled row by row and centred ([how](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#choose-a-spells-grid)) | Fixed (played: 17 icons in rows of six, centred) |
| The **EXP line** on View Character | The label lost its last letter, the space: "EXP:1234" | "EXP: 1234" (found by Shattered Lands Enhanced) | Fixed |
| The **six recent spells' panel** | A psionic power in it was greyed out, or not, by asking whether another number could be used: the power plus its icon's place in the pictures | Asks about the power itself (found by Shattered Lands Enhanced) | Not needed: the sequel asks about the power |
| A **talk menu of more than one page** | Paged on from where the last long menu's paging stopped, so its first page down could skip lines or not move | Each new menu pages from its top (found by Shattered Lands Enhanced; seen in Kurzak's talk) | Fixed: each page up or down starts from the menu's first line shown |

### Pictures and memory

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **Graphics disappearing in a busy area** (SSI's note 2712 for Wake of the Ravager, the same engine) | The game keeps 300 picture slots for walls, doors, figures and items lying about, and gives none back until the next area: once a visit had used 300 (items of many kinds dropped, bodies, spells, new monsters), a new picture got no slot and wasn't drawn: an item on the ground, a body, a figure, a doorway | Once all 300 are taken, a slot holding a picture nothing uses now (out of memory, named by no wall or thing on the map) is reused, its picture put where it fits in the store (a different limit from the picture store [the party's outfits](FEATURES.md#what-the-party-wears) fill) ([how](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-CONTENT.md#graphics-disappearing-in-a-busy-area)) | Fixed (played): SSI's note 2712 was written for this game |
| A party member **standing inside a person** on the map (seen beside Reyhan in Wake of the Ravager's Harbinger's Roost) | Someone standing where four squares meet marks only one of them as taken, so a member walking behind the leader could stop on another and be drawn half inside them; a member whose own square was taken walked up to the leader instead and stopped wherever its way ended, sometimes in the leader's figure | All the squares under such a person's feet count as taken while the party walks, so members stop beside them; a member with no square of its own takes the free one round the leader nearest to it. Nobody else is moved: people walking their rounds walk as before ([how](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-whole-party-in-view)) | Fixed (played: the Roost beside Reyhan) |
| A magic item's **glow in a shop** | Stood still: a shop runs its own loop, which never turned the colours that make it shine | Shines, as on the map and in the inventory | Fixed |
| **Cilla's figure** (the elf of the game's own party) | The half-elf woman's | The elf woman's ([elves and half-elves](FEATURES.md#elves-and-half-elves)) | Shattered Lands' alone: Cilla is its party's |

## People and quests

### Scripts that stuck, or ran twice

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| **The Trustee** in the slave pens | His rounds' two pauses took their corner from numbers other scripts in the pens change, so he could set off for a spot that doesn't exist and stay busy ("I'd love to talk more...") for good. And his key, picked in his talk by a thief with no room for it, fell at his feet: after each step of his rounds he went back for it ("There it is!") without picking it up, and stalled the same way | The pauses keep a corner of their own, and his busy line starts his rounds again, so one already stuck walks on once talked to; the key stays where it lies, for the party to pick up, and he says the busy line once and walks on; and a save made while he (or anyone on rounds of their own) walked no longer leaves him standing when loaded | Fixed (played: Tyr's pedestrians, one left standing with a walk set walking on) |
| **Kurzak's door** in the slave pens (the entryway to his stop) | It could stand open, both its leaves drawn open, while the map the walkers use still had its doorway shut: the party couldn't step in, and Legcrusher, sent to fetch them, stood still for good (a user's save) | Once its leaves have stood open over a shut doorway for 10 seconds of game time, out of a fight, the doorway opens on that map too; in that save Legcrusher walked through at once | Shattered Lands' alone |
| **Alagorn's** clothes when the party carries none | He said "no magic clothes", then "Ah, magic clothes", and showed an empty menu: the script's two nested tests for clothes disagreed | The two tests are kept: he says one thing, and the menu matches | Shattered Lands' alone |
| **Kurzak** calling for **Legcrusher** once the party has killed him (he sends him when they're slow to come to a fight) | Kurzak went on calling for him, greeting the party as if he'd brought them, and speaking of him as still about (Dinos too) | He notices: "Legcrusher? Where has that lump got to? Gladiators! Get up here yourselves!", "I sent Legcrusher after you, and he never came back. You wouldn't know anything about that, would you?", "That was Legcrusher, the monster trainer. He's gone missing."; Dinos says Kurzak will come down himself | Shattered Lands' alone |
| **Legcrusher** sent for a party that is at the fountain (its room, or the passage before it) | He gave his warning to bring them to the arena as if they were in their cells | He sees the gladiators out of their cells and yells for the guards, the fountain's roar drowns him (as it masks a guard's yell there), and he attacks alone: no alarm, no guards ([the scene](PEOPLE.md#legcrusher-at-the-fountain), spoilers); elsewhere he says what the game has him say | Shattered Lands' alone |
| **Darkhold**'s scripts | Story events left some creatures' triggers pointing at an empty script: the wyvern scene's creature and two in the queen's chamber lost their look text, and the portcullis guard no longer fought back when attacked | Each keeps its own | Shattered Lands' alone |
| The **Lava Rifts** ranger | His sight trigger, set again, pointed at the hermit's script: endless hermit talk, and a second Iron Necklace | He keeps his own | Shattered Lands' alone |
| **Linara** in Gedron | Once the extract was delivered, her talk ended with no menu, so Jasmine's spellbook could never come up | Her talk goes on to her menu | Shattered Lands' alone |
| The slave pens' **sewer grate** | The search for a weapon in hand stopped at once, so "hack the lock off" was never offered; and a hack that worked left the grate shut; one that failed said the weapon broke, and kept it; an attack on the grate always broke its lock | Offered to a member with a melee weapon in either hand (not a bow, sling, chatkcha or shield), and the weapon named is the one used (the game named the next item carried). A hack works half the time, always with Bloodwrath, and opens the grate, saying "his" or "her" as picking the lock does (one that fails breaks a weapon that can break in a fight, a plain wooden, bone, stone or obsidian one, which is lost; a metal or magic one "rings off the grate, unharmed"). An attack breaks the lock on a Strength roll, as ripping the grate open does, or "fails to damage the lock" | Shattered Lands' alone |
| **Pehtucl's ambush** at the slave pens' fountain | Besides the five guards he calls, every other Arena Guard and Guard in the pens (up to ten) was sent after the party from wherever it stood, and a guard attacked in the passage before the fountain, where the party stands as he turns on them, raised the alarm (every guard in the pens hunting), though the fight was meant to be fought there unheard ("the roar of the fountain masks his voice") | Only Pehtucl and the five guards he calls hunt the party; the fountain masks a yell in that passage too, as in the fountain's room | Shattered Lands' alone |
| **Kurzak at the slave pens' main door**, once Mirlon has his gem | Whatever the party said at the door, even "Take me to the Arena! I want a fight!", Kurzak came, said "Come on then, don't stand around" and led them off to the left door on the way to Pehtucl: his script asked whether Mirlon had the gem, not what the party had said | Only "Let me in! Mirlon sent me." opens the way to Pehtucl; asking for a fight takes the party to the arena, and the Mirlon deal stands for another knock | Shattered Lands' alone |
| The **Rebel Mindhome** in Undermountain | Once the party had killed the four spiders, every talk to the Mindhome's leader gave the thanks and its 5000 XP again | The 5000 XP comes once | Shattered Lands' alone |
| The **messenger in region 9** (the men who burst from the sand, after the elves leave) | Came only if the party left the region and came back after the elves had gone, so a party that stayed never met him | He comes once the elves have left | Shattered Lands' alone |
| The **Draj serf** led to region 10 | One left more than 14 squares behind stayed in region 38 without his orders, and talking to him again ran the whole deal and gave a second obelisk gem | He comes along however far behind | Shattered Lands' alone |
| The elven slavers' **leader**, asked "Who are you?" | Of the four replies, "Sorry to bother you. Goodbye." alone went straight to "Guards! Take these strangers to the slave pen!" and the question whether the party consents; the others carry on to the templar's accusation | Goodbye carries on as the others do (the templar's accusation, then the question whose replies can still lead to the arrest) | Shattered Lands' alone |

### Who is talking: class, race and sex

| Bug | The game | With the Loader | In Wake of the Ravager |
|---|---|---|---|
| A **ranger tracking** at the Wagon Train's bodies | The check looked for the ranger's flag where the character's record isn't, so found no ranger; it tested a ranger's level as a bit of its class; and the d20 had to beat the score, not come under it: "You cannot interpret the tracks surrounding the body" | A ranger reads the tracks on a d20 under its score (WIS, more at higher ranger levels), for XP | Shattered Lands' alone |
| A **multi-class preserver or psionicist** talking about the haystack | The talk tested the class as the whole class word, so only a single-class one could answer "Being a powerful magician, I scried it" or "I can read your very thoughts" | Any preserver or psionicist | Shattered Lands' alone |
| **Dagolar's slime book**, in his laboratory | "Magical training" to read it took a psionicist, a preserver, a fighter or an air cleric, not an earth, fire or water cleric or a druid | A cleric, druid, preserver or psionicist (any one of the character's classes); a fighter has no magical training | Shattered Lands' alone |
| The cave guide's "Why don't you go bother someone **your own size**" | Asked "not a dwarf, or not a halfling?", true of everyone, so a dwarf or halfling heard it too | A dwarf or halfling is told to bother "someone else" | Shattered Lands' alone |
| Lines that depend on the **race or sex** of the one talking to someone | Read from the wrong record, so they always took the party's active member for a man of no race: a halfling was never greeted as a fellow halfling ("Oh, it is a relief to see a fellow halfling") nor named by race in the insult that follows, a woman was told "only a mad man would think of fighting Draj" and of "his purse", a thri-kreen never heard the bell the mastyrial hears near Demothi's camp, nor was told "your help" rather than "the help of any humanoid" | Each reads the active member's own race or sex | The sequel's own such lines mended: [its bugs](#the-sequels-own-bugs) |
| **Typos** in the text | 32 misspellings in the talk and the story's text ("tommorrow", "curiousity", "destory", "existance", "the sorceror-king's power, he layed", "the high warrrens", "Veilled", "Freindly" and the like) | Spelled right; the dialects, cries and the first letters printed apart left as written | The sequel's own typos mended: [its bugs](#the-sequels-own-bugs) |

## Rules it got wrong

Most of the mod's [rule changes](FEATURES.md#rule-changes) put right a rule the game gets wrong: they
are listed with the rule changes, as [rules the game got wrong](FEATURES.md#rules-the-game-got-wrong),
each with its word on Wake of the Ravager. Each is always on, with no switch.

## In Wake of the Ravager

Started from the Loader (**Play Wake of the Ravager**), the sequel runs a patched copy of its
program with the fixes below. Its own story and scripts aren't Shattered Lands', so the fixes under
[People and quests](#people-and-quests), Alagorn's stories, Cilla's figure and the game's own items
(Sling +1, Great Axe +3, Quicksilver Glove) are Shattered Lands' alone; those items come across mended
when [the party is taken to the sequel](RAVAGER.md#taking-the-party-to-wake-of-the-ravager). How the port is
built, fix by fix: [the port
plan](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/wake-of-the-ravager-port-plan.md).

### Shattered Lands' fixes in the sequel

Each table above has a column, **In Wake of the Ravager**, for the Loader's copy of the sequel.
**Fixed**: it has the fix; "played" that the fix was seen at work in a game of the sequel, and "not yet
seen on screen" or "not met in play yet" that it is in, read against Shattered Lands' code, but no game
has reached the case. **Not needed**: the sequel hasn't the bug. **Shattered Lands' alone**: a script,
person or item the sequel hasn't. No fix is left to port.

### The sequel's own bugs

Bugs of Wake of the Ravager that Shattered Lands hasn't, or that the port found first. The last column
says how each stands in Shattered Lands. **Not needed**: Shattered Lands hasn't the bug. **The sequel's
alone**: a script, person, creature or item Shattered Lands hasn't. A link: the same bug, mended there too.

| Bug | The game | With the Loader | In Shattered Lands |
|---|---|---|---|
| A new character's **hit points** | The creation screen rolled the hit dice, but the most hit points weren't worked out again: a new 7th-level fighter had 7/7 | The most hit points are the dice rolled plus CON's bonus a level, as Shattered Lands works them out | Not needed: it works them out at creation |
| A new character's **weapon hand** | The starting gear put a fighter's +1 long sword (and a cleric's, druid's, preserver's or psionicist's weapon) in the left hand, which swings once a round whatever the weapon specs, and a fighter's shield in the right | The weapon in the weapon hand and the shield in the left | Not needed: a new character's weapon starts in the weapon hand |
| **Terrannus's hands** (the sequel's own party) | He started with his Shield +1 in the right hand and his Longsword +1 in the left, so he swung once a round whatever his specs | Swapped as a new game starts and once at each load, so a game under way is mended too (played: two long sword swings a round in the ambush) | The sequel's alone |
| The **opening party's spell slots** (the sequel's own party) | Some were spent as the game began, with nothing cast: the opening data holds fewer than a rest gives | Every slot is there as a new game starts: the Loader fills them when it fits the party to the rules ([the sequel's own party](RAVAGER.md#the-sequels-own-party)) | Not needed: its own party starts with every slot |
| The **message box** (a scroll's YOU LEARN THE SPELL, a shop's I COULDN'T SELL THAT) | Never on screen: drawn and gone at once | Shown as briefly as Shattered Lands' box (about a twentieth of a second), with no pause at each NO PATH FROM HERE or ONLY ACTIVE CHAR CAN CAST; the options' MESSAGE DELAY starts at its lowest and adds reading time above it; a click or a key closes it at once ([the sequel's messages](RAVAGER.md#the-mod-in-the-sequel)) | Not needed: its box is drawn (what a scroll says had a bug of its own: [above](#numbers-and-pointers-on-screen)) |
| A **worn item's spell** | Never ended when the item came off: the test whether the item has a spell compared unsigned, so the spell's removal was skipped for every item | Ends as the item comes off, as in Shattered Lands | Not needed: it ends as the item comes off |
| **Saving throws** past the table | Held at the table's last row: a warrior at 11/11/11/13/11 from 10th level, and no save better than 8 | The Player's Handbook's saves by class group and level ([the level cap](RAVAGER.md#the-mod-in-the-sequel)) | The same bug, mended: [saves that stop improving](#saving-throws) |
| Twelve of the sequel's **magic items' icons** (Dragonsbane, the Toothed Club, the Chatchka +1, the Gloves +3, three magic armours, the Boots, the Amulet, the Ioun Stone, the Necklace and the Rod) | Never shone, as its other magic items do | Shine as the others ([magic items' icons](FEATURES.md#magic-items-icons)) | The sequel's alone |
| **The inn's room** in Tyr | Never rested: Reyhan's ring's script deleted the ring on the last paid night before the rest could run, so a night paid gave no rest | The night rests; the spent ring goes at the next look | The sequel's alone |
| **Ptar's key** (Humbleton) | Picking the sleeping giant's pocket could be done again and again: a key to Magnolia's chains and 2,000 XP each time, and he still had the key when killed or asked for it | Once: after it his pockets are empty, his body has no second key, and he says he can't find it | The sequel's alone |
| **Ore vouchers** (the mines' cashiers) | Past 327 vouchers the sum went negative, so cashing them in took money away (460 vouchers: a total of -19,536 and -7,818 paid) | A sale takes 327 vouchers at most, its sums right; the rest stay for the next sale | The sequel's alone |
| **DEBUG messages** on screen | "DEBUG : got to here!", "DEBUG: sur_main" and two more of the developers' messages printed in play | Not printed | The sequel's alone |
| Ptar's **"warrior"** and **"I let Magnolia go!"**, a camp **peon's look**, a **"magician"** in the forest | A druid or cleric was called a warrior and a fighter wasn't; the taunt missed one of the two ways she is freed; one peon had no look text; an air cleric or a druid was told "we could use another sword-arm" | As meant ([the report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-script-bugs-2026-11-28.md)) | The sequel's alone |
| Lines that depend on the **race or sex** of the one talking | Read straight off the combat record, which has neither, in 17 places: a thri-kreen was never called a "bug" or told of its mandibles, a woman never "lass", "girl" or "woman", the halfling's "you're a halfling, too" and the races' insults never fitted | Each reads the character's own race or sex, as the rest of the sequel's talk does (as Shattered Lands' same fix) | The same bug in its own lines, mended: [above](#who-is-talking-class-race-and-sex) |
| **Typos** in the text | 75 misspellings ("acquaintence", "recieve", "thier", "a headress clorored tourquoise", "Youa re", "reknowned for for", "definately", "mind flayes", "Veilled" and the like) | Spelled right, as Shattered Lands' (the dialects and the yuan-ti's hisses left as written) | Its own 32 mended: [above](#who-is-talking-class-race-and-sex) |
| **Resist Fire, Resist Cold, Protection from Fire** and **from Lightning**, **Fire Shield** | Never lessened a spell of fire or cold alone: the damage routine's test whether the target is guarded from every kind the spell does was the wrong way round, so a Fireball or a Cone of Cold did full damage and only a spell of two kinds was halved | Halved, as in Shattered Lands (a saved Fireball's 11 is 5 under Protection from Fire) | Not needed: they halve a spell there |
| **Detonate** at a level up | Never offered to a psionicist gaining a power: the list's routine skipped the first power (Shattered Lands lists it) | Listed with the other Kinetics powers | Not needed: it is listed there |
| The **ranger's warning** of the forest ambush | Never given: the tracking roll's result was stored in one flag and read from another | Given when the roll succeeds | The sequel's alone |
| **Xarax's potions** (the alchemist) | The potion of Free Action was paid for and never handed over (an object no file has); a second order was mixed up with the first; his brewing time was shared with the earth temple's count | The potion is handed over; each order kept apart; his own clock ([the report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-walkthrough-bugs-2026-11-28.md)) | The sequel's alone |
| **Kell's crystal sword** and **Elovan's drake-claw gloves** (the earth temple) | Each craft counted its 24 hours in a number the mines' scripts use for where the mine cart and the lift stand: a ride in the mines while a craft was under way made it ready early or late, and each hour of a craft moved the cart or the lift to another station than the one it stood at ([the report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/script-bugs-round-two-2026-11-29.md)) | Each craft has a clock of its own; the cart and the lift keep theirs | The sequel's alone |
| **The volcano's countdown**, the escape after it and **the earth temple's hours** | Counted in passes of the scripts, not game time: faster or slower with the computer's speed, standing still in the Look pointer and the menus, and so short at the GOG speed that players called the hardest one impossible | On the game clock, as Shattered Lands' timers: 4 h to 2 h for the core by difficulty, 90 to 45 min for the escape, crafts of 4 hours, Romila's wait 15 minutes ([the timers](RAVAGER.md#the-mod-in-the-sequel)) | Not needed: its timers are on the game clock |
| **The bags in the Sorrows** (Under Tyr) | Three bags lying about were the maze's "bag of money", an item called "Bag" worth nothing, neither coins nor a container ([the report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/script-bugs-round-two-2026-11-29.md)) | They are coin bags, as the region's others are | The sequel's alone |
| **The Sorrows' chests** | Disarming a trap rolled pick pockets, not find/remove traps; and a chest opens only for someone of strength 15 or more, but a weaker character read only "The lid remains firmly shut", so a thief who had just disarmed one couldn't open it and wasn't told why ([the report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/script-bugs-round-two-2026-11-29.md)) | The disarm rolls find/remove traps, as Shattered Lands' does; the lid's line says it takes someone stronger | The sequel's alone |
| **Bloodletter** (the Sorrows' sword) | No curse, though the clue book gives it one: its record has no power for it | Cursed as the clue book has it: its wielder's AC is 4 worse while it is in a hand, no worse than 10 ([magic weapons in the sequel](ITEMS.md#magic-weapons-in-the-sequel)) | The sequel's alone |
| The **crystal rod** | Had no picture: in a body's or the party's slots it looked like an empty cell | The sequel's rod picture | The sequel's alone |
| **Four magic items with no picture** (the Net +1, the Metal Dagger +1 and +2, Darts +1) | No picture in the game's data, as the crystal rod: each looked like an empty cell (Helmine carries two of the nets, Magnolia the Metal Dagger +2) | Each has a picture: the daggers Shattered Lands' metal dagger, shining fire and violet as the sequel's stone Dagger +1 and +2 do, the darts the sequel's own darts, their points and flights green, and the net a rope mesh drawn for the mod, its knots violet ([magic weapons in the sequel](ITEMS.md#magic-weapons-in-the-sequel)) | The sequel's alone |
| **Weapons that cast a spell** (Life Stealer, the Beast Club, the Staff of Paralysis, the Javelin of Lightning, Magma Blade...) | Each hit spent a charge, and the weapon vanished with its last: the use routine's spending ran for a hit's spell too | A hit's spell is free, as in Shattered Lands: the weapon keeps its charges and stays (the charges count for USE alone, and the item box shows none on a weapon) | Not needed: a hit's spell spends no charge there |
| **Sunstroke** | Held its target for good: the burn ended with the spell, but the target stayed Paralyzed; one that saved got Heat Exhaustion (-2 to saves) for good | As in Shattered Lands: Paralyzed and burning 1d4 a round for 2 rounds a level, nothing on a save | Not needed: its Sunstroke is the mod's own spell ([6th-level priest spells](FEATURES.md#6th-level-priest-spells)) |
| **Water of Life** | Healed as Heal does | The target's wounds pass to the caster, who keeps at least 5 hit points, as Shattered Lands' Water of Life (with the manual's spells) | Not needed: its Water of Life is the mod's own spell |
| **Spells of several shots** cast again | U (C, I) before the last shot started the spell again with fresh shots and never spent the slot: Hold Person over and over for one slot ([the report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-walkthrough-bugs-2026-11-28.md)) | The earlier cast is spent as the new one starts (played with a control) | Not needed: it crosses the cast spell's icons out (its own bug with such spells: [above](#effects-that-did-the-wrong-thing)) |
| The **intellect devourers** | Unharmed by any weapon, or by one under +3 (classes shared with the Obsidian Golem and a Scout), and spells as anyone | As the Monstrous Manual: only a +3 weapon or better harms one, for 1 point a hit; a spell does 1 point a die; Death Spell slays one a time in four, Power Word Kill always; Protection from Evil keeps one from touching its wearer. Known by name, so a game saved where they stand gets the rules too (played on the ambush's Draxans renamed as devourers) | The sequel's alone |
| **Items' weights** | 71 of its 102 item types weighed nothing, though the program still reads weight as Shattered Lands' does: two heavy weapons could be held together, nothing said HEAVY, a great axe could backstab, and pockets ignored weight | Each weighs what it does in Shattered Lands, and those rules work again ([the mod in the sequel](RAVAGER.md#the-mod-in-the-sequel)) | Not needed: its items have their weights (but the leather chest armour's: [above](#items)) |
| **Weapons' class lists** | 19 of the sequel's plain weapon types let other classes use them than Shattered Lands' same weapon does: the polearm no fighter or ranger (no Myrmidon could wield its own weapon spec), the obsidian axe a gladiator alone, the gythka and the stone dagger no air cleric, the staff sling a water cleric but no preserver | Each that of Shattered Lands' weapon of the same kind and material | Not needed: the lists are its own |
| The **Double Spear** | Given a range of 2 squares, which the game takes as a shot: once a round, DEX to hit and no STR damage | A range of 1, as Shattered Lands' double spear: it swings beside its foe at the warrior's rate | The sequel's alone (the double spear the mod adds to Shattered Lands has a range of 1) |
| The **club, bow and sling** | Of no material, so an earth or water priest (who may wield only some materials) was refused them | Shattered Lands' wood and leather | Not needed: wood and leather there |
| **Characters brought from Shattered Lands** (SSI's own transfer, the item pairs in `ITEMS.BIN`) | 20 of Shattered Lands' weapons crossed as another material or kind (a bone Long Sword the sequel's obsidian one, the Great Axe +3 obsidian, the Polearm +1 a double spear, Terror Blade a stone dagger, Bloodwrath a metal sword), and Dragonsbane, metal in Shattered Lands, was the sequel's obsidian sword; Draketooth and Dag's Dagger lost their STR +3 and CHA +1; the Helm of Might and the Belt of Might became a plain Helm +1 and a leather chest piece | Each weapon keeps its material and kind, and the sequel's Dragonsbane is metal; Draketooth and Dag's Dagger keep their scores, the Helm of Might comes as the sequel's Helm +1 of STR +1 and the Belt of Might as its Belt of STR 24 ([taking the party across](RAVAGER.md#taking-the-party-to-wake-of-the-ravager)) | The sequel's alone: its transfer |
| **Quiet speech** | The game menu's SOUND EFFECT VOLUME starts at half, which the emulated Sound Blaster plays 16 dB (GOG's DOSBox) to 24 dB (DOSBox-X) under the recording, while the CD music plays at full: the narration was hard to hear under the music | Starts at full, the speech as loud as the music in both emulators; a volume set in the menu stays | Not the same bug: its music is MIDI. Its effects start a notch up in DOSBox-X alone, as loud there as in GOG's DOSBox |
