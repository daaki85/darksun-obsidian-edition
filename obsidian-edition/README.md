# Obsidian Edition

Obsidian Edition is a mod for the GOG releases of **Dark Sun: Shattered Lands** and its sequel, **Wake of the
Ravager**. It needs both games installed, whichever one you play. You start it with the **Dark Sun Obsidian Edition
Loader**, a window that starts the game with the mod and your options, and shows your party and every roll beside it.
The sequel has most of the mod, and your party can go on into it ([Wake of the Ravager](RAVAGER.md)).

**Where to start**

- **New here?** [Start here](https://github.com/daaki85/darksun-obsidian-edition#start-here), on the project's front
  page, has the five steps and the one download you need.
- **You have the mod's own download?** Double-click `Start Obsidian Edition.bat` and press **Play Shattered Lands**
  ([Running it](#running-it-windows)). It plays in DOSBox-X, which the Windows download brings, or on Dark Sun Recompiled
  if it finds that ([which engine starts](ENGINES.md#which-engine-starts)).
- **Never played it before?** [Your first evening](FIRST-EVENING.md) takes you from the title menu to your first fight,
  rest and save, click by click.
- **You have Dark Sun Recompiled 0.3.0 or newer?** The mod is in it: double-click `dsun` and click a game marked OBSIDIAN
  EDITION. It runs both games without DOSBox, in a 16:9 [wide view](RECOMPILED.md#the-wide-view), and is still an alpha
  ([the program and the mod](RECOMPILED.md#the-program-and-the-mod)).
- **Have an old save?** It loads, but [without some of the mod](#compatibility-with-older-saves). Start a **new game** to
  get all of it.
- **To learn the rules:** [the player's guide](PLAYER-GUIDE.md), without
  spoilers, with a [glossary](PLAYER-GUIDE.md#glossary) of THAC0, AC, PSP and
  the rest.
- [Make your own area](AREA-EDITOR.md) and connect it to a map in either game.
- **What runs the game:** [DOSBox-X or GOG's DOSBox](ENGINES.md) (which starts, how they differ, the picture and the
  music), or [Dark Sun Recompiled](RECOMPILED.md) (the wide view, its first start and its switches).
- **The Loader's window:** [its own page](LOADER.md): the tabs, the dice log, named saves, every
  switch of the Options tab, and accessibility.
- **If something goes wrong:** [When something goes
  wrong](#when-something-goes-wrong).
- **As web pages:** these pages are also the manual, web pages that link to each other, in the
  `manual` folder (open `manual/index.html`, or press the Loader's **Help** button) and
  [online](https://daaki85.github.io/darksun-obsidian-edition/), where they follow the work in progress. The bar at the
  top of every page has the pages in four menus, and a search box (or **/**) that finds a word anywhere in the manual, on
  the disk as online.
- **Everything in detail:** the contents below, and
  - the player's guide's other pages, without spoilers but for a few marked ones: [characters](CHARACTERS.md) (making a party,
    the classes, kits and levels), [magic](MAGIC.md) (spell slots, spells, status effects and resting) and
    [playing with the mod](PLAYING-WITH-THE-MOD.md) (the screens, keys, saves, day and night and game speed);
  - [features and rules](FEATURES.md): everything the mod changes, with a switch on the Options tab or
    without, one short entry each;
  - [outfits and portraits](OUTFITS.md): every class outfit the party wears and every inventory
    painting, race by race;
  - [kits](KITS.md): every kit's gains, costs and starting gear;
  - [Wake of the Ravager](RAVAGER.md): the sequel from the Loader, your party taken across, and the mod there;
  - [weapon specs](WEAPON-SPECS.md): weapon specialization, who picks what, and the attacks a round;
  - [items](ITEMS.md) (spoilers): every item and where it is, and [Wake of the Ravager's items](ITEMS-RAVAGER.md)
    (spoilers), the sequel's;
  - [creatures](CREATURES.md) (spoilers): every one, its size, and whether cahulaks (two weighted heads on a rope) can tangle it;
  - [people](PEOPLE.md) (spoilers): the mod's new people and scenes in the slave pens, the arena, on the road to the Grey Isles, on the Isles and in the City of Draj;
  - [the game's bugs, fixed](GAME-BUGS.md) (some spoilers): every bug of the original game the mod mends;
  - [the dice log, line by line](DICE-LOG.md): how to read it, and every kind of line;
  - [how the game works, and the manual's rules](HOW-THE-GAME-WORKS.md), from its code;
  - [the patch notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/PATCH-NOTES.md):
    what the mod adds and changes from the original game, and its main bug fixes; also in the
    release's folder as a page of the manual, `manual/changes.html`, and beside the zip on the
    Releases page as `patch-notes.html`, with a button that copies them for a forum;
  - for developers, [the development notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md).

## Contents

- [What it does](#what-it-does)
- [Requirements](#requirements)
  - [Suggested system requirements](#suggested-system-requirements)
- [Running it (Windows)](#running-it-windows)
  - [One-time setup](#one-time-setup)
  - [Every time you play](#every-time-you-play)
  - [Other ways to start](#other-ways-to-start)
- [DOSBox-X or GOG's DOSBox](#dosbox-x-or-gogs-dosbox)
- [Dark Sun Recompiled](#dark-sun-recompiled)
- [Files, backups and recovery](#files-backups-and-recovery)
  - [Where your saves are](#where-your-saves-are), [what the mod writes](#what-the-mod-writes)
- [Updating](#updating)
- [Compatibility with older saves](#compatibility-with-older-saves)
- [Uninstalling](#uninstalling)
- [When something goes wrong](#when-something-goes-wrong)
  - [Troubleshooting](#troubleshooting)
  - [Known issues](#known-issues)
  - [Crash, freeze and item reports](#crash-freeze-and-item-reports)
  - [Reporting a problem](#reporting-a-problem)
- [Version, licence and credits](#version-licence-and-credits)

## What it does

Ten families of changes, each one line here; [Features and rules](FEATURES.md) has every one in a
short entry, and the Loader's **Options** tab has [a switch for some of
them](LOADER.md#the-options-tab-at-a-glance). Most are always on.

- **Shows what the game keeps hidden:** [the dice log](LOADER.md#the-dice-log), [the
  journal](LOADER.md#the-journal-tab), a combat log and names on the map, THAC0 and saves on the game's screens.
- **Brings the rules closer to AD&D:** over twenty [rule changes](FEATURES.md#rule-changes), most always on.
- **More ways to build a character:** weapon specialization, [kits](KITS.md) (a
  class's specialities), STORE and RECALL to keep a roll and bring it back, fuller starting gear.
- **Expanded play:** thieves' AD&D skills, shop prices by the party leader's CHA, and magical items you
  sold to buy back.
- **More of Athas:** new spells, people, a quest, a last arena bout and new items ([with
  spoilers](FEATURES.md#new-content)). In Shattered Lands, a road leads from the elven slavers' camp
  to the Grey Isles, SSI's dropped expansion, in four acts ([the Grey Isles](FEATURES.md#the-grey-isles)). After the last battle the party can go back to
  the city it escaped from, for a last chapter ([the City of Draj](FEATURES.md#the-city-of-draj)).
- **Graphics:** [class outfits](OUTFITS.md), gear on figures, shadows, dust, shining magic items, [day
  and night](FEATURES.md#day-and-night) with lights.
- **A wide view:** both games in 16:9 on [Dark Sun Recompiled](RECOMPILED.md#the-wide-view), an alpha.
- **Quality of life:** [controls](FEATURES.md#controls), [quick saves](FEATURES.md#quick-save-quick-load-and-autosave),
  more saves, [game speed](FEATURES.md#game-speed), [reports](#crash-freeze-and-item-reports).
- **Fixes the game's bugs:** dozens, always on ([the list](GAME-BUGS.md)).
- **Wake of the Ravager too:** the sequel with most of the mod, and your party taken across
  ([Wake of the Ravager](RAVAGER.md)).

**What it changes on your computer:** the Loader patches copies of the games' programs and data,
never the originals. In the games' folders it sets the starting sound volumes in each roster (`CHARSAVE.GFF`, the game's
list of your characters), and converts Wake of the Ravager's roster and saves for the mod when you start it from the Loader, a
copy of each kept ([files, backups and recovery](#files-backups-and-recovery) lists what the mod writes, and where).

## Requirements

- **Both games installed**: Dark Sun: Shattered Lands and Dark Sun: Wake of the Ravager, whichever one you
  play. The mod takes pictures from the files of both. GOG and Steam sell the two together, so you probably own both
  already. The game you play must be the GOG release (below); for the other any copy will do, GOG's, Steam's or
  the original disc's. The Loader looks beside the game you start and in GOG's and Steam's usual folders. If it
  can't find one, it says which when you press Play: answer **Yes** and choose that game's folder, and the
  Loader remembers it. **No** starts nothing and changes nothing, your saves included.
- **Windows** and the **GOG release** of Dark Sun: Shattered Lands (its
  `DSUN.EXE` is 611,408 bytes; with another version the Loader starts the
  original game, without the mod, and says why). The Loader runs it in DOSBox-X, which
  comes with the mod (the `dosbox-x` folder), or in the DOSBox that comes with the GOG release if
  you choose it on the Options tab ([the engine](#dosbox-x-or-gogs-dosbox)).
- **64-bit Python 3.8+** (32-bit Python can't read 64-bit DOSBox's memory),
  with no extra packages. The `.bat` files offer to install it
  ([One-time setup](#one-time-setup)).
- **Linux**: **Play Shattered Lands** works there, dice log included, with [DOSBox-X as the
  engine](#dosbox-x-or-gogs-dosbox), and needs no root (**On Linux**, below, has the steps). You need:
  - the game's files: the folder holding `DSUN.EXE`, with the starting files in it (GOG's `DOSBOX`
    folder isn't used);
  - your own **DOSBox-X 2025.01.01 or later** (Ubuntu 24.04's package, 2024.03.01, is too old);
  - Python 3.8+ with tkinter (`python3-tk` on Debian and Ubuntu);
  - a `/dev/shm` or temp folder your user can write to (the Loader keeps a 32 MB file there while
    the game runs);
  - for music, a soundfont (`.sf2`).

  The `.bat` files and the Python install are Windows only. Without DOSBox-X the window can still show the party of a DOSBox
  you start yourself, given root or `kernel.yama.ptrace_scope=0`, but the dice log can't follow it.
  macOS: [not run yet](ENGINES.md#what-has-been-tried).
- **The mod's own pages in the game** (the [Journal](PLAYING-WITH-THE-MOD.md#the-journal-in-the-game), the [world
  map](PLAYING-WITH-THE-MOD.md#the-world-map), the calendar and the keys, opened from the game menu). Over a game
  in DOSBox they are a window of the Loader's, which needs Tk. On Linux or macOS,
  run `python3 -m tkinter` with the Python you use for the Loader to check that a test
  window opens. On macOS the Python installer from python.org includes Tk. On Linux
  with X11, `xdotool` lets the Loader return the mouse to DOSBox after **Done**.
  Dark Sun Recompiled draws them in the game's window, without Tk.
- **What each game takes from the other**, as it starts: in Shattered Lands the
  [6th-level priest spells](FEATURES.md#6th-level-priest-spells) take their icons, and Blade
  Barrier and Wall of Thorns their pictures on the map, from Wake of the Ravager; so do the
  weapons taken from it and the great axes their inventory icons (in the game's colours, each head
  in its material). The sequel takes figures, screens and icons from Shattered Lands. The Options tab's
  **Wake of the Ravager** section says where the sequel was found, and **Choose its folder...** points the
  Loader anywhere else.

**On Linux**, step by step:

1. Install Python with tkinter (`sudo apt install python3-tk` on Debian and Ubuntu). `python3 -m
   tkinter` must open a small window.
2. Get DOSBox-X 2025.01.01 or later: your distribution's package if it is new enough, or build it from
   `dosbox-x-source-....tar.gz`, beside the mod's zip on the [Releases
   page](https://github.com/daaki85/darksun-obsidian-edition/releases/latest) (its `BUILD.md` has the
   steps). A Flatpak or Snap is [untried](ENGINES.md#what-has-been-tried).
3. Copy both games' whole folders somewhere safe, your saves with them. Then unzip the mod into a folder
   you can write to. The game's folder must be writable too, and its path without accented letters (spaces are fine).
4. If you unpacked GOG's installer with `innoextract`, copy the starting files into the folder that
   holds `DSUN.EXE`. In that folder: `cp -n __support/save/* .` (Wake of the Ravager's the same).
5. In the mod's folder, start the Loader: `python3 -m dsloader view`.
6. **Before the first Play**, open the Options tab's **What runs the game** section, press **Choose the
   DOSBox-X program...** and pick yours. The line under the engine must name it.
7. Press **Play Shattered Lands**. The Loader has no usual places to look in on Linux, so the first time
   it asks for the folder that holds `DSUN.EXE`, and then for Wake of the Ravager's unless that is beside it.

### Suggested system requirements

DOSBox runs the whole game on one processor core, so what counts is the speed of
a single core, not how many there are. By [game speed](FEATURES.md#game-speed)
setting. These are estimates, not tested limits. Each setting's cycles differ between GOG's DOSBox
and DOSBox-X: [speed presets by engine](PLAYING-WITH-THE-MOD.md#speed-presets-by-engine).

| Game speed | Processor (one core's speed), an estimate | Memory |
|---|---|---|
| As the game ships | anything that runs the game | 2 GB |
| Faster | a dual-core from about 2010 on, 2 GHz or more (Intel Core i3 or AMD Phenom II) | 4 GB |
| Fastest (the default) | a processor from about 2015 on, 3 GHz or more (Intel Core i5 or AMD Ryzen) | 4 GB |

On Dark Sun Recompiled, which runs the game as a program of its own, the game speed setting doesn't apply.

The Loader itself (Python and its window) needs about 100 MB of memory and
little processor time. A screen of 1920×1080 or more shows the game's window
at **Triple** size beside the Loader's; on a smaller one choose **Double**.
Fastest, the default, draws nearly every frame in time and is the smoothest.
If the computer can't keep up, the sound crackles or stutters and the game
slows instead of speeding up: choose the next setting down.

## Running it (Windows)

These are the steps for the mod's own download, which plays in DOSBox. With Dark Sun Recompiled's download, the five
steps of [Start here](https://github.com/daaki85/darksun-obsidian-edition#start-here) are all you need.

**Do you have Dark Sun Recompiled too?** The Loader plays on it when it finds it. For DOSBox, choose **DOSBox-X** on the
Options tab, under **What runs the game**, before you press **Play**. The two may read [different copies of a save
slot](#where-your-saves-are).

### One-time setup

1. Download the latest release,
   `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip`, from the [Releases
   page](https://github.com/daaki85/darksun-obsidian-edition/releases), and
   unzip it into any folder you can write to (not `C:\Program Files`): the files you need are in its
   `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>` folder. (Or the project
   as it stands: on its GitHub page click **Code → Download ZIP**; the files are
   then in its `obsidian-edition` folder.)
2. **Back up your saves**, before you double-click any of the `.bat` files: two of them start a game
   straight away. Copy each game's whole folder somewhere safe, the one with `DSUN.EXE` in it. Your saves
   (`SAVE*`) and characters (`CHARSAVE.GFF`) are in it, or in its `cloud_saves` folder. Later the mod
   adds saves of its own (`SAVB*`, `SAVC*`, `SAVD*` and `SAVQ*`); which folder each engine reads is in
   [where your saves are](#where-your-saves-are). The Loader never changes the game's programs or data,
   but the patched game writes your saves. With the Options tab's *New items* on (the default) a save can
   hold item types the original game doesn't have: load such a save with the Loader. To go back to the
   original game, start it the GOG way and load a save from before the mod.
3. **Get Python.** Double-click `Start Obsidian Edition.bat`. It checks for a 64-bit Python 3.8 or later.
   If there is none, it asks whether to install it with Windows' own package manager (winget): that
   downloads the official, signed installer from python.org, for your user
   only, with no administrator rights. Answer **Y**: when it's done, the `.bat`
   file carries on by itself; only if it says "Python is installed, but this
   window doesn't know yet", close it and start the `.bat` file again. (If you'd rather do it yourself, or winget isn't
   there, install the 64-bit Python from <https://www.python.org/downloads/>
   and tick **"Add python.exe to PATH"** on the installer's first screen.)

**"Open File - Security Warning"** ("The publisher could not be verified") comes up for any `.bat`
unzipped from a download. Check that you downloaded the zip from this project's GitHub page, then
press **Run**. The Loader then takes the download mark off the files in its own folder, so Windows
normally doesn't ask again. If it couldn't change a file (one in use, or a folder it may not write
to), Windows can ask again for that file. You can also tick **Unblock** in the zip's Properties
before unzipping. The `.bat` files and the Python in `dsloader` are plain text, and so are the
sources of the four small DOS programs in `dos` ([DEVELOPMENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md)).

### Every time you play

1. Double-click **`Start Obsidian Edition.bat`** in that folder. The Loader
   opens, with a **Start here** panel that says what to press and whether both games are found.
2. On its **Options** tab, pick what you want: the new content, a few rules,
   how much the combat log says and so on. The defaults are a good start (see [The Loader's
   window](LOADER.md#the-loaders-window) and [Rule changes](FEATURES.md#rule-changes);
   the rest is always on). They're remembered for next time.
3. Press **Play Shattered Lands** (top left).

That starts Shattered Lands ([in DOSBox-X, GOG's DOSBox or Dark Sun Recompiled](ENGINES.md#which-engine-starts))
with the dice log helper loaded and your options in force, and the Loader attaches to it once the game is up.
Your saves are the same ones the game normally uses ([where your saves are](#where-your-saves-are)). The first time, it looks
for the game in the usual GOG folders; if it can't find it, it asks you where
the game is installed and remembers the answer.

DOSBox opens in a window three times the game's size (960x720). **Game
window** at the top of the Loader picks **Single**, **Double**, **Triple**,
**Quadruple** or **Full screen** from the next start; while playing, full screen is F11 and F
together in DOSBox-X on Windows (F12 and F elsewhere) and Alt+Enter in GOG's DOSBox. Quadruple has
DOSBox stretch its window with OpenGL; if your graphics driver doesn't take to that, pick Triple.
When Dark Sun Recompiled is the engine, the list offers its wide view's 16:9 **Wide** sizes instead
([the sizes](LOADER.md#settings-restore-defaults-leaves-alone)); F11 or Alt+Enter switches to full screen while playing.

The Options tab's other choices for the start: [the picture](ENGINES.md#the-picture), [the music
device](ENGINES.md#the-music-device) and [Dark Sun Recompiled's switches](RECOMPILED.md#its-switches-on-the-options-tab).

Start a new game, or load one. Kits, fuller starting gear and much of the new content come [only with a new
game](#compatibility-with-older-saves). The party's stats fill in by themselves on the **Characters** tab, and
rolls appear in the **Dice log** tab as they happen.

### Other ways to start

Every way of starting from this folder keeps the dice log. With the game started the normal way
instead (GOG's own shortcut), the Loader still shows the party, but the dice log will say the game
was started without it.

**Just the game, with the in-game additions, no Loader window:** double-click
**`Play Shattered Lands (no Loader window).bat`**, or **`Play Wake of the Ravager (no Loader window).bat`** for the sequel
(its folder found as for the Loader's button, below). The dice log runs unseen and stops
when you close DOSBox. It uses the switches on the Loader's Options tab as you
last set them (the combat log's level, the Look box, the few rules with a
switch); the new items, the new people and the cooked vulture are there too.
If anything goes wrong it tells you in a message box and writes the details to
`play.log`. Only one Loader (a window, or a start with no Loader window) can start or follow the
game at a time, from this folder or another version's: a second one says which has it and leaves the game
alone. A Loader from before 3.0.0 and the game's own shortcut don't check, so
[don't run them at the same time](#updating).

**Wake of the Ravager:** the Loader's **Play Wake of the Ravager** button, beside
**Play Shattered Lands**, starts the sequel (found
as above, or the folder chosen on the Options tab) in the same engine as Shattered Lands
(DOSBox-X, or its own GOG DOSBox), with the mod's fixes, rules, in-game additions
and the Loader's tabs ported to it ([what comes
across](RAVAGER.md#taking-the-party-to-wake-of-the-ravager)). Not found,
the button asks for its folder. **Each start converts
the sequel's roster and saves** in its folder for the mod (each file kept first as `NAME.42H`); after
that they load only from the Loader until you convert them back ([your sequel saves are
converted](RAVAGER.md#your-sequel-saves-are-converted)).

**Checking a save file:** drag a save file onto **`Show Save.bat`** to see the party it holds,
Shattered Lands' or Wake of the Ravager's. Which folder the game reads depends on the game and the
engine: [where your saves are](#where-your-saves-are). Which file is which page and slot: [saving and
loading](PLAYING-WITH-THE-MOD.md#saving-and-loading).

**From a command prompt** in this folder, `py -3-64 -m dsloader play` starts Shattered Lands with no Loader
window, and `play --ravager` the sequel. `launch` in place of `play` opens the Loader's window too.
`--fullscreen`, `--windowed` and `--window-scale` (1 to 4, the **Single** to **Quadruple** sizes) set the game
window, and are remembered. A folder can follow `--ravager`: the sequel's, when the Loader doesn't find it.

**Without DOSBox:** see [Dark Sun Recompiled](#dark-sun-recompiled).

## DOSBox-X or GOG's DOSBox

The game needs an emulator of an old PC. The mod runs it in [DOSBox-X](https://dosbox-x.com) whenever
there is one, and in the DOSBox 0.74 of GOG's release otherwise. The Windows download comes with
DOSBox-X; on Linux and macOS you install it yourself (2025.01.01 or later). Choose between them in the Options tab's
**What runs the game** section, from the next start.

[DOSBox-X or GOG's DOSBox](ENGINES.md), a page of its own, has the rest: [which engine
starts](ENGINES.md#which-engine-starts), [why DOSBox-X](ENGINES.md#why-dosbox-x), [what
differs](ENGINES.md#what-stays-and-what-differs), [the picture](ENGINES.md#the-picture) (plain,
scanlines, TV or sharp) and [the music device](ENGINES.md#the-music-device).

## Dark Sun Recompiled

![Shattered Lands on Dark Sun Recompiled's 16:9 wide view: a fight in Mikquetzl's temple, the combat log at the bottom right](docs/recompiled-wide-view.png)

[Dark Sun Recompiled](https://github.com/daaki85/darksun-recompiled) runs both games without DOSBox, in
a 16:9 wide view. It is **still an alpha**: the opening areas of each game have
been played through on it and only parts of the rest, so it may stop with an error. Keep your DOSBox
installation and [back up your saves](#files-backups-and-recovery).

From 0.3.0 its download has this mod in it, so that one download is enough ([Start
here](https://github.com/daaki85/darksun-obsidian-edition#start-here)). To play on it from this folder instead, with the
options, named saves and Journal you have here, unzip `darksun-recompiled-windows-x64.zip` (on Linux, unpack its
`.tar.gz`) into this folder, the one with `Start Obsidian Edition.bat`. From then on **Play** starts it instead of
DOSBox, unless you choose another in the **What runs the game** section. The first start builds the game from your own
copy, a few minutes.

[Dark Sun Recompiled](RECOMPILED.md), a page of its own, has the rest: [keeping the program elsewhere,
its saves and its first start](RECOMPILED.md#the-program-and-the-mod), [the wide
view](RECOMPILED.md#the-wide-view) screen by screen, and [its switches on the Options
tab](RECOMPILED.md#its-switches-on-the-options-tab).

## Files, backups and recovery

**Back up before you switch engines, update or uninstall.** Copy the save and roster files from
Shattered Lands' game folder and, if it has one, its `cloud_saves` folder, and the same two
from Wake of the Ravager's. If you started Wake of the Ravager from the Loader, keep playing it with the Loader,
on any engine. To play the sequel without the Loader again, [convert its saves
back](RAVAGER.md#your-sequel-saves-are-converted) while the Loader is still there. Converting back
drops the weapon specs.

### Where your saves are

Do you start the mod through RecompLauncher, or with a data folder (`--data`)? Then the table's third row is yours, for
either game. The rows that name a game's own folder are for every other start.

| The game, and how it runs | Where its saves are | What can load them |
|---|---|---|
| Shattered Lands in DOSBox-X or GOG's DOSBox (from the Loader, or GOG's way) | The game folder's `cloud_saves` folder, if it has one (GOG's release makes it). A slot that isn't there is read from the game folder. With no `cloud_saves` folder, the game folder. | The mod, on any engine. The original game reads only page 1 of the save window (`SAVE*`, its own ten saves), and only a save with none of the new items. The other pages (`SAVB*`, `SAVC*`, `SAVD*`, `SAVQ*`) need the mod. |
| Shattered Lands on Dark Sun Recompiled, with no data folder | The game folder only. An older copy of the same slot may still be in `cloud_saves`, from a game in DOSBox. | As above. Check which copy is the newer before you move or replace a slot. |
| Either game with the mod on Dark Sun Recompiled (0.3.0 or later), started by RecompLauncher or with a data folder | That data folder's `saves/shatteredlands-obsidian` or `saves/wakeofravager-obsidian`. A save that only the game folder has, or its `cloud_saves`, is copied there when the mod starts. If both have a save in one slot, Shattered Lands gets the newer, and the Loader names the other; Wake of the Ravager gets the game folder's. If you save in that slot in the game folder again, say in DOSBox, the next start copies the new save, and keeps the first copy beside it as `NAME.BAK`. If you have saved over the copy, yours stays, and the Loader names the other. The game folder isn't changed, so a save you take out of the data folder comes back while the game folder still has it (one from `cloud_saves` doesn't). | The mod, on any engine, once the save is copied to the folder that engine reads. |
| Wake of the Ravager from the Loader, on any engine, with no data folder | The sequel's own folder. A save GOG's shortcut keeps in its `cloud_saves` folder is copied here at the start, if its slot here is empty. If GOG's game saves in that slot again, the next start copies the new save, and keeps the first copy beside it as `NAME.BAK`. If you have saved over the copy, yours stays, and the Loader names the other. A copy you take out of this folder comes back only when GOG's game saves in that slot again: to get it sooner, copy it from `cloud_saves` yourself. Each start converts the roster, `DARKRUN.GFF`, `DARKSAVE.GFF` and the saves there, the quick saves too. | Only the Loader, until you convert them back. |
| Wake of the Ravager without the Loader, GOG's way | GOG's setup puts the `cloud_saves` folder over the sequel's, as it does Shattered Lands', so look in both. The Loader copies such a save into an empty slot by itself. To play one whose slot is taken, or on Dark Sun Recompiled without the mod, copy it from `cloud_saves` into the sequel's folder (keep a copy of any file it would replace). | As the next row. |
| Wake of the Ravager on Dark Sun Recompiled without the mod | The sequel's folder only, the files in the game's own form. | The plain sequel. A file the Loader converted must be [converted back](RAVAGER.md#your-sequel-saves-are-converted) first, or put back from a backup. |

`Show Save.bat` shows the party in any of these files ([other ways to start](#other-ways-to-start)).
The Loader's [named saves](LOADER.md#named-saves) are copies of the manual saves on pages 1 to 4, not
of the QUICK page's quick saves and autosaves.

### What the mod writes

The first rows are in the Loader's own folder. From **your saves** on they are in the games' folders:

| File or folder | What it holds |
|---|---|
| `settings.json` | your options, and what the Loader remembers (who has had their pockets picked, speakers' names); if it is ever damaged, it is kept as `settings.json.bad` (then `settings.json.bad-2` and on, none written over) and the defaults used |
| `crash-logs` | crash, freeze and item reports |
| `Named saves` and `Named saves (Wake of the Ravager)` | a copy of each save under the name you gave it, made while the Loader's window is open or a game started with no Loader window runs: one a slot. In it, `Earlier saves` has what the slots held before, by date. The Loader deletes none of them: delete the ones you don't need yourself. Copies from before 3.0.0 can be there as `Replaced - ...` |
| `Journal` | the journal: everything said and every reward, for every game played, and the quests as last read from the game ([the Journal tab](LOADER.md#the-journal-tab)) |
| `dosbox_dicelog.conf` | DOSBox's settings for the game the Loader starts, written at each start |
| `dosbox-x` | [DOSBox-X](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x): on Windows the program itself (`dosbox-x.exe`, with its licence `COPYING.txt` and `SOURCE.txt`, where its source is); with it as the engine, its settings for the game (`obsidian.conf`), what it printed (`dosbox-x.log`) and anything it writes itself; and, while the game runs, a 32 MB file `obsidian-edition-....mem` in `/dev/shm` or the temp folder, removed when the game ends |
| `area-test-saves` | only from the area editor's [**Test from here**](AREA-EDITOR.md): your saves while a test runs, put back when it ends (or at the next start, if it was cut short). `made-in-test` in it keeps what was saved during your tests, and `from-before` your saves from before one, by name, if the Loader can't be sure the folder is still the tested game's or one of the kept copies is damaged |
| `area-recovery-....json` | only from the area editor: a copy of a map not saved yet, offered at its next start if the editor was cut off; and beside it a small `area-editor-....lock`, by which the Loader knows that the editor still runs |
| `play.log` | what went wrong, when the game was started with `Play Shattered Lands (no Loader window).bat` or `Play Wake of the Ravager (no Loader window).bat` |
| `dos` | the Loader's helpers, and the patched copy of the game (`DSUNLOG.EXE`) with copies of its data; `PREPCACHE.JSON` notes what each copy was made from, so a copy whose game files, options and mod version are unchanged is kept for the next start instead of being made again. Some files in it are yours ([updating](#updating)): `RAVITEMS.GFF`, the items made for Wake of the Ravager when a party is taken across, and `sl-area-items.json` and `wotr-area-items.json`, the numbers of the items you made for maps of your own |
| `game.lock`, `settings.lock` | the first keeps a second window of this Loader off the game being played, the second keeps two of them from saving your options at once. They stay there, empty |
| `layouts`, `.dsloader-search.json` | only from the Memory tools ([DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#mapping-memory)) |
| your saves, in the game folder and its `cloud_saves` if it has one | page 1 in the game's own `SAVE` files, pages 2 to 4 as `SAVB`, `SAVC` and `SAVD`, the quick saves and autosaves as `SAVQ` |
| `CHARSAVE.GFF`, beside them | your characters. The Loader sets two volumes in it at each start. The sound effects' goes a notch up for DOSBox-X and back for GOG's DOSBox and Dark Sun Recompiled; one you chose in the game stays. A music volume above the game's own 100 goes back to 100: an earlier Loader left 159 there, which played as 100 but spoiled the game's music bar |
| `sl-area-numbers.json`, in the game folder | only if you made maps of your own: the numbers your saves know those maps' people and things by. Keep it there: a new version of the Loader reads it |
| `quick-saves.json`, beside the saves of either game | the order the quick saves and autosaves were made in |
| `obsidian-edition.lock`, there too | tells a Loader from another folder to leave the game alone while this one or its game runs. It stays there afterwards, empty; you can delete it once no Loader and no game is open |
| `obsidian-edition.area-test-...`, there too | only while an area editor's test runs or its saves wait to be put back: by it the Loader knows the folder again if you move it |
| Wake of the Ravager's folder | its roster (`CHARSAVE.GFF`, where the sound effects' starting volume is set to full, a volume you chose staying; the same in a `CHARSAVE.GFF` in its `cloud_saves`, with no copy kept), `DARKRUN.GFF`, `DARKSAVE.GFF` and saves, converted for the mod at each start from the Loader, each kept first as `NAME.42H`; `CHARSAVE.GFF.BAK`, `.BAK-2` and on, the roster from before each party transfer ([your sequel saves are converted](RAVAGER.md#your-sequel-saves-are-converted)); `RAVITEMS.GFF`, the items the Loader made for a party taken there (a damaged one is kept as `RAVITEMS.GFF.damaged-1`); `cloud-saves.json` and `copied-saves.json`, which saves were copied here from `cloud_saves`, and an older copy of such a save as `NAME.BAK`; and, for your own maps, `wotr-area-numbers.json`, as Shattered Lands' above |

Page 1's saves (`SAVE*`) and `CHARSAVE.GFF` of Shattered Lands load in the original game as long as they
hold none of the new items ([back up your saves](#one-time-setup)); the extra pages (`SAVB*`, `SAVC*`,
`SAVD*`, `SAVQ*`) are read only by the mod's patched game. Wake of the Ravager's converted files load
only from the Loader ([where your saves are](#where-your-saves-are)). On Dark Sun Recompiled
[people breathe as they stand](RECOMPILED.md#figures-that-move-while-they-stand). If you load a save made there in the
original Shattered Lands, somebody may be out of sight until they move. The mod shows everyone, on any program.

## Updating

1. Close the game and the Loader. [Back up your saves](#files-backups-and-recovery). Do you use the [area
   editor](AREA-EDITOR.md), or a map that somebody made with it? Then look at three things in the old version first:
   - **A game saved on a map of your own.** The mod's own maps take Shattered Lands' areas 1, 12, 16, 19, 20, 21, 22, 24,
     25, 36, 37 and 49 (the Grey Isles) and 11, 38, 40, 41, 42, 46, 47, 48 and 50 (the City of Draj). The new version
     leaves out a map of yours with one of these numbers. If a game is saved on such a map, load it in the old version,
     leave the map and save.
   - **A test that was cut short.** If the old Loader's `area-test-saves` folder has a `saves.json`, open the old Loader
     once more: it puts your own saves back.
   - **A map you hadn't saved.** If the old Loader's folder has an `area-recovery-....json`, open its area editor once
     more: it offers you the map.

   Then close the old version again.
2. Unzip the new release into a new, empty folder. The Loader's title bar shows which version you are playing.

   Do you play on [Dark Sun Recompiled](#dark-sun-recompiled)? Update it too: from 3.0.0 the mod needs Dark Sun Recompiled
   0.3.0 or newer, and the program's 0.2.7 and older can't play it. From 0.3.0 the program's download has the mod in it,
   so that download is the whole update, and its `obsidian-edition` folder is the new Loader folder. When you click a game
   marked OBSIDIAN EDITION, the program asks about your old Loader folder, and **New version** does step 3 for you. It
   finds that folder, whatever its name, inside its own, beside it, or beside the folder that holds it. With the old one in
   `C:\Games`, both `C:\Games\darksun-recompiled` and `C:\Games\Recompiled-0.3.1\darksun-recompiled` will do. **If it
   doesn't ask**, it didn't find the old folder: do step 3 yourself.
3. Copy these files and folders from the old Loader folder into the new one, those that are there:
   - `settings.json` keeps your options.
   - **Named saves** keeps the named copies of manual saves, the ones in its `Earlier saves` folder and the
     `Replaced -` copies of older versions. Any of them can be the only remaining copy of a save.
   - **Named saves (Wake of the Ravager)** keeps the sequel's.
   - **Journal** keeps your journal history and the last quest reading. Each game save
     contains a reference to its journal history here.
   - `dos/sl-area-items.json` and `dos/wotr-area-items.json`, **if you made items in the [area editor](AREA-EDITOR.md)**,
     keep the numbers your saves know those items by. Without them an item of yours can turn into another one. Copy them
     into the new `dos` folder before you first start the new Loader. (From 3.0.0 on the Loader keeps the numbers beside
     your saves too, and finds them there.)
   - `dos/RAVITEMS.GFF`, **if you have taken a party to Wake of the Ravager**, keeps the items the
     Loader made for it: without it the party loses them. (From 3.0.0 on the Loader keeps a copy beside the sequel's
     saves too, and finds it there by itself.) Copy this one file into the new `dos` folder;
     the rest of `dos` is made again at each start.
   - `area-test-saves`, if it is still there, keeps your saves from before a map's test that was cut short and what was
     saved during your tests: the only copies of them.
   - Your own areas from the [area editor](AREA-EDITOR.md), in `areas/sl` and `areas/wotr`: copy
     only your own `.json` files. The new release brings its own: the Grey Isles' twelve
     (`cliff.json`, `collapsed-tunnel.json`, `curse-ruins.json`, `druids-isle.json`, `elven-pass.json`,
     `far-sands.json`, `fear-maze.json`, `giants-isle.json`, `merchants-isle.json`, `skimmer-crossing.json`,
     `tribe-village.json` and `tsalaxa-outpost.json`) and the City of Draj's nine
     (`draj-arena.json`, `draj-fields.json`, `draj-hemp.json`, `draj-market.json`, `draj-pens.json`, `draj-pyramid.json`, `draj-sewers.json`,
     `draj-teaquetzl.json` and `draj-villa.json`).
   - `settings.json.bad` and numbered copies (`settings.json.bad-2` and on), if any, are options the
     Loader couldn't read. Keep them until you have mended them or no longer want them.
4. Your old [Dark Sun Recompiled](#dark-sun-recompiled) folder, if you have one, holds `dsun.ini`: your settings for the
   window and the music, and where your games are. Copy it into the new `darksun-recompiled` folder. The new program
   builds each game again at the first start.
5. From now on use the new Loader only. Never have the old one, or the game's own shortcut, open while the new
   one runs the game: two at once change the same saves and characters and can write over each other's.
6. **If you have maps of your own**, press Play and look for the Loader's line "Started without ...". It names each map
   it left out, and why. Is it because the mod uses the map's number now? Then open the map in the new area editor: it
   offers to give it free numbers, and its items stay what they are in your saves. Was a save from 2.21.7 or older made
   on a map of your own, or in an area with a door to one? Then let the party leave that area and come back once: the
   people, doors and talk of your maps have other numbers now. Until then the door does nothing.
7. Check before you delete the old Loader folder: open a known save from the new Loader and check
   that its journal history appears; open each game's named-save folder and check that your backups
   are there; with a party in Wake of the Ravager, check that its items are still there.

Your game saves and characters stay where they were ([where your saves are](#where-your-saves-are)).
Wake of the Ravager's saves stay converted: the new Loader reads them.

## Compatibility with older saves

A save from the original game or an earlier version of the mod loads in this one. It plays with every
fix and rule change from the moment it is loaded (what an old bug already did stays in it). Kits,
fuller starting gear and much of the new content come only with a new game, and new gear only in
areas the save hasn't been to. The road to the Grey Isles opens in an older save too. A save made on
the elven slavers' map needs the party to leave it and come back first. You can save on the
Grey Isles' maps as well: their people, doors and talk keep the same numbers from one release to the next, so
the save still finds them after an update. The City of Draj opens in an older save too, once its last battle is won.
A save made in Teaquetzl, the fields, the sewers or the slave pens needs the party to leave the map and come back first.

A save made with a newer version may not load, or may play wrongly, in an older one: one made with
3.0.0 can hold places and items that 2.21 and earlier don't have. Each release that changed what a
save holds explains this in [its release
notes](https://github.com/daaki85/darksun-obsidian-edition/releases), with what follows an older save.

Wake of the Ravager's saves are converted at each start from the Loader, and then load only from the
Loader: [your sequel saves are converted](RAVAGER.md#your-sequel-saves-are-converted) says how to
turn them back.

## Uninstalling

1. Close the game and the Loader.
2. Keep what you want of the Loader's own files ([what the mod writes](#what-the-mod-writes)): the
   **Named saves** folders (with all in them), **Journal**, `area-test-saves` if it is there, your own areas in `areas` and, with a party taken to
   Wake of the Ravager, `dos/RAVITEMS.GFF`. Back up your game saves too, from every folder in [where
   your saves are](#where-your-saves-are).
3. If you played Wake of the Ravager from the Loader and want to play it without the mod, **convert
   its saves back now**, while the Loader is there to do it ([your sequel saves are
   converted](RAVAGER.md#your-sequel-saves-are-converted)). The weapon specs are dropped. Each file is
   copied first as `NAME.48H` (the `NAME.42H` copies are from before it was converted for the mod). Start the plain sequel and check that the party and the save you want
   are there.
4. Keep your own copy of the saves as well: a later start from the Loader converts them again, and
   its `.42H` copies replace the older ones.
5. Then delete the Loader's folder.
6. In the sequel's folder, the `.42H` and `.48H` copies and those of `CHARSAVE.GFF.BAK` can go once your saves load.
   So can `cd` (90 MB), which Dark Sun Recompiled unpacked there, if you don't play the sequel on it.

Shattered Lands' saves need no converting: see [what the mod writes](#what-the-mod-writes) for which
of them the original game reads.

## When something goes wrong

### Troubleshooting

- **Windows warns about the `.bat` file** ("Open File - Security Warning"):
  see [One-time setup](#one-time-setup).
- **Windows or an antivirus program warns about the Loader.** A SmartScreen notice
  ("Windows protected your PC") says only that the program isn't signed by a known
  publisher: it isn't a virus detection. If an antivirus program reports a detection,
  don't override it: stop, and report it on the [issues page](https://github.com/daaki85/darksun-obsidian-edition/issues) with the Loader's version,
  where you downloaded it and the alert's exact name.
- **My saves look empty, or older than I left them.** Don't save into a slot that looks empty:
  it may write over the copy you want. Close the game. Check which game you started, on which engine
  and with or without the Loader, and look in the folder [where your saves are](#where-your-saves-are)
  for that case. Back up both of Shattered Lands' folders (the game folder and `cloud_saves`). Drag the
  likely files onto `Show Save.bat` to see which party each holds, and check its file time. Only then
  copy the right one into place, or put a named copy back with **Put a save in a slot...** ([named
  saves](LOADER.md#named-saves); quick saves and autosaves have no named copies). For Wake of the
  Ravager, a save the Loader converted shows only from the Loader ([your sequel saves are
  converted](RAVAGER.md#your-sequel-saves-are-converted)).
- **"DARKSAVE.GFF to DARKRUN.GFF failed"**, or the game quits as soon as it starts. The game couldn't copy
  its starting file. Check, in this order:
  - `DARKSAVE.GFF` and `CHARSAVE.GFF` are in the folder with `DSUN.EXE`. A game unpacked with `innoextract`
    has them only in `__support\save`: copy what is in there into the game's folder (Wake of the Ravager's
    too), leaving any file that is already there;
  - you can write to the game's folder: a read-only one gives the same message;
  - on Linux with DOSBox-X, the folder's path has no accented letter (`Jeux été`): rename or move it.
- **"[Errno 13] Permission denied"** as you press Play. If it names `settings.json`, the mod's folder is
  read-only: move it to one you can write to. If it names `DOSBox.exe` or `dosbox-x.exe` on Linux, no Linux
  DOSBox-X is chosen: step 6 of **On Linux** in [Requirements](#requirements).
- **The game runs slowly, or the sound stutters:** choose a lower
  [game speed](FEATURES.md#game-speed).
- **Walking looks jerky with the whole party in view:** **Steady pace** (a switch on
  the Options tab, on by default) is skipping pictures so no one slows down. **Fastest** game speed on a quick
  computer skips almost none; untick Steady pace to see every picture at the
  game's slower walk ([game speed](FEATURES.md#game-speed)).
- **The mouse is stuck in the game's window.** DOSBox, as GOG sets it up,
  takes the mouse at the first click in its window (that click does nothing
  in the game). **Ctrl+F10** lets it go; a click in the window takes it again.
- **"DOSBox can't be given a folder whose path has ... in it"** as the game
  starts: DOSBox reads its configuration in Windows' code page, and the game's
  folder or the Obsidian Edition folder has a letter that code page hasn't
  (from another alphabet, say). Move the game, or the Obsidian Edition folder,
  to a folder whose path has only ordinary letters for your Windows.
- **The Loader shows no party or rolls:** check that Python is the 64-bit one
  ([Requirements](#requirements)) and that the game was started from the
  Loader or one of its `.bat` files.
- **Python is installed, but the `.bat` file says it isn't.** The `.bat` files
  take only a 64-bit Python 3.8 or later with tkinter (the window toolkit:
  python.org's installer's "tcl/tk and IDLE", on by default). A 32-bit
  Python, an older one, or one installed without tkinter counts as none: install
  the 64-bit one from python.org beside it, keeping the installer's defaults.
- **The Loader starts the wrong copy of the game** (you moved it, or have
  two): it remembers the game folder from the first time. Name another once, in
  a command prompt opened in this folder:
  `py -3-64 -m dsloader launch --game-dir "D:\Games\Dark Sun Shattered Lands"`
  (the folder that holds `DSUN.EXE`; it is remembered from then on). Or delete
  the `"game_dir"` entry from `settings.json` in this folder, and the Loader
  looks in GOG's usual folders again and asks if it can't find the game.
- **"Started without ..."** as the game starts: the Loader couldn't make one of
  its copies of the game's files (the new items, one of the new people, the script repairs, an area from `areas`). It
  says which and why. The game runs on its own file there, and a save made
  meanwhile may not load once the copy is back: put the cause right (often a
  file of the game's missing or held by another program) and start the game
  again.
- **"Could not remove the game data override"** at startup. The Loader found
  an unusable copy in its own `dos` folder. Close any program using the file
  named in the error, check that you can delete the copy, then start the game again.
- **"settings.json can't be read just now ...: it may be held by a backup or a
  virus scan for a moment"**: the Loader couldn't read your options just then, and changed
  nothing in them. Start the game again in a little while.

### Known issues

Being looked into; a crash report, a save from just before and what you were
doing help (see [Reporting a problem](#reporting-a-problem)):

- **The game can stop with an error after a fight in the arena.** The Loader
  writes a crash report; load the last save to go on. (Listed since 2.5.0;
  its cause isn't known yet.)
- **In a long session, figures can vanish from the screen and the game then
  freeze** (much rarer now: three causes are fixed, [the game's
  bugs](GAME-BUGS.md#screens-and-memory)). If it happens, press **Freeze report** on the Loader
  before closing DOSBox.
- **Out of memory.** The game has little memory to spare, and the mod needs
  some of it, so in a long session it can run out ("Out of memory in
  OEOpenGraph": the map needs 60,000 bytes in one piece each time it comes
  back). Part of the game's code and its music buffer are kept in upper memory
  to leave more room (about 97 KB with the map up; the original game had 57 KB,
  and with the mod's first additions only 53 KB were left). The Loader watches
  it, and if it gets low with the map up, the dice log warns you: save and
  restart the game soon, as a fresh start has all of it back.
- **DOSBox-X is untried on macOS** ([what has been tried](ENGINES.md#what-has-been-tried)). If the game won't
  start or misbehaves under DOSBox-X, choose **DOSBox 0.74, which comes with the game** in the Options tab's
  **What runs the game** section and tell us what happened.

### Crash, freeze and item reports

When something goes wrong, the Loader saves a report in the `crash-logs`
folder (beside `Start Obsidian Edition.bat`), named for the time, and tells you
in the dice log (or, with `Play Shattered Lands (no Loader window).bat`, in a message
box). Send it along with what you were doing just before (see
[Reporting a problem](#reporting-a-problem)). Reports need the game started
from the Loader or one of its `.bat` files: from GOG's own shortcut the Loader
can't see how the game closed. Every report holds the Loader's switches, the
last 300 lines of the dice log and the last 80 of the dialogue (which name your
characters), and the table says what else. DOSBox's own messages in a crash
report can name the folders the game is in, so read a report before you post
it anywhere public.

| Report | When | What else it holds |
|---|---|---|
| **Crash** (`crash-2026-10-04-213012.txt`) | the game stops with an error, or DOSBox closes while the game still runs | how DOSBox closed (its exit code), what the game left on the screen and the message it last wrote, with the calls that led to it; how long the game ran and the game speed; DOSBox's own `stdout.txt` and `stderr.txt`, if it wrote them (with DOSBox-X, the end of its `dosbox-x.log`; with Dark Sun Recompiled, of its `dsun.log`); any writes into the game the Loader refused as unsafe; the game's memory at the last reading and at its lowest |
| **Freeze** (`freeze-2026-10-16-213012.zip`) | you press **Freeze report**; with Dark Sun Recompiled, also by itself when its window stops answering for 8 seconds or the game's code stops for 15 | where the game was running for the last few seconds (the helper notes it about 4 times a second; with Dark Sun Recompiled, the last functions the game entered, whether its window and the game still run, and the end of its `dsun.log`), whether the game's timer and the map still move, the helper's own state, and a copy of the game's memory (about 1 MB: the party, the map and the fight, nothing outside the game); and, to play the freeze again, the game's running files (`DARKRUN.GFF`, `DARKSAVE.GFF`, `CHARSAVE.GFF`), your five newest saves (autosaves and quick saves too), the Loader's `settings.json` and the logs (`dsun.log` and `dsun-previous.log` with Dark Sun Recompiled, DOSBox-X's log, and `play.log` with the no-Loader-window `.bat` files) |
| **Item** (`item-2026-10-18-213012.txt`) | an item vanishes from the party | the item, who had it and where, what its record in the game's item table says now (freed, or reused for another item), the game's time, the region, whether a fight was on and whose turn, the item's record when last seen and now, and its type's record, and the owner's and the party's items |

**A crash.** When the game stops with an error (such as "Null pointer
assignment"), DOSBox waits with the game's message on screen ("The game
stopped with an error", then press a key) rather than closing over it. Some of
the game's own errors (its memory manager's `ABEND: ...`, its script engine's
`Mel Fatal Error`) are printed while the screen is still in graphics and wiped
as the game quits; the helper keeps what the game last wrote, so the report
has them anyway. The dice log also says how DOSBox closed:
`DOSBox closed: it crashed (an access violation, code C0000005h)` means DOSBox
itself failed, not the game. If DOSBox closes while the game is still running
(after a freeze, DOSBox stopping with an error of its own, or its window's
button), the report says the game didn't end on its own. A game ended from
its own menu (Exit to DOS) writes none.

**A freeze.** If the game stops responding but DOSBox stays open, leave DOSBox
as it is, switch to the Loader and press **Freeze report**. The Loader watches
the game for a second, then saves the zip and says where. With Dark Sun
Recompiled it also saves one by itself (the table says when; Windows calls such a window "Not
responding" and may close it), and the dice log says where.

The Loader keeps the newest 20 freeze reports (about 1 MB each) and removes older ones.

The zip is all a freeze needs: send it as it is. The Loader can't save a game
that has stopped (only the game itself writes a save), so it takes the newest
files there are: the game's own running file, which a save copies, and your
newest saves, so the game can be loaded close to where it stopped. Your name
is taken out of the folder paths in its text files (`C:\Users\<you>\...`).

**An item gone.** The Loader watches the party's items (every member's, worn
or carried). When one is gone from the whole party for two seconds with
nothing ordinary to explain it, it saves the report (loading a game starts
the watch afresh):

```
Leather Inixhide +1 is gone from Gerakis's chest: its record is empty: the game freed it (destroyed, used up or discarded). An item report is saved in ...
```

The ordinary ways for an item to go pass in silence: dropped, put in a chest,
given, sold or stolen; used up or taken for a quest; a spell's weapon
(Shillelagh, Flame Blade) ending; a weapon that broke; an item handed to
another member or moved between areas. An item the game destroys (acid,
Detonate's blast) is reported too, so the loss is on record. Wake of the Ravager
started from the Loader is watched the same way.

### Reporting a problem

Open an issue on [the project's Issues
page](https://github.com/daaki85/darksun-obsidian-edition/issues), saying what
you were doing, the version (the Loader's title bar), and attaching the crash,
freeze or item report if there is one (all three are in `crash-logs`). A save
from just before it happened helps most of all.

## Version, licence and credits

**Version:** the Loader's title bar shows it, and the release's folder is named for it
(`Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>`). What each version changed is in its
release notes, on [the Releases page](https://github.com/daaki85/darksun-obsidian-edition/releases).

**Licence:** Obsidian Edition's own code and documentation are free software under the GNU General
Public License v3.0 (`LICENSE`, in this folder). That doesn't extend to the game's own art shown in
these pages, which isn't the project's to license. The Loader's own artwork (its carved controls, weathered stone
borders, silver name plates, portrait backdrops, connection light, and the title strip's stone rail
and jewel) is original and under the same licence; its title is drawn in your installed game's font,
or a system font without it. Obsidian Edition is a fan project, not affiliated
with or endorsed by the owners of Dark Sun or Dungeons & Dragons, whose names and trademarks are
theirs, and it includes none of the game's files: you need your own copy of the GOG release.

**Credits:** the code and documentation were written by Claude, Anthropic's AI model, in Claude
Code, under the direction and testing of daaki85. Most of the mod's own art (the class outfits, the
inventory paintings, the sequel's redrawn figures, the new item icons, Celgor's figure and face) was
drawn by Codex, OpenAI's AI coding model, which also wrote some of the code and reviews the work for
bugs. The games are Dark Sun: Shattered Lands (1993) and Dark Sun: Wake of the Ravager (1994), by
Strategic Simulations, Inc., under licence from TSR, Inc.; the Dark Sun setting was created by Troy
Denning and Timothy B. Brown. The research, rules and tools the mod draws on are credited in full on
[the project's page](https://github.com/daaki85/darksun-obsidian-edition#credits).
