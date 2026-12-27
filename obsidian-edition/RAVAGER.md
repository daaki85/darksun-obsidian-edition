# Wake of the Ravager

Wake of the Ravager (Wake) is the second game, and a harder one from its first fight on. New characters start it at level 7, so finish Shattered Lands first if you can. Play it with [its own four](#the-sequels-own-party), with a party you make, or with [your party from Shattered Lands](#taking-the-party-to-wake-of-the-ravager). [Your first evening](FIRST-EVENING.md#if-you-start-with-wake-of-the-ravager) shows how to win that first fight.

**Back up Wake's folder before the first start.** The mod changes Wake's save files, and after that the game can't read them without the Loader. You can [change them back](#your-sequel-saves-are-converted).

## Starting the sequel

Install [both games](README.md#requirements), then press **Play Wake of the Ravager** in the Loader. If it asks for a game, choose the folder with that game's `DSUN.EXE` in it.

On Windows you can also double-click `Play Wake of the Ravager (no Loader window).bat`. If the game doesn't start that way, the reason is in `play.log`.

### Your sequel saves are converted

A saved character in Wake has no room for the mod's weapon training. So the Loader makes that room at every start, in the list of characters (`CHARSAVE.GFF`), in `DARKRUN.GFF`, in `DARKSAVE.GFF` and in every save, the quick saves too. **From then on play Wake only from the Loader.** On its own, the game shows the mod's items as money bags and can stop in the middle of a fight.

The Loader copies each file before it changes it. The copy has `.42H` at the end of its name, and the next one replaces it, so keep a backup of your own too.

**To play Wake without the Loader again**, put your backup back or have the Loader change the files back. Do that before you delete the Loader. When the files change back, your characters lose their weapon training. Open a command prompt in the Loader's folder and type this, with the path of Wake's folder in place of FOLDER:

- Windows: `py -3-64 -m dsloader.ravager narrow "FOLDER"`
- Linux: `python3 -m dsloader.ravager narrow "FOLDER"`

This copies each file first as well, with `.48H` at the end. The next start from the Loader changes them again.

## Taking the party to Wake of the Ravager

1. In the Loader, open **Options**, then **Wake of the Ravager**, and press **Take the party to Wake of the Ravager...**.
2. Choose the Shattered Lands save with your party in it. You see files here, not the names you gave. The number is the line in the save window: `SAVQ` files are the QUICK page, `SAVE` files are page 1, and `SAVB`, `SAVC` and `SAVD` files are pages 2 to 4. If you aren't sure, take the newest. The save itself isn't changed.
3. The Loader asks before it goes on. If Wake already has characters with the same names, the question lists them: **Yes** replaces them with this party, **No** keeps them and adds the party beside them, and **Cancel** stops.
4. Wait up to half a minute. Then a window lists what came across.
5. Start Wake from the Loader and choose **CREATE CHARACTERS**. Right-click an empty place, choose **ADD**, click a name and press the **ADD** button. Do this for all four. Then close the window with the arch at its lower right, and press **START GAME**.

**Playing on Dark Sun Recompiled?** Its own menu has the same button: **Obsidian Loader**, under **Transfer a party**. The **SSI transfer** beside it is for a party that never played with the mod. It turns the mod's items into money bags.

Wake's list has room for twelve characters of yours beside its own four. If too few places are free, nothing is changed: delete some characters in Wake, then try again. The Loader also keeps the list as it was, as `CHARSAVE.GFF.BAK`, then `.BAK-2` and so on.

### What comes with you

- **Your characters**, with their spells, powers, [kits](KITS.md#in-wake-of-the-ravager) and [weapon training](WEAPON-SPECS.md#in-wake-of-the-ravager). Three to twelve months pass between the games, so some of them may be [a year older](CHARACTERS.md#ages). The dead stay dead.
- **Experience**, up to Shattered Lands' limit: 749,999 points for one class, 374,999 in each of two or 249,999 in each of three. A human who changed class brings that limit less what the old class's levels cost. The list at the end tells you what stayed behind.
- **Money.** Each of you carries an equal share of the party's coins. Add all four before you press START GAME: whoever joins after the first day brings nothing. Your coins replace the 5,000 that a new game starts with.
- **Gear.** Weapons, armour and magic items keep their powers. A scroll becomes Wake's scroll or spellbook of the same spell. Quest items, and scrolls of spells that Wake hasn't got, become keepsakes, which you can only carry and sell. You can still read letters: right-click one and press **USE**. Only weapons made by a spell stay behind. [What becomes of each item](ITEMS-RAVAGER.md#shattered-lands-items-in-the-sequel) (spoilers).
- **Your story.** Wake's own people don't speak of what you did in Shattered Lands. Maps that players make for Wake can.

**Don't delete `RAVITEMS.GFF`.** It holds the items that the Loader made for Wake, and it lies beside Wake's saves. Without it your party would lose them. If it's missing, the Loader names the characters and saves that need it. [Updating from 2.21.7 or older?](README.md#updating) Copy it from the old Loader's `dos` folder.

**Did your party cross before 3.0.0?** Their letters can be read now. For their money, their story and items that a map maker changed, take them across again and start a new game. If a dead member shows as **Animated** there, load the game once. That makes them Dead, and then Raise Dead works.

## The sequel's own party

Press **START GAME** with no characters made and you get these four. The mod gives each of them weapon training and, with **Kits** on, something of a kit.

| Character | Weapon specialization | With kits |
|---|---|---|
| **Gerakis**, half-giant gladiator | the long sword, the gythka and the trikal | **Wild Fighting**, as in Shattered Lands |
| **Thy'rokh**, thri-kreen fighter and fire druid | the gythka (mastery at once: he is a 6th-level fighter) | a **Grove Warden's AC**: 1 better for every 3 druid levels |
| **Terrannus**, human earth cleric | the long sword, his kit's chosen weapon spec | a **Crusader** (a warrior's THAC0, expertise with the long sword, a warrior's extra attacks), at the kit's full cost: one fewer spell slot at each spell level |
| **Ar'Anda**, elf preserver, psionicist and thief | | the **Elven Shadow-walker's** hiding (never halved in daylight), and she **casts in light armour** (leather, or of no material), though a multiclass preserver |

The **Effects** screen lists what each of them has. Ar'Anda holds **Shadowseeker**, a short sword +1 that lets her see invisible enemies. With **New items** off she has a long sword +1 instead. Don't put that one down: she can't take it up again.

## Saves in the sequel

Saving and loading work [as in Shattered Lands](PLAYING-WITH-THE-MOD.md#saving-and-loading), quick saves and autosaves too. Two things differ:

- **F5** is the quick save. In the original game it turned the sound effects on and off. That switch is in the game menu now.
- The Loader keeps [copies of your saves under their names](LOADER.md#named-saves) in a folder of Wake's own, **Named saves (Wake of the Ravager)**. If you put one back while Wake is running, start the game again to see it.

![Wake of the Ravager's load window opened with F9 on the QUICK page (its button greyed): two quick saves named by the date and time, Quick - 15 Octavus, 08:04 and 08:06, the newest chosen, and the PAGE 1 to PAGE 4 and QUICK buttons under LOAD and EXIT](docs/ravager-save-pages.png)

## The mod in the sequel

Most of the mod works the same way in both games, [the keys](PLAYER-GUIDE.md#the-games-keys) too. A few things are different in Wake:

- **Notices** such as NO PATH FROM HERE are gone in a blink. To have more time to read them, raise **MESSAGE DELAY** in the game's options. A click or a key closes a notice at once.
- **Taking a move back.** After your last step Wake opens the **END MOVE** box. Press **Escape** to close it, then **F10** to go back to where you started.
- **Quests.** The Journal knows 43 of Wake's deeds. Most of them appear only when you have done them.
- **Names.** Many people in Wake share a face, so the Loader's Journal may show the wrong name. Put it right with **Name speaker...**.
- **Music** comes from the game's CD, so choosing a music device, MT-32 or GUS changes nothing.

<<<<<<< HEAD
- **[Kits](KITS.md#in-wake-of-the-ravager)** come across with each character (with its spells and
  starting age), and every kit works there whole. A new character takes one from KITS on the creation
  panel, and a human with no kit is asked for one right after DUAL. The Spellarcher's spell arrows need
  Shattered Lands found too, for their pictures.
- **[Weapon specs](WEAPON-SPECS.md#in-wake-of-the-ravager)** come across, in all twenty-two: the sequel's
  Twohand Sword and Crystal sword count as two-handed swords. A new warrior's starting weapon becomes a
  +1 weapon of its first pick's kind.
- **[Preservers' first spells](FEATURES.md#preservers-first-spells) and [psionic powers at
  creation](FEATURES.md#psionic-powers-at-creation)** are picked in the sequel too, in place of its own
  grants (a new 7th-level preserver's ten spells, some at random, and a psionicist's fixed eighteen powers).
  With the Loader, **DONE** opens **CHOOSE A SPELL** for as many as the game would have given, level by
  level, then **PICK A PSIONIC POWER**, then any weapon specs, one window at a time. **EXIT** leaves the rest to the game, and **EDIT** keeps the powers
  of a member whose classes and disciplines stay. A human who becomes a preserver by **DUAL** picks its first four
  spells the same way, a Scholar one more.
- **[A level cap by XP](FEATURES.md#level-cap-by-xp)** of its own in the sequel: **5,625,000 XP**, shared between a
  character's classes as Shattered Lands' 749,999 is, in place of the game's stop at 15th, with levels on to
  30th by AD&D's tables and THAC0, thief skills, spell slots and saving throws with them: [the higher
  levels](CHARACTERS.md#in-wake-of-the-ravager), class by class.

**Rules**

- **[Hiding in shadows](FEATURES.md#hiding-in-shadows-to-backstab)**: Tyr's streets, the forest, the Jann's
  desert, the Silt Sea Islands, the Clouds and Limbo count as the open sky. A cloak, boots and a belt help as in
  Shattered Lands, and two of the sequel's own items do more: its Boots (movement +6) add 20 to moving
  silently, where other boots add 10, and its Gloves +3, held in a hand, add 10 to climbing walls.
- **Spells as the sequel's own manual describes them**, where its records slipped: Lower Resistance lasts 1 turn
  + 1 round a level (not 1 round + 1 a level); Sand Spray blinds 1d6 rounds and deals 1d10, a save stopping both;
  the priests' Confusion lasts rounds, not turns, and allows a save at -2 as the wizards'; Sandstorm no longer
  gives its targets protection from lightning, nor +5 on their save; Heat Exhaustion allows no save, and is -2 to hit and to saves for 1 turn a level; Thorns of
  Binding lasts 1 turn + 1 turn a level; Sunray blinds 1d3 rounds, and Symbol of Persuasion lasts 2d10 turns (the
  manual's 1 to 20). Ironskin stops a blow a caster level, and Bestow Curse works [as in Shattered
  Lands](MAGIC.md#the-spells-and-powers-it-changes) (its record gave 1 turn a level).
  What is left, and why: [the report](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-spells-against-the-manual.md).
- **Items weigh what they do in Shattered Lands** (most weighed nothing: [the sequel's own
  bugs](GAME-BUGS.md#the-sequels-own-bugs)), so the sequel's own rules of [weight and
  carrying](HOW-THE-GAME-WORKS.md#weight-and-carrying) work again: two heavy weapons (over 3 lb each: metal
  long swords, maces, axes) can't be held together, the item box says HEAVY, a backstab needs a weapon of
  4 lb or less (no great axe, polearm or two-handed sword), and picking pockets goes by weight. The few
  weapons SSI made oddly light weigh as Shattered Lands' copies of them do (the two-handed sword 15 lb,
  the lotulis 10). As in Shattered Lands, no load is too heavy and nothing slows a loaded character.
- **The story's timers run on the game clock**, as every timer in Shattered Lands does (the clock the mod's
  ages and the combat log's `16 Fortuary, 14:20` read): the sequel by itself counted the volcano's countdown, the escape
  after it and the earth temple's hours another way, so they ran faster or slower with the computer's speed and
  stood still in the Look pointer and the menus. With more time too: the volcano's core 4 hours, 3, 2½ or 2 by
  difficulty, the escape 90, 75, 60 or 45 minutes, half an hour left on the way back through the temple; the
  countdown still flashes red at each quarter, and resting at the temple's fire ring still sets off the eruption.
  Leaving the erupting temple by its tapestry loses it for good, so the tapestry asks first.
  The temple's crafts take a sixth of the time: Kell's crystal sword and Elovan's gloves 4 hours of game time (a day
  before), Zydeko's scrolls and Xarax's potions 8 to 36 hours; and Romila waits 15 minutes for the party where she waited 6. Aravinda's and the Cup of Life's times
  were on the game clock already and are as they were.
- **[Old writing](FEATURES.md#reading-old-writing) a thief can read** (spoilers). The Pay Schedule: INT 17 or more
  read it at once before. Now a thief rolls read languages first, and anyone it fails, or who isn't a thief, rolls INT
  at each look: a d20 no higher than INT less 16 (5% at INT 17, 10% at 18, 20% at 20, 30% at 22; none below 17). It
  shows its pages and sets nothing the story checks. Zydeko's scroll shelf: a thief who reads the old records, once a
  game, earns 500 XP and finds a Stone Skin scroll among them.
- **The mod's items** work as they did, by the sequel's own rules where those differ: Focus Heat burns for
  2d6+6. The Tome of Understanding and the Manual of Quickness in Action work the other way round from Shattered Lands: they are read **only
  in a fight**, on their reader's turn (right-click the book in the pack, then click its icon). Outside a fight the icon
  does nothing.

**Screens, keys and the mouse**

- **[Squares in reach](FEATURES.md#squares-in-reach), [F10](FEATURES.md#f10-takes-a-whole-move-back) and
  [Alt](FEATURES.md#showing-what-can-be-used-alt)**: after the last step the sequel opens its own **END MOVE**
  menu (GUARD, WAIT, END TURN), and F10 does nothing while it is up: Escape closes it, and F10 then puts the
  member back where the turn began, with the move to walk again (`F10: Lex's move taken back (can walk
  again)`). Without the Loader the sequel gives the points back but not the walk, so a click goes nowhere.
- **[The pointer in scenes, and where it starts](FEATURES.md#the-pointer-in-scenes-and-where-it-starts)**:
  the arrow is on screen in the sequel's films and in the narrated opening after START GAME, and a click
  skips them (the sequel by itself skips its intro only with Shift held about a second, and its opening not
  at all). A click ends a voice in the sequel's spoken scenes too: the game keeps the next text box back until
  the voice is over, about two and a half minutes for one of them. The pointer starts in the middle, keeps its place between screens and moves as far up and down
  as across, as in Shattered Lands. The arrow is Shattered Lands' (the sequel has none of its own for
  scenes), taken from your Shattered Lands folder each start.
- **The sequel's messages are seen**: its message box (a scroll's [YOU LEARN THE
  SPELL](FEATURES.md#what-a-scroll-says) and the rest, a shop's I COULDN'T SELL THAT) was never on screen, drawn
  and gone at once; now it shows as briefly as Shattered Lands' does (about a twentieth of a second; it held
  the game five seconds before), and a click or a key closes it, as in Shattered Lands. The options' **MESSAGE
  DELAY** slider starts at its lowest, that brief flash, and each step up keeps notices longer (up to eight
  seconds more), for a player who wants time to read them (NO PATH FROM HERE or NO LINE
  OF SIGHT need not hold up a fight), and with it [a wizard's INT](FEATURES.md#preservers-int)'s YOU FAIL TO LEARN THE SPELL and TOO MANY
  SPELLS OF THAT LEVEL.

**The Loader's window**

- **The Loader's Journal tab follows the sequel**: every conversation with the replies
  offered and the one chosen (`You chose: Who are you?`), each speaker named from its face from
  the first line, as in Shattered Lands (`Matthias Morthen`; a face several people share is told apart
  by what is said, or shows a role or the two it stands for; or name it with **Name speaker...**, kept apart
  from Shattered Lands' faces), and each message box in the journal and in the dice log (`Message: YOU ALREADY KNOW THIS
  SPELL`). The journal follows the sequel's saves as Shattered Lands' does: its place is kept in the
  save, so a game loaded shows its own journal. The Journal tab's **Quests** list the sequel's own: 43 deeds read from its
  scripts (the Elder Brain, Helmine in the drakes' nest, Fayina's debt, the halflings of the tunnels and the
  rest), each listed once the game has marked it or its reward's message
  is in the journal. As in Shattered Lands, most show only once finished: six can appear while still in
  progress, and the rest are finds and fights no one asks for. The **Freeze report** works for the sequel too.
=======
[The levels](CHARACTERS.md#in-wake-of-the-ravager) go up to 30, and [the spells](MAGIC.md#wake-of-the-ravager) to the tenth. The Grey Isles, the City of Draj and the mod's other new stories are in Shattered Lands only.
>>>>>>> origin/claude/second-patch

### Every feature in the sequel

[Features and changes](FEATURES.md) marks every feature that works in both games. In Wake these follow rules of their own:

<<<<<<< HEAD
| Feature | In the sequel | What differs |
|---|---|---|
| [The combat log in the game](FEATURES.md#the-combat-log-in-the-game) | yes | its panel is darker, from the sequel's own colours, and each kind of line takes the nearest of them that reads at 5:1 or better and stays apart from the other kinds (the sequel has few of the Loader's colours) |
| [What hurts a monster (the Look box)](FEATURES.md#what-hurts-a-monster-the-look-box) | yes | — (a monster's whole description in the dialogue window, as here) |
| [Names over figures](FEATURES.md#names-over-figures) | yes | the arrows left show for a bow (the sequel's slings take no stones) |
| [The chance to hit before the swing](FEATURES.md#the-chance-to-hit-before-the-swing) | yes | — |
| [Squares in reach](FEATURES.md#squares-in-reach) | yes | — |
| [F10 takes a whole move back](FEATURES.md#f10-takes-a-whole-move-back) | yes | after the last step, close the sequel's own END MOVE menu first ([above](#the-mod-in-the-sequel)) |
| [Showing what can be used: Alt](FEATURES.md#showing-what-can-be-used-alt) | yes | — |
| [Rules the game got wrong](FEATURES.md#rules-the-game-got-wrong) | yes | each as its entry says; the spell save is the sequel's own rule already |
| [Class restrictions](FEATURES.md#class-restrictions) | yes | — |
| [Multiclass hit points](FEATURES.md#multiclass-hit-points) | yes | — |
| [Hit dice: the better of two](FEATURES.md#hit-dice-the-better-of-two) | yes, the same switch | — |
| [Scores and hit points as rolled](FEATURES.md#scores-and-hit-points-as-rolled) | yes | — |
| [AD&D's class tables](FEATURES.md#adds-class-tables) | yes | on to the sequel's higher levels ([the tables](CHARACTERS.md#in-wake-of-the-ravager)); past 20th, Dragon Kings' slots for a preserver's 10th spell level and a cleric's 8th to 10th, and illusions for a thief ([spell slots](MAGIC.md#spell-slots)) |
| [CON as in AD&D](FEATURES.md#con-as-in-add) | yes | a save the dice log names no spell for gives a dwarf's or halfling's bonus against paralysis/poison/death and rods/staves/wands ([dwarves' and halflings' saves](GAME-BUGS.md#saving-throws)) |
| [Ages and magical aging](FEATURES.md#ages-and-magical-aging) | yes | the party ages between the games ([taking it across](#taking-the-party-to-wake-of-the-ravager)); Restore Youth too; the hair greys on the map and in a fight |
| [Dual-classing as the manual has it](FEATURES.md#dual-classing-as-the-manual-has-it) | yes | — |
| [Level cap by XP](FEATURES.md#level-cap-by-xp) | a cap of its own | 5,625,000 XP, levels on to 30th ([above](#the-mod-in-the-sequel)) |
| [Two weapons](FEATURES.md#two-weapons) | yes | a ranger is let off the penalties only in light armour (leather, or of no material), as in Shattered Lands; the sequel by itself let a ranger off in any armour |
| [Half-giants' two-handed weapons](FEATURES.md#half-giants-two-handed-weapons) | yes, the same switch | — |
| [Elves' weapons](FEATURES.md#elves-weapons) | yes | Bloodletter counts as a long sword |
| [Weapon traits](FEATURES.md#weapon-traits) | yes | each trait below |
| [Cahulaks](FEATURES.md#cahulaks) | yes | sparing the same: the half-giants, the large (and the Enlarged), the shapeless (the sequel's elementals, dust devil and Mordenkainen's Sword too) and Shattered Lands' by name ([its creatures](CREATURES.md#wake-of-the-ravager)) |
| [Gythka](FEATURES.md#gythka) | yes | on the sequel's gythka too |
| [Lotulis and double spear](FEATURES.md#lotulis-and-double-spear) | yes | on the sequel's own; its Double Spear's range is 1, as Shattered Lands' double spear's, so it swings beside its foe at the warrior's rate ([its bug](GAME-BUGS.md#the-sequels-own-bugs)) |
| [Trikal](FEATURES.md#trikal) | yes | on the sequel's own trikal, reaching two squares |
| [Staff sling stinkpots](FEATURES.md#staff-sling-stinkpots) | yes | — |
| [Polearm reach](FEATURES.md#polearm-reach) | yes | — |
| [Creature size](FEATURES.md#creature-size) | yes | by the sequel's own table of sizes ([its creatures](CREATURES.md#wake-of-the-ravager)); the item box shows both dice there too |
| [Held targets](FEATURES.md#held-targets) | yes | — |
| [Attacks of opportunity](FEATURES.md#attacks-of-opportunity) | yes | — |
| [Rings and cloaks of protection](FEATURES.md#rings-and-cloaks-of-protection) | yes | the sequel's Ring +3 and Cloak +2 too ([the mod's gear](#the-mods-gear-in-the-sequel)) |
| [Helms give AC 1](FEATURES.md#helms-give-ac-1) | yes, the same switch | — |
| [Items saving against acid](FEATURES.md#items-saving-against-acid) | yes | — |
| [Wyverns in flight](FEATURES.md#wyverns-in-flight) | no | the sequel has no wyverns to meet |
| [Rangers' casting level](FEATURES.md#rangers-casting-level) | yes | — |
| [Preservers' INT](FEATURES.md#preservers-int) | yes | — |
| [Spells saved against with the spell save](FEATURES.md#spells-saved-against-with-the-spell-save) | yes | the sequel's own rule already |
| [Fire, cold and electricity](FEATURES.md#fire-cold-and-electricity-dex-instead-of-a-doubled-d20) | yes | — |
| [Enlarge](FEATURES.md#enlarge-multiplies-the-weapons-dice-only) | yes | — |
| [Spells and psionics as the manual describes them](FEATURES.md#spells-and-psionics-as-the-manual-describes-them) | yes | for the spells and powers the two games share, and Turn Undead; the monsters' powers are Shattered Lands' monsters'; the sequel's own spells as its own manual has them ([above](#the-mod-in-the-sequel)) |
| [Spells roll to hit](FEATURES.md#spells-roll-to-hit) | yes | — |
| [The enemies' strongest spells](FEATURES.md#the-enemies-strongest-spells) | yes, the same switch | the wizards of level 14, the templars of level 15 and the Lord Warrior get theirs, six spells in all |
| [Travel time and waiting](FEATURES.md#travel-time-and-waiting) | yes | 2 hours between Tyr and the forest, 2 days with the caravan; an inn's paid room gives its night's rest with no question |
| [Travel by the world map](FEATURES.md#travel-by-the-world-map) | yes | the volcano and the giants' isles are reached by the Veiled Alliance's tapestries alone |
| [Resting as in AD&D](FEATURES.md#resting-as-in-add) | yes | a night in a room paid for at an inn is the same rest; there is no camping anywhere else |
| [Weapon specialization](FEATURES.md#weapon-specialization) | yes | [In Wake of the Ravager](WEAPON-SPECS.md#in-wake-of-the-ravager) |
| [Kits](FEATURES.md#kits) | every kit | [In Wake of the Ravager](KITS.md#in-wake-of-the-ravager) |
| [STORE and RECALL](FEATURES.md#store-and-recall-on-the-creation-screen) | yes | — |
| [Fuller starting gear](FEATURES.md#fuller-starting-gear) | yes | fitted to the class and kit from the sequel's own items |
| [The game's own party](FEATURES.md#the-games-own-party) | the sequel's own four | [the sequel's own party](#the-sequels-own-party) |
| [New wizard spells](FEATURES.md#new-wizard-spells) | yes | the *New spells* box counts from the sequel's next start (Shattered Lands' at once); with spellbooks at Notaku's ([the mod's gear](#the-mods-gear-in-the-sequel)) |
| [Nine high-level wizard spells](FEATURES.md#nine-high-level-wizard-spells-wake-of-the-ravager) | the sequel's alone | Shattered Lands' wizards stop below 8th level |
| [6th-level priest spells](FEATURES.md#6th-level-priest-spells) | yes, with the switch | the sequel's own spells sorted as Shattered Lands' (Blade Barrier for air, Sunstroke for fire alone, Wall of Thorns for earth), the mod's Whirlwind and Restore Youth added, and Water of Life passing the wounds to the caster; a Healer cleric casts Heal and Restore Youth as the sphere of the cosmos's. Sunstroke as in Shattered Lands: paralysed 2 rounds a level unless the target saves, burning 1d4 a round, nothing on a save (the sequel's held its target for good, and gave one that saved Heat Exhaustion for good) |
| [Celgor](FEATURES.md#celgor), [Semyon](FEATURES.md#semyon), [the cooked vulture](FEATURES.md#the-cooked-vulture), [the champions' bout](FEATURES.md#the-champions-bout), [new creatures in the arena](FEATURES.md#new-creatures-in-the-arena), [uses for leftover items](FEATURES.md#uses-for-leftover-items) | no | Shattered Lands' story only (a Shadowseeker made +2 stays +2) |
| [Defilers' scrolls](FEATURES.md#defilers-scrolls) | yes, with the switch | its defilers are the Lord Warrior, El, Fermin, the Pyramid's Defilers, the Yuan-ti, Solurnis and Raenika; the scroll is the sequel's kind that teaches, a Spellbook (right-clicked, its spell icon teaches it), of any of its wizard spells (and the new ones with the new spells on), 3,000 a spell level |
| [New items](FEATURES.md#new-items) | partly | the mod's weapons, lights, Bone Helm, Warden's Plate and Chitinward, a ring, a cloak and a robe in its shops and on its people; Bracers of Defense AC 8 in two shops, and the sequel's own bracers are the AC 9 (its plain pair), AC 4 (its +1) and AC 2 (its +3) pairs ([the mod's gear](#the-mods-gear-in-the-sequel)); the rest come with a party taken across |
| [The engine](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x) | yes | the same engine |
| [Game speed](FEATURES.md#game-speed) | yes | the speeds and steady pace |
| [Day and night](FEATURES.md#day-and-night) | mostly | the tint, the carried and world lights and the night's rules; not the hunters after dark or Arant's sleeping camp, which change scripts only Shattered Lands has; feyrs stalk Tyr's streets at night, in the sequel alone; elves dance, gamble and trade in Shadow Square by night, as in Shattered Lands' Elven Caravan; its own bands carry the lights (Draxans, mercenaries, Tyrian soldiers, warriors, guards and the Pyramid's defilers); the sequel has no roofless map open to the sun, as the slave pens are |
| [The Merchants' Calendar](FEATURES.md#the-merchants-calendar) | yes | a year later: Wind's Reverence; the birthdays the same |
| [Festivals](FEATURES.md#festivals) | partly | the festival days, the dice log's line and the shops' 10% off; a shop, the Harbinger's Roost and Zhur's Tavern in Tyr greet the party; no arena and no prizes ([festivals](PLAYING-WITH-THE-MOD.md#festivals)) |
| [Make your own area](FEATURES.md#make-your-own-area) | yes | — (the editor opens either game's maps) |
| [The Grey Isles](FEATURES.md#the-grey-isles) | no | Shattered Lands only; its items come with a party that has them |
| [The City of Draj](FEATURES.md#the-city-of-draj) | no | Shattered Lands only; its items come with a party that has them |
| [Picture and music](FEATURES.md#picture-and-music) | the picture | the music device isn't needed: the sequel's music is its CD's audio |
| [Dark Sun Recompiled](FEATURES.md#dark-sun-recompiled) | Wide view, Smooth scrolling, Map zoom at the start, the map edge, Show FPS and Full log | the MT-32 ROMs and GUS patches change nothing (its music is the CD's); the map edge's rate is the sequel's alone |
| [Shattered Lands' screens and icons in the sequel](FEATURES.md#shattered-lands-screens-and-icons-in-the-sequel) | the sequel's alone | [Shattered Lands' look](#shattered-lands-look-in-the-sequel) |
| [More saves](FEATURES.md#more-saves), [quick save, quick load and autosave](FEATURES.md#quick-save-quick-load-and-autosave), [saves under their names](FEATURES.md#saves-under-their-names) | yes | in the sequel's own save window, the named saves in a folder of their own ([saves in the sequel](#saves-in-the-sequel)) |
| [The ADD list shows the character](FEATURES.md#the-add-list-shows-the-character) | yes | — |
| [More characters](FEATURES.md#more-characters) | not needed | the sequel's own roster holds 40 |
| [The leader's CHA at shops](FEATURES.md#the-leaders-cha-at-shops) | yes | a shopkeeper's own discount (Tasarla's for the Veiled Alliance) comes on top |
| [Buying back magical items](FEATURES.md#buying-back-magical-items) | yes | — |
| [Shapeshift](FEATURES.md#shapeshift) | yes | a fire drake too, from 17th level |
| [Improved thieving](FEATURES.md#improved-thieving) | yes | each part below |
| [Thief skills from AD&D's table](FEATURES.md#thief-skills-from-adds-table) | yes | the table goes on to 17th ([the guide](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets)) |
| [Hiding in shadows to backstab](FEATURES.md#hiding-in-shadows-to-backstab) | yes, the gear too | its own places under the open sky, and its own Boots and Gloves +3 do more ([above](#the-mod-in-the-sequel)); Merzol's haystack is Shattered Lands' alone |
| [Picking pockets](FEATURES.md#picking-pockets) | yes | a cleric/thief keeps Turn Undead alone on the USE screen (no purse beside it), a right click on the purse shows no description, and there are no weapons worth XP to lift |
| [Reading old writing](FEATURES.md#reading-old-writing) | yes | its own two places ([above](#the-mod-in-the-sequel)) |
| [Elves and half-elves](FEATURES.md#elves-and-half-elves) | the sequel's own figures | redrawn in Shattered Lands' style ([below](#shattered-lands-look-in-the-sequel)) |
| [What the party wears](FEATURES.md#what-the-party-wears) | yes | [dressed as in Shattered Lands](#shattered-lands-look-in-the-sequel) |
| [The people's weapons](FEATURES.md#the-peoples-weapons) | yes | on the sequel's figures as the mod redraws them ([the sequel's figures redrawn](#the-sequels-figures-redrawn)) |
| [Shadows](FEATURES.md#shadows), [dust](FEATURES.md#dust), [see-through figures](FEATURES.md#see-through-figures) | yes | — |
| [The sequel redrawn](FEATURES.md#the-sequel-redrawn) | the sequel's own | [the sequel's figures redrawn](#the-sequels-figures-redrawn) |
| [Choosing an enemy](FEATURES.md#choosing-an-enemy-tab-enter-and-the-rings) | yes | without the Loader, Tab does nothing in a fight |
| [Scrolling the map](FEATURES.md#scrolling-the-map) | yes, started from the Loader | the sequel by itself scrolls only at the screen's edge |
| [The view in fights](FEATURES.md#the-view-in-fights) | yes | — |
| [Looking round in the enemies' turns](FEATURES.md#looking-round-in-the-enemies-turns) | yes | — |
| [The pointer in scenes](FEATURES.md#the-pointer-in-scenes-and-where-it-starts) | yes, started from the Loader | in its films, the narrated opening after START GAME and the spoken scenes, which a click ends ([above](#the-mod-in-the-sequel)) |
| [The whole party in view](FEATURES.md#the-whole-party-in-view) | yes | — |
| [Spells on the Effects screen](FEATURES.md#spells-on-the-effects-screen) | yes | — |
| [THAC0, saves and thief skills](FEATURES.md#thac0-saves-and-thief-skills) | yes | — |
| [The creation screen](FEATURES.md#the-creation-screen) | yes | — |
| [Spell slots on the USE screen](FEATURES.md#spell-slots-on-the-use-screen) | yes | — |
| [Charges in item boxes](FEATURES.md#charges-in-item-boxes) | yes | — |
| [The Effects screen](FEATURES.md#the-effects-screen) | yes | the charges are in the effect's own name (ARMOR (14 CHARGES)) |
| [What a scroll says](FEATURES.md#what-a-scroll-says) | yes | in the game's message box, which now stays on screen ([above](#the-mod-in-the-sequel)) |
| [No manual check](FEATURES.md#no-manual-check) | yes | the sequel's own check is gone too |
| [Preservers' first spells](FEATURES.md#preservers-first-spells), [psionic powers at creation](FEATURES.md#psionic-powers-at-creation) | yes | in place of the sequel's own grants ([above](#the-mod-in-the-sequel)) |
| [Psionic defence modes](FEATURES.md#psionic-defence-modes) | yes | — |
| [The game menu](FEATURES.md#the-game-menu) | yes | — |
| [Looting a body: T and Shift+T](FEATURES.md#looting-a-body-t-and-shiftt) | yes | a body's window opens with the eye (right-click twice); without the Loader T is the game's key and leaves the window open |
| [Selling plain gear: S](FEATURES.md#selling-plain-gear-s) | yes | with the sequel's own sell box (TAKE IT, LEAVE IT), the shop kept open; without the Loader S is the game's key |
| [M, U and I](FEATURES.md#m-u-and-i-open-a-screen-close-it-again) | yes | M is the sequel's own overhead map; O does nothing on the map there too |
| [Magic items' icons](FEATURES.md#magic-items-icons) | yes, in its shops too | an item both games have glows in the same colour in each (Shattered Lands'), what the party brings across too ([Shattered Lands' look](#shattered-lands-look-in-the-sequel)) |
| [Spells on the ground](FEATURES.md#spells-on-the-ground) | partly | the sequel's own pictures for its own spells, and Whirlwind's funnel |
| [The game's bugs, fixed](FEATURES.md#the-games-bugs-fixed) | most | [in Wake of the Ravager](GAME-BUGS.md#in-wake-of-the-ravager) |
=======
- **Hiding.** Tyr's streets, the forest, the Jann's desert, the Silt Sea Islands, the Clouds and Limbo count as the open sky. [Ranger Boots](ITEMS-RAVAGER.md#other-worn-items-in-the-sequel) help you to move silently and the [Drakeclaw Glove](ITEMS-RAVAGER.md#shields-and-gloves-in-the-sequel) to climb.
- **Picking pockets.** A cleric who is also a thief can't do it in Wake: the USE screen has room only for Turn Undead.
- **Two books.** Read the Tome of Understanding and the Manual of Quickness in Action **during a fight**, on their reader's turn. Right-click the book in the pack, then click its icon.
- **Spells.** Lower Resistance lasts ten rounds and one more for each level. Heat Exhaustion lasts ten rounds for each level. An item that casts Focus Heat deals 2d6+6 damage.
- **Scrolls that teach** are spellbooks here. [Any defiler can drop one](FEATURES.md#defilers-scrolls).

## Places and deadlines

**Story spoilers.** The rest of this page names people, places and events in Wake.

### Travelling and shopping

- For the forest, take the road to Humbleton, which is two hours from Tyr. For the Jann Oasis, ask the caravan master at Tyr's main gate. The caravan takes two days, and two more to come back.
- After dark, feyrs hunt in the streets of Tyr. In Shadow Square elves trade and gamble until morning.
- You can rest at a fire ring, or in a room that you have paid for [at an inn](MAGIC.md#resting).
- Shops take 10% off on festival days. A shopkeeper's own discount, such as Tasarla's for friends of the Veiled Alliance, is added to the one for your leader's Charisma.

### The volcano

**Resting at the temple's fire ring sets off the eruption**, so do your resting before you go there. If you leave by the tapestry during the eruption, you can never come back to the temple. [How to get there](PLAYING-WITH-THE-MOD.md#travel-by-the-world-map).

You have two deadlines, by the game's own clock, and both depend on the [difficulty](PLAYER-GUIDE.md#difficulty).

| | Easy | Balanced | Hard | Hideous |
|---|---|---|---|---|
| In the core | 4 hours | 3 hours | 2½ hours | 2 hours |
| The escape | 90 minutes | 75 minutes | 60 minutes | 45 minutes |

The screen flashes red after each quarter of the time. Every second left at the end earns 4 experience points. On the way back through the temple you have half an hour more.

### Other deadlines and encounters

- Kell needs four hours for the crystal sword, and Elovan four hours for the gloves. Zydeko's scrolls and Xarax's potions take 8 to 36 hours.
- Romila waits for you for 15 minutes once the Lord Warrior's men have fallen.
- The Pay Schedule is in old writing. A thief may be able to read it. Anyone else needs an Intelligence of 17 or more and some luck, but can look again as often as they like. The story doesn't depend on it.
- A thief who reads the old records on Zydeko's scroll shelf earns 500 experience points and a scroll of Stone Skin.
- [The strongest spells](FEATURES.md#the-enemies-strongest-spells) come from wizards of level 14, templars of level 15 and the Lord Warrior.
- The defilers who may drop a spellbook are the Lord Warrior, El, Fermin, the Pyramid's defilers, the yuan-ti, Solurnis and Raenika.
>>>>>>> origin/claude/second-patch

## Shattered Lands' look in the sequel

Wake's people, monsters and furniture are redrawn in the style of Shattered Lands, and your party wears the same [class outfits](OUTFITS.md#in-wake-of-the-ravager). [The list of monsters](CREATURES.md#monsters-in-wake-of-the-ravager) marks the redrawn ones. The colours are still Wake's own, so a picture from Shattered Lands can look a little different here.

The menus and icons are Shattered Lands' too. For Wake's own, clear **Shattered Lands' screens and icons in Wake of the Ravager** in Options and start the game again.

## The mod's gear in the sequel

[Wake's items](ITEMS-RAVAGER.md#wake-of-the-ravagers-items) lists everything and where it is. The mod adds weapons of kinds that Wake hardly had, and armour, rings and robes. Nineteen of Wake's own items and seven psionic bracelets were in the game's files but nobody had them. Now somebody does.

**Start a new game to find it all.** In an older save the shops get the new stock once, but people and chests keep what they had.

This table has the places of the weapons that the item list groups together:

| Weapon | +1 | +2 | +3 |
|---|---|---|---|
| Short sword | metal: Notaku's stall in Tyr | obsidian: a Draxan in Tyr | metal: a body in the Crypt |
| Pick | metal: the Receptionist in the mines | stone: the crate in the Underdark's kitchen | metal: Keign on the Silt Sea Islands |
| Great axe | metal: a Draxan in Tyr | bone: a Draxan in the Pyramid | obsidian: a Miner |
| Cahulaks | bone: a Draxan who fights with them | obsidian: the Runner in the yuan-ti tunnels | bone: Tantris in El's temple |
| Polearm | metal: a Draxan in Tyr who fights with one | bone: a Draxan on the volcano's third level | bone: the dead team from Urik in the Crypt |

- **Plain weapons.** Tyr's Weaponer sells them all but the picks. The Receptionist and two other stalls have those. The Armorers sell the Bone Helm.
- **[New spells](FEATURES.md#new-wizard-spells).** Notaku in Tyr sells a spellbook for each of the six, on the second and third pages of his list. Cat's Grace costs 6,000 ceramic pieces and the others 3,000 each. Three of Wake's wizards carry one too. In an older save Notaku has room for only four.
- **Bracers of Defense.** An Armorer and a Salesperson in Tyr sell a pair of [AC 8](ITEMS.md#bracers-of-defense) for 6,000.
- **Warden's Plate** is the best metal armour in Wake but for Promere's, and it doesn't slow you down. The Templar who breaks the bridge in the volcano's core wears its chest piece, and looks like a Draxan. [The item list](ITEMS-RAVAGER.md#body-armour-in-the-sequel) has the places of the other three.
- **Kalaobuta**, in the templars' meeting room, leaves her things on the floor if you win her over with a charm: a spellbook of Pebble to Boulder, the Toothed Club +2, a Bracelet of Life Drain and her note.
