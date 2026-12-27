# Obsidian Edition

Obsidian Edition adds adventures, character choices and visible dice rolls to **Dark Sun: Shattered Lands** and **Wake of the Ravager**.
Install both games. Start with Shattered Lands if you're new. You can [take your party into Wake](RAVAGER.md#taking-the-party-to-wake-of-the-ravager).

- [Install on Windows](#running-it-windows) or [Linux](#linux). Already have [Dark Sun Recompiled](#dark-sun-recompiled)? You may already have the mod.
- [Trouble starting?](#troubleshooting) You can also [update an older copy](#updating) or [find a save file](#where-your-saves-are).

**Your first game**

[Your first evening](FIRST-EVENING.md) takes you from the title menu to your first fight, rest and save, click by click.

- [Choose a party](CHARACTERS.md#making-a-party) and [beginner kits](KITS.md#choosing-a-first-kit) or [change the mod's settings](LOADER.md#the-options-tab-at-a-glance).
- [Walk, talk, pick things up and put on armour](PLAYER-GUIDE.md#playing). You can also [look up a key](PLAYER-GUIDE.md#the-games-keys) or [a word](PLAYER-GUIDE.md#glossary).
- [Fight and end your turn](PLAYER-GUIDE.md#how-to-end-a-turn) or [cast a spell or use a psionic power](MAGIC.md#magic).
- [Heal wounds and cure poison](PLAYER-GUIDE.md#getting-started), [rest](MAGIC.md#resting) or [bring someone back to life](PLAYER-GUIDE.md#falling-dying-and-raising-the-dead).
- [Save your game or load an earlier one](PLAYING-WITH-THE-MOD.md#saving-and-loading).

Press **Help** in the Loader or open `manual/index.html` for this manual offline.
Press **/** to search. The [online manual](https://daaki85.github.io/darksun-obsidian-edition/) follows work in progress.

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

The **Loader** is the program that starts either game with the mod and your settings. It changes only copies of the games'
programs and data. Your saves are still the games' own files, so **back up both game folders before your first start.**

- Choose a [kit](KITS.md) to specialise in your class. Learn [weapons](WEAPON-SPECS.md) and [magic](MAGIC.md).
- See your [party](LOADER.md), read [dice rolls](DICE-LOG.md) and follow quests in the [Journal](LOADER.md#the-journal-tab).
- Explore by day or night. See [Playing with the mod](PLAYING-WITH-THE-MOD.md), [outfits](OUTFITS.md) and [changes by game](FEATURES.md).
- **Spoilers** follow in [People](PEOPLE.md), [Creatures](CREATURES.md) and the item lists for [Shattered Lands](ITEMS.md) and [Wake](ITEMS-RAVAGER.md).
- Developers and map makers can read [how the game works](HOW-THE-GAME-WORKS.md), the [bug fixes](GAME-BUGS.md) (spoilers), the
  [area editor guide](AREA-EDITOR.md) and the
  [development notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md).

## Requirements

You need both games, whichever one you play, because the mod uses pictures from each. The one you play must be the GOG
release. The other can also be the Steam version or the original disc. You must be able to write to both folders.

In the GOG release of Shattered Lands, `DSUN.EXE` is 611,408 bytes. With another version the Loader starts the original
game without the mod, and tells you why.

The Windows release includes DOSBox-X, and it can install Python for you. The Loader needs 64-bit Python 3.8 or later with
Tk, and no other packages. Nobody has tried the mod on [macOS](ENGINES.md#what-has-been-tried) yet.

### Linux

While a game runs, the Loader keeps a 32 MB file in `/dev/shm`, or in your temporary folder. For music you need a
soundfont, a `.sf2` file of instrument sounds. With X11, install `xdotool` too: it gives the mouse back to DOSBox when you
close one of the mod's pages.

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
7. Click **Play Shattered Lands** or **Play Wake of the Ravager**. [Wake converts your saves at launch](RAVAGER.md#your-sequel-saves-are-converted).
   When the Loader asks for a game, choose the folder that contains that game's `DSUN.EXE`.
   It may find the other game beside it.

### Suggested system requirements

These are estimates for DOSBox, where the speed of one processor core is what counts. If the sound stutters,
[choose a slower setting](PLAYING-WITH-THE-MOD.md#game-speed). Dark Sun Recompiled doesn't use this setting.

| Game speed | Processor (one core's speed), an estimate | Memory |
|---|---|---|
| As the game ships | anything that runs the game | 2 GB |
| Faster | a dual-core from about 2010 on, 2 GHz or more (Intel Core i3 or AMD Phenom II) | 4 GB |
| Fastest (the default) | a processor from about 2015 on, 3 GHz or more (Intel Core i5 or AMD Ryzen) | 4 GB |

The Loader itself needs about 100 MB of memory.

## Running it (Windows)

These steps cover the separate Windows download. For the bundled version see [Dark Sun Recompiled](#dark-sun-recompiled).

### One-time setup

1. Install [both games](#requirements). Find each folder containing `DSUN.EXE`. Copy both entire folders somewhere safe, including `cloud_saves`, before running any batch file.
2. Download `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip` from [Releases](https://github.com/daaki85/darksun-obsidian-edition/releases/latest).
   Extract the whole zip to a writable folder outside `C:\Program Files`. Open the folder named after the release.
   If you used **Code → Download ZIP**, open `obsidian-edition` instead.
3. Double-click **Start Obsidian Edition.bat**. If Windows asks about an unknown publisher, verify the download came from this project before choosing **Run**.
   You can also select **Unblock** in the zip's Properties before extracting. If your antivirus program names a threat, [stop](#troubleshooting).
4. If asked to install Python, answer **Y**. Windows uses winget to install it for your account. Setup continues automatically.
   If the window says it can't see the new installation, close it and start the batch file again.
5. Without winget, install [64-bit Python](https://www.python.org/downloads/) yourself. Keep **tcl/tk and IDLE** selected.
   Tick **Add python.exe to PATH** and reopen the batch file.

### Every time you play

1. Open **Start Obsidian Edition.bat**. The **Start here** panel shows whether the Loader found both games.
2. Keep the defaults or choose [Options](LOADER.md#the-options-tab-at-a-glance). If Recompiled is installed, select **What runs the game → DOSBox-X** to use DOSBox-X instead.
3. Click **Play Shattered Lands** or **Play Wake of the Ravager**. **Wake converts your saves at launch.** [Read this first](RAVAGER.md#your-sequel-saves-are-converted).
4. If a game is missing, answer **Yes** and select its folder containing `DSUN.EXE`. The Loader remembers it. **No** cancels.
5. Start a new game for all the additions or [load a save](#compatibility-with-older-saves). Check **Characters** and **Dice log** in the Loader.

**The size of the game's window.** Choose it under **Game window** at the top of the Loader, for the next start. In DOSBox the
sizes are Single (320×240), Double (640×480), Triple (960×720, the usual one) and Quadruple (1280×960). If Quadruple doesn't work
on your computer, choose Triple. Dark Sun Recompiled has [wide sizes](LOADER.md#settings-restore-defaults-leaves-alone) instead.

**Full screen** while you play:

- DOSBox-X: F11 and F together on Windows, F12 and F elsewhere.
- GOG's DOSBox: Alt+Enter.
- Dark Sun Recompiled: F11 or Alt+Enter.

### Other ways to start

Run only one of these at a time, because they share your saves. That goes for older Loaders and GOG's own shortcuts too.

- **Play Shattered Lands (no Loader window).bat** and **Play Wake of the Ravager (no Loader window).bat** start a game with
  your last settings and no Loader window. If the game doesn't start, `play.log` has the reason.
- Drag a save onto **Show Save.bat** to see the party in it, from either game.
- GOG's own shortcut starts the original game, without the mod. The Loader can show that party, but not its rolls.

**From a command prompt** in this folder, `py -3-64 -m dsloader play` starts Shattered Lands with no Loader
window, and `play --ravager` the sequel. `launch` in place of `play` opens the Loader's window too.
`--fullscreen`, `--windowed` and `--window-scale` (1 to 4, the **Single** to **Quadruple** sizes) set the game
window, and are remembered. A folder can follow `--ravager`: the sequel's, when the Loader doesn't find it.

## DOSBox-X or GOG's DOSBox

The games were made for old PCs, so another program has to run them on yours. That program is called the **engine**. The
Windows download brings one, DOSBox-X. GOG's release brings an older one, DOSBox 0.74, and the third is Dark Sun Recompiled. Before you start a
game you can choose [the engine](ENGINES.md#which-engine-starts), [the picture](ENGINES.md#the-picture) and
[the music device](ENGINES.md#the-music-device).

## Dark Sun Recompiled

[Recompiled](RECOMPILED.md#the-program-and-the-mod) runs both games directly in widescreen. It's still an alpha. Keep DOSBox and your backups.

From 0.3.0 the download includes the mod. Follow [Start here](https://github.com/daaki85/darksun-obsidian-edition#start-here).
Open `dsun` and choose a game marked **OBSIDIAN EDITION**.
To use your existing Loader, unpack `darksun-recompiled-windows-x64.zip` or the Linux `.tar.gz` beside `Start Obsidian Edition.bat`.
The Loader prefers Recompiled when available. The first build takes a few minutes.

![Shattered Lands on Dark Sun Recompiled's 16:9 wide view: a fight in Mikquetzl's temple, the combat log at the bottom right](docs/recompiled-wide-view.png)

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

### What the mod writes

In the Loader's own folder, the files worth keeping are those listed under [Updating](#updating). Its
[reports](#crash-freeze-and-item-reports) are in `crash-logs`.

In the games' folders the mod writes the list of your characters (`CHARSAVE.GFF`), your saves and the order of the quick
saves (`quick-saves.json`). Two more matter if you make maps of your own:

- `sl-area-numbers.json`, in the game's folder. Your saves need it to find the people and things on your maps.
- `area-test-saves`, in the Loader's folder. It holds your own saves while you try a map from the area editor, so don't
  delete it until they are back.

Page 1's saves (`SAVE*`) and `CHARSAVE.GFF` of Shattered Lands load in the original game as long as they
hold none of the new items ([back up your saves](#one-time-setup)); the extra pages (`SAVB*`, `SAVC*`,
`SAVD*`, `SAVQ*`) are read only by the mod's patched game. Wake of the Ravager's converted files load
only from the Loader ([where your saves are](#where-your-saves-are)). On Dark Sun Recompiled
[people breathe as they stand](RECOMPILED.md#figures-that-move-while-they-stand). If you load a save made there in the
original Shattered Lands, somebody may be out of sight until they move. The mod shows everyone, on any program.

## Updating

1. Close both programs. [Back up both games](#files-backups-and-recovery). For custom maps, do these checks in the old version first.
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
   Recompiled users need version 0.3.0 or later. Its download includes the new Loader in `obsidian-edition`.
   Choose a game marked **OBSIDIAN EDITION**. If it finds the old Loader, choose **New version** to copy the files in step 3.
   It looks inside the new program's folder, beside that folder and one folder further up. If it doesn't ask, copy the files yourself.

3. Copy these from the old Loader folder if present. Keep the same paths.
   - `settings.json` and any damaged `settings.json.bad` copies you want to recover.
   - Both **Named saves** folders with all backups, including **Earlier saves** and **Replaced -** copies.
   - **Journal** for the history linked to each save.
   - `dos/RAVITEMS.GFF` for transferred equipment and `dos/sl-area-items.json` and `dos/wotr-area-items.json` for custom items.
     Missing files can cost you items or change their identity. Leave the rest of `dos` alone.
   - `area-test-saves` and only your own JSON maps in `areas/sl` and `areas/wotr`. Keep the new release's Grey Isles and Draj maps.
4. Copy `dsun.ini` between Recompiled folders for game paths, music and window settings. Expect a rebuild.
5. From now on use only the new Loader. If you have maps of your own, press Play and look for a line that begins with
   **Started without**. It names each map that was left out. If the mod uses that map's number now, open the map in the new area
   editor, which gives it a free one. In a save from 2.21.7 or earlier, leave your own maps, and the maps with a door to them, and come back.
6. Before deleting the old folder, load a familiar save. Check its Journal, both named save folders and any items transferred to Wake.

## Compatibility with older saves

An older save loads, and gets all the current rules and fixes. What an old bug has already done to it stays. For kits, the
full starting gear and all the new content, start a new game. In an older save, new gear appears only in areas that the party
hasn't visited yet. Don't open a newer save with an older version of the mod.

**Shattered Lands story spoilers.** The road to the Grey Isles starts on the Elven Slavers' map, and the City of Draj opens
after the final battle. If you saved on the Elven Slavers' map, in Teaquetzl, in the fields, in the sewers or in the slave
pens, leave that map and come back first.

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

- **A security warning.** See [the setup](#one-time-setup). If your antivirus program names a threat, stop. [Tell us](#reporting-a-problem)
  its name, where you downloaded the mod and which version it is.
- **A slot is empty or holds an old save.** Don't save over it. Close the game, [find the right folder](#where-your-saves-are) and back up
  both copies. **Show Save.bat** shows you the party in each. Then put the right file back, or use
  [Put a save in a slot](LOADER.md#named-saves).
- **The game ends at once, or says that copying DARKSAVE.GFF to DARKRUN.GFF failed.** `DARKSAVE.GFF` and `CHARSAVE.GFF` must be beside
  `DSUN.EXE`. If one is missing, copy it from the game's `__support\save` folder, but don't replace a file that is already
  there. You must be able to write to the game's folder.
- **An error about permission or a path.** Put the games and the mod in folders that you can write to, with no accented letters in
  their names. On Linux choose your own DOSBox-X in [step 6](#linux).
- **The party walks in jerks.** See [Steady pace](PLAYING-WITH-THE-MOD.md#steady-pace).
- **The mouse can't leave the game's window.** In DOSBox, Ctrl+F10 lets it go. A click in the window catches it again.
- **The Loader shows no party or no rolls.** Start the game from the Loader or one of its batch files. The Loader needs
  [64-bit Python with Tk](#requirements).
- **The Loader starts the wrong copy of the game.** Open a command prompt in the Loader's folder and type
  `py -3-64 -m dsloader launch --game-dir "D:\Games\Dark Sun Shattered Lands"`, with your own path. Or delete the `"game_dir"`
  line from `settings.json`, and the Loader searches again.
- **Started without ...** The Loader couldn't add some part of the mod, and tells you which and why. Close the game without saving,
  because such a save may not load later. Put the cause right, often a file that is missing or open in another program, and start again.
- **Could not remove the game data override.** Another program has a file in the Loader's `dos` folder open. The message names
  it. Close that program, check that you can delete the file, and start again.
- **settings.json can't be read just now.** A backup or a virus scan may have the file open. Start the game again in a little while.

### Known issues

- **The game can stop with an error after a fight in the arena.** Load your last save to go on. We don't know the cause yet.
- **In a long session, figures can vanish from the screen and the game then freezes.** This is rare now. If it happens,
  press **Freeze report** in the Loader before you close the game.
- **The game can run out of memory in a long session.** The dice log warns you when little is left. Then save and start the
  game again.
- **DOSBox-X is untried on macOS** ([what has been tried](ENGINES.md#what-has-been-tried)). If the game won't
  start or misbehaves under DOSBox-X, choose **DOSBox 0.74, which comes with the game** in the Options tab's
  **What runs the game** section and tell us what happened.

### Crash, freeze and item reports

When something goes wrong, the Loader writes a report into its `crash-logs` folder and names the file in the dice log or in a
message box. It can do that only if you started the game from the Loader or one of its batch files.

**Read a report before you share it.** It can hold the paths of your folders, your characters' names, your settings, the last 300
lines of the dice log and the last 80 of the dialogue.

| Report | What to look for |
|---|---|
| Crash (.txt) | Error, last screen, game speed, memory use and program logs |
| Freeze (.zip) | Recent activity, game memory, running saves and roster, five newest saves, settings and logs |
| Item (.txt) | Missing item, owner, location, turn and inventory before and after |

Recompiled also saves a freeze report if its window stops responding for eight seconds or the game stops for 15.

- **After a crash**, read the error on the screen before you press a key. The report says whether the game or DOSBox failed.
- **When the game freezes**, press **Freeze report** in the Loader before you close the game, and send the whole zip. It has your
  newest saves in it. The Loader keeps the last 20.
- **When an item vanishes** from the whole party with nothing to explain it, the Loader writes an item report by itself. An item
  that acid or Detonate destroys is reported too.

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

**Licence:** The GNU General Public License v3.0 (`LICENSE`, in this folder) covers Obsidian Edition's
own work. It gives you no rights to the original games or to the original art, text or code that the
mod's redrawn figures, outfits and patches build on. You need your own copy of each game you play.

The Loader's own artwork (its carved controls, weathered stone
borders, silver name plates, portrait backdrops, connection light, and the title strip's stone rail
and jewel) is original and under the same licence; its title is drawn in your installed game's font,
or a system font without it. Obsidian Edition is a fan project, not affiliated
with or endorsed by the owners of Dark Sun or Dungeons & Dragons, whose names and trademarks are
theirs. It includes none of the games' files.

**Credits:** the code and documentation were written by Claude, Anthropic's AI model, in Claude
Code, under the direction and testing of daaki85. Most of the mod's own art (the class outfits, the
inventory paintings, the sequel's redrawn figures, the new item icons, Celgor's figure and face) was
drawn by Codex, OpenAI's AI coding model, which also wrote some of the code and reviews the work for
bugs. The games are Dark Sun: Shattered Lands (1993) and Dark Sun: Wake of the Ravager (1994), by
Strategic Simulations, Inc., under licence from TSR, Inc.; the Dark Sun setting was created by Troy
Denning and Timothy B. Brown. The research, rules and tools the mod draws on are credited in full on
[the project's page](https://github.com/daaki85/darksun-obsidian-edition#credits).
