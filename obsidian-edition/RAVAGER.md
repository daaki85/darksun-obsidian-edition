# Wake of the Ravager

*Part of Obsidian Edition's documentation, from the [README](README.md) and
[Features and rules](FEATURES.md#wake-of-the-ravager).*

Dark Sun: Wake of the Ravager, the sequel (GOG sells it with Shattered Lands), starts from **the Loader**
(the program that starts either game with the mod) with most of the mod, and a Shattered Lands party can go on into it. This page is what the mod does
there: how to start it, how the party comes across, and the mod's rules, screens and keys in the
sequel, and [how it looks](#shattered-lands-look-in-the-sequel), with [its figures redrawn](#the-sequels-figures-redrawn). Which kits work there: [In Wake of the Ravager](KITS.md#in-wake-of-the-ravager). Which of
the game's bugs are mended there: [the game's bugs](GAME-BUGS.md#in-wake-of-the-ravager). The levels
past Shattered Lands': [Characters](CHARACTERS.md#in-wake-of-the-ravager). Its creatures, their sizes and redrawn
figures: [Creatures](CREATURES.md#wake-of-the-ravager). Its dice log: [the dice log](DICE-LOG.md#in-wake-of-the-ravager).

## Starting the sequel

**Always play the sequel from the Loader**: once it has converted your saves, the sequel started by itself
can't read them ([below](#your-sequel-saves-are-converted)).

**Play Wake of the Ravager**, beside **Play Shattered Lands** at the top of the window, starts it
from its folder in the same engine as Shattered Lands ([the
engine](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x)), with the mod's fixes and rules ported to it
(below) and the dice log of its fights. When the Loader hasn't found it, the button asks for its folder. The mod
needs Shattered Lands installed too, and asks for that the same way ([requirements](README.md#requirements)). **It converts the sequel's
roster and saves first** ([below](#your-sequel-saves-are-converted)). `Play Wake of the Ravager (no Loader window).bat` starts it with
the in-game additions and no Loader window, as `Play Shattered Lands (no Loader window).bat` does Shattered Lands (a
problem said in a message box and written to `play.log`).

### Your sequel saves are converted

**Each start from the Loader converts the sequel's roster and saves**, in the sequel's own folder:
`CHARSAVE.GFF` (the roster), `DARKRUN.GFF`, `DARKSAVE.GFF`, the saves `SAVEnn.SAV`, `SAVBnn.SAV`,
`SAVCnn.SAV` and `SAVDnn.SAV` (`01` to `10`) and the quick saves and autosaves `SAVQnn.SAV`, each made to
hold the Loader's longer character sheet. A copy you named otherwise (`SAVE01-backup.SAV`) is left
alone, and so are Shattered Lands' files.

Before it converts a file, the Loader copies it as it was, as `NAME.42H` (`CHARSAVE.GFF.42H`). A file
already converted is skipped. If you play the sequel without the Loader, the game writes its files
again in its own form; the next start from the Loader converts them again and **replaces the `.42H`
copy with the newer one**. So a `.42H` copy holds only the file as it was before its latest
conversion: keep a backup of your own if you want an older one. ([Taking the party
across](#taking-the-party-to-wake-of-the-ravager) changes the roster too, and keeps it first as
`CHARSAVE.GFF.BAK`, then `.BAK-2` and on.)

Once converted, the files are the Loader's, so play them from the Loader. **The sequel started by
itself can't read them**: it shows the Loader's items as money bags, and can stop in a fight on the
turn of a member with a kit.

**To play the sequel without the Loader again**, convert the roster and saves back. Do it before you
delete the Loader, since converting back needs it. Converting back **drops the characters' weapon
specs**, and copies each file first as `NAME.48H`. Open a command prompt in the Loader's folder and
type this, with FOLDER the path to the sequel's game folder:

    py -3-64 -m dsloader.ravager narrow "FOLDER"

On Linux: `python3 -m dsloader.ravager narrow FOLDER`. The roster and the saves are then the game's
again. The next start from the Loader converts them once more.

Or put back a `.42H` copy by hand: rename it without `.42H`, and you have the file as it was before
its latest conversion.

## Taking the party to Wake of the Ravager

The Options tab's **Take the party to Wake of the Ravager...** button puts the party of a Shattered
Lands save into the sequel's roster, for a game that goes on with the same characters.

1. Choose the save. The save itself is not changed.
2. The Loader asks whether to go on. If the roster already has characters of the same names, it lists
   them: **Yes** replaces them with this party, **No** keeps them and puts the party in free places,
   and **Cancel** stops.
3. A window lists what came across.
4. Start Wake of the Ravager from the Loader and **ADD** the party on its CREATE CHARACTERS screen.

On Dark Sun Recompiled, the picker has two buttons under **Transfer a party**. For a party played
with the Obsidian Edition, choose **Obsidian Loader**: it is the Loader's transfer described here,
and keeps the mod's items. **SSI transfer** runs SSI's own
program (CHARTRAN), which is for a party from the original game: it knows only that game's items and
turns the mod's into money bags.

- **XP comes across up to Shattered Lands' cap of 749,999.** A character of one class brings up to
  749,999 XP; one of two classes up to 374,999 for each, and one of three up to 249,999 for each. A
  human who changed class brings up to the cap less the XP that the old classes' levels needed. XP
  banked past the cap in an older save stays behind, and the report after the transfer shows it
  (`XP 749,999 (Shattered Lands' cap: 2,000,000 in the save)`).
- **Carried equipment and items come across, except weapons a spell made.** What the sequel has, it gets as the sequel's own item (as SSI's
  CHARTRAN does); the rest, which CHARTRAN turns into money bags, the Loader makes for the sequel,
  with its picture and name from your own Shattered Lands files: the mod's weapons, armour and magic
  items (worn as the sequel's own armour, shields, rings, necklaces and boots are), and the game's quest items as keepsakes (carried and sold, no use in the sequel's story).
  The Grey Isles' new items come across under their own names: Grey's Scale's chest and helm as the sequel's
  metal armour of their AC, the silt runners' Javelin and Short Sword as a javelin and a bone short sword, Last Word with its curse, the Judge's Collar as a necklace, and the
  Isles' quest items as keepsakes. Draj's come across too, with their powers: Moonlight (stronger at night in the sequel as well, and
  as good a light), Stoneheart, the Smoking Mirror, the Maca, Moonscale's three pieces, the Jaguar Helm, the Braxat Shield, the Cloak of Arachnida, the
  Cloak of Protection +2, Kalkin's Necklace, Chimali's Ring of Protection +2, the Wyrm Silk Robe and Ular's Collar; the Golem's Heart is a keepsake there. A name keeps up to about 18 letters, what the sequel's item box has room for.
  **Nothing becomes another thing**: SSI's pairs made the Light of Dawn, a ring, a wizard's Rod, Dagolar's Wand a thrown
  Chatchka and a Lime of Dispel Magic a Fruit of Cure Critical Wounds, and left Blackmace or the Serpent Ring no name of
  their own; with the Loader each crosses as itself ([the list](ITEMS-RAVAGER.md#shattered-lands-items-in-the-sequel)).
  **Letters can be read there**: the messengers' scrolls and the Count's unsent letter have the USE button in their box, and
  their words are Shattered Lands' own. **Dark Flame, the Searing Blade, the Chatkcha +1 and the Light of Dawn** give the same
  [light](ITEMS.md#carried-lights) there. **An item a map maker changed** (a stock sword with a name, a bonus or a spell of its
  own) crosses as it was changed, not as the plain one.
  Scrolls come across as the sequel's scroll of that spell (a wizard learns a spellbook's spell from its
  box outside a fight); a spell the sequel lacks makes a keepsake.
  Weapons a spell made (Shillelagh, Flame Blade, Spiritual Hammer) stay behind. The sequel's own
  weapons the mod brought into Shattered Lands (the two-handed sword, lotulis, double spear, trikal
  and javelin, and their magic ones of the same material) go back as the sequel's own weapon of that
  kind (the darts, wooden, as the mod's own: the sequel's are stone or of no material), and a spec in one of them stays that spec, for the sequel's own weapons of it ([In Wake of
  the Ravager](WEAPON-SPECS.md#in-wake-of-the-ravager)). **Every weapon keeps its kind and its
  material**: the metal great sword, lotulis and javelin, the obsidian lotulis and the bone great sword
  (a fire cleric's Obsidian Lotulis +1, a water cleric's Bone Great Sword +1) are their own types there,
  with Shattered Lands' damage, weight and who may wield them; and where SSI's own swap gave one of
  Shattered Lands' weapons another material or kind (a bone Long Sword the sequel's obsidian one, the
  Great Axe +3 an obsidian axe, the Polearm +1 a double spear, Terror Blade a stone dagger, Bloodwrath a
  metal sword) the Loader makes it in its own material and kind instead. The sequel had no bone long
  sword: the Loader adds Shattered Lands' to it. Dragonsbane is metal in both games (SSI made the sequel's
  obsidian), so Shattered Lands' Dragonsbane crosses as the sequel's own, and there is one of it.
  **Items that raise a score keep it**: Draketooth (STR +3) and Dag's Dagger (CHA +1) while wielded, the Helm
  of Might (STR +1) as the sequel's Helm +1 of STR +1 and the Belt of Might (STR at least 24) as its Belt (SSI's
  pairs made them a plain Helm +1 and a leather chest piece), and a score or movement on any weapon in a hand
  counts, as in Shattered Lands (the sequel counted worn items only; [the sequel's own
  powers](ITEMS-RAVAGER.md#wake-of-the-ravagers-items)).
  A weapon's item box shows its damage against a large foe too, as Shattered Lands' does
  (`1D8+4/1D12+4`; [creature size](FEATURES.md#creature-size)). Its club and bow are wood and its sling leather, as in
  Shattered Lands (SSI made them of no material), so an earth or water cleric, druid or ranger may use
  them there too. The items the Loader makes are kept in its `dos` folder as `RAVITEMS.GFF`, and beside the
  sequel's saves, where a new version of the Loader finds them. From 2.21.7 or older, copy the file across when you
  [update the mod](README.md#updating), or a party taken across loses them. Where the file is missing, the Loader names the
  characters and saves with such items when it starts the game, and the next party transfer asks before it goes on.
- **The party's ceramic pieces come across.** Each member carries an equal share of the party's money (the
  first member the odd pieces), and the share goes into the party's money once the new game has started with
  that member in the party (on the game's first day: a member added later brings nothing), in place of the 5,000 a new game starts with (1,810 in a Shattered Lands save is
  1,810 in the sequel). A member left out of the party leaves its share behind; a party with no one taken
  across keeps the 5,000. The dice log sets the money (`Lex brings 454 ceramic pieces from Shattered Lands
  (the party's money: 1,810)`), so start the sequel from the Loader. Each new game started with the party gets the
  money again, as it gets the party's items again. Loading a save never pays a second time, and nor does
  dropping a member and adding them back. A member given a new name with **EDIT NAME** keeps the share. A game saved before this came in gets no money when loaded.
- **The story comes across.** The transfer keeps what the party did in Shattered Lands, and a new game started with that party
  remembers the main turns of it: the last battle, the letters stopped, who lived and who died in Draj and on the Grey Isles.
  The sequel's own people don't speak of it. Maps made for the sequel with the [area editor](AREA-EDITOR.md#what-the-party-brings-into-wake)
  can. The dice log tells it on the first day (`Lex brings the story so far from Shattered Lands`), so start
  the sequel from the Loader. With members from several saves, the first one with a story tells it.
- **A party taken across before 3.0.0**: its letters can be read once the game is loaded with the Loader. Its changed items and
  its story were not kept then: take the party across again from its Shattered Lands save, for a new game.
- **Time passes between the games**: 3 to 12 months, rolled once. Each member ages a year with a
  chance of the months in twelve, with the [age rule](FEATURES.md#ages-and-magical-aging)'s usual effects.
- **The dead stay dead.** A dead member comes across dead, and the report says so.
  In a party taken across earlier, a dead member may stand as "Animated": no turn in a fight, left behind as the
  others walk, and Raise Dead refused. Loading that game makes them Dead, so Raise Dead works.
- **The roster**: the sequel's own is kept first as `CHARSAVE.GFF.BAK`, and before each later
  transfer as `.BAK-2` and on; none is written over. If the roster
  already has a character of a member's name, the Loader names it and asks: **Yes**
  replaces it (the same character, taken across before), **No** keeps it and puts the whole party in
  free places. The four characters that come with the sequel are never replaced. There is room for the four and twelve
  of yours. With too few places free, the Loader tells you and changes nothing: delete characters in the
  sequel first. A transfer that fails changes nothing in the roster, so it can be tried again.

## The sequel's own party

The sequel's own four (a new game started with no party made) are fitted to the mod as [Shattered Lands' own
party](FEATURES.md#the-games-own-party) is. The Loader does so once, when
it finds them with no weapon specs and no kit (a game saved before, too), and notes it in the dice log:

| Character | Weapon specialization | With kits |
|---|---|---|
| **Gerakis**, half-giant gladiator | the long sword, the gythka and the trikal | **Wild Fighting**, as in Shattered Lands |
| **Thy'rokh**, thri-kreen fighter and fire druid | the gythka (mastery at once: he is a 6th-level fighter) | a **Grove Warden's AC**: 1 better for every 3 druid levels |
| **Terrannus**, human earth cleric | the long sword, his kit's chosen weapon spec | a **Crusader** (a warrior's THAC0, expertise with the long sword, a warrior's extra attacks), at the kit's full cost: one fewer spell slot at each spell level |
| **Ar'Anda**, elf preserver, psionicist and thief | | the **Elven Shadow-walker's** hiding (never halved in daylight), and she **casts in light armour** (leather, or of no material), though a multiclass preserver |

Without these, the sequel's level up would ask each of them for weapon specs, as it does in Shattered Lands
for a game begun before the rule. Fitted so at a new game, each starts with every spell slot the rules give, as
Shattered Lands' party does: the sequel's opening data has some of them spent. A saved game further on, the
rules switched on since, keeps the slots left as they are.

Each one's features of their own are listed on the Effects screen's panel, under the kits and weapon specs, as
Shattered Lands' Cilla's are. And whatever the rules, Terrannus, whom the sequel starts with his shield in the
right hand (the weapon hand, the one the attacks a round count for) and his long sword in the left, has them
swapped when a game is begun or loaded (a game under way is mended too).

Ar'Anda starts the sequel with a Longsword +1 in her hand, though no psionicist may use a long sword, so once she
put it down she could never take it up again. The Loader gives her **Shadowseeker** in its place (Shattered
Lands' short sword +1, Kurzak's: whoever wields it sees the invisible), in the same hand and readied, its Detect
Invisibility on her at once, when a game is begun or loaded (a game under way is mended too). It comes with the
mod's *New items*; with them off she keeps the Longsword. If too many spells and
powers are in play for the sword's to be added, she keeps the Longsword until a later load.

## Saves in the sequel

The game menu's LOAD/SAVE GAME window has Shattered Lands' **RESTART** under SAVE, which the sequel had left
out: it goes back to the title menu (START GAME, CREATE CHARACTERS, LOAD SAVED GAME, EXIT TO DOS), as Shattered
Lands' does. In a fight the window is LOAD/RESTART GAME with LOAD and RESTART, SAVE left out, as in Shattered
Lands.

The sequel's save and load window has [more saves](FEATURES.md#more-saves) as Shattered Lands' does: four
pages of ten (`SAVE01.SAV` to `SAVE10.SAV`, then `SAVB..`, `SAVC..` and `SAVD..`) and the QUICK page, with the
same PAGE 1 to PAGE 4 and QUICK buttons under EXIT (the page shown greyed) and PgDn and PgUp. In the load window
an empty page shows with LOAD greyed (PgDn and PgUp pass it by), and the window opens on the page of 1 to 4
shown last.

![Wake of the Ravager's load window opened with F9 on the QUICK page (its button greyed): two quick saves named by the date and time, Quick - 15 Octavus, 08:04 and 08:06, the newest chosen, and the PAGE 1 to PAGE 4 and QUICK buttons under LOAD and EXIT](docs/ravager-save-pages.png)

[Quick save, quick load and autosave](FEATURES.md#quick-save-quick-load-and-autosave) work in the sequel too
(started from the Loader), with the same switches, in its own save and load window: F9 opens its LOAD window
on the QUICK page (`SAVQ01.SAV` to `SAVQ10.SAV` beside the game's `SAVE..`) with the newest chosen, and once it
is shut the window is back on the page of 1 to 4 shown last (the sequel's own F1 and F2 windows never open on
the QUICK page by themselves). Its autosaves have shorter names, to fit its narrower rows (`Auto 15 Octavus, 08:06
fight`; where the area would be cut short the hour goes: `Auto 15 Octavus Mines 1`). Each quick save keeps its own part of the map's limits, which the sequel stores beside a save, so
loading one never takes another save's. While the
switch is on and the Loader is there, F5 is the quick save, not the sequel's own F5 (the sound effects on
and off: F4 and the game's menu still have the music, and the menu the sound effects); with the switch off
or without the Loader, F5 is the game's again.

[Saves under their names](FEATURES.md#saves-under-their-names) work for the sequel too: its forty manual slots on four pages of ten
are copied into **Named saves (Wake of the Ravager)** (`Page 1 slot 02 - In Tyr.SAV`), the **Wake of the
Ravager's** button opens that folder, and a sequel's save put back into a slot is made the Loader's (the
bigger character sheets) as it goes in (a game already running lists it from its next start).

## The mod in the sequel

Started from the Loader, the sequel has the mod's rules, screens and keys as Shattered Lands does. Each
entry of [Features and rules](FEATURES.md) says whether the sequel has it (**Both games**), and [the table
below](#every-feature-in-the-sequel) says, entry by entry, what differs there; the
[kits](KITS.md#in-wake-of-the-ravager) and the [weapon specs](WEAPON-SPECS.md#in-wake-of-the-ravager) have
a section for the sequel each, the [dice log](DICE-LOG.md#in-wake-of-the-ravager) lists its lines there,
and [the game's bugs, fixed](GAME-BUGS.md#in-wake-of-the-ravager) says which fixes the sequel shares and
which bugs of its own are mended. First, what differs at more length.

**Characters**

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

### Every feature in the sequel

Each entry of [Features and rules](FEATURES.md), with related features grouped together: whether the sequel
has it, and what differs there. "—" means it is as in Shattered Lands.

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

## Shattered Lands' look in the sequel

Started from the Loader, the sequel is drawn as much like Shattered Lands as its colours allow: its figures,
furniture, screens, icons, portraits and the party's clothes are Shattered Lands' or redrawn in its style. The
Shattered Lands pictures are taken from your Shattered Lands folder at each start and put into the Loader's
copies of the sequel's files (nothing in the sequel's own folder changes). Its colours stay its own ([the sequel's
colours](#the-sequels-colours)).

- **The sequel's figures drawn in Shattered Lands' style**: its people, the party's figures, its creatures,
  the Tarrasque and its three drakes, redrawn at Shattered Lands' size and look, and its furniture
  lowered to match ([the sequel's figures redrawn](#the-sequels-figures-redrawn)).

- **Shattered Lands' screens and icons in the sequel**: the USE screen, the inventory, the status box, the
  END menu and the other screens the two games share draw Shattered Lands' own pictures (smoother, a little
  bluer stone), and 221 spell, psionic and button icons are Shattered Lands' drawings of the same thing,
  taken from your Shattered Lands folder each start and put in the sequel's colours. The MORE and scroll
  buttons stay the sequel's, since they sit on its own talk boxes. The box "Shattered Lands' screens and icons in
  Wake of the Ravager", in the Options tab's Wake of the Ravager section, turns it off (from the sequel's next
  start).
- **Item pictures as Shattered Lands'**: where Shattered Lands has the same item, 62 of the
  sequel's item pictures are Shattered Lands' picture of it (weapons, armour pieces, shields, helms, boots,
  belts, rings), and 11 of its own that clashed (ten clothes and a weapon) are redrawn in Shattered Lands'
  style (outlined and shaded in each dye). The other 355 stay: 93 are already Shattered Lands' art, recoloured, and the rest are
  the sequel's own things (quest items, keys, notes, potions, its gems and named weapons), drawn by the same
  hands ([the comparison, icon by icon](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-item-icons/README.md)).
  Five items the sequel gave no picture, which looked like an empty slot, have one: the Net +1, the Metal
  Dagger +1 and +2, Darts +1 and the Crystal Rod ([which picture each](ITEMS-RAVAGER.md#wake-of-the-ravagers-items)).
- **Class pictures on the inventory**: as in Shattered Lands, the inventory shows a full-length picture
  dressed for the character's classes: a human in the active class's clothes (eight classes, the man and
  the woman), the dwarf, elf, half-elf, half-giant, halfling and mul in a picture for each class and
  multiclass, and the thri-kreen in one picture for all its builds. They are Shattered Lands' figures,
  dressed as there, taken from your Shattered Lands folder each start and put in the sequel's colours that
  no area changes. The creation screen's full-length picture is the same, for the classes being picked,
  changing with a class, the race or the sex, and with no class picked it is Shattered Lands' own picture of
  the figure, as there (the thri-kreen keeps its one painting). Every painting and outfit, race by race: [Outfits and
  portraits](OUTFITS.md#in-wake-of-the-ravager).
- **[The party dressed as in Shattered Lands](FEATURES.md#what-the-party-wears)**: the party wears its class
  outfits on the map, in a fight, in the party column and on the creation screen's small figure,
  and over them the gear it has on (weapons, shields, armour, helms, cloaks, boots and belts), magic gear
  glinting in its icon's colour. A second member with the same figure gets a picture of their own, and the
  hair greys with age, as in Shattered Lands.
- **Talk portraits at Shattered Lands' size**: the sequel's faces in its talk and message boxes were 72 by
  72 in a box 72 high, the text starting a quarter of the way across. The Loader's copy draws them as
  Shattered Lands does: a 32 by 32 face in a 48-pixel stone frame at the box's top left, the box 58 high
  and the text from the same place as Shattered Lands' (five lines, as there). The empty frame at the end
  of a fight ("Each party member receives ... experience points!") and the merchant's face in a shop are
  the smaller size too. The faces are the sequel's own made smaller
  ([side by side](docs/ravager-portrait-resample.png)), the eyes, nose and mouth touched up so they read at
  that size.
  ![Uhubito's talk box: the sequel's own, with its 72 by 72 face (left), and the Loader's, with the face at Shattered Lands' size (right)](docs/ravager-small-portraits.png)
  With no speaker the frame holds Shattered Lands' stone dark-sun emblem, as there (or the sequel's grey
  wash, with the box for Shattered Lands' screens and icons unticked), and the shop's
  right-hand panel is laid out as Shattered Lands': the merchant's face at the top, SELL under it, MORE
  alone at the bottom.
  ![The no-speaker frame: Shattered Lands' (left) and the sequel's with the Loader (right)](docs/ravager-no-speaker.png)
  ![The shop's right-hand panel: Shattered Lands' (left) and the sequel's with the Loader (right)](docs/ravager-shop-panel.png)
- **[Shadows](FEATURES.md#shadows)** under the figures in the sequel too: every living creature on the map (the
  party, the people, the monsters, the drakes and the Tarrasque too; not the dead) casts its see-through
  shadow on the floor from its feet, laid long toward the lower right, beside the walls' shade. Most of the
  sequel's areas have that painted in; the Loader's copy adds it in the three that need it (Tyr, the forest
  ruins and the ruined keep).
- **[Dust](FEATURES.md#dust)** in the sequel too: whoever walks over dirt or sand raises little puffs behind them
  (Tyr's squares and yards; its grey cobbles and the dark floors indoors take none).
- **[Magic items' icons](FEATURES.md#magic-items-icons)** shine in the sequel's shops too (they stood still on a
  shop's screen), and twelve of its own magic items that never shone now do as the others: Dragonsbane,
  the Toothed Club, the Chatchka +1, the Gloves +3, three magic armours, the Boots, the Amulet, the Ioun
  Stone, the Necklace and the Rod; those with a glint of a pixel or two shine as the rest too. **An item both
  games have glows in the same colour in each**, Shattered Lands' (its Mace +2, Gythka +3 and Dragonsbane the
  water's blue, not fire; its magic arrows violet; its rings, gloves and Living Cloak as there), and what the
  party brings across shines as it did (its own picture where the sequel's was a plain one: the Bow +2,
  Tanelyv's arm and leg pieces, Grey's Scale +2, the Silk Armor, Soulcrusher).
- **[See-through figures](FEATURES.md#see-through-figures)** in the sequel too: a party member hidden in shadows in
  a fight, and anyone invisible (unless the party detects invisibility), is drawn half see-through.

## The sequel's figures redrawn

The sequel's figures were drawn bigger and in a different hand from Shattered Lands': tall, pale and
smooth beside Shattered Lands' small, dark, outlined people and monsters. The Loader's copies of the
sequel's files carry redraws of them at Shattered Lands' size and in its style: the people, the creatures,
the Tarrasque (in its fight and in the cinematic where it appears) and its three drakes, each drawn
again from the sequel's own figure on every side it shows, walking and attacking, and checked in play. They are put in at each start, as [the rest of the look](#shattered-lands-look-in-the-sequel),
and every redrawn creature is marked in [the creatures' table](CREATURES.md#monsters-in-wake-of-the-ravager).

**Before and after.** Sixteen of the sequel's monsters standing, the sequel's own figure above the
redraw, at the game's size doubled:

![Eight of the sequel's monsters, the sequel's figure above and the redraw below: the Umber Hulk, the Mind Flayer, the Yuan-ti, the Giant Snake, the Shambling Mound, the Revenant, the SkeletonWarrior and the Magma Golem, each smaller, darker and more outlined when redrawn](docs/ravager-redraws-1.png)

![Eight more: the Intellect Devourer, the Fire Elemental, the Jann, the Ptar, the Snappersaw, the Sundew, the Shadow and the Obsidian Golem, the sequel's figure above and the redraw below](docs/ravager-redraws-2.png)

**Rising.** In the Crypt the Giant Skeletons lie as piles of bones until the scene wakes them, and
each rises from the floor. Recorded in the game, the sequel on the left and the Loader's redraw on the
right, slowed down so the rise can be seen:

![The Crypt in the game, the party by the stone portal: on the left the sequel's piles of bones rise into tall white skeletons with glowing yellow ribcages; on the right the same piles rise into the redraw, smaller grey skeletons with a sword and a round shield at Shattered Lands' size](docs/ravager-skeleton-rising.gif)

The rise up close, at the game's size, from the design study made before the redraw went in: the
sequel's skeleton and the redraw in the Crypt, and the redraw beside a Shattered Lands creature (the
Outcast) for scale:

![A pile of bones rising, frame by frame: on the left the sequel's tall white skeleton in the Crypt ("Ravager in the Crypt"); in the middle the redraw in the same place ("Obsidian Edition in the Crypt"); on the right the redraw alone ("The redraw") beside Shattered Lands' Outcast, the two the same size](docs/ravager-skeleton-rising-close.gif)

**Moving.** The sequel's figure above and the redraw below, in each facing, standing, walking and
attacking:

![The SkeletonWarrior, a skeleton in a red cloak with a curved sword: above, the sequel's figure; below, the redraw at Shattered Lands' size, walking and striking in each facing](docs/ravager-skeleton-warrior.gif)

![The Umber Hulk, a horned grey beast with green eyes: above, the sequel's big smooth figure; below, the redraw, smaller and outlined, walking and striking in each facing](docs/ravager-umber-hulk.gif)

**In their fights.** The same moment in each game, the sequel's figure on the left and the redraw on
the right:

![The sequel's air drakes in their fight at the Cloud, the same moment of the fight in each game: on the left the sequel's own figures, long cyan and white serpents; on the right the Loader's redraw, winged grey drakes with teal wings at Shattered Lands' scale around the party](docs/ravager-air-drakes.gif)

![The Aurumvorax prowling the room behind the Templars' offices in Limbo: on the left the sequel's own figure, a spiky golden blob; on the right the Loader's redraw, a golden badger-like beast with legs, head and tail at Shattered Lands' scale](docs/ravager-aurumvorax.gif)

**The Tarrasque.** The cinematic of the Tarrasque rising before its fight, the sequel's on the left
and the redraw on the right, frame by frame:

![The Tarrasque's cinematic: on the left the sequel's pale, rounded beast with a curled tail; on the right the redraw, a darker, more muscled Tarrasque with tusks, its tail sweeping and its head lunging toward the viewer](docs/ravager-tarrasque-cinematic.gif)

The redraws are of the people lying or sitting in its scenes too, a mul or an elf of the sequel on the
same body as Shattered Lands', and its elementals Shattered Lands' own; the redrawn Elderbrain appears in
its tank and when the glass breaks, and freeing Kovar leaves his shackles on the wall.

**The furniture.** The sequel's tables, beds, chests, jars and thrones were drawn for its bigger
people, so beside the redrawn party they stood too tall. The Loader lowers them for Shattered Lands'
steeper view in all twenty of the sequel's areas, keeping each one's place on the floor (Tyr's to
two-thirds of its height), with what stands on them kept at its size and pieces drawn in two still
meeting; the Mines' dining room is laid out again for its smaller furniture, five soup bowls in front of
the seated mind flayers. The sequel's room before, the same room after, and a Shattered Lands room for
scale:

![Three rooms of the sequel before and after, with a Shattered Lands room beside each: the Forest dining room, its table, chairs and pot lowered; the Veiled Alliance's crate and vase, smaller; the throne in the third mine, shorter and narrower; and beside them Gedron's table, the upper castle's chest and Gedron's throne from Shattered Lands](docs/ravager-furniture-squash.png)

Every room checked in play: [the furniture review](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/ravager-furniture/README.md).

## The mod's gear in the sequel

[The item tables](ITEMS-RAVAGER.md#wake-of-the-ravagers-items) list every item of the sequel and where it is.
Wake of the Ravager has no short sword at all and no magic pick, and few magic great axes, cahulaks,
staff slings and polearms. The mod adds 14 magic weapons, +1 to +3, plain-named as the game's own,
and puts the 15 plain items the mod brought to Shattered Lands (bone, metal and obsidian short swords,
daggers, maces, axes, great axes, picks, polearms, cahulaks and the Bone Helm) in the sequel's shops,
on its people and in its chests. Pictures are Shattered Lands', from your copy; the magic ones shimmer
as Shattered Lands' do, in the colour the sequel gives its own of the kind (the great axes violet, the
cahulaks fire, the staff slings the water's blue) or spread among the four (short swords green, violet
and blue, picks violet, green and blue), never fire by default.

It adds a Ring of Protection +3 and a Cloak of Protection +2 too: Shattered Lands' Ring
and Cloak of Protection +1 with a bigger plus, their names, pictures and glows (the ring water blue, the cloak
violet), counted for AC and saves as AD&D has them (a ring's AC only without magical armour, of two rings the
better; a cloak's only without magical or metal armour and without a shield), at 15,000 a plus. Shattered Lands
has only the +1s, so a party brought across can't have these twice. And a third robe after Shattered Lands' Ashen
(+1) and Veiled (+2) Robes: a **Robe +3** for those who go without armour, AC 3 better, +1 on every save and a
wizard spell slot more at levels 1 to 3, as the Veiled Robe (the robes' rules know them by their plus), 60,000.
Its name is the Dusk Robe, with the Veiled Robe's picture.

**Names.** The sequel's items of a power of their own that it showed plainly have names with the Loader: the Wooden Longsword +1 of INT +3 is **Agafari Sage**, the Stone Dagger +3 of movement +1
**Sandstrider**, Elovan's Gloves +3 the **Drakeclaw Glove**, the Boots **Ranger Boots**, the Amulet +1
**Scarab/Protectn**, the Ring of STR +1 **Ring/Strength** and the Helm +3 the **Cloud Helm** (the clue book's
names where it has them), and what a party brings of Shattered Lands' Steadfast Ring, Ring of Insight, El's Ring,
Wind Ring, Belt of Might, Helm of Might and Helm of Contemplation keeps its name. A game saved before keeps the
names its items had.

Every one of these is on someone the party fights, in a shop it uses or a body or chest it can loot, some
in optional places. None is on a friend.

| Item | Where |
|---|---|
| Short Sword +1 | Notaku's stall, Tyr |
| Short Sword +2 | a Draxan in Tyr |
| Short Sword +3 | a body in the Crypt |
| Pick +1 | the receptionist who sells picks |
| Pick +2 | a crate in the third mine level |
| Pick +3 | Keign, the wolf-headed giants' leader on the Silt Sea Islands |
| Great Axe +1 | a Draxan in Tyr |
| Great Axe +2 | a Draxan in the Pyramid |
| Cahulaks +1 | a Draxan with cahulaks |
| Cahulaks +2 | the Runner, the Yuan-ti tunnels |
| Polearm +1 | a Draxan with a polearm, Tyr |
| Polearm +2 | a Draxan, the third volcano level |
| Staff Sling +1 | the ranged-weapon stall, Tyr |
| Staff Sling +2 | Sureshot, in the forest |
| Ring of Protection +3 | Raenika, the Pyramid's preserver |
| Cloak of Protection +2 | Keign, the wolf-headed giants' leader on the Silt Sea Islands |
| Dusk Robe (a Robe +3) | Fermin, the old defiler at the Crypt's door in Tyr |
| Warden's Helm | Raenika, the Pyramid's preserver |
| Warden's Arms | the crate in the Underdark's kitchen |
| Warden's Legs | Keign, the wolf-headed giants' leader on the Silt Sea Islands |
| Warden's Chest | the Templar who breaks the bridge in the volcano's core |

The weaponer sells every plain weapon but the pick; the receptionist and two other stalls sell that; the armourers the Bone Helm; other stalls a few each. A game
saved before has them in its shops too: the Loader stocks each seller once, as you meet it, and what you
buy isn't put back; its other people and chests keep what they had. The Bone Helm gives AC 1 with
[Helms give AC 1](FEATURES.md#helms-give-ac-1), as in Shattered Lands (a transferred one too). The Loader
makes all of these.

**The Warden's Plate.** Plate mail +1 in four pieces ([the Warden's Plate](ITEMS.md#the-wardens-plate)), AC 10 to −2
in all: the sequel's best metal set but Promere's Armor, and it doesn't slow its wearer. The chest gives Resist Fire
and the helm Cloak of Bravery while worn. Up to 2.21.7 it was Shattered Lands'; a party that found pieces there
brings them along. New games only.

**The Chitinward.** The greater set of the mod's [thri-kreen armour](ITEMS.md#the-chitinward), +1 (chest, arms
and legs: AC 5 to −1 on a thri-kreen; its chest gives Free Action), is carried by **Gamemaster Yiss** in the
Underdark, whom the party kills for his piece of the tri-key. Only a thri-kreen can wear it, as in Shattered
Lands; a party from Shattered Lands keeps its lesser set. New games only, as the weapons on people.

With the [new wizard spells](FEATURES.md#new-wizard-spells) on, **Notaku** sells a spellbook of each of the six (Cat's
Grace 6000, Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends 3000 each: 3000 a level, the sequel's own
price), on his list's second and third pages after the Short Sword +1; read from the inventory, a book teaches
its spell (not in the shop's screen). Three of the sequel's wizards who carry a spellbook carry one more,
Fogbolt, Spook or Reflected Image, as a defiler in Shattered Lands may. In Shattered Lands Celgor sells Cat's
Grace. A game saved before gets them at Notaku's as the weapons (four of the six fit his pack).

The sequel also has the mod's [nine 8th and 9th-level wizard spells](FEATURES.md#nine-high-level-wizard-spells-wake-of-the-ravager)
(Lightning Storm, Sunstrike, Laeral's Invisible Blade, Mystic Shield, Sunburst, Iron Body, Tempest, Volcanic
Circle, Immunity to Undeath), learnt at a level up only. Shattered Lands has no wizard spells of those levels.

**Bracers of Defense.** The sequel's own bracers are the mod's [Bracers of
Defense](ITEMS.md#bracers-of-defense): the plain pairs its people carry are the AC 9 pair, its Bracers +1 the
AC 4 pair and its Bracers +3 the AC 2 pair, worn by any class and giving their AC only with no armour worn,
and a preserver casts in them (the sequel's were leather arm armour, plain, +1 and +3, on its list for
preservers alone). The Armorer and a Salesperson sell the AC 8 pair, at 6,000, in place of their plain pair
(with the new items on; else they sell the AC 9 pair). A game saved before gets the AC 8 pair in those
two shops beside the plain one, and the bracers it already holds stay the sequel's own, in the new pictures.

**Helmine's Net +1.** The sequel's only Nets +1 are the two Helmine carries, and in the game she kept both, so
no player ever had one. With the Loader she gives one of them with the Stalker Cloak when the party frees her
from the air drakes' nest ([the net's row](ITEMS-RAVAGER.md#wake-of-the-ravagers-items)).

**Kalaobuta's book and club when she is charmed.** A charm (Charm Person, Charm Mammal) that ends the fight in
the templars' meeting room takes Kalaobuta off the map, as the game does with every charmed foe when its fight
ends, and in the game her things went with her: the sequel's only Spellbook of Pebble to Boulder and her Toothed
Club +2. With the Loader she leaves both on the floor where she stood, beside her note, with the Bracelet of Life
Drain the mod gives her. Killed, she drops them all.

**The sequel's lost items.** Some of the sequel's own items were in its data but in no one's hands: no
person, body, chest or script gave them, and two only SSI's own party transfer (CHARTRAN) made, for
Draketooth and Dag's Dagger, which the Loader's transfer keeps as they are. With the Loader each of the
nineteen (Agafari Sage, Sandstrider, the Metal Dagger +1, the Trikal +2, the Double Spear +3, the Polearm
+3, the Darts +1 and Arrow of Binding, the Javelin +2 and Javelin Lightning, the Arrow of Harm, the Helm +3,
the Shield +3, the Leather Armor +3 of Free Action, the Scale Armor +1, the two Ioun Stones, the Circlet of
Clarity and the Gem of Sunray) is in a new game, with the sequel's own stats; the Ioun Stone that gave
movement +0 gives WIS +1. So are the seven psionic bracelets nobody gave (Life Drain, Animal Affinity, Flesh Armor,
Energy Containment, Intellect Fortress, Psionic Blast and Synaptic Static). Where each is: [the sequel's items](ITEMS-RAVAGER.md#wake-of-the-ravagers-items) (marked
"the mod: no one had it").

A game saved before keeps what its people and chests had, but Notaku's stall gets the dagger as the mod's
weapons. The Belt and the Helms of STR +1 and of Gaze Reflection stay as they were: they are what Shattered
Lands' Belt of Might, Helm of Might and Helm of Contemplation become with a party brought across.

**Materials.** The sequel's arrows and darts are wooden with the Loader, its helms and gloves leather or
metal, its Crystal Sword obsidian and Promere Hammer metal, each as Shattered Lands has the same kind of item
(the sequel gave them none); [the plain items' table](ITEMS-RAVAGER.md#plain-weapons-and-armour-in-the-sequel) says
which. The Chameleon Gloves a Shattered Lands party brings are Shattered Lands' own again: leather, worn in a hand
and blinding whoever they touch (the sequel had given them a gem's type, of no material and no weapon).

**Darts' rate.** The sequel's Darts and Darts +1 throw 2 a round with the Loader, as Shattered Lands' darts
(the sequel threw them half a dart a round); every missile weapon throws at least once a turn ([the rule](WEAPON-SPECS.md#attacks-a-round)).

## The sequel's colours

Wake of the Ravager keeps its own colours: the two games number their 256 colours differently, and no
colour is free in every one of the sequel's areas, so Shattered Lands' pictures in the sequel ([its
look](#shattered-lands-look-in-the-sequel)) take the sequel's nearest colours. Matching the colours
themselves is planned for the [recompiled program](https://github.com/daaki85/darksun-recompiled).

## Not in the sequel yet

Nothing is waiting. The rows of [the table above](#every-feature-in-the-sequel) that say "partly", "mostly" or
"no" are meant so: Shattered Lands' story (Celgor, Semyon, the cooked vulture, the
champions' bout) and the fixes to its people, quests and items are that game's alone; the new items
the sequel's shops and people do not hold come with a party taken across; and the spells on the
ground keep the sequel's own pictures, with the mod's Whirlwind funnel.
