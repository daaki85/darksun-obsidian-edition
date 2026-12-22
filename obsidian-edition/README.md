# Obsidian Edition

Obsidian Edition is a mod for **Dark Sun: Shattered Lands** (the GOG release). You play it in
DOSBox-X (it comes with the mod on Windows), in GOG's own DOSBox, or on [Dark Sun
Recompiled](#dark-sun-recompiled), a separate program, still an alpha, that runs the game with no DOSBox. Start
the game with the **Dark Sun Obsidian Edition Loader**, the program you double-click: it starts the game
with the mod and your options, and shows your party and every roll beside it. If you have **Wake of the Ravager** too, the Loader starts the sequel with most of the mod, and your party
can go on into it ([Wake of the Ravager](RAVAGER.md)).

**Where to start**

- **To play:** download the latest [Obsidian
  Edition](https://github.com/daaki85/darksun-obsidian-edition/releases/latest) and unzip it, then
  double-click `Start Obsidian Edition.bat` and press **Play Shattered Lands** ([Running
  it](#running-it-windows)). That is all you need: the Windows download comes with DOSBox-X. Start a
  **new game** to get all of the mod: an old save loads, but [without some of it](#compatibility-with-older-saves).
- **For the wide view (optional):** download [Dark Sun
  Recompiled](https://github.com/daaki85/darksun-recompiled/releases/latest) too, for its
  16:9 [wide view](#the-wide-view). **It is an alpha:** only the opening areas of each game have been played
  on it, and past them it may stop with an error. Once it is in place the Loader starts it by default; you
  can go back to DOSBox at any time ([which engine starts](#which-engine-starts)).
- **To learn the rules:** [the player's guide](PLAYER-GUIDE.md), without
  spoilers, with a [glossary](PLAYER-GUIDE.md#glossary) of THAC0, AC, PSP and
  the rest.
- [Make your own area](AREA-EDITOR.md) and connect it to a map in either game.
- **The Loader's window:** [its own page](LOADER.md): the tabs, the dice log, named saves, every
  switch of the Options tab, and accessibility.
- **If something goes wrong:** [When something goes
  wrong](#when-something-goes-wrong).
- **As web pages:** these pages are also the manual, web pages that link to each other, in the
  `manual` folder (open `manual/index.html`, or press the Loader's **Help** button) and
  [online](https://daaki85.github.io/darksun-obsidian-edition/). The bar at the top of every page has
  the pages in four menus, and a search box (or **/**) that finds a word anywhere in the manual, on the disk as online.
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
  - [people](PEOPLE.md) (spoilers): the mod's new people and scenes in the slave pens, the arena and on the road to the Grey Isles;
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
  - [Why DOSBox-X](#why-dosbox-x), [what stays and what differs](#what-stays-and-what-differs),
    [what has been tried](#what-has-been-tried), [the picture](#the-picture), [the music
    device](#the-music-device)
- [Dark Sun Recompiled](#dark-sun-recompiled)
  - [The wide view](#the-wide-view): [the map](#the-map-in-the-wide-view), [zoom](#zoom),
    [the inventory and shops](#the-inventory-and-shops-in-the-wide-view), [making
    characters](#making-characters-in-the-wide-view), [the other screens](#the-other-screens-in-the-wide-view)
  - [Its switches on the Options tab](#its-switches-on-the-options-tab)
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
  toward the Grey Isles ([Act 1](FEATURES.md#the-grey-isles-act-1)).
- **Graphics:** [class outfits](OUTFITS.md), gear on figures, shadows, dust, shining magic items, [day
  and night](FEATURES.md#day-and-night) with lights.
- **A wide view:** both games in 16:9 on [Dark Sun Recompiled](#the-wide-view), an alpha.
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
  macOS: [not run yet](#what-has-been-tried).
- **The calendar's window** (the [Merchants' Calendar](PLAYING-WITH-THE-MOD.md#the-merchants-calendar), opened
  from the combat log's date). DOSBox and older Recompiled builds use Tk. On Linux or macOS,
  run `python3 -m tkinter` with the Python you use for the Loader to check that a test
  window opens. On macOS the Python installer from python.org includes Tk. On Linux
  with X11, `xdotool` lets the Loader return the mouse to DOSBox after **Done**.
  Recompiled builds with the built-in calendar draw it in the game window without Tk.
- **Wake of the Ravager** (optional; GOG sells it with Shattered Lands): the
  [6th-level priest spells](FEATURES.md#6th-level-priest-spells) take their icons, and Blade
  Barrier and Wall of Thorns their pictures on the map, from your copy as the game starts; so do the
  weapons taken from it and the great axes their inventory icons (in the game's colours, each head
  in its material). Without it they have icons of their own (the game's, recoloured), and the walls
  are the game's fire wall in grey or dark brown; Fire Seeds bursts as a fireball either way. The
  Loader looks beside Shattered Lands and in GOG's usual folders; the Options tab's **Wake of the
  Ravager** section says whether it found it, and **Choose its folder...** points it anywhere else.
  The sequel can be played from the Loader too: [Wake of the Ravager](#other-ways-to-start).

**On Linux**, step by step:

1. Install Python with tkinter (`sudo apt install python3-tk` on Debian and Ubuntu). `python3 -m
   tkinter` must open a small window.
2. Get DOSBox-X 2025.01.01 or later: your distribution's package if it is new enough, or build it from
   `dosbox-x-source-....tar.gz`, beside the mod's zip on the [Releases
   page](https://github.com/daaki85/darksun-obsidian-edition/releases/latest) (its `BUILD.md` has the
   steps). A Flatpak or Snap is [untried](#what-has-been-tried).
3. Unzip the mod into a folder you can write to. The game's folder must be writable too, and its path
   without accented letters (spaces are fine).
4. If you unpacked GOG's installer with `innoextract`, copy the starting files into the folder that
   holds `DSUN.EXE`. In that folder: `cp -n __support/save/* .` (Wake of the Ravager's the same).
5. In the mod's folder, start the Loader: `python3 -m dsloader view`.
6. **Before the first Play**, open the Options tab's **DOSBox** section, press **Choose the DOSBox-X
   program...** and pick yours. The line under the engine must name it.
7. Press **Play Shattered Lands**. The Loader has no usual places to look in on Linux, so the first time
   it asks for the folder that holds `DSUN.EXE`.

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

### One-time setup

1. Download the latest release,
   `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip`, from the [Releases
   page](https://github.com/daaki85/darksun-obsidian-edition/releases), and
   unzip it into any folder you can write to (not `C:\Program Files`): the files you need are in its
   `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>` folder. (Or the project
   as it stands: on its GitHub page click **Code → Download ZIP**; the files are
   then in its `obsidian-edition` folder.)
2. Python: the first time you double-click one of the `.bat` files, it
   checks for a 64-bit Python 3.8 or later. If there is none, it asks
   whether to install it with Windows' own package manager (winget): that
   downloads the official, signed installer from python.org, for your user
   only, with no administrator rights. Answer **Y**: when it's done, the `.bat`
   file carries on by itself; only if it says "Python is installed, but this
   window doesn't know yet", close it and start the `.bat` file again. (If you'd rather do it yourself, or winget isn't
   there, install the 64-bit Python from <https://www.python.org/downloads/>
   and tick **"Add python.exe to PATH"** on the installer's first screen.)
3. **Back up your saves.** Before the first game with the mod, copy the game's whole folder somewhere
   safe: the one with `DSUN.EXE` in it. Your saves (`SAVE*`) and characters (`CHARSAVE.GFF`) are in it,
   or in its `cloud_saves` folder. If you have Wake of the Ravager, copy its folder too. Later the mod
   adds saves of its own (`SAVB*`, `SAVC*`, `SAVD*` and `SAVQ*`); which folder each engine reads is in
   [where your saves are](#where-your-saves-are). The Loader never changes the game's programs or data,
   but your saves are written by the patched game: one made with the Options tab's *New items* on (the
   default) can hold item types the original game doesn't have, so load such a save with the Loader. To go back to the original game, start it the
   GOG way and load a save from before the mod.

**"Open File - Security Warning"** ("The publisher could not be verified") comes up for any `.bat`
unzipped from a download. Check that you downloaded the zip from this project's GitHub page, then
press **Run**. The Loader then takes the download mark off the files in its own folder, so Windows
normally doesn't ask again. If it couldn't change a file (one in use, or a folder it may not write
to), Windows can ask again for that file. You can also tick **Unblock** in the zip's Properties
before unzipping. The `.bat` files and the Python in `dsloader` are plain text, and so are the
sources of the four small DOS programs in `dos` ([DEVELOPMENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md)).

### Every time you play

1. Double-click **`Start Obsidian Edition.bat`** in that folder. The Loader
   opens on its own.
2. On its **Options** tab, pick what you want: the new content, a few rules,
   how much the combat log says and so on. The defaults are a good start (see [The Loader's
   window](LOADER.md#the-loaders-window) and [Rule changes](FEATURES.md#rule-changes);
   the rest is always on). They're remembered for next time.
3. Press **Play Shattered Lands** (top left).

That starts Shattered Lands ([in DOSBox-X, GOG's DOSBox or Dark Sun Recompiled](#which-engine-starts))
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

The Options tab's other choices for the start: [the picture](#the-picture), [the music
device](#the-music-device) and [Dark Sun Recompiled's switches](#its-switches-on-the-options-tab).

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
game at a time: a second one says which has it and leaves the game alone.

**Wake of the Ravager:** the Loader's **Play Wake of the Ravager** button, beside
**Play Shattered Lands**, starts the sequel (found
as above, or the folder chosen on the Options tab) in the same engine as Shattered Lands
(DOSBox-X, or its own GOG DOSBox), with the mod's fixes, rules, in-game additions
and the Loader's tabs ported to it ([what comes
across](RAVAGER.md#taking-the-party-to-wake-of-the-ravager)). Not found,
the button tells you and points to the Options tab's **Choose its folder...**. **Each start converts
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

The game runs in an emulator of an old PC. GOG's release comes with one, DOSBox 0.74. The mod runs
it in a newer one, [DOSBox-X](https://dosbox-x.com), whenever there is one, and in GOG's DOSBox
otherwise. Choose in the Options tab's **DOSBox** section,
from the next start. A third way needs no emulator: [Dark Sun Recompiled](#dark-sun-recompiled),
an alpha, started in place of DOSBox when it is found and no engine is chosen there ([which engine
starts](#which-engine-starts)). Switching engines changes where Shattered Lands' saves are read:
[where your saves are](#where-your-saves-are).

- **On Windows DOSBox-X comes with the mod.** The release's `dosbox-x` folder holds DOSBox-X's own
  64-bit Windows program, unchanged, with its licence (it is free software under the GNU GPL,
  version 2) and `SOURCE.txt`, which says where its source is (a copy of it is beside the mod's
  download).
- **On Linux and macOS** install DOSBox-X yourself, and point the Loader to its program with
  **Choose the DOSBox-X program...** in the **DOSBox** section; the tab then says which version it
  found. It needs **DOSBox-X 2025.01.01 or later**: an older one is refused, with the reason, and
  isn't used by default. So is an **OS-free** build (DOSBox-X's downloads with "osfree" in their
  name, on a release page of their own): it has no DOS of its own, so it can't run the game. For
  another DOSBox-X on Windows, the right download is `dosbox-x-vsbuild-win64-VERSION-portable.zip`, its `bin\x64\Release
  SDL2\dosbox-x.exe`.
- A DOSBox-X you choose goes before the one that comes with the mod. To play in GOG's DOSBox, choose
  **DOSBox 0.74, which comes with the game** in the same section. **Restore defaults** takes the choice away again (DOSBox-X whenever there
  is one) and remembers where your DOSBox-X is.
- **Wake of the Ravager**, started from the Loader, runs in the same engine: in DOSBox-X with its CD
  and its music tracks mounted as in GOG's DOSBox (GOG's `DOSBOX` folder isn't needed then), or in
  its own GOG DOSBox when that is the engine.

### Which engine starts

| What you do | What starts |
|---|---|
| Press **OBSIDIAN EDITION** in Dark Sun Recompiled's own window, or start `launch --recompiled PROGRAM` | That program, for this start, whatever the **DOSBox** section says. Its path is remembered. |
| Choose **DOSBox-X** or **DOSBox 0.74, which comes with the game** in the **DOSBox** section, then press **Play** | That emulator, even when Dark Sun Recompiled is found. |
| Press **Play** with no engine chosen (the default) | The first of these that the Loader finds: 1. Dark Sun Recompiled, at its remembered path or in or beside this folder (for Wake of the Ravager, only a program that has the sequel or can build it); 2. a DOSBox-X that works; 3. GOG's DOSBox. |
| Start `launch --dosbox` | DOSBox from then on: Dark Sun Recompiled isn't looked for until `--recompiled` names it again. |
| Press **Restore defaults** | The **DOSBox** section's engine choice is cleared, so the default row applies again. A choice made with `--recompiled` or `--dosbox` is kept. |

The **DOSBox** section shows the engine the next start uses. When the Loader finds Dark Sun Recompiled, it is
the first in the list: choose it to go back to it after an emulator.

The line at the head of the Options tab's **Dark Sun Recompiled** section says whether the next start
is on it. The dice log says which engine runs as the game starts.

### Why DOSBox-X

- **More memory for the mod.** The mod's helper in the game, DSCLOG, lives in the PC's *upper
  memory*, a few blocks between the screen's memory and the BIOS. As the Loader sets them up, GOG's
  DOSBox has 152 KB of it and DOSBox-X 192 KB (its BIOS made smaller), so the helper has about
  40 KB more room to grow into.
- **Linux without root.** The Loader has to read and write the game's memory while it runs. With
  DOSBox 0.74 it does that through DOSBox's process, which on Linux needs root or a system setting
  (`kernel.yama.ptrace_scope=0`), and GOG's DOSBox is a Windows program there besides. DOSBox-X can
  keep the emulated PC's memory in a file, and the Loader follows the game through that file: no
  root, no setting, and **Play Shattered Lands** works on Linux with only the game's folder.
- **Music without a synthesizer set up outside.** DOSBox-X has a synthesizer of its own
  (FluidSynth). Give it a soundfont, a `.sf2` file of instrument sounds that you have, with **Choose
  a soundfont file...** in the **DOSBox** section (**No soundfont** forgets it), and it
  plays the game's music through it. The Loader comes with no soundfont. A **Music device** chosen
  there goes before the soundfont. With neither, DOSBox-X uses its own default, which on Linux
  usually means no music.

### What stays and what differs

The same on both: the saves (a game saved on one engine loads on the other), every feature of the
mod, the Loader's window, the dice log, the game window's four sizes and full screen, the four
pictures, and the three game speeds, each set to walk as it does on GOG's DOSBox.

| | GOG's DOSBox 0.74 | DOSBox-X |
|---|---|---|
| Comes with | the game | the mod, on Windows; elsewhere your own copy, 2025.01.01 or later |
| Upper memory (DSCLOG's room) | 152 KB (CA00h-EFFFh; 128 KB before the Loader's `UMBPLUS.COM` widens it) | 192 KB (CC00h-FBFFh) |
| Full screen while playing | Alt+Enter | F12 and F together (F11 and F on Windows) |
| **Plain** at Triple and Quadruple, and **Sharp** | Plain is DOSBox's own drawing; Sharp needs OpenGL | both drawn with OpenGL, and they look alike: every pixel a block |
| **Scanlines** and **TV** at Quadruple | the twice-size picture doubled and smoothed | the twice-size picture doubled, not smoothed |
| Music | Windows' MIDI devices | the same, or its own synthesizer with your soundfont file |
| Screenshots, DOSBox's own keys | DOSBox 0.74's (Ctrl+F5) | DOSBox-X's (its menu is hidden; F12, F11 on Windows, is its key for its own commands) |

### What has been tried

- **Windows:** both games played under DOSBox-X (Shattered Lands under the one that comes with the mod).
- **Linux:** played with DOSBox-X 2026.10.01: a fight, quick saves and autosaves, a rest, the walk
  from the slave pens into the arena and twenty minutes without a stop.
- **macOS:** not run at all; the Loader's side is written from DOSBox-X's source.
- A DOSBox-X in a sandbox (a Flatpak, a Snap, the Steam Deck's) may not reach the Loader's memory
  file; untried.

If DOSBox-X doesn't work for you, choose **DOSBox 0.74, which comes with the game** in the Options tab's **DOSBox**
section, and [tell us what happened](#reporting-a-problem).

### The picture

The Options tab's **DOSBox** section also has the **Picture** and the **Music** device, both from the next start,
in either engine; where DOSBox-X draws or plays them differently, the table above says how.

**Picture** is how DOSBox draws the game's 320x200 picture larger, in a [game
window](#every-time-you-play) of twice the game's size or more, and in full screen. A **Single**
window is always plain. The window's size and the pointer's speed are the same with every picture.

| Picture | What you see |
|---|---|
| **Plain** (the default) | Every pixel of the game as a block of one colour. |
| **Scanlines** | A black line under each row of the picture, as an old monitor showed it. The picture is darker for it: at Double half of it is black, at Triple and in full screen a third. |
| **TV** | Each row fades downwards instead of ending in a black line: softer than scanlines, and darker than plain. |
| **Sharp** | Hard-edged pixels at any size: DOSBox stretches the picture to its window (and to the whole screen in full screen) without smoothing it. Drawn with OpenGL; if your graphics driver doesn't take to that, DOSBox falls back to its plain drawing by itself. |

![The party in its class outfits in the slave pens in a Triple window, the same spot three times: Plain on the left, every pixel a block; Scanlines in the middle, a black line under each row; TV on the right, each row fading downwards, the whole darker](docs/picture-modes.png)

*Plain, Scanlines and TV in a Triple window (a part of it, at its own size). Sharp looks like Plain
at this size.*

DOSBox has Scanlines and TV at twice and three times the game's size only. So a Quadruple window
shows the twice-size one doubled and smoothed, and full screen stretches the three-times one to your
screen (on a screen whose height isn't a multiple of the game's rows the lines can't all be the same
thickness). Sharp is plainest to see at Quadruple and in full screen, where DOSBox smooths the plain
picture as it stretches it.

### The music device

**Music device** is where DOSBox sends the game's music. The game writes its music as General MIDI
notes. GOG's DOSBox has no synthesizer of its own: it hands the notes to Windows, which plays them on
its default MIDI device (the "Microsoft GS Wavetable Synth", unless you have set another).

- If you have installed another MIDI device (a software synthesizer that plays a soundfont, a driver
  that imitates a Roland MT-32, a real sound module on a MIDI port), the list names it and you can
  pick it. The Loader comes with none and doesn't change Windows' settings: it only tells DOSBox
  which of Windows' devices to use.
- If the device you chose isn't there the next time (unplugged, or its program not running), the
  list shows it as missing, and the game would play without music until you choose again: DOSBox doesn't fall
  back by itself.
- The game still sends its General MIDI score whatever the device. On an MT-32 that is the wrong
  set of instruments; the game's own MT-32 score is chosen in its sound setup, which the Loader
  leaves alone. Sound effects and speech don't go to this device.
- Where the Loader can't read Windows' list (it runs on Linux, say, with the game's DOSBox under
  Wine), there is a field for the device's number in place of the list, 0 the first. A Linux DOSBox
  takes an ALSA port there, such as `128:0`. Empty is the default.
- The device is for Shattered Lands only: [Wake of the Ravager](RAVAGER.md)'s music is its CD's
  audio tracks, which DOSBox plays itself. The Loader starts the sequel with the picture and speed
  chosen here, but leaves its music as it is.

On Dark Sun Recompiled, MT-32 ROMs and GUS patches take the place of the device: [its
switches](#its-switches-on-the-options-tab).

## Dark Sun Recompiled

![Shattered Lands on Dark Sun Recompiled's 16:9 wide view: a fight in Mikquetzl's temple, the combat log at the bottom right](docs/recompiled-wide-view.png)

[Dark Sun Recompiled](https://github.com/daaki85/darksun-recompiled) is the game translated into a
program of its own. It carries none of the game: it builds each one on your computer, from your own copy.

**It is still an alpha.** Only the opening areas of each game have been played on it ([how
far](https://github.com/daaki85/darksun-recompiled#status-alpha)); past them it may stop with an error. Keep
your DOSBox installation and [back up your saves](#files-backups-and-recovery).

**Installing it.** Unzip its `darksun-recompiled-windows-x64.zip` (on Linux, unpack its `.tar.gz`) into this
folder, the one with `Start Obsidian Edition.bat`: the program is then `darksun-recompiled\dsun.exe` here. A
`darksun-recompiled...` folder beside this one works too, but only when you start the game from the Loader:
the program's own window looks for the mod around itself and doesn't know this folder's name. From then on the Loader starts it instead of DOSBox, with the dice log and the
Loader's window as usual, unless an engine is chosen in the Options tab's **DOSBox** section
(**DOSBox-X** or **DOSBox 0.74, which comes with the game**; **Restore defaults** takes the choice away: [which engine
starts](#which-engine-starts)). The dice log says
which one runs as the game starts. The game's own `DSUN.EXE` is never taken for it. If you
keep the program anywhere else, tell the Loader where once, in a command prompt opened in this folder (the
second line goes back to DOSBox):

```
py -3-64 -m dsloader launch --recompiled "C:\path\to\dsun.exe"
py -3-64 -m dsloader launch --dosbox
```

(`py -3-64` runs the 64-bit Python, as the `.bat` files do; a plain `python` can be a 32-bit one
installed beside it and first on the path, which can't follow the game. These pages' other
commands are typed the same way.)

**The first start builds the game.** Its release carries none of the game: the first time it starts
a game (Shattered Lands or Wake of the Ravager, with or without the mod) it asks to build it from
your own copy, a few minutes in a window of its own. It asks again after a mod update that brings
a new helper. Meanwhile the Loader's status line says how far the build has got (from Dark Sun
Recompiled 0.2.5). With both games installed it also offers **Build both**: the Loader then builds the
other game too, and its window comes up with neither game started. Nothing is downloaded or sent
anywhere; the Loader attaches once the game appears. The program reads the game's data from the GOG
folder and the mod's `dos` folder, and keeps what it builds (`build\ds1o` and the like: the memory
images and the translated code) next to itself.

**Its saves.** Dark Sun Recompiled reads and writes Shattered Lands' saves in the game folder only,
not in GOG's `cloud_saves` folder, which DOSBox reads first. A game saved in DOSBox may be in
`cloud_saves`, so it doesn't show here until you copy it: [where your saves are](#where-your-saves-are).

**What applies.** DOSBox's settings (the speed, the picture, the music device) don't; the **Game
window** choice does ([16:9 sizes](LOADER.md#settings-restore-defaults-leaves-alone) in its wide view), and so do [its own
switches](#its-switches-on-the-options-tab). In the wide view the Loader also gives its screens more
text: the creation screen's panel on each race, class and kit, from these pages, and on the item
parchment each item's full name (where the game cuts it short), a weapon's kind, hands and what its
trait does, and a short word on armour and other things.

**Started on its own.** You can also start Dark Sun Recompiled first, by double-clicking it, when
its folder is inside this one. In its picker, a button marked OBSIDIAN EDITION (one for each game) hands the
start to this Loader (`dsloader launch --recompiled`, so that start is on the program whatever engine
is chosen). The Loader's window opens beside the game with the dice log, and the game runs with your
saved options, as through **Play** (kits, the rules, the outfits and shadows on the map and the rest,
as you set them). For that start the Options tab's **DOSBox** section (the engine, the speed, the picture and the
music) is greyed, under a line saying both games start on Dark Sun Recompiled. Started without the Loader, the program would have only the
mod's files.

**Wake of the Ravager** runs on it too, with the mod, when the program has the sequel's mod built in
(a `build\ds2o` folder beside `dsun.exe`) or can build it (a release's `builder` folder beside it):
**Play Wake of the Ravager** then starts it instead of DOSBox, after making the sequel's copies and
widening the roster's sheets as for DOSBox, and the first time unpacks the CD's files from
`game.gog` into a `cd` folder in the sequel's folder. An older program without it is passed over and
the sequel starts in DOSBox.

### The wide view

Dark Sun Recompiled shows both games in 16:9 (the Options tab's **Wide view**, on by default), where
DOSBox shows the game's own 4:3 picture. The game is the same underneath: it still plays out in its
own 320 by 200 view, and the wide view draws the map around it and gives its busiest screens a
layout for the wider screen. The pictures below put the game's own picture (Wide view off) beside
the wide one.

#### The map in the wide view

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

#### Zoom

![The mouse wheel zooming the map in the slave pens out from 3x to 2x, then in to 5x and back to 3x](docs/wide-zoom.gif)

**The mouse wheel zooms the map**, forward to come closer and back to see more, in five steps: 2x,
2.5x, 3x (the first start's), 4x and 5x the game's pixels on a 1080-line screen. At 5x the window
shows little more than the game's own view, at the size of the game's own windows. Only the map
zooms: the game's windows, the pointer and the combat log keep their size. The wheel does nothing with
a window open over the map, and over the combat log it scrolls the log instead. The zoom you leave
the game at is the next start's, unless the Options tab's **Map zoom at the start** names one. DOSBox
can't zoom ([the map and the view](PLAYING-WITH-THE-MOD.md#the-map-the-view-and-the-pointer)).

#### The inventory and shops in the wide view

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
- **Under the message bar**, each member's classes in white (a priest's in the colour of the
  sphere) and kits in gold, which the game's own screen has no room for.
- **On a shop's shelf**, the good under the mouse shows its name, as the game's own screen does (from Dark
  Sun Recompiled 0.2.8, its next release).
- Windows opened over it (the portrait's menu, a spell's text, INFO's list, a shop's question) open
  at the size of the game's windows where they would on the game's screen.

#### Making characters in the wide view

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

#### The other screens in the wide view

Conversations have a wide layout of their own, the speaker's words and your replies in wider
boxes. Every other window (the game menu, saving and loading, USE, the overhead map, resting)
shows at the size of the game's windows over the darkened map, a level-up's choices larger, and the title, the main menu and the cut scenes on their own background.

With the mod's [Look box](FEATURES.md#what-hurts-a-monster-the-look-box) on, a monster looked at in a fight
has a wider box: its hit points, AC, THAC0, magic resistance and alignment in a column beside the game's own
lines. When the Loader has more to tell (its defences and attacks), that is in full below them.

**Wake of the Ravager** has the same wide map, zoom and screens as Shattered Lands. On a PC where its
wide map runs slowly, **Wake of the Ravager's map edge** draws the outer part of it less often.

**To play in 4:3**, switch **Wide view** off: the game shows its own picture throughout, at the
4:3 **Game window** sizes.

### Its switches on the Options tab

The Options tab's **Dark Sun Recompiled (from the next start)** section holds the switches that only
Dark Sun Recompiled reads, in both games; DOSBox and DOSBox-X don't read them. The line at its head
says whether the next start is on Dark Sun Recompiled. A switch left at its default passes the program
nothing, so the program goes by its own settings: Wide view, Smooth scrolling and the map edge by its
built-in defaults (on, on, every frame), the zoom by the last one used, and the MT-32 ROMs, the GUS
patches and the full log by its own `dsun.ini` (`mt32roms=`, `guspatches=`, `log=full`), if that names
any. A variable you set by hand for the program counts too.

- **Wide view**: the map shown around the game's own view, in a 16:9 window (the default). Off, the
  game shows its own 4:3 picture throughout, and the [Game window](#every-time-you-play) list offers
  the 4:3 sizes.
- **Smooth scrolling**: the wide map glides between the game's own scroll steps instead of jumping
  (on by default).
- **Map zoom at the start**: the wide map's zoom as a game starts, 2x, 3x, 4x or 5x; the default is the
  last one used. The mouse wheel still zooms it while playing.
- **Wake of the Ravager's map edge**: how often the outer part of the sequel's wide map is drawn
  again: every frame (the default), or 20 or 15 times a second, for a PC on which the sequel's wide
  map runs slowly.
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

## Files, backups and recovery

**Back up before you switch engines, update or uninstall.** Copy the save and roster files from
Shattered Lands' game folder and, if it has one, its `cloud_saves` folder, and the same two
from Wake of the Ravager's. If you started Wake of the Ravager from the Loader, keep playing it with the Loader,
on any engine. To play the sequel without the Loader again, [convert its saves
back](RAVAGER.md#your-sequel-saves-are-converted) while the Loader is still there. Converting back
drops the weapon specs.

### Where your saves are

| The game, and how it runs | Where its saves are | What can load them |
|---|---|---|
| Shattered Lands in DOSBox-X or GOG's DOSBox (from the Loader, or GOG's way) | The game folder's `cloud_saves` folder, if it has one (GOG's release makes it). A slot that isn't there is read from the game folder. With no `cloud_saves` folder, the game folder. | The mod, on any engine. The original game reads only page 1 of the save window (`SAVE*`, its own ten saves), and only a save with none of the new items. The other pages (`SAVB*`, `SAVC*`, `SAVD*`, `SAVQ*`) need the mod. |
| Shattered Lands on Dark Sun Recompiled | The game folder only. An older copy of the same slot may still be in `cloud_saves`, from a game in DOSBox. | As above. Check which copy is the newer before you move or replace a slot. |
| Wake of the Ravager from the Loader, on any engine | The sequel's own folder (a save GOG's shortcut keeps in its `cloud_saves` folder is copied here at the start, if its slot here is empty). Each start converts the roster, `DARKRUN.GFF`, `DARKSAVE.GFF` and the saves there, the quick saves too. | Only the Loader, until you convert them back. |
| Wake of the Ravager without the Loader, GOG's way | GOG's setup puts the `cloud_saves` folder over the sequel's, as it does Shattered Lands', so look in both. The Loader copies such a save into an empty slot by itself. To play one whose slot is taken, or on Dark Sun Recompiled without the mod, copy it from `cloud_saves` into the sequel's folder (keep a copy of any file it would replace). | As the next row. |
| Wake of the Ravager on Dark Sun Recompiled without the mod | The sequel's folder only, the files in the game's own form. | The plain sequel. A file the Loader converted must be [converted back](RAVAGER.md#your-sequel-saves-are-converted) first, or put back from a backup. |

`Show Save.bat` shows the party in any of these files ([other ways to start](#other-ways-to-start)).
The Loader's [named saves](LOADER.md#named-saves) are copies of the manual saves on pages 1 to 4, not
of the QUICK page's quick saves and autosaves.

### What the mod writes

What the mod writes, and where (in the games' own folders only the two last rows):

| File or folder | What it holds |
|---|---|
| `settings.json` | your options, and what the Loader remembers (who has had their pockets picked, speakers' names); if it is ever damaged, it is kept as `settings.json.bad` (then `settings.json.bad-2` and on, none written over) and the defaults used |
| `crash-logs` | crash, freeze and item reports |
| `Named saves` and `Named saves (Wake of the Ravager)` | a copy of each save under the name you gave it, made while the Loader's window is open: one a slot, replaced when the game saves over that slot (not a backup history), and the `Replaced -` copies a restore keeps |
| `Journal` | the journal: everything said and every reward, for every game played, and the quests as last read from the game ([the Journal tab](LOADER.md#the-journal-tab)) |
| `dosbox_dicelog.conf` | DOSBox's settings for the game the Loader starts, written at each start |
| `dosbox-x` | [DOSBox-X](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x): on Windows the program itself (`dosbox-x.exe`, with its licence `COPYING.txt` and `SOURCE.txt`, where its source is); with it as the engine, its settings for the game (`obsidian.conf`), what it printed (`dosbox-x.log`) and anything it writes itself; and, while the game runs, a 32 MB file `obsidian-edition-....mem` in `/dev/shm` or the temp folder, removed when the game ends |
| `play.log` | what went wrong, when the game was started with `Play Shattered Lands (no Loader window).bat` or `Play Wake of the Ravager (no Loader window).bat` |
| `dos` | the Loader's helpers, and the patched copy of the game (`DSUNLOG.EXE`) with copies of its data; `PREPCACHE.JSON` notes what each copy was made from, so a copy whose game files, options and mod version are unchanged is kept for the next start instead of being made again. One file is yours: `RAVITEMS.GFF`, the items made for Wake of the Ravager when a party is taken across ([updating](#updating)) |
| `layouts`, `.dsloader-search.json` | only from the Memory tools ([DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#mapping-memory)) |
| the game folder (and its `cloud_saves`, if it has one) | your saves (page 1 in the game's own `SAVE` files, pages 2 to 4 as `SAVB`, `SAVC` and `SAVD`, the quick saves and autosaves as `SAVQ`) and characters in `CHARSAVE.GFF`, where the Loader sets the sound effects' starting volume at each start, a notch up for DOSBox-X and back for GOG's DOSBox and Dark Sun Recompiled (a volume you chose in the game stays), and sets a music volume above the game's own 100 back to 100 (an earlier version of the Loader left 159 there, which played as 100 but spoiled the game's music bar) |
| Wake of the Ravager's folder | its roster (`CHARSAVE.GFF`, where the sound effects' starting volume is set to full, a volume you chose staying; the same in a `CHARSAVE.GFF` in its `cloud_saves`, with no copy kept), `DARKRUN.GFF`, `DARKSAVE.GFF` and saves, converted for the mod at each start from the Loader, each kept first as `NAME.42H`; `CHARSAVE.GFF.BAK` from the first party transfer ([your sequel saves are converted](RAVAGER.md#your-sequel-saves-are-converted)) |

Page 1's saves (`SAVE*`) and `CHARSAVE.GFF` of Shattered Lands load in the original game as long as they
hold none of the new items ([back up your saves](#one-time-setup)); the extra pages (`SAVB*`, `SAVC*`,
`SAVD*`, `SAVQ*`) are read only by the mod's patched game. Wake of the Ravager's converted files load
only from the Loader ([where your saves are](#where-your-saves-are)).

## Updating

1. Close the game and the Loader. [Back up your saves](#files-backups-and-recovery). If you have
   taken a party to Wake of the Ravager, keep `dos/RAVITEMS.GFF` too (step 3): the party's mod
   items depend on it.
2. Unzip the new release into a folder of its own.
3. Copy these files and folders from the old Loader folder into the new one, those that are there:
   - `settings.json` keeps your options.
   - **Named saves** keeps the named copies of manual saves and the `Replaced -` copies from
     restores. A restore copy can be the only remaining copy of a save.
   - **Named saves (Wake of the Ravager)** keeps the sequel's named and replaced saves.
   - **Journal** keeps your journal history and the last quest reading. Each game save
     contains a reference to its journal history here.
   - `dos/RAVITEMS.GFF`, **if you have taken a party to Wake of the Ravager**, keeps the items the
     Loader made for it: without it the party loses them. Copy this one file into the new `dos` folder;
     the rest of `dos` is made again at each start.
   - Your own areas from the [area editor](AREA-EDITOR.md), in `areas/sl` and `areas/wotr`: copy
     only your own `.json` files. The new release brings its own (the Grey Isles' `cliff.json`,
     `collapsed-tunnel.json`, `elven-pass.json` and `far-sands.json`). Act 1 uses Shattered Lands'
     areas 1, 19, 20 and 22, so a layout of yours for one of them can't be built beside it. The
     Loader's line "Started without ..." names what it left out. Move yours to another free area.
   - `settings.json.bad` and numbered copies (`settings.json.bad-2` and on), if any, are options the
     Loader couldn't read. Keep them until you have mended them or no longer want them.
4. If you installed [Dark Sun Recompiled](#dark-sun-recompiled) inside the old Loader folder, move it
   into the new folder or into a `darksun-recompiled...` folder beside it.
5. Check before you delete the old Loader folder: open a known save from the new Loader and check
   that its journal history appears; open each game's named-save folder and check that your backups
   are there; with a party in Wake of the Ravager, check that its items are still there.

Your game saves and characters stay where they were ([where your saves are](#where-your-saves-are)).
Wake of the Ravager's saves stay converted: the new Loader reads them.

## Compatibility with older saves

A save from the original game or an earlier version of the mod loads in this one. It plays with every
fix and rule change from the moment it is loaded (what an old bug already did stays in it). Kits,
fuller starting gear and much of the new content come only with a new game, and new gear only in
areas the save hasn't been to. The road to the Grey Isles opens in an older save too. A save made on
the elven slavers' map needs the party to leave it and come back first.

A save made with a newer version may not load in an older one: one made with 2.18.0 or later doesn't
load in 2.17 or earlier. Each release that changed what a save holds explains this in [its release
notes](https://github.com/daaki85/darksun-obsidian-edition/releases), with what follows an older save.

Wake of the Ravager's saves are converted at each start from the Loader, and then load only from the
Loader: [your sequel saves are converted](RAVAGER.md#your-sequel-saves-are-converted) says how to
turn them back.

## Uninstalling

1. Close the game and the Loader.
2. Keep what you want of the Loader's own files ([what the mod writes](#what-the-mod-writes)): the
   **Named saves** folders (their `Replaced -` copies too), **Journal**, your own areas in `areas` and, with a party taken to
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
6. In the sequel's folder, the `.42H` and `.48H` copies and `CHARSAVE.GFF.BAK` can go once your saves load.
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
- **DOSBox-X is untried on macOS** ([what has been tried](#what-has-been-tried)). If the game won't
  start or misbehaves under DOSBox-X, choose **DOSBox 0.74, which comes with the game** in the Options tab's **DOSBox**
  section and tell us what happened.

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
