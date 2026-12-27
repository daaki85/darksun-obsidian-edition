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

The **Loader** starts a game with your settings. It changes copies of the programs and game data.
The game still writes to your saves. **Back up both game folders before your first start.**

- Choose a [kit](KITS.md) to specialise in your class. Learn [weapons](WEAPON-SPECS.md) and [magic](MAGIC.md).
- See your [party](LOADER.md), read [dice rolls](DICE-LOG.md) and follow quests in the [Journal](LOADER.md#the-journal-tab).
- Explore by day or night. See [Playing with the mod](PLAYING-WITH-THE-MOD.md), [outfits](OUTFITS.md) and [changes by game](FEATURES.md).
- **Spoilers** follow in [People](PEOPLE.md), [Creatures](CREATURES.md) and the item lists for [Shattered Lands](ITEMS.md) and [Wake](ITEMS-RAVAGER.md).

- For developers and map makers, see [how the game works](HOW-THE-GAME-WORKS.md),
  [bug fixes](GAME-BUGS.md) (spoilers) and the [area editor guide](AREA-EDITOR.md).
- [Development notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md).

## Requirements

Use the GOG release of the game you play. The mod needs artwork from the other game too.
For that copy you can use GOG, Steam or the original disc. Keep both folders writable.
For Shattered Lands check that `DSUN.EXE` is 611,408 bytes. A different version can start without the mod.

The standalone Loader needs 64-bit Python 3.8 or later with Tk. No extra Python packages are needed to play.
The Windows release includes DOSBox-X. [Check engine support](ENGINES.md#what-has-been-tried) for macOS.

### Linux

Allow 32 MB in a writable `/dev/shm` or temporary folder. For music choose a soundfont (`.sf2`).
On X11 install `xdotool` to return the mouse to DOSBox after closing a menu page.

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

These estimates depend on single-core speed. [Choose a slower preset](PLAYING-WITH-THE-MOD.md#speed-presets-by-engine) if sound stutters.

| Game speed | Processor (one core's speed), an estimate | Memory |
|---|---|---|
| As the game ships | anything that runs the game | 2 GB |
| Faster | a dual-core from about 2010 on, 2 GHz or more (Intel Core i3 or AMD Phenom II) | 4 GB |
| Fastest (the default) | a processor from about 2015 on, 3 GHz or more (Intel Core i5 or AMD Ryzen) | 4 GB |

Allow about 100 MB more for the Loader. Use Double on smaller screens or Triple at 1920×1080 and above.

## Running it (Windows)

These steps cover the separate Windows download. For the bundled version see [Dark Sun Recompiled](#dark-sun-recompiled).

### One-time setup

1. Install [both games](#requirements). Find each folder containing `DSUN.EXE`. Copy both entire folders somewhere safe, including `cloud_saves`, before running any batch file.
2. Download `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip` from [Releases](https://github.com/daaki85/darksun-obsidian-edition/releases/latest).
   Extract the whole zip to a writable folder outside `C:\Program Files`. Open the folder named after the release.
   If you used **Code → Download ZIP**, open `obsidian-edition` instead.
3. Double-click **Start Obsidian Edition.bat**. If Windows asks about an unknown publisher, verify the download came from this project before choosing **Run**.
   You can also select **Unblock** in the zip's Properties before extracting. Stop for an [antivirus detection](#troubleshooting).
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

Choose **Game window** before the next start. DOSBox defaults to Triple (960×720). If Quadruple fails, try Triple.
For full screen press F11+F in DOSBox-X on Windows, F12+F elsewhere, Alt+Enter in GOG DOSBox or F11 or Alt+Enter in Recompiled.

### Other ways to start

Run only one copy at a time, including older Loaders and GOG shortcuts. They share saves.

- Use **Play Shattered Lands (no Loader window).bat** or **Play Wake of the Ravager (no Loader window).bat** for your last settings and background logging. Check `play.log` for errors.
- Drag a save onto **Show Save.bat** to inspect the party in either game.
- GOG's own shortcut starts the original game. The Loader can show the party but won't log rolls.

**From a command prompt** in this folder, `py -3-64 -m dsloader play` starts Shattered Lands with no Loader
window, and `play --ravager` the sequel. `launch` in place of `play` opens the Loader's window too.
`--fullscreen`, `--windowed` and `--window-scale` (1 to 4, the **Single** to **Quadruple** sizes) set the game
window, and are remembered. A folder can follow `--ravager`: the sequel's, when the Loader doesn't find it.

## DOSBox-X or GOG's DOSBox

[Choose the engine](ENGINES.md#which-engine-starts), [picture](ENGINES.md#the-picture) and [music device](ENGINES.md#the-music-device) before starting.
DOSBox emulates an older PC. With no other engine available the Loader can use GOG's DOSBox 0.74.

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

Keep the files listed under [Updating](#updating). Check [reports](#crash-freeze-and-item-reports) in `crash-logs`.
Your game folders hold the roster (`CHARSAVE.GFF`), saves and quick save order (`quick-saves.json`).
Keep `sl-area-numbers.json` with custom maps. Don't discard area test backups until your saves return.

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
   Choose a game marked **OBSIDIAN EDITION**. If it finds the old folder, choose **New version** to copy the files in step 3.
   Keep the old Loader near the new program, inside its folder or beside it or its parent. If no prompt appears, copy them yourself.

3. Copy these from the old Loader folder if present. Keep the same paths.
   - `settings.json` and any damaged `settings.json.bad` copies you want to recover.
   - Both **Named saves** folders with all backups, including **Earlier saves** and **Replaced -** copies.
   - **Journal** for the history linked to each save.
   - `dos/RAVITEMS.GFF` for transferred equipment and `dos/sl-area-items.json` and `dos/wotr-area-items.json` for custom items.
     Missing files can cost you items or change their identity. Leave the rest of `dos` alone.
   - `area-test-saves` and only your own JSON maps in `areas/sl` and `areas/wotr`. Keep the new release's Grey Isles and Draj maps.
4. Copy `dsun.ini` between Recompiled folders for game paths, music and window settings. Expect a rebuild.
5. Use only the new Loader. Check **Started without** messages for omitted maps. Open conflicting maps in the new editor to get free numbers.
   For saves from 2.21.7 or earlier, leave and re-enter custom areas and maps with doors to them.
6. Before deleting the old folder, load a familiar save. Check its Journal, both named save folders and any items transferred to Wake.

## Compatibility with older saves

Older saves get the current rules and fixes. Existing damage can remain. Start fresh for kits, full starting gear and all new content.
Look for new gear in areas you haven't visited. Avoid opening newer saves in older versions.

**Shattered Lands story spoilers.** For the Grey Isles road, leave and revisit the Elven Slavers' map.
Draj opens after the final battle. If saved in Teaquetzl, the fields, sewers or slave pens, leave and return.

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

- **Security warning**. See [setup](#one-time-setup). If antivirus detects a threat, stop. Report the alert name, download source and Loader version.
- **Empty or old slot**. Don't overwrite it. Close the game. [Find the right folder](#where-your-saves-are), back up both copies and compare times.
  Check the party with Show Save.bat. Restore the right file or use [Put a save in a slot](LOADER.md#named-saves).
- **DARKSAVE.GFF to DARKRUN.GFF failed** or immediate exit. Check for `DARKSAVE.GFF` and `CHARSAVE.GFF` beside `DSUN.EXE`.
  Copy missing files from `__support\save` without overwriting. Check write access.
- **Permission or path error**. Use writable folders with simple unaccented names. On Linux select your own DOSBox-X under [Options](#linux).
- **Jerky movement**. Enable [Steady pace](PLAYING-WITH-THE-MOD.md#steady-pace).
- **Mouse trapped**. Ctrl+F10 releases it. Click to capture it again.
- **Missing rolls or Python**. Check [Python and Tk](#requirements) and start from the Loader.
- **Wrong game folder**. Run `py -3-64 -m dsloader launch --game-dir "D:\Games\Dark Sun Shattered Lands"` with your path.
  Or remove `"game_dir"` from `settings.json` to search again.
- **Started without**. Fix missing or locked files and restart before saving. A partial installation can leave incompatible saves.
- **Could not remove the game data override**. Close programs using the named file in `dos`. Check you can delete that copy and restart.
- **Settings temporarily unreadable**. Wait for any backup or scan to finish and retry.

### Known issues

Save and restart if memory runs low. After an arena crash reload your last save.
If figures disappear or the game freezes, leave it open and collect a report.

- **DOSBox-X is untried on macOS** ([what has been tried](ENGINES.md#what-has-been-tried)). If the game won't
  start or misbehaves under DOSBox-X, choose **DOSBox 0.74, which comes with the game** in the Options tab's
  **What runs the game** section and tell us what happened.

### Crash, freeze and item reports

Start through the Loader or its batch files for reports. Check the dice log or message box for the file in `crash-logs`.
**Read before sharing.** Reports can include paths, character names, settings, the last 300 log lines and 80 lines of dialogue.

| Report | What to look for |
|---|---|
| Crash (.txt) | Error, last screen, game speed, memory use and program logs |
| Freeze (.zip) | Recent activity, game memory, running saves and roster, five newest saves, settings and logs |
| Item (.txt) | Missing item, owner, location, turn and inventory before and after |

Recompiled also saves a freeze report if its window stops responding for eight seconds or the game stops for 15.

- After a crash read the error before pressing a key. The report distinguishes a DOSBox failure from a game error.
- For a freeze press **Freeze report** before closing the game. Send the whole zip. It includes recent saves. Only the last 20 freeze reports are kept.
- Unexplained losses from the whole party trigger an item report after two seconds. Loading resets the check. Acid and Detonate can trigger reports too.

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
