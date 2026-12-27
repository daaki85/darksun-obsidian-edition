# Obsidian Edition: Dark Sun Recompiled

Both games without DOSBox, in a 16:9 wide view, with the mod: installing the program,
its first start, what the wide view does screen by screen, and its switches on the Options tab. How
the other engines start and differ: [DOSBox-X or GOG's DOSBox](ENGINES.md).

## Contents

- [The program and the mod](#the-program-and-the-mod)
- [Figures that move while they stand](#figures-that-move-while-they-stand)
- [The wide view](#the-wide-view)
  - [The map](#the-map-in-the-wide-view)
  - [Zoom](#zoom)
  - [The inventory and shops](#the-inventory-and-shops-in-the-wide-view)
  - [Making characters](#making-characters-in-the-wide-view)
  - [The other screens](#the-other-screens-in-the-wide-view)
- [Its switches on the Options tab](#its-switches-on-the-options-tab)

## The program and the mod

![Shattered Lands on Dark Sun Recompiled's 16:9 wide view: a fight in Mikquetzl's temple, the combat log at the bottom right](docs/recompiled-wide-view.png)

[Dark Sun Recompiled](https://github.com/daaki85/darksun-recompiled) is the game translated into a
program of its own. It carries none of the game: it builds each one on your computer, from your own copy.

**It is still an alpha.** The opening areas of each game have been played through on it, and only parts of the
rest ([how far](https://github.com/daaki85/darksun-recompiled#status-alpha)), so it may stop with an error. Keep
your DOSBox installation and [back up your saves](README.md#files-backups-and-recovery).

**Installing it.** From 0.3.0 its download brings the mod too, in an `obsidian-edition` folder of its own, with a Python
that runs the Loader. So that one download is enough, and there is no Python to install: [Start
here](https://github.com/daaki85/darksun-obsidian-edition#start-here) has the steps. The `obsidian-edition` folder is
then the Loader's own: your options, **Named saves** and **Journal** are in it. This copy comes without DOSBox-X.
RecompLauncher, a launcher for programs like this one, can install it as well, and shows each game twice: with the mod
and without.

**It needs both games**, as every start of the mod does ([requirements](README.md#requirements)). When a button of the
program's window says the other game isn't found yet, click it and choose that game's folder. The games **Without the
mod** need only themselves.

**Updating it.** Keep your old folder until you have checked the update. With two copies of the mod there, Dark Sun
Recompiled starts the one you played last, and asks before another takes its place. At the first start it asks about an
older one, whatever its name: **New version** first copies your options, **Named saves**, **Journal** and own maps from it
([where it looks](README.md#updating), step 2). If it doesn't ask, copy them yourself (step 3 there). [Its own
guide](https://github.com/daaki85/darksun-recompiled/blob/HEAD/docs/PLAYING.md#the-obsidian-edition-that-comes-with-it) has every case.

**With the mod's own download.** To play on it from this folder, with the options, named saves and Journal you have here,
unpack its download into this folder, the one with `Start Obsidian Edition.bat`. On Windows that is
`darksun-recompiled-windows-x64.zip`, and the program is then `darksun-recompiled\dsun.exe` here. On Linux it is the
`.tar.gz`, and the program is `darksun-recompiled/dsun`. A `darksun-recompiled...` folder beside this one works too. From
then on the Loader starts it instead of DOSBox, with the dice log and the Loader's window as usual, unless another is chosen in the Options tab's **What runs the game** section
(**DOSBox-X** or **DOSBox 0.74, which comes with the game**; **Restore defaults** takes the choice away: [which engine
starts](ENGINES.md#which-engine-starts)). The dice log says
which one runs as the game starts. The game's own `DSUN.EXE` is never taken for it. If you
keep the program anywhere else, tell the Loader where once, in a command prompt opened in this folder (the
second line goes back to DOSBox):

```
py -3-64 -m dsloader launch --recompiled "C:\path\to\dsun.exe"
py -3-64 -m dsloader launch --dosbox
```

(`py -3-64` runs the 64-bit Python, as the `.bat` files do; a plain `python` can be a 32-bit one
installed beside it and first on the path, which can't follow the game. On Linux, type `python3` in its place. These
pages' other commands are typed the same way.)

**Update both together.** From 3.0.0 the mod needs Dark Sun Recompiled 0.3.0 or newer. With an older one the Loader
says so before the game starts, and asks whether to start it anyway: **No** opens the download page. On the older
program a game can stop after a save loads, or its first build may never end.

**The first start builds the game.** Its release carries none of the game: the first time it starts
a game (Shattered Lands or Wake of the Ravager, with or without the mod) it asks to build it from
your own copy, a few minutes in a window of its own. It asks again after a mod update that brings
a new helper. Meanwhile the Loader's status line says how far the build has got (from Dark Sun
Recompiled 0.2.5). It also offers **Build both**: the Loader then builds the
other game too, and its window comes up with neither game started. Nothing is downloaded or sent
anywhere; the Loader attaches once the game appears. The program reads the game's data from the GOG
folder and the mod's `dos` folder, and keeps what it builds (`build\ds1o` and the like: the memory
images and the translated code) next to itself.

**Its saves.** Where they are depends on how you start the game:

- **By RecompLauncher, or with `--data`**, which names a data folder. From 0.3.0 the mod's saves are in that folder, in
  `saves/shatteredlands-obsidian`, or `saves/wakeofravager-obsidian` for the sequel. A save that only the game folder
  has, or its `cloud_saves`, is copied there when the mod starts ([which one, if both have
  it](README.md#where-your-saves-are)). The game folder itself is not changed. The mod then runs from a copy in
  `obsidian-edition` in the data folder, with your options, **Named saves** and **Journal**, and an update keeps them.
- **Any other way.** Shattered Lands' saves are in the game folder only, not in GOG's `cloud_saves` folder, which
  DOSBox reads first. A game saved in DOSBox may be in `cloud_saves`, so it doesn't show here until you copy it: [where
  your saves are](README.md#where-your-saves-are).

**What applies.** DOSBox's settings (the speed, the picture, the music device) don't; the **Game
window** choice does ([16:9 sizes](LOADER.md#settings-restore-defaults-leaves-alone) in its wide view), and so do [its own
switches](#its-switches-on-the-options-tab). In the wide view the Loader also gives its screens more
text: the creation screen's panel on each race, class and kit, from these pages, and on the item
parchment each item's full name (where the game cuts it short), a weapon's kind, hands and what its
trait does, and a short word on armour and other things.

**With a game controller.** From 0.3.0 both games can be played with one, with the mod or without: [what each button
does](https://github.com/daaki85/darksun-recompiled/blob/HEAD/docs/PLAYING.md#with-a-controller). With the mod, the game menu's
**Keys** page [lists the buttons](PLAYING-WITH-THE-MOD.md#the-controllers-buttons) while one is connected (from 0.3.1). In DOSBox they need
the mouse and keyboard.

**Started on its own.** You can also start Dark Sun Recompiled first, by double-clicking it, when
its folder is inside this one (from 0.3.0 wherever it is, with the mod that came with it). In its picker, a button marked OBSIDIAN EDITION (one for each game) hands the
start to this Loader (`dsloader launch --recompiled`, so that start is on the program whatever engine
is chosen). The Loader's window opens beside the game with the dice log, and the game runs with your
saved options, as through **Play** (kits, the rules, the outfits and shadows on the map and the rest,
as you set them). For that start the Options tab's **What runs the game** section and its **DOSBox** section (the speed, the
picture and the music) are greyed, each with a line saying the games start on Dark Sun Recompiled. Started without the Loader, the program would have only the
mod's files.

**Wake of the Ravager** runs on it too, with the mod, when the program has the sequel's mod built in
(a `build\ds2o` folder beside `dsun.exe`) or can build it (a release's `builder` folder beside it):
**Play Wake of the Ravager** then starts it instead of DOSBox, after making the sequel's copies and
widening the roster's sheets as for DOSBox, and the first time unpacks the CD's files from
`game.gog` into a `cd` folder in the sequel's folder. An older program without it is passed over and
the sequel starts in DOSBox.

## Figures that move while they stand

In the games a figure that isn't walking or fighting is a still picture. On Dark Sun Recompiled a
wyvern keeps its wings going where it stands, a mastyrial works its pincers, a jaguar swings its tail,
and most people breathe, your own party with them, whatever they wear and hold. Now and then
they look about, bow their heads or shift their weight, each in their own time: two guards side by side
don't move as one. Townspeople and captives rest longer in between, and giants breathe slower.
In the wide view each drawing slides into the next, so a chest rises and a head sinks without a jump.

![A moving picture of a party standing in the desert among beasts: a wyvern beats its wings, a mastyrial works its pincers, a jaguar swings its tail and a screamer beetle clicks its jaws, while the party breathes](docs/moving-figures-beasts.gif)

Some creatures have a movement of their own: a screamer beetle clicks its jaws, a floater rises and sinks,
a giant snake sways and flicks its tongue, a silt spawn's arms writhe, a Sand Howler blinks, a mind flayer's
tentacles stir, and a fire elemental's flames burn.

![A moving picture of the same party among monsters: a floater rises and sinks, a silt spawn's arms writhe, a Sand Howler blinks its eyes, a fire elemental's flames burn and a braxat breathes](docs/moving-figures-monsters.gif)

Skeletons, zombies, golems and earth elementals don't breathe, and stand still. A druid changed into a
beast ([Shapeshift](PLAYER-GUIDE.md#shapeshift)) moves as the beast does.

**A** (or **F6**), the game's key for its animations, stops and starts it. DOSBox and DOSBox-X show
the figures as the games do; a game saved on one can be played on in the other. How it works:
[DEVELOPMENT-GRAPHICS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand). **Both games, with the mod.**

## The wide view

Dark Sun Recompiled shows both games in 16:9 (the Options tab's **Wide view**, on by default), where
DOSBox shows the game's own 4:3 picture. The game is the same underneath: it still plays out in its
own 320 by 200 view, and the wide view draws the map around it and gives its busiest screens a
layout for the wider screen. The pictures below put the game's own picture (Wide view off) beside
the wide one.

### The map in the wide view

![The slave pens in Shattered Lands, the game's own 4:3 picture beside the wide view](docs/wide-map-sl.png)

![Tyr in Wake of the Ravager, the game's own 4:3 picture beside the wide view](docs/wide-map-ravager.png)

- **More of the map.** The map reaches out to the window's sides, at 3x the game's pixels at first
  ([Zoom](#zoom)), and the [combat log](PLAYING-WITH-THE-MOD.md#the-combat-log-on-the-map) sits at
  the bottom right.
- **Walking off the game's view.** A left click on the wider map walks the party there: it sets off
  towards that side, and once the view has followed far enough, walks on to the spot. A right click
  there changes the pointer as on the game's own view.
- **What stays in the game's view.** The game itself only sees its own 320 by 200 view, in the middle
  of the window. The hit chance, "Miss" and the like show over figures there, not
  in the wider rim, and a monster the game brings on "off the screen" can step in from the rim.
- **Scrolling** is the mod's as in DOSBox (the pointer at the window's edge, or a drag with the
  wheel held down), but the map glides between the game's scroll steps instead of jumping
  (**Smooth scrolling**, on by default).

### Zoom

![The mouse wheel zooming the map in the slave pens out from 3x to 2x, then in to 5x and back to 3x](docs/wide-zoom.gif)

**The mouse wheel zooms the map**, forward to come closer and back to see more, in five steps: 2x,
2.5x, 3x (the first start's), 4x and 5x the game's pixels on a 1080-line screen. At 5x the window
shows little more than the game's own view, at the size of the game's own windows. Only the map
zooms: the game's windows, the pointer and the combat log keep their size. The wheel does nothing with
a window open over the map, and over the combat log it scrolls the log instead. The zoom you leave
the game at is the next start's, unless the Options tab's **Map zoom at the start** names one. DOSBox
can't zoom ([the map and the view](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer)).

### The inventory and shops in the wide view

![Gerakis in Shattered Lands, the game's own 4:3 beside the wide view: above, the inventory with his attributes, saving throws and weapons; below, his gythka's item box and the wide view's parchment with its rows and its trait](docs/wide-inventory-sl.png)

![Thy'rokh in Wake of the Ravager, the game's own 4:3 beside the wide view: above, the inventory with his attributes; below, his gythka's item box and the wide view's parchment](docs/wide-inventory-ravager.png)

The inventory and the shops are drawn again at 16:9 from the game's own background, with the same
places to click:

- **The character's page** beside the portrait gives the attributes, the saving throws by name, and
  each weapon's damage, attacks a round and THAC0 in a table, where the game's own screen abbreviates
  them down a narrow column.
- **A thief's skills** get a column of their own, **SKILLS**, beside the saving throws: picking
  pockets, opening locks, finding traps, moving silently, hiding in shadows and climbing walls, and
  under them **READ**, the mod's chance to [read languages](PLAYER-GUIDE.md#thieves-skills-and-picking-pockets).

![Cilla in Shattered Lands and Ar'Anda in Wake of the Ravager, the game's own 4:3 beside the wide view: the thief skills squeezed beside the attributes, then the wide view's SKILLS column beside the saving throws](docs/wide-inventory-thief.png)

- **The item box** opens on a parchment where the character sheet is, its lines as labelled rows:
  the value, the hands it takes (for the member whose inventory it is: Gerakis, a half-giant, swings a
  gythka in one), its material, its damage against small and large, its bonus to
  hit, and after **INFO**, who can use it. With the Loader running it also gives each item's full
  name (where the game cuts it short), a weapon's kind and what its [trait](PLAYER-GUIDE.md#equipment)
  does, and a short word on armour and the other things carried.
- **What a magic item does** is listed there too, with the Loader running and from Dark Sun Recompiled 0.3.0: the
  saving throws and ability scores it raises, the spells it casts, how far its light reaches.

![Six item boxes of the wide view in Shattered Lands. Under each item's value and material stands what it does: the Cahulaks cast Cause Light Wounds on a hit, the Ring of Protection +1 adds 1 to AC and saving throws, the Veiled Robe +2 gives a wizard more spells a day](docs/wide-item-box.png)

- **Under the message bar**, each member's classes in white (a priest's in the colour of the
  sphere) and kits in gold, which the game's own screen has no room for.
- **On a shop's shelf**, the good under the mouse shows its name, as the game's own screen does (from Dark
  Sun Recompiled 0.3.0).
- Windows opened over it (the portrait's menu, a spell's text, INFO's list, a shop's question) open
  at the size of the game's windows where they would on the game's screen.

### Making characters in the wide view

![Making a Battle Mage in Shattered Lands, the game's own board beside the wide board with the kit's panel, and SPELLS beside WEAPONS](docs/wide-creation-sl.png)

![Making a Mind Warrior in Wake of the Ravager, the game's own board beside the wide board with the kit's panel, PSIONICS and WEAPONS](docs/wide-creation-ravager.png)

With the mod, the character creation board is widened to 16:9 with a parchment on its right:

- **The panel** tells about what was picked last: the race while no class is chosen (its score
  changes and the classes open to it), then the class or kit (how it plays, from
  [Characters](CHARACTERS.md) and [Kits](KITS.md)), the priest's sphere or the psionicist's
  discipline. A multiclass pick gives what the combination gives and allows.
- **SPELLS, PSIONICS and WEAPONS**, under the parchment, open the game's own pick windows before
  **DONE**: a preserver's first spells, the psionic powers, and the weapon specs. Each button shows
  once the character has picks of that kind due: SPELLS for a preserver of the levels whose spells
  are picked at creation, PSIONICS for every character once a class and a psionic discipline are
  marked (a psionicist's powers once the class is), WEAPONS for a fighter, gladiator or ranger, or
  a kit with a weapon of choice. A second press starts that kind's picks over. At
  **DONE** the picks are taken as they are, and the windows the game would open then are answered
  for you. Picks not made from the board are made at **DONE** as on the game's own board.
- **STORE and RECALL** sit a little lower than on the game's board, clear of the scores.

![Four of the panel's pages: the thri-kreen, a mul druid/fighter, the sphere of fire, and Wake of the Ravager's half-giant](docs/wide-creation-panels.png)

The game without the mod (on Dark Sun Recompiled with neither the Loader nor the mod's files) shows
its own board, at the size of the game's windows on a background of its own.

### The other screens in the wide view

Conversations have a wide layout of their own, the speaker's words and your replies in wider
boxes. Every other window (the game menu, saving and loading, USE, the overhead map, resting)
shows at the size of the game's windows over the darkened map, a level-up's choices larger, and the title, the main menu and the cut scenes on their own background.

The mod's own pages, opened from the game menu, are wide too: the [Journal](PLAYING-WITH-THE-MOD.md#the-journal-in-the-game),
the [world map](PLAYING-WITH-THE-MOD.md#the-world-map), the [calendar](PLAYING-WITH-THE-MOD.md#the-merchants-calendar)
and the keys.

With the mod's [Look box](FEATURES.md#what-hurts-a-monster-the-look-box) on, a monster looked at in a fight
has a wider box: its hit points, AC, THAC0, magic resistance and alignment in a column beside the game's own
lines. When the Loader has more to tell (its defences and attacks), that is in full below them.

**Wake of the Ravager** has the same wide map, zoom and screens as Shattered Lands. On a PC where its
wide map runs slowly, **Wake of the Ravager's map edge** draws the outer part of it less often.

**To play in 4:3**, switch **Wide view** off: the game shows its own picture throughout, at the
4:3 **Game window** sizes.

## Its switches on the Options tab

The Options tab's **Dark Sun Recompiled (from the next start)** section holds the switches that only
Dark Sun Recompiled reads, in both games; DOSBox and DOSBox-X don't read them. The line at its head
says whether the next start is on Dark Sun Recompiled. A switch left at its default passes the program
nothing, so the program goes by its own settings: Wide view, Smooth scrolling and the map edge by its
built-in defaults (on, on, every frame), the zoom by the last one used, and the frames a second, the MT-32 ROMs, the GUS
patches and the full log by its own `dsun.ini` (`fps=1`, `mt32roms=`, `guspatches=`, `log=full`), if that names
any. A variable you set by hand for the program counts too.

- **Wide view**: the map shown around the game's own view, in a 16:9 window (the default). Off, the
  game shows its own 4:3 picture throughout, and the [Game window](README.md#every-time-you-play) list offers
  the 4:3 sizes.
- **Smooth scrolling**: the wide map glides between the game's own scroll steps instead of jumping
  (on by default).
- **Map zoom at the start**: the wide map's zoom as a game starts, 2x, 3x, 4x or 5x; the default is the
  last one used. The mouse wheel still zooms it while playing.
- **Wake of the Ravager's map edge**: how often the outer part of the sequel's wide map is drawn
  again: every frame (the default), or 20 or 15 times a second, for a PC on which the sequel's wide
  map runs slowly.
- **Show FPS**: two numbers in the picture's upper left corner, off by default. **FPS** is how many
  pictures the window shows a second, up to your screen's own rate. **Game** is how many new ones the game finished in
  that second: up to about 70 while the party walks, and few when little moves. **F12** switches them on and off
  while playing, and so does a controller's left stick pressed with RT held (from 0.3.1). The last one counts: what you
  choose there stays until you click this box again.
- **MT-32 ROMs**: **Choose a folder...** for the folder holding a Roland MT-32's ROMs of yours; the
  program then plays the music as on an MT-32. Neither program comes with them. **No ROMs** forgets
  the folder.
- **GUS patches**: Shattered Lands can play the music it came with for the Gravis UltraSound card,
  from patch files (`.pat`) of yours. **Choose a folder...** takes Gravis's own `ULTRASND\MIDI`
  folder (the game's own instrument map finds them by name); **Choose a .cfg file...** takes a patch
  set that comes with a TiMidity configuration, such as freepats or eawpats. The Loader comes with no
  patches. **No patches** takes the Loader's choice away. The line under the buttons says what is chosen.

  Shattered Lands' music on Dark Sun Recompiled comes from the first of these that works: MT-32 ROMs,
  then GUS patches, then the FM music. Wake of the Ravager's music is its CD's tracks either way.
- **Full log**: every line in the program's `dsun.log`, none left out, for a bug report (off by
  default: the log grows large).
