# Obsidian Edition

Obsidian Edition is a mod for **Dark Sun: Shattered Lands** (the GOG release)
in DOSBox (DOSBox-X, which comes with the mod on Windows, or GOG's own) or on
[Dark Sun Recompiled](#dark-sun-recompiled), the game made a program of its own. You start
the game with the **Dark Sun Obsidian Edition Loader**, which loads the mod with
your options; if you have **Wake of the Ravager** too, the Loader starts the sequel
with most of the mod, and your party can go on into it ([Wake of the Ravager](RAVAGER.md)).

**Where to start**

- **To play:** [Running it](#running-it-windows): unzip, double-click
  `Start Obsidian Edition.bat`, press **Play Shattered Lands**.
- **To learn the rules:** [the player's guide](PLAYER-GUIDE.md), without
  spoilers, with a [glossary](PLAYER-GUIDE.md#glossary) of THAC0, AC, PSP and
  the rest.
- **If something goes wrong:** [When something goes
  wrong](#when-something-goes-wrong).
- **As web pages:** these pages are also the manual, web pages that link to each other, in the
  `manual` folder (open `manual/index.html`, or press the Loader's **Help** button) and
  [online](https://daaki85.github.io/darksun-obsidian-edition/).
- **Everything in detail:** the contents below, and
  - [features and rules](FEATURES.md): every switch of the Options tab and every change with none,
    one short entry each;
  - [outfits and portraits](OUTFITS.md): every class outfit the party wears and every inventory
    painting, race by race;
  - [kits](KITS.md): every kit's gains, costs and starting gear;
  - [Wake of the Ravager](RAVAGER.md): the sequel from the Loader, your party taken across, and the mod there;
  - [weapon specs](WEAPON-SPECS.md): weapon specialization, who picks what, and the attacks a round;
  - [items](ITEMS.md) (spoilers): every item and where it is;
  - [creatures](CREATURES.md) (spoilers): every one, its size, and whether cahulaks can tangle it;
  - [people](PEOPLE.md) (spoilers): the mod's new people and scenes in the slave pens and the arena;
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
  - [Its switches on the Options tab](#its-switches-on-the-options-tab)
- [The Loader's window](#the-loaders-window)
  - [The Characters tab](#the-characters-tab)
  - [The Spells tab](#the-spells-tab)
  - [The Dialogue tab](#the-dialogue-tab)
  - [The Journal tab](#the-journal-tab)
  - [The dice log](#the-dice-log)
  - [Named saves](#named-saves)
- [The Options tab at a glance](#the-options-tab-at-a-glance)
  - [Elsewhere in the Loader](#elsewhere-in-the-loader)
- [Accessibility](#accessibility)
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

Nine families of changes. Most are always on; the new content and a few others have a switch on the
Loader's **Options** tab ([each switch, its default and when it counts](#the-options-tab-at-a-glance));
[Features and rules](FEATURES.md) has every one in full.

- **Shows what the game keeps hidden.** Every roll as it happens, with what it
  needed and where each bonus came from ([the dice log](#the-dice-log)); a
  journal of everything said and every reward, which follows your saves ([the
  Journal tab](#the-journal-tab)); a
  combat log over the map, names over figures and the Look box ([In the
  game](FEATURES.md#in-the-game)); THAC0, saves, thief skills, spell slots and
  charges on the game's own screens ([Always on](FEATURES.md#always-on)).
- **Brings the rules closer to AD&D.** Over twenty rule changes for
  characters, weapons and armour, and magic, from class restrictions and levels
  past 9th to creature size and spell saves, all always on but three with a
  switch (hit dice, half-giants' weapons, helms) ([Rule changes](FEATURES.md#rule-changes);
  in play, [the player's guide](PLAYER-GUIDE.md)).
- **More ways to build a character.** Weapon specialization, kits for every
  class and for some multiclass characters, STORE and RECALL, fuller starting
  gear ([More character customization](FEATURES.md#more-character-customization);
  every kit in [Kits](KITS.md), and the weapon specs in [Weapon specs](WEAPON-SPECS.md)).
- **Expanded play.** Thieves with AD&D's skills who hide in shadows and pick
  pockets; the leader's CHA at shops and magical items to buy back ([Expanded
  features](FEATURES.md#expanded-features)).
- **More of Athas.** New wizard and 6th-level priest spells, new people, a
  quest, a last arena bout and new items ([New
  content](FEATURES.md#new-content), with spoilers; without them, the guide's
  [spell lists](PLAYER-GUIDE.md#spell-lists) and [new
  items](PLAYER-GUIDE.md#new-items); every item in [Items](ITEMS.md)).
- **Graphics.** The party's gear on its figures, shadows, dust, see-through
  figures, elves and half-elves of their own look, magic items' icons
  that shine ([Graphics](FEATURES.md#graphics)), and [day and night](FEATURES.md#day-and-night) with
  lights to carry.
- **Quality of life.** Better [controls](FEATURES.md#controls), [quick saves and
  autosaves](FEATURES.md#quick-save-quick-load-and-autosave), [more saves and
  characters](FEATURES.md#saves), a [game
  speed](FEATURES.md#game-speed) setting, a choice of [picture and music
  device](FEATURES.md#picture-and-music), [crash, freeze and item
  reports](#crash-freeze-and-item-reports) and [no manual
  check](FEATURES.md#no-manual-check).
- **Fixes the game's bugs.** Dozens of them, always on, from spells that never did
  what they say to the scripts' broken checks, and the rules it got wrong
  ([The game's bugs, fixed](GAME-BUGS.md)).
- **Wake of the Ravager too.** The sequel starts from the Loader with most of the mod, and your
  party can go on into it with its gear, kits and weapon specs ([Wake of the Ravager](RAVAGER.md);
  what it lacks yet, [its list](RAVAGER.md#not-in-the-sequel-yet)).

**What it changes on your computer:** Shattered Lands' own files never; Wake of the Ravager's roster
and saves are converted for the mod when you start it from the Loader, a copy of each kept ([Uninstalling](#uninstalling)
says what the mod writes, and where).

## Requirements

- **Windows** and the **GOG release** of Dark Sun: Shattered Lands (its
  `DSUN.EXE` is 611,408 bytes; with another version the Loader starts the
  original game, without the mod, and says why). The Loader runs it in DOSBox-X, which
  comes with the mod (the `dosbox-x` folder), or in the DOSBox that comes with the GOG release if
  you choose it on the Options tab ([the engine](#dosbox-x-or-gogs-dosbox)).
- **64-bit Python 3.8+** (32-bit Python can't read 64-bit DOSBox's memory),
  with no extra packages. The `.bat` files offer to install it
  ([One-time setup](#one-time-setup)).
- **Linux**: **Play Shattered Lands** works there with [DOSBox-X as the
  engine](#dosbox-x-or-gogs-dosbox), with the dice log and everything else,
  and needs neither root nor `kernel.yama.ptrace_scope=0`. What it needs: the game's files (the
  folder holding `DSUN.EXE`, as GOG's installer unpacks them; GOG's `DOSBOX` folder isn't used),
  your own **DOSBox-X 2025.01.01 or later** (many distributions' packages are older: Ubuntu 24.04's
  is 2024.03.01), chosen with **Choose the DOSBox-X program...** on the Options tab, Python 3.8+ with
  tkinter (on Debian and Ubuntu, `python3-tk`), a `/dev/shm` or temp folder your user can write to
  (the Loader keeps a 32 MB file there while the game runs), and for music a soundfont (`.sf2`)
  file. Start the Loader with `python3 -m dsloader view` in this folder. The `.bat` files and the
  Python install are Windows only. With no DOSBox-X, the Loader's window can still show the party of
  a DOSBox you start yourself, if you can read other processes' memory (root, or
  `kernel.yama.ptrace_scope=0`), but the dice log can't follow that game. On macOS nothing has been
  run yet ([what has been tried](#what-has-been-tried)).
- **Wake of the Ravager** (optional; GOG sells it with Shattered Lands): the
  [6th-level priest spells](FEATURES.md#6th-level-priest-spells) take their icons, and Blade
  Barrier and Wall of Thorns their pictures on the map, from your copy, read as the game starts; so
  do the weapons taken from it and the great axes their inventory icons (in the game's colours, each
  head in its material). Without it they have icons of their own (the game's, recoloured), and the
  walls are the game's fire wall in grey or dark brown. Fire Seeds bursts as a fireball either way,
  a picture Shattered Lands has too ([Wake of the Ravager's art](FEATURES.md#wake-of-the-ravager)). The Loader looks beside Shattered Lands and in GOG's usual
  folders; the Options tab's **Wake of the Ravager** section says whether it
  found it, and **Choose its folder...** points it anywhere else. The sequel can
  be played from the Loader too: [Wake of the Ravager](#other-ways-to-start).

### Suggested system requirements

DOSBox runs the whole game on one processor core, so what counts is the speed of
a single core, not how many there are. By [game speed](FEATURES.md#game-speed)
setting (suggestions, not tested limits):

| Game speed | Processor (one core's speed) | Memory |
|---|---|---|
| GOG's own (7,000 cycles) | anything that runs GOG's release | 2 GB |
| Faster (20,000 cycles) | a dual-core from about 2010 on, 2 GHz or more (Intel Core i3 or AMD Phenom II) | 4 GB |
| Fastest (35,000 cycles, the default) | a processor from about 2015 on, 3 GHz or more (Intel Core i5 or AMD Ryzen) | 4 GB |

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
   unzip it anywhere: the files you need are in its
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
3. **Back up your saves.** Before the first game with the mod, copy the save files (`SAVE*`, and
   `SAVB*`, `SAVC*`, `SAVD*` and `SAVQ*` once you have them) and `CHARSAVE.GFF` somewhere safe: from the
   game folder's `cloud_saves` folder if it has one (the game reads its saves from there first),
   else from the game folder. The Loader never changes the game's own files, but your saves are
   written by the patched game: one with the new items ticked can hold item types the original game
   doesn't have, so load such a save with the Loader. To go back to the original game, start it the
   GOG way and load a save from before the mod.

**"Open File - Security Warning"** ("The publisher could not be verified") comes up for any `.bat`
unzipped from a download. Press **Run** the first time: the Loader then takes the download mark off
the files in its own folder, so it asks only once (or tick **Unblock** in the zip's Properties
before unzipping). The `.bat` files and the Python in `dsloader` are plain text, and so are the
sources of the three small DOS programs in `dos` ([DEVELOPMENT.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md)).

### Every time you play

1. Double-click **`Start Obsidian Edition.bat`** in that folder. The Loader
   opens on its own.
2. On its **Options** tab, pick what you want: the new content, a few rules,
   the combat log's level, the Look box and so on (see [The Loader's
   window](#the-loaders-window) and [Rule changes](FEATURES.md#rule-changes);
   the rest is always on). They're remembered for next time.
3. Press **Play Shattered Lands** (top left).

That starts Shattered Lands (in DOSBox-X, or in GOG's DOSBox if chosen on the Options tab) with the dice log helper
loaded and your options in force, and the Loader picks it up once DOSBox is up.
Your saves are the same ones the game normally uses. The first time, it looks
for the game in the usual GOG folders; if it can't find it, it asks you where
the game is installed and remembers the answer.

DOSBox opens in a window three times the game's size (960x720). **Game
window** at the top of the Loader picks **Single**, **Double**, **Triple**,
**Quadruple** or **Full screen** from the next start, and Alt+Enter switches between window
and full screen while playing. Quadruple has DOSBox stretch its window with
OpenGL; if your graphics driver doesn't take to that, pick Triple. When Dark Sun Recompiled is
the engine, its wide view fills a 16:9 window, so the list offers **Wide** sizes instead
(960x540 to 2560x1440, those that fit on your screen; 1280x720 at first) and **Full screen**,
for both games; F11 or Alt+Enter switches to full screen while playing.

On the Options tab, **Picture and music** has two more choices for DOSBox, also from the next
start: the **Picture** (Plain, Scanlines, TV or Sharp) and the **Music device** (Windows' default,
or another MIDI device you have installed, such as a software synthesizer with a soundfont):
[the picture](#the-picture) and [the music device](#the-music-device). Its **Dark Sun Recompiled** section holds
what only Dark Sun Recompiled reads: the wide view, smooth scrolling, the map's zoom, the sequel's
map edge, MT-32 ROMs, GUS patches and a full log: [its switches](#its-switches-on-the-options-tab).

Load your game. The party's stats fill in by themselves, and rolls appear in
the **Dice log** tab as they happen.

### Other ways to start

**Game and Loader in one double-click:** **`Start Game with Dice Log.bat`**
starts the game and opens the Loader next to it, with the options as you last
set them on the Options tab (every way of starting from this folder keeps the
dice log). With the game started the normal way instead (GOG's own shortcut),
the Loader still shows the party, but the dice log will say the game was
started without it.

**Just the game, with the in-game additions, no Loader window:** double-click
**`Play Dark Sun (in-game rolls).bat`**, or **`Play Wake of the Ravager (in-game rolls).bat`** for the sequel
(its folder found as for the Loader's button, below). The dice log runs unseen and stops
when you close DOSBox. It uses the switches on the Loader's Options tab as you
last set them (the combat log's level, the Look box, the few rules with a
switch); the new items, the new people and the cooked vulture are there too.
If anything goes wrong it says so in a message box and writes the details to
`play.log`. Only one Loader (a window, or the in-game rolls) can start or follow the
game at a time: a second one says which has it and leaves the game alone.

**Wake of the Ravager:** the Loader's **Play Wake of the Ravager** button, beside
**Play Shattered Lands**, or **`Play Wake of the Ravager.bat`**, starts the sequel (found
as above, or the folder chosen on the Options tab) in the same engine as Shattered Lands
(DOSBox-X, or its own GOG DOSBox), with the mod's fixes, rules, in-game additions
and the Loader's tabs ported to it ([what comes
across](RAVAGER.md#taking-the-party-to-wake-of-the-ravager)). Not found,
the button says so and points to the Options tab's **Choose its folder...**. **Each start converts
the sequel's roster and saves** in its folder for the mod (each file kept first as `NAME.42H`); after
that they load only from the Loader until you convert them back ([your sequel saves are
converted](RAVAGER.md#your-sequel-saves-are-converted)).

**Checking a save file:** drag a save file onto **`Show Save.bat`** to see the
party it holds, a Shattered Lands save or a Wake of the Ravager one (from the sequel's folder): `SAVE01.SAV` to `SAVE10.SAV` (page 1), or pages 2 to 4's
`SAVB01.SAV`, `SAVC01.SAV`, `SAVD01.SAV` and so on (the quick saves and autosaves are
`SAVQ01.SAV` on), from the game folder, or
from its `cloud_saves` folder if it has one (GOG's release keeps the saves
there, and the Loader starts either engine with them).

**Without DOSBox:** see [Dark Sun Recompiled](#dark-sun-recompiled).

## DOSBox-X or GOG's DOSBox

The game runs in an emulator of an old PC. GOG's release comes with one, DOSBox 0.74. The mod runs
it in a newer one, [DOSBox-X](https://dosbox-x.com), whenever there is one, and in GOG's DOSBox
otherwise (nothing about that start has changed). Choose in the Options tab's **Engine** section,
from the next start. A third way needs no emulator: [Dark Sun Recompiled](#dark-sun-recompiled),
started in place of DOSBox when it is found and no engine is chosen there.

- **On Windows DOSBox-X comes with the mod.** The release's `dosbox-x` folder holds DOSBox-X's own
  64-bit Windows program, unchanged, with its licence (it is free software under the GNU GPL,
  version 2) and `SOURCE.txt`, which says where its source is (a copy of it is beside the mod's
  download).
- **On Linux and macOS** install DOSBox-X yourself, and point the Loader to its program with
  **Choose the DOSBox-X program...** in the **Engine** section; the tab then says which version it
  found. It needs **DOSBox-X 2025.01.01 or later**: an older one is refused, with the reason, and
  isn't used by default. So is an **OS-free** build (DOSBox-X's downloads with "osfree" in their
  name, on a release page of their own): it has no DOS of its own, so it can't run the game. On
  Windows the right download is `dosbox-x-vsbuild-win64-VERSION-portable.zip`, its `bin\x64\Release
  SDL2\dosbox-x.exe`.
- A DOSBox-X you choose goes before the one that comes with the mod. To play in GOG's DOSBox, choose
  it in the same section. **Restore defaults** takes the choice away again (DOSBox-X whenever there
  is one) and remembers where your DOSBox-X is.
- **Wake of the Ravager**, started from the Loader, runs in the same engine: in DOSBox-X with its CD
  and its music tracks mounted as in GOG's DOSBox (GOG's `DOSBOX` folder isn't needed then), or in
  its own GOG DOSBox when that is the engine.

### Why DOSBox-X

- **More memory for the mod.** The mod's helper in the game, DSCLOG, lives in the PC's *upper
  memory*, a few blocks between the screen's memory and the BIOS. GOG's DOSBox has 128 KB of it.
  DOSBox-X, as the Loader sets it up, has 192 KB (its BIOS made smaller), so the helper has about
  64 KB more room to grow into.
- **Linux without root.** The Loader has to read and write the game's memory while it runs. With
  DOSBox 0.74 it does that through DOSBox's process, which on Linux needs root or a system setting
  (`kernel.yama.ptrace_scope=0`), and GOG's DOSBox is a Windows program there besides. DOSBox-X can
  keep the emulated PC's memory in a file, and the Loader follows the game through that file: no
  root, no setting, and **Play Shattered Lands** works on Linux with only the game's folder.
- **Music without a synthesizer set up outside.** DOSBox-X has a synthesizer of its own
  (FluidSynth). Give it a soundfont, a `.sf2` file of instrument sounds that you have, with **Choose
  a soundfont file...** in the **Picture and music** section (**No soundfont** forgets it), and it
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
| Upper memory (DSCLOG's room) | 128 KB (D000h-EFFFh) | 192 KB (CC00h-FBFFh) |
| Full screen while playing | Alt+Enter | F12 and F together (F11 and F on Windows) |
| **Plain** at Triple and Quadruple, and **Sharp** | Plain is DOSBox's own drawing; Sharp needs OpenGL | both drawn with OpenGL, and they look alike: every pixel a block |
| **Scanlines** and **TV** at Quadruple | the twice-size picture doubled and smoothed | the twice-size picture doubled, not smoothed |
| Music | Windows' MIDI devices | the same, or its own synthesizer with your soundfont file |
| Screenshots, DOSBox's own keys | DOSBox 0.74's (Ctrl+F5) | DOSBox-X's (its menu is hidden; F12, F11 on Windows, is its key for its own commands) |

### What has been tried

On Linux, with DOSBox-X 2026.10.01, the mod was played through a fight, quick saves and autosaves, a
rest, the walk from the slave pens into the arena and twenty minutes without a stop. **On Windows
both games have been played** under DOSBox-X (Shattered Lands under the one that comes with the mod),
and work. **On macOS it has not been run at all**: the Loader's side is written from DOSBox-X's
source, but nobody has started it there. A packaged DOSBox-X that runs in a sandbox (a Flatpak, a
Snap, the Steam Deck's) may not be able to reach the Loader's memory file; that is untried too. If
it doesn't work for you, choose GOG's DOSBox.

### The picture

The Options tab's **Picture and music** section has two choices for DOSBox, both from the next start,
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
  list says so, and the game would play without music until you choose again: DOSBox doesn't fall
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
program of its own, with the mod's patched game and helper built in. Its release carries none of
the game: the first time it starts a game (Shattered Lands or Wake of the Ravager, with or without
the mod) it asks to build it from your own copy, which takes a few minutes in a window of its own,
and again, by itself, after you update the mod (a new helper). With both games installed it also offers
**Build both**: the Loader then builds the other game too, and its window comes up with neither game started. Nothing is downloaded or sent
anywhere; the Loader waits and attaches once the game appears. Unzip its
`darksun-recompiled-windows-x64.zip` into this folder (so that `recompiled\dsun.exe`, or `dsun.exe`
itself, is here) or into its own `darksun-recompiled...` folder next to this one, and the Loader
starts it instead of DOSBox from then on, with the dice log and the Loader's window as usual, unless
an engine is chosen on the Options tab's **Engine** section (**DOSBox-X** or **GOG's DOSBox**: then that
one runs; **Restore defaults** takes the choice away). The dice log says which one runs as the game starts. The game's own `DSUN.EXE` is never taken for it.
A program elsewhere is named once, in a command prompt opened in this folder (the second line goes
back to DOSBox):

```
py -3-64 -m dsloader launch --recompiled "C:\path\to\dsun.exe"
py -3-64 -m dsloader launch --dosbox
```

(`py -3-64` runs the 64-bit Python, as the `.bat` files do; a plain `python` can be a 32-bit one
installed beside it and first on the path, which can't follow the game. These pages' other
commands are typed the same way.)

It reads the game's data from the GOG folder and the mod's `dos` folder, and keeps what it builds
(`build\ds1o` and the like: the memory images and the translated code) next to itself; DOSBox's own settings (the speed, the
picture, the music device) don't apply to it, but the **Game window** choice does ([16:9 sizes](#every-time-you-play) in its wide view).
In the wide view the Loader also gives it the text its screens show beside the game's: the creation screen's
panel on each race, class and kit, from these pages, and on the item parchment each item's full name (where the game
cuts it short), a weapon's kind, hands and what its trait does, and a short word on armour and other things.
Double-clicked on its own, in or beside this folder, its picker's buttons marked
OBSIDIAN EDITION (one for each game) hand the start to this Loader (`dsloader launch`, naming the
program with `--recompiled`: that start is the program's whatever engine is chosen on the Options tab):
the game starts and the Loader's window opens beside it, with the dice log, and the Options tab's engine
choices greyed, with a line saying its games, both of them, start on Dark Sun Recompiled. So kits, the rules, the outfits and shadows on the map, the dust and
the middle button's scrolling are all on, as through **Play**. Started without the Loader the
program would have only the mod's files.

**Wake of the Ravager** runs on it too, with the mod, when the program has the sequel's mod built in
(a `build\ds2o` folder beside `dsun.exe`) or can build it (a release's `builder` folder beside it):
**Play Wake of the Ravager** then starts it
instead of DOSBox, the same way, after making the sequel's copies and widening the roster's sheets
as for DOSBox. An older program without it is passed over and the sequel starts in DOSBox. It unpacks the CD's files from `game.gog` into a `cd` folder in the sequel's folder
the first time.

### Its switches on the Options tab

The Options tab's **Dark Sun Recompiled (from the next start)** section holds the switches that only
Dark Sun Recompiled reads, in both games; DOSBox and DOSBox-X don't read them. The line at its head
says whether the next start is on Dark Sun Recompiled. Each switch left at its default leaves the
choice to the program's own `dsun.ini`.

- **Wide view**: the map shown around the game's own view, in a 16:9 window (the default). Off, the
  game shows its own 4:3 picture throughout, and the [Game window](#every-time-you-play) list offers
  the 4:3 sizes.
- **Smooth scrolling**: the wide map glides between the game's own scroll steps instead of jumping
  (on by default).
- **Map zoom at the start**: the wide map's zoom, 2x to 5x, as a game starts; the default is the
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
  patches. **No patches** goes back to the FM music. The line under the buttons says what is chosen.
- **Full log**: every line in the program's `dsun.log`, none left out, for a bug report (off by
  default: the log grows large).

## The Loader's window

The window has the party on one side and the logs and tools on the other, with
**Play Shattered Lands**, **Play Wake of the Ravager** ([the sequel](#other-ways-to-start)), the game window's size, the text size, **Freeze report**
(see [reports](#crash-freeze-and-item-reports)), **Reconnect** (to find the
game again) and **Help** (this manual, in your browser) along the top. The party pane has the
**Characters** tab (Alt+C): a card for each character, laid out like the game's View Character
screen ([The Characters tab](#the-characters-tab)).

The other side has the **Dice log**, **Dialogue**, **Journal** and **Spells** tabs (below) and **Options**
(Alt+O) with the Loader's switches, in sections that open and close: click a section's heading (or
Tab to it and press Space or Enter) to open it, ▸ when closed and ▾ when open. Which sections are
open is remembered. Everything there applies in games started from the Loader or its `.bat` files;
a switch that says "from the next start" waits until the game is started again. Every switch is on
by default; [the Options tab at a glance](#the-options-tab-at-a-glance), below, lists each with its
default and when it counts, and links it to its page in [Features and rules](FEATURES.md). The
**Wake of the Ravager (optional)** section says where the sequel is, for **Play Wake of the
Ravager** and the 6th-level priest spells' icons and pictures ([Requirements](#requirements)), and
switches Shattered Lands' screens and icons in the sequel. **Restore defaults**, at the bottom of the
tab, sets them all back (after asking). In a window too small to show the open sections, the tab
scrolls (scrollbar, mouse wheel, or arrow and page keys once it has the focus).

![The Options tab with every section open: In the game (the combat log's level, the Look box, names over figures, the red ring, the chance to hit, squares in reach, day and night, F10's move back, showing what can be used), Rule changes (three switches: hit dice, half-giants' two-handed weapons, helms), More character customization (kits, fuller starting gear), New content, Engine (DOSBox-X found and chosen), Game speed, Picture and music, Dark Sun Recompiled, Wake of the Ravager and Saves (quick saves and autosaves)](docs/options.png)

The **All fields** and **Memory tools** tabs are for mapping the game's memory
([DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#mapping-memory)).

### The Characters tab

A card holds, from the top (scroll with the mouse wheel, or Tab to the cards
and use the arrow and Page keys):

- their full-length figure as the inventory shows it, in the mod's [class painting](FEATURES.md#what-the-party-wears)
  for their race, sex and classes (in both games; the game's own figure where a build has none), their
  name, and HP and PSP (PSP in blue);
- their condition (New, for a character not yet played, Okay, Stunned, Out
  Cold, Dying, Dead, Animated, Petrified or Gone), then the spells and
  effects on them with the rounds or charges left: `Blur (22 rounds)`,
  `Stoneskin (5 charges)`;
- the character sheet: scores, sex, race and alignment, classes and levels,
  experience, AC (the one the game last used in a fight, with the base AC
  beside it), THAC0 with each weapon ready (`THAC0: 15 with Wooden Club, 14
  with Wooden Bow (base 19)`), the saves as the d20 needed now (see
  [In the game](FEATURES.md#thac0-saves-and-thief-skills)), movement (`Move: 12 (14 in
  a fight: Stalker)`) and attacks, with each weapon where specialization changes
  them (`Attacks: 5/2 a round with Obsidian Chatkcha`); the kits (`Kit: Wild
  Fury`; for the game's own party, its features: `Features: Wild Fighting`), and the weapon specs with
  their rank (`Weapons: long sword (specialized)`); their [age](FEATURES.md#ages-and-magical-aging), its category and the next to come (`Age: 45, middle-aged;
  old at 53`);
- what they wear and hold, by the game's own slot names ("Right hand: Bone
  Long Sword"; "Carried" for the backpack), with each item's material and
  plus;
- last, spell slots for spellcasters (see below), thief skills for thieves,
  and for rangers their chances to hide and move silently (`Ranger skills
  now`).

What some of its lines mean:

**Spell slots.** `Priest spells left: 1st 5/5, 2nd 3/3, 3rd 2/2` means five
first-level priest spells can still be cast out of five, and so on. Casting a
spell uses one slot of its level, and resting fills them again. The "most" is
worked out as the game does it when it refills them, with the mod's tables
(AD&D's, a cleric's or druid's WIS bonus, kits, the Veiled Robe), and only the
spell levels the character's class levels reach are shown: how many each class
has, [spell slots](PLAYER-GUIDE.md#spell-slots).

**AC.** The AC shown (**Current AC** on All fields) is the one the game last
used for each character in a fight (armour, DEX and spells included), and the
rows under it say what it was made of: armour and shield (and spells that take
their place, such as Spirit Armor and Magical Vestments), DEX (the game's table:
−1 at 15 down to −6 at 24; not counted when attacked from behind), and spells,
rings (the [rings of protection](FEATURES.md#rings-and-cloaks-of-protection))
and anything else. They show "-" until the game has worked out that character's
AC in a fight.

**Scores.** Ability scores such as `STR 24 (20 without spells)` show the score
now and, in brackets, the character's own score when a spell (Strength, for
one) has raised it. The character's own score already includes the racial
adjustment: a half-giant's 20 + 4 shows as 24.

### The Spells tab

What each wizard and priest spell and psionic power does, read from the running
game's records: its damage dice and kinds (and that damage stops growing at
caster level 10), its saving throw (which of the five, any modifier, whether the
d20 counts double, and whether saving halves or stops the damage), the effect it
gives and what that does, how long it lasts, and each party member's caster
level for it. With the [new spells](FEATURES.md#new-content) on, the mod's
spells are listed too; a 6th-level priest spell built on another spell's record
(Harm on Cause Critical Wounds', say) has its lines written out, as the record
would mislead. **Show** picks wizard, priest, psionic or all, and **Only spells the
party has a caster level for** leaves out the rest. **Save...** writes it to a
text file. It's filled when you open the tab (or press **Refresh**) while the
game is running.

### The Dialogue tab

Everything the game shows in its dialogue window, one entry per window of
text, with the replies offered numbered underneath (and the list's title,
such as "Answer Yes or No", above them), and then the one you picked:
`You chose: No`.

![The Dialogue tab at the arena's opening show: the Announcer, with his portrait, introducing the Defiler's show and calling the gladiators into the arena; the Characters tab beside it with Gerakis's and K'ratchek's ages and their features](docs/dialogue.png)

**Who's speaking.** The game's dialogue window has only a portrait, never a
name, so a speaker shows as `Portrait 57` until the log learns its name from
a conversation started on it (in the pens, portrait 5 becomes `Kurzak`) or
you name it: right-click the name line in the Dialogue tab, or press **Name
speaker...** (it names the latest speaker). Your name wins over a learned one
and replaces the number on every line, the ones already shown included; leave
it empty to go back to the number. Names are kept in `settings.json`, and the
command-line log uses them too. Portrait 119 is `The Announcer`, as the game
calls him. Text shown without a face (the emblem instead) is `Narration`.
([How names are learned](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-dialogue-tab).)

Each entry shows the speaker's portrait, as the game's own dialogue window
does. Portraits and the title's lettering are read from your installed game at
run time (GPLDATA.GFF and RESOURCE.GFF in the install folder the Loader
remembers); nothing from the game is copied into the Loader. Without the game
installed the window uses its own lettering and no portraits.

### The Journal tab

The Dialogue tab shows what was said since the Loader was started. The **Journal** keeps it:
everything said to the party, the replies offered and the one you chose, every reward ("Cilla
receives 200 experience points!") and every other message the game showed, each under the game's
day and the area it happened in. It is written to disk as you play (the `Journal` folder beside
the Loader), so it is there the next time, for every game you play.

**It follows your saves.** Load an older save and the journal shows what had happened up to that
save, no more; play on another way and that game has a journal of its own from there, while the
first is still there for its own saves. A new game begins an empty one. (The journal's place is
kept in the save itself, in two of the game's numbers its scripts don't use. A save made without
the Loader, or before the journal, has none: its journal begins when it is loaded.)

- **Show:** everything, talk only, rewards, rewards and messages, or **Quests** (below).
- **Only entries with:** type a word or a name (any case) and only the entries holding it are
  shown, a talk with its answer; the count beside it says how many. The **Find** box under it marks
  words in what is shown, as on the other tabs.
- **Save...** writes what is shown to a text file. **Open the folder** opens the `Journal` folder,
  where `journal.jsonl` holds every game's entries.
- **Keep a journal** (ticked unless you clear it) switches it off and on. Switched off, nothing is
  written, to the file or to your saves; what the journal holds stays.

**Quests.** Choose **Quests** in the Show box and the tab lists the quests of the game you are
playing: the **open** ones first, each with its name, where it belongs and what you were told when
it was given, then the **finished** ones with how they ended. The count beside the box says how
many of each ("2 open, 5 finished"). The game itself keeps no such list; the Loader reads it from
the game's own record of the story as you play, so it is right for the save you loaded, and goes
back when you load an older one.

- **No spoilers.** A quest is listed only once your party has it. An open quest says what you were
  told and nothing of how it ends; a quest you haven't met isn't there at all.
- Many deeds have no one asking for them (a hidden door found, a prisoner given water): those
  appear under Finished once done. A quest with several parts says how far it has come ("Done so
  far: 2 of 3").
- **Only entries with:** narrows the list to the quests whose name, place or words hold what you
  type.
- The list covers the quests the game rewards with experience that the mod could tell apart for
  certain (47 so far, the mod's own among them; 43 in Wake of the Ravager), not every errand in
  the game. A few leave no mark in the game but their reward's message: those are finished when
  the journal holds that message, so they need the journal kept while you play.
- **Without the game running**, the tab shows the quests as the Loader last read them, and says
  so, if the journal shown is the one it was reading then. Otherwise it can only show the quests
  whose reward the journal itself holds, and says that instead.

An area the Loader has no name for yet is shown by its number ("Area 1Fh"). The game started
without the Loader's window (`Play Dark Sun (in-game rolls).bat`) keeps the journal too.
([How it works](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-SCREENS.md#the-journal-tab).)

### The dice log

![The Loader during the arena's opening show, in the readable layout: the Characters tab with the game's own party (Gerakis's Features: Wild Fighting and his age; K'ratchek's chatkcha 5/2 attacks a round and her open sky spells and psionics), and the dice log's last round: round 3's initiative, the Defiler's miss with a bone dagger and the Rampager's two hits, each with its outcome first, the d20 and the AC in columns and the working under it, the acid and the Defiler's save against it, the Defiler's death, the party's PSP back, the fight's summary and the autosave after it](docs/dicelog.png)

Every roll the game makes appears here as it happens, with what it needed and where each bonus
came from. **Readable layout** (above the log; on unless unticked, and remembered) puts what came
of each event first, with the HP it left and the roll in columns at the right and the working dim
under it:

```
● Seneca hits Arena Guard for 11 — backstab, Bone Hayneedle +1      19/30 (−11)   d20 15 vs 4+ (85%) · AC 8
```

**Show details**, unticked, hides the working; **Show unlabelled rolls** adds everything else the game
randomises, as raw numbers, for finding rolls worth labelling. As a fight ends, the log sums it up:
`Fight over: 3 rounds, 4 kills; the party dealt 61 damage and took 19`, then a line for each
member, `Seneca: 2 of 2 attacks hit, 30 dealt, 1 kill`.

![Seneca's turn in the readable layout, the working shown (above) and hidden (below): hidden and unheard, the Templar chosen with Tab and each weapon's chance, her backstab, the poison saved against, her two later swings missing, then the Templar's swing back](docs/dicelog-readable.png)

How to read it (the colours, the lines as written, the summary's rules) and every kind of line,
with an example: [The dice log, line by line](DICE-LOG.md).

**Finding something.** Type a word in **Find** above the log (Ctrl+F puts
you there) and press Enter: every match lights up, the log jumps to the first,
and the count beside it says which one of how many you're on. Enter or **Next**
goes on to the next, Shift+Enter or **Previous** back, round the end either
way; Escape clears it. Case doesn't matter, and hidden details aren't searched
(tick **Show details** to include them). While you're looking at a match the
log stays put as new lines come in. The Dialogue tab has the same box.

The log keeps its newest line in view. Scroll up to read back and it stays
where you are; scroll to the bottom again and it follows the new lines once
more. The Dialogue tab does the same.

### Named saves

Only the game's list says which file is which save. While the Loader's window is open (not with the
`.bat` files that start the game without it), the Loader copies each manual save slot, under the
name you typed for it, into its own **Named saves** folder (`Page 2 slot 05 - Before Scar's
battle.SAV`). Saving over a slot replaces that slot's copy. The QUICK page's quick saves and
autosaves are not copied ([saving and loading](PLAYER-GUIDE.md#saving-and-loading)).

- **Open the folder**, in the Options tab's **Saves** section, opens it.
- **Put a save in a slot...** copies a named save (or another Shattered Lands save) into the page and
  slot you give. It asks first if one is there, and keeps the save it replaces as `Replaced - Page 1
  slot 05 - NAME.SAV`.

Older saves: [compatibility with older saves](#compatibility-with-older-saves).

## The Options tab at a glance

Every switch on the Loader's **Options** tab, in the tab's order, in the Loader's words, with its
default, when it takes effect and where [FEATURES.md](FEATURES.md) describes it. The switches count in
games started from the Loader or its `.bat` files. **Restore defaults**, at the bottom of the tab, sets
every switch back to its default and leaves the folders, programs and files chosen there and the
settings [elsewhere in the Loader](#elsewhere-in-the-loader) as they are. Where a row lists choices
(separated by /), one of them is picked.

**Takes effect**:

- **at once**: in the game running, as soon as the box is ticked or unticked;
- **next start**: the next time the game is started (the label says "from the next start");
- **new characters**: characters made from then on; those already made keep what they have;
- **first visit**: from the next start, in an area the party hasn't visited yet (a saved game keeps
  what it already has, people met and items given; a new game has it all).

Most of the mod has no switch and is always on ([always on](FEATURES.md#always-on) lists it). A
settings file from an older Loader with one of those unticked has it on all the same.

**In the game**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| The combat log in the game (L on the map shows and hides it): ... at the least: what came of each attack and spell / ... in short: each roll, what it needed and the damage / ... in detail, as in the log | in short | at once | [Combat log](FEATURES.md#the-combat-log-in-the-game) |
| What hurts a monster (the Look box): Look at one in a fight for its hit points, AC, THAC0 and defences; closing the box shows the rest in a window | on | at once | [Look box](FEATURES.md#what-hurts-a-monster-the-look-box) |
| Names over figures: a spell's name over its caster, "Miss" over whoever an attack missed, a used charge ("Armor: 7 left") over its owner, and the arrows left over a party archer after each shot | on | at once | [Names](FEATURES.md#names-over-figures) |
| A red ring on the ground in a fight: ... none / ... under the enemy chosen with Tab | under the enemy | at once | [Rings](FEATURES.md#choosing-an-enemy-tab-enter-and-the-rings) |
| The chance to hit: with an enemy chosen with Tab, what the d20 must show to hit it and the chance, in the dice log and the combat log's header | on | at once | [Chance to hit](FEATURES.md#the-chance-to-hit-before-the-swing) |
| The chance to hit under the pointer: in a fight, with the pointer over an enemy, what the d20 must show and the chance float over it | on | at once | [Chance to hit](FEATURES.md#the-chance-to-hit-before-the-swing) |
| Squares in reach: in a fight, a small cross on each square the party member whose turn it is can still walk to (hidden until R shows them in a fight) | on | at once | [Squares](FEATURES.md#squares-in-reach) |
| Day and night: outdoor colours follow the clock, rooms dim at night, and carried lights and fires light the map | on | at once | [Day and night](FEATURES.md#day-and-night) |
| F10 takes a whole move back: after the last step too, the party member can walk again (the game's F10 puts it back but lets it walk no more) | on | at once | [F10](FEATURES.md#f10-takes-a-whole-move-back) |
| Showing what can be used: hold Alt on the map, out of a fight | on | at once | [Alt](FEATURES.md#showing-what-can-be-used-alt) |

**Rule changes**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Hit dice: the better of two, each die rolled twice at creation and at every level (every character) | on | at once | [Hit dice](FEATURES.md#hit-dice-the-better-of-two) |
| Half-giants' two-handed weapons: a half-giant wields one in one hand, a shield or a light weapon in the other | on | at once | [Half-giants](FEATURES.md#half-giants-two-handed-weapons) |
| Helms give AC 1 (the game's helms give none) | on | at once | [Helms](FEATURES.md#helms-give-ac-1) |

**More character customization**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Kits: three for each class and some for multiclass characters, one a character, each giving something and costing something (chosen on the creation panel's KIT page, or after DUAL by a human with none) | on | new characters, and a human's DUAL | [Kits](FEATURES.md#kits); [every kit](KITS.md) |
| Fuller starting gear: new characters (and the game's own party) also get a weapon they can use, a sling, and leather armour where they may wear it | on | new characters (the game's own party: in a new game) | [Starting gear](FEATURES.md#fuller-starting-gear) |

**New content** (the tab's note: "People, a quest, an arena bout and items:
from the next start, in places not yet visited. What a saved game already has
(people met, items given) stays in it. The new spells and defilers' scrolls: at
once.")

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| New spells: six for wizards (Cat's Grace, Erdlu Claw, Fogbolt, Reflected Image, Spook and Friends) and ten 6th-level priest spells (Heal, Harm, Blade Barrier...); in Wake of the Ravager also nine 8th and 9th-level wizard spells | on | at once | [Wizard](FEATURES.md#new-wizard-spells), [priest](FEATURES.md#6th-level-priest-spells), [Ravager](FEATURES.md#nine-high-level-wizard-spells-wake-of-the-ravager) spells |
| Kalzith, a defiler slave in the slave pens who sells arcane scrolls | on | first visit (the slave pens) | [Kalzith](FEATURES.md#kalzith) (spoilers) |
| Semyon in the slave pens after he leaves the arena, and breaking out with Scar | on | first visit (the slave pens) | [Semyon](FEATURES.md#semyon) (spoilers) |
| The cooked vulture: Dinos cooks it for the party (XP and a full rest) | on | next start | [Vulture](FEATURES.md#the-cooked-vulture) (spoilers) |
| Defilers' scrolls: a defiler in a fight carries a scroll of a random preserver spell one time in 20, dropped where it dies | on | at once | [Scrolls](FEATURES.md#defilers-scrolls) (spoilers) |
| New items, magical and mundane: weapons, armour and other gear on the game's people, in its shops and chests, and the champions' arena bout after Scar's death | on | first visit (each item's area) | [New items](FEATURES.md#new-items) (spoilers); [player guide](PLAYER-GUIDE.md#new-items) |

**Engine (from the next start)**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| DOSBox-X (the default when there is one: it comes with the mod on Windows; elsewhere choose your own below) / GOG's DOSBox 0.74, which comes with the game | DOSBox-X when there is one, else GOG's DOSBox | next start | [Engine](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x) |
| Choose the DOSBox-X program... | (a button) |  | your own DOSBox-X (2025.01.01 or later): [Engine](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x) |

**Game speed (from the next start)**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| GOG's own (walking can be choppy with shadows and dust) / Faster: for an older PC (fewer pictures a second with the whole party in view) / Fastest: the whole party walks at full speed, nearly every picture shown (the default) | Fastest | next start | [Game speed](FEATURES.md#game-speed) |
| Steady pace: walking at full speed on the map whatever is drawn (a picture skipped rather than the party slowed) | on | next start | [Game speed](FEATURES.md#game-speed) |

**Picture and music (from the next start)**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Plain: every pixel of the game as a block (the default) / Scanlines: a black line under each row of the picture, as on an old monitor / TV: a dimmed line under each row of the picture, softer than scanlines / Sharp: hard-edged pixels at any size, the stretching left unsmoothed (DOSBox's OpenGL) | Plain | next start | [Picture](FEATURES.md#picture-and-music) |
| Music device | Windows' default | next start | [Music](FEATURES.md#picture-and-music) |
| Choose a soundfont file... | (a button) |  | DOSBox-X only; **No soundfont** forgets it: [Engine](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x) |

**Dark Sun Recompiled (from the next start)**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Wide view: the map around the game's own view, in a 16:9 window (off: the game's own 4:3 picture throughout) | on | next start | [Recompiled](FEATURES.md#dark-sun-recompiled) |
| Smooth scrolling: the wide map glides between the game's scroll steps | on | next start | [Recompiled](FEATURES.md#dark-sun-recompiled) |
| Map zoom at the start | the last one used | next start | 2x to 5x: [Recompiled](FEATURES.md#dark-sun-recompiled) |
| Wake of the Ravager's map edge | every frame | next start (of the sequel) | [Recompiled](FEATURES.md#dark-sun-recompiled) |
| MT-32 ROMs | none (the program's own `dsun.ini` decides) | next start | **Choose a folder...**, **No ROMs**: [Recompiled](FEATURES.md#dark-sun-recompiled) |
| GUS patches | none (the program's own `dsun.ini` decides: the FM music) | next start | **Choose a folder...**, **Choose a .cfg file...**, **No patches**: [Recompiled](FEATURES.md#dark-sun-recompiled) |
| Full log: every line in dsun.log, none left out, for a bug report (the log grows large) | off | next start | [Recompiled](FEATURES.md#dark-sun-recompiled) |

**Wake of the Ravager (optional)** and **Saves**

| Loader label | Default | Takes effect | More |
|---|---|---|---|
| Choose its folder... | found by itself where it can be | next start | [Requirements](#requirements) |
| Shattered Lands' screens and icons in Wake of the Ravager (the USE screen, the inventory, the menus and the spell and psionic icons, from its next start) | on | next start (of the sequel) | [Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| Take the party to Wake of the Ravager... | (a button) |  | [Taking the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) |
| Quick save and quick load: on the map, F5 saves at once on the QUICK page of the save window, and F9 opens the load window there (in Wake of the Ravager too, where F5 is otherwise the sound effects' key) | on | at once | [Quick save](FEATURES.md#quick-save-quick-load-and-autosave) |
| Autosave: on coming into another area and after a fight, on the QUICK page of the save window | on | at once | [Autosave](FEATURES.md#quick-save-quick-load-and-autosave) |
| Open the folder | (a button) |  | the Named saves folder: [Named saves](FEATURES.md#saves-under-their-names) |
| Wake of the Ravager's | (a button) |  | the sequel's: [Saves in the sequel](RAVAGER.md#saves-in-the-sequel) |
| Put a save in a slot... | (a button) |  | [Named saves](FEATURES.md#saves-under-their-names) |

### Elsewhere in the Loader

The Loader's other settings are outside the Options tab, and **Restore defaults** leaves them be.

| Setting | Where | Default | Kept |
|---|---|---|---|
| **Game window**: Single (320x240), Double (640x480), Triple (960x720), Quadruple (1280x960) or Full screen; with Dark Sun Recompiled as the engine, Wide (960x540, 1280x720, 1600x900, 1920x1080, 2560x1440: those that fit the screen) or Full screen | the top of the window | Triple (960x720); Wide (1280x720) | remembered (`settings.json`); counts from the next start |
| **Text size**: **A+** and **A-** (or Ctrl +, Ctrl - and Ctrl 0), up to 2.5 times | the top of the window | normal | for this session: the Loader opens at the normal size |
| **Readable layout** | above the dice log | on | remembered (`settings.json`) |
| **Show details (the sums behind each roll)** | above the dice log | on | for this session |
| **Show unlabelled rolls** | above the dice log | off | for this session |
| **The game folder** | asked for at the first **Play Shattered Lands** when it isn't in GOG's usual folders, or `--game-dir` ([troubleshooting](#troubleshooting)) | found in GOG's usual folders | remembered (`settings.json`) |
| **Dark Sun Recompiled or DOSBox** | found in or beside this folder, or `--recompiled` and `--dosbox` ([Dark Sun Recompiled](#dark-sun-recompiled)) | Recompiled when it is found and no engine is chosen on the Options tab; else the Options tab's engine | looked for at each start; a choice made with `--recompiled` or `--dosbox` remembered (`settings.json`) |
| **The DOSBox-X program** and **the soundfont file** | the Options tab (**Choose the DOSBox-X program...**, **Choose a soundfont file...**: [the engine](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x)) | none | remembered (`settings.json`); **Restore defaults** sets the engine back to the default (DOSBox-X when there is one, else GOG's DOSBox) and leaves these two |
| **The combat log's panel**: shown or hidden (**L**), and its size (**-** and **+**) | on the game's map ([the combat log](FEATURES.md#the-combat-log-in-the-game)) | shown, seven lines | remembered (`settings.json`) |
| **Speakers' names** | the Dialogue tab (**Name speaker...**, or a right-click on a name) | learned from the talk | remembered (`settings.json`) |
| **Which Options sections are open** | the Options tab (a section's header) | all closed | remembered (`settings.json`) |
| **Show** and **Only spells the party has a caster level for** | the Spells tab | all, off | for this session |
| **Keep a journal** | the Journal tab | on | remembered (`settings.json`) |

What each does: [the Loader's window](#the-loaders-window) and [the dice
log](#the-dice-log).

## Accessibility

The Loader aims at Ontario's accessibility standard (the AODA's) for software people read, WCAG 2.0
level AA:

- **Contrast:** every colour used for text has at least 4.5:1 contrast with
  its background (the game's lighter stone is kept for bevels, not behind
  text).
- **Colour is never the only signal:** log lines say `HIT`, `miss`, `saves`
  and so on in words, and changed bytes in the record view are underlined as
  well as highlighted.
- **Text size:** **A+** / **A-** at the top, or **Ctrl +**, **Ctrl -** and
  **Ctrl 0** (back to normal), enlarge or shrink all text up to 2.5 times.
  The Options tab's longer lines wrap to the window rather than run out of it.
- **Keyboard:** Tab and Shift+Tab move between controls, and the one with the
  keyboard focus is outlined in yellow. **Ctrl+Tab** switches tabs, as do
  **Alt+L** (Dice log), **Alt+I** (Dialogue), **Alt+J** (Journal), **Alt+S** (Spells), **Alt+M**
  (Memory tools) and **Alt+O** (Options), and on the party side **Alt+C**
  (Characters) and **Alt+A** (All fields).
- **In the game,** Tab and Enter choose and attack an enemy in a fight with no
  aiming of the mouse (see
  [Choosing an enemy](FEATURES.md#choosing-an-enemy-tab-enter-and-the-rings)).
- **The game's font** is only used for the window's title: it's a 9-pixel
  bitmap font, fine enlarged as a heading but harder to read than ordinary
  text, so everything else is in the system's fonts. The combat log in the
  game uses a small font of the Loader's (8 pixels a line; its header, buttons and filters in the game's); the
  same lines are in the Dice log tab at any text size.
- **Screen readers:** tkinter's windows are not read well by screen readers.
  **Save...** on the Dice log, Dialogue and Journal tabs writes the log to a text file,
  and `py -3-64 -m dsloader dicelog` prints the same log (dialogue included) in
  a command prompt, which screen readers do read.

## Updating

Close the game and the Loader, then unzip the new release into a folder of its own.
Copy these files and folders from the old Loader folder if present.

- `settings.json` keeps your options.
- **Named saves** keeps the named copies of manual saves and the `Replaced -` copies from
  restores. A restore copy can be the only remaining copy of a save.
- **Named saves (Wake of the Ravager)** keeps the sequel's named and replaced saves.
- **Journal** keeps your journal history and the last quest reading. Each game save
  contains a reference to its journal history here.
- `dos/RAVITEMS.GFF`, if you have taken a party to Wake of the Ravager, keeps the items the Loader
  made for it. Copy this one file into the new `dos` folder; the rest of `dos` is made again
  at each start.
- `settings.json.bad` and numbered copies (`settings.json.bad-2` and on), if any, are options the
  Loader couldn't read. Keep them until you have mended them or no longer want them.

Your game saves and characters stay in the game folder or its `cloud_saves` folder.
If you installed [Dark Sun Recompiled](#dark-sun-recompiled) inside the old Loader folder,
move it into the new folder or into a `darksun-recompiled...` folder beside it.
Before deleting the old Loader folder, open a known save from the new Loader and
check that its journal history appears. Open each game's named-save folder and confirm that your backups are there.

## Compatibility with older saves

A save from the original game or an earlier version of the mod loads in this one and plays with
every fix and rule change from the moment it is loaded (what an old bug already did stays in it),
but kits, fuller starting gear and much of the new content come only with a new game, and new gear
only in areas the save hasn't been to. A save made with a newer version may not load in an older
one: one made with 2.18.0 or later doesn't load in 2.17 or earlier (each release that changed what
a save holds says so in [its release
notes](https://github.com/daaki85/darksun-obsidian-edition/releases), with what follows an older save).

Wake of the Ravager's saves are converted at each start from the Loader, and then load only from the
Loader: [your sequel saves are converted](RAVAGER.md#your-sequel-saves-are-converted) says how to
turn them back.

## Uninstalling

Delete the Loader's folder. If you played Wake of the Ravager from the Loader, **first convert its
saves back** (it needs the Loader: [your sequel saves are
converted](RAVAGER.md#your-sequel-saves-are-converted)), or they won't load in the sequel by itself.
**What the mod changes on your computer:** the Loader patches copies of program and data files. Its changes in the game folders include roster sound preferences and the sequel save conversion described above.

| File or folder | What it holds |
|---|---|
| `settings.json` | your options, and what the Loader remembers (who has had their pockets picked, speakers' names); if it is ever damaged, it is kept as `settings.json.bad` (then `settings.json.bad-2` and on, none written over) and the defaults used |
| `crash-logs` | crash, freeze and item reports |
| `Named saves` and `Named saves (Wake of the Ravager)` | a copy of each save under the name you gave it, made while the Loader's window is open: one a slot, replaced when the game saves over that slot (not a backup history), and the `Replaced -` copies a restore keeps |
| `Journal` | the journal: everything said and every reward, for every game played, and the quests as last read from the game ([the Journal tab](#the-journal-tab)) |
| `dosbox_dicelog.conf` | DOSBox's settings for the game the Loader starts, written at each start |
| `dosbox-x` | [DOSBox-X](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x): on Windows the program itself (`dosbox-x.exe`, with its licence `COPYING.txt` and `SOURCE.txt`, where its source is); with it as the engine, its settings for the game (`obsidian.conf`), what it printed (`dosbox-x.log`) and anything it writes itself; and, while the game runs, a 32 MB file `obsidian-edition-....mem` in `/dev/shm` or the temp folder, removed when the game ends |
| `play.log` | what went wrong, when the game was started with `Play Dark Sun (in-game rolls).bat` or `Play Wake of the Ravager (in-game rolls).bat` |
| `dos` | the Loader's helpers, and the patched copy of the game (`DSUNLOG.EXE`) with copies of its data; `PREPCACHE.JSON` notes what each copy was made from, so a copy whose game files, options and mod version are unchanged is kept for the next start instead of being made again. One file is yours: `RAVITEMS.GFF`, the items made for Wake of the Ravager when a party is taken across ([updating](#updating)) |
| `layouts`, `.dsloader-search.json` | only from the Memory tools ([DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#mapping-memory)) |
| the game folder | your saves (page 1 in the game's own `SAVE` files, pages 2 to 4 as `SAVB`, `SAVC` and `SAVD`, the quick saves and autosaves as `SAVQ`) and characters in `CHARSAVE.GFF` |
| Wake of the Ravager's folder | its roster (`CHARSAVE.GFF`), `DARKRUN.GFF`, `DARKSAVE.GFF` and saves, converted for the mod at each start from the Loader, each kept first as `NAME.42H`; `CHARSAVE.GFF.BAK` from the first party transfer ([your sequel saves are converted](RAVAGER.md#your-sequel-saves-are-converted)) |

Page 1's saves (`SAVE*`) and `CHARSAVE.GFF` load in the original game as long as they hold none of
the new items ([back up your saves](#one-time-setup)); the extra pages (`SAVB*`, `SAVC*`, `SAVD*`, `SAVQ*`)
are read only by the mod's patched game.

## When something goes wrong

### Troubleshooting

- **Windows warns about the `.bat` file** ("Open File - Security Warning"):
  see [One-time setup](#one-time-setup).
- **An antivirus program blocks or quarantines the Loader.** The Loader reads
  and writes DOSBox's memory while you play, as debuggers and game trainers do,
  which some antivirus programs distrust. Allow the Loader's folder, or start
  just the game with **`Play Dark Sun (in-game rolls).bat`** to see whether
  the trouble is the Loader's window.
- **The game runs slowly, or the sound stutters:** choose a lower
  [game speed](FEATURES.md#game-speed).
- **Walking looks jerky with the whole party in view:** steady pace is
  skipping pictures so no one slows down. **Fastest** game speed on a quick
  computer skips almost none; untick steady pace to see every picture at the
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
  its copies of the game's files (the new items, Kalzith, the script repairs), and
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
  it, and if it gets low with the map up, the dice log says so: save and
  restart the game soon, as a fresh start has all of it back.
- **DOSBox-X is not confirmed yet on macOS.** DOSBox-X is the default engine, and on Windows it
  comes with the mod. Both games have been played under it on Linux and on Windows; on macOS nothing
  has been run ([what has been tried](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x)).
  If the game won't start or misbehaves under it, choose **GOG's DOSBox 0.74** in
  the Options tab's **Engine** section and tell us what happened.

### Crash, freeze and item reports

When something goes wrong, the Loader saves a report in the `crash-logs`
folder (beside `Start Obsidian Edition.bat`), named for the time, and says so
in the dice log (or, with `Play Dark Sun (in-game rolls).bat`, in a message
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
| **Crash** (`crash-2026-10-04-213012.txt`) | the game stops with an error, or DOSBox closes while the game still runs | how DOSBox closed (its exit code), what the game left on the screen and the message it last wrote, with the calls that led to it; how long the game ran and the game speed; DOSBox's own `stdout.txt` and `stderr.txt`, if it wrote them (with Dark Sun Recompiled, the end of its `dsun.log`); any writes into the game the Loader refused as unsafe; the game's memory at the last reading and at its lowest |
| **Freeze** (`freeze-2026-10-16-213012.zip`) | you press **Freeze report**; with Dark Sun Recompiled, also by itself when its window stops answering for 8 seconds or the game's code stops for 15 | where the game was running for the last few seconds (the helper notes it about 4 times a second; with Dark Sun Recompiled, the last functions the game entered, whether its window and the game still run, and the end of its `dsun.log`), whether the game's timer and the map still move, the helper's own state, and a copy of the game's memory (about 1 MB: the party, the map and the fight, nothing outside the game); and, to play the freeze again, the game's running files (`DARKRUN.GFF`, `DARKSAVE.GFF`, `CHARSAVE.GFF`), your five newest saves (autosaves and quick saves too), the Loader's `settings.json` and the logs (`dsun.log` and `dsun-previous.log` with Dark Sun Recompiled, DOSBox-X's log, and `play.log` with the in-game rolls' `.bat` files) |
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
Recompiled the Loader doesn't wait for you: when the game's window stops
answering for 8 seconds (Windows then calls it "Not responding" and may close
it), or the game's code stops for 15, it saves a freeze report by itself and
the dice log says where. You can still press **Freeze report** too.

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
these pages, which isn't the project's to license. Obsidian Edition is a fan project, not affiliated
with or endorsed by the owners of Dark Sun or Dungeons & Dragons, whose names and trademarks are
theirs, and it includes none of the game's files: you need your own copy of the GOG release.

**Credits:** the code and documentation were written by Claude, Anthropic's AI model, in Claude
Code, under the direction and testing of daaki85. The game is Dark Sun: Shattered Lands (1993), by
Strategic Simulations, Inc., under licence from TSR, Inc.; the Dark Sun setting was created by Troy
Denning and Timothy B. Brown. The research, rules and tools the mod draws on are credited in full on
[the project's page](https://github.com/daaki85/darksun-obsidian-edition#credits).
