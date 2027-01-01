# Obsidian Edition

Obsidian Edition is a mod for **Dark Sun: Shattered Lands** and its sequel, **Wake of the Ravager**. It adds adventures and choices for your
characters, mends the games' faults and shows you every roll of the dice. You start the games from its window, the **Loader**.

- **Install it** on [Windows](#running-it-windows) or [Linux](#linux), or get it with [Dark Sun Recompiled](#dark-sun-recompiled), which has the mod in it.
- **Play.** The [quick start guide](FIRST-EVENING.md) takes you from the title menu to your first fight, rest and save, click by click. Start with Shattered
  Lands: you can [take your party into Wake](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) later.
- **Something is wrong?** See [Troubleshooting](#troubleshooting).
- **You have an older version?** See [Updating](#updating).

Press **Help** in the Loader to read this manual offline, and **/** to search it. What you find can give away parts of the story. The [online
manual](https://daaki85.github.io/darksun-obsidian-edition/) describes the newest work, so it can mention things that your version doesn't have yet.

## The pages of this manual

**To play**

- [Quick start guide](FIRST-EVENING.md): your first hour.
- [Player's guide](PLAYER-GUIDE.md): walking, talking, fighting, the [keys](PLAYER-GUIDE.md#the-games-keys) and a [glossary](PLAYER-GUIDE.md#glossary).
- [Characters](CHARACTERS.md): races, classes and [which party to make](CHARACTERS.md#making-a-party). [Kits](KITS.md), [weapon specs](WEAPON-SPECS.md) and
  [magic](MAGIC.md) have pages of their own.
- [Playing with the mod](PLAYING-WITH-THE-MOD.md): travel, day and night, the calendar, [saving](PLAYING-WITH-THE-MOD.md#saving-and-loading) and shops.
- [Wake of the Ravager](RAVAGER.md): what is different in the sequel.

**The programs**

- [The Loader](LOADER.md): its tabs, and [every option](LOADER.md#the-options-tab-at-a-glance).
- [Dark Sun Recompiled](RECOMPILED.md) and its widescreen picture, or [DOSBox](ENGINES.md).

**To look up**

- [Features and changes](FEATURES.md): all that the mod adds, mends and changes.
- [The dice log](DICE-LOG.md): what its lines mean.
- [Outfits and portraits](OUTFITS.md): the clothes of every class.
- **Spoilers:** the items of [Shattered Lands](ITEMS.md) and of [Wake](ITEMS-RAVAGER.md), the [creatures](CREATURES.md) and the [people](PEOPLE.md).

**For developers and map makers**

- [How the game works](HOW-THE-GAME-WORKS.md), the [bug fixes](GAME-BUGS.md) (spoilers), the [area editor guide](AREA-EDITOR.md) and the
  [development notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md).

## On this page

- [Requirements](#requirements)
- [Running it (Windows)](#running-it-windows): [the setup](#one-time-setup), [every time you play](#every-time-you-play) and [other ways to
  start](#other-ways-to-start)
- [Linux](#linux)
- [Dark Sun Recompiled](#dark-sun-recompiled)
- [Files, backups and recovery](#files-backups-and-recovery): [where your saves are](#where-your-saves-are) and [what the mod writes](#what-the-mod-writes)
- [Updating](#updating), [older saves](#compatibility-with-older-saves) and [uninstalling](#uninstalling)
- [When something goes wrong](#when-something-goes-wrong): [troubleshooting](#troubleshooting), [known issues](#known-issues) and [reporting a
  problem](#reporting-a-problem)
- [Version, licence and credits](#version-licence-and-credits)

## Requirements

- **Both games**, whichever one you play, because the mod uses pictures from each. The one you play must be GOG's. The other can be GOG's, Steam's
  or the original disc.
- **Folders you can write to**, both for the games and for the mod.
- **Windows:** the release brings DOSBox-X, and it can install Python for you.
- **Linux:** you install both of these [yourself](#linux). The Loader needs 64-bit Python 3.8 or later with Tk, and nothing else.
- **macOS:** nobody has [tried the mod there](ENGINES.md#what-has-been-tried) yet.

With any other version of `DSUN.EXE` than GOG's, the Loader starts the original game without the mod, and tells you why.

## Running it (Windows)

These steps are for the mod's own download, which plays the games in DOSBox-X. If you have Dark Sun Recompiled, [you have the mod already](#dark-sun-recompiled).

### One-time setup

1. Install [both games](#requirements). Before you start anything, **copy both games' whole folders somewhere safe**. They are the folders with `DSUN.EXE` in them, and your saves are
   in them too. The mod changes only copies of the games' programs and data, but your saves are the real files.
2. Download `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip` from [Releases](https://github.com/daaki85/darksun-obsidian-edition/releases/latest).
   Extract the whole zip to a writable folder outside `C:\Program Files`. Open the folder named after the release.
   If you used **Code → Download ZIP**, open `obsidian-edition` instead.
3. Double-click **Start Obsidian Edition.bat**. If Windows says "The publisher could not be verified", make sure that you downloaded the zip from the page above, then click **Run**.
   To avoid the question, tick **Unblock** in the zip's Properties before you extract it. If your antivirus program names a threat, [stop](#troubleshooting).
4. If a window asks to install Python, answer **Y**. Windows installs it for your account, and then the setup goes on by itself.
   If the window says it can't see the new Python, close it and start the batch file again.
5. If Windows can't install it because it has no winget, get [64-bit Python](https://www.python.org/downloads/) yourself. In its setup,
   tick **Add python.exe to PATH** and leave **tcl/tk and IDLE** selected. Then start the batch file again.

### Every time you play

1. Open **Start Obsidian Edition.bat**. The **Start here** panel shows whether the Loader found both games.
2. Keep the options as they are, or [change them](LOADER.md#the-options-tab-at-a-glance). The first section, **What runs the game**, lets you choose [DOSBox-X, GOG's DOSBox or Dark Sun
   Recompiled](ENGINES.md).
3. Click **Play Shattered Lands** or **Play Wake of the Ravager**. **Wake converts your saves at launch.** [Read this first](RAVAGER.md#your-sequel-saves-are-converted).
4. If the Loader can't find a game, it asks. Answer **Yes** and choose the folder with that game's `DSUN.EXE`, and it will remember the place.
5. Start a new game to see everything the mod adds, or [load an older save](#compatibility-with-older-saves). The Loader shows your party under **Characters** and the rolls under **Dice log**.

**The size of the game's window.** Choose it under **Game window** at the top of the Loader, for the next start. In DOSBox **Triple** is the usual one. If **Quadruple**
doesn't work on your computer, choose Triple.

**Full screen** while you play:

- DOSBox-X: F11 and F together on Windows, F12 and F elsewhere.
- GOG's DOSBox: Alt+Enter.
- Dark Sun Recompiled: F11 or Alt+Enter.

### Other ways to start

Run only one of these at a time, because they share your saves. That goes for older Loaders and GOG's shortcuts too.

- **Play Shattered Lands (no Loader window).bat** and **Play Wake of the Ravager (no Loader window).bat** start a game with
  your last settings and no Loader window. If the game doesn't start, `play.log` has the reason.
- Drag a save onto **Show Save.bat** to see the party in it, from either game.
- GOG's shortcut starts the original game, without the mod. The Loader can show that party, but not its rolls.

**From a command prompt** in the mod's folder, `py -3-64 -m dsloader play` starts Shattered Lands with no Loader
window, and `play --ravager` the sequel. `launch` in place of `play` opens the Loader's window too.
`--fullscreen`, `--windowed` and `--window-scale` (1 to 4, the **Single** to **Quadruple** sizes) set the game
window, and are remembered. A folder can follow `--ravager`: the sequel's, when the Loader doesn't find it.

### Suggested system requirements

These are estimates for DOSBox, where the speed of one processor core is what counts. If the sound stutters,
[choose a slower setting](PLAYING-WITH-THE-MOD.md#game-speed). Dark Sun Recompiled doesn't use this setting.

| Game speed | Processor (one core's speed), an estimate | Memory |
|---|---|---|
| As the game ships | anything that runs the game | 2 GB |
| Faster | a dual-core from about 2010 on, 2 GHz or more (Intel Core i3 or AMD Phenom II) | 4 GB |
| Fastest (the default) | a processor from about 2015 on, 3 GHz or more (Intel Core i5 or AMD Ryzen) | 4 GB |

## Linux

These steps are for playing in DOSBox-X. [Dark Sun Recompiled](#dark-sun-recompiled) runs on Linux too, and is simpler to set up.

1. Install Python with tkinter (`sudo apt install python3-tk` on Debian and Ubuntu). `python3 -m
   tkinter` must open a small window.
2. Get DOSBox-X 2025.01.01 or later: your distribution's package if it is new enough, or build it from
   `dosbox-x-source-....tar.gz`, beside the mod's zip on the [Releases
   page](https://github.com/daaki85/darksun-obsidian-edition/releases/latest) (its `BUILD.md` has the
   steps). A Flatpak or Snap is [untried](ENGINES.md#what-has-been-tried).
3. Copy both games' whole folders somewhere safe, your saves with them. Then unzip the mod into a folder
   you can write to. You must be able to write to the game's folder too, and its path must have no accented letters (spaces are fine).
4. If you unpacked GOG's installer with `innoextract`, copy the starting files into the folder that
   holds `DSUN.EXE`. To do it, type `cp -n __support/save/* .` in that folder. Do the same for Wake of the Ravager.
5. In the mod's folder, start the Loader: `python3 -m dsloader view`.
6. **Before the first Play**, open the Options tab's **What runs the game** section, press **Choose the
   DOSBox-X program...** and pick yours. The line under the engine must name it.
7. Click **Play Shattered Lands** or **Play Wake of the Ravager**. [Wake converts your saves at launch](RAVAGER.md#your-sequel-saves-are-converted).
   When the Loader asks for a game, choose the folder that contains that game's `DSUN.EXE`.
   It may find the other game beside it.

Three things more:

- For music you need a soundfont, a `.sf2` file of instrument sounds. Choose it under **Options**, [in the **DOSBox** section](ENGINES.md#why-dosbox-x).
- With X11, install `xdotool` too. It gives the mouse back to DOSBox when you close one of the mod's pages.
- While a game runs, the Loader keeps a 32 MB file in `/dev/shm`, or in your temporary folder.

## Dark Sun Recompiled

[Dark Sun Recompiled](RECOMPILED.md#the-program-and-the-mod) runs both games in widescreen, without DOSBox. It's still an alpha, so keep your backups.

Its download has the mod in it. Follow [Start here](https://github.com/daaki85/darksun-obsidian-edition#start-here), then
open `dsun` and choose a game marked **OBSIDIAN EDITION**. The first time, it takes a few minutes to build the game.

If you already have the Loader, you can keep using it. Unpack `darksun-recompiled-windows-x64.zip`, or the `.tar.gz` on Linux, beside
`Start Obsidian Edition.bat`. The Loader then starts the games with Recompiled, unless you choose otherwise.

![Shattered Lands in Dark Sun Recompiled's 16:9 wide view: the party at the gate of the opening arena, with the combat log at the bottom right](docs/recompiled-wide-view.png)

## Files, backups and recovery

**Back up before you switch engines, update or uninstall.** Copy both games' whole folders, or at least the saves and the list of your
characters (`CHARSAVE.GFF`) in them and in their `cloud_saves` folders.

**Once you have started Wake of the Ravager from the Loader**, keep playing it that way, on any engine. The Loader converts Wake's saves, and the original
game can't read them until you [convert them back](RAVAGER.md#your-sequel-saves-are-converted).

### Where your saves are

Your saves are in the game's folder, the one with `DSUN.EXE`. In DOSBox, Shattered Lands keeps them in the folder `cloud_saves` inside it.

| How you play | Where the saves are |
|---|---|
| Shattered Lands on Dark Sun Recompiled | In the game's folder |
| Shattered Lands in DOSBox-X or GOG's DOSBox | In `cloud_saves` in the game's folder. A save that isn't there is read from the game's folder itself. |
| Wake of the Ravager from the Loader or on Dark Sun Recompiled | In the game's folder |
| Wake of the Ravager from GOG's shortcut | In `cloud_saves` or in the game's folder. Look in both. |
| Either game with the mod, started through [RecompLauncher](RECOMPILED.md#the-program-and-the-mod) or with `--data` | In the data folder that it uses, under `saves/shatteredlands-obsidian` or `saves/wakeofravager-obsidian` |

**Is a slot empty, or older than you remember?** The same slot can have a save in two of these folders. Compare the dates of the two files before
you save over one or move it. To use the other copy, close the game and copy the file to the folder that your program reads. Keep a copy of
any file it replaces.

**The Loader copies some saves for you** to the folder that the game reads. It does this when it starts Wake of the Ravager, for saves in
`cloud_saves`. With a data folder, it does it for both games, for saves in the game's folder too.

- An empty slot gets the save. If you later save in the same slot where it came from, for example in DOSBox, the next start copies the new
  save too, and keeps the first copy beside it as `NAME.BAK`.
- If you have saved over the copy yourself, yours stays, and the Loader names the other one.
- With a data folder, the first time both folders have a save in one slot, Shattered Lands gets the newer one. Wake of the Ravager gets the one
  from the game's folder.
- The folder a save came from is never changed. If you remove only the save file from the data folder, the Loader
  can copy it again. A matching file that ends in `.deleted` tells the Loader to leave that save out.

**Which program can load them?**

- **Shattered Lands' saves** load with the mod on any program. The original game loads only page 1 of the save window (`SAVE*`), and only
  saves without any of the new items.
- **Wake of the Ravager's saves** are converted each time you start it from the Loader. After that only the Loader's game can load them, until
  you [convert them back](RAVAGER.md#your-sequel-saves-are-converted) or restore a backup.

`Show Save.bat` shows the party in any of these files ([other ways to start](#other-ways-to-start)).

### What the mod writes

- **In the Loader's folder:** your options, Journal and named saves ([the files worth keeping](#updating)), and [reports](#crash-freeze-and-item-reports) in
  `crash-logs`.
- **In the games' folders:** the list of your characters (`CHARSAVE.GFF`), your saves and the order of the quick saves (`quick-saves.json`). The
  extra pages of the save window are the files `SAVB*`, `SAVC*`, `SAVD*` and, for QUICK, `SAVQ*`. Only the mod reads those.
- **If you make maps**, two more matter. `sl-area-numbers.json`, in the game's folder, lets your saves find the people and things on your maps.
  `area-test-saves`, in the Loader's folder, holds your saves while you try a map from the area editor. Don't delete it until they are back.

## Updating

1. Close the game and the Loader, and [back up both games](#files-backups-and-recovery). Did you make maps? Then read [the steps for your
   maps](#updating-with-maps-you-made) first.
2. Unzip the new version into a new, empty folder. Keep the old folder for now.
3. **With Dark Sun Recompiled**, start the new one and click a game marked **OBSIDIAN EDITION**. If it finds your old folder, it asks. Choose **New
   version**, and it copies your options, Journal, named saves and the maps you made. It looks inside the new program's folder, beside it and one folder
   further up.
4. **In DOSBox, or if it didn't ask**, copy these from the old folder to the same places in the new one, if they are there:
   - `settings.json`, your options
   - both **Named saves** folders
   - the **Journal** folder
   - `RAVITEMS.GFF`, `sl-area-items.json` and `wotr-area-items.json` from the `dos` folder. Without them you can lose items, or they can turn into others.
     Leave the rest of `dos` alone.
   - for Dark Sun Recompiled, `dsun.ini`. It holds the games' folders and your music and window settings.
5. Start the new version. Dark Sun Recompiled first builds the games again. The Loader's title bar shows which version you are playing.
6. Load a save you know. Look at its Journal, your named saves and any gear you took to Wake. If all is there, you can delete the old folder.

From then on use only the new version.

### Updating with maps you made

Skip this if you never used the [area editor](AREA-EDITOR.md).

**Before you update**, do three things in the old version:

- **Leave your maps.** The mod's maps take Shattered Lands' areas 1, 12, 16, 19, 20, 21, 22, 24, 25, 36, 37 and 49 (the Grey Isles) and 11, 38, 40, 41,
  42, 46, 47, 48 and 50 (the City of Draj). The new version leaves out a map of yours with one of these numbers. If a game is saved on such a map,
  load it, leave the map and save.
- **Finish a test that was cut short.** If the folder `area-test-saves` has a `saves.json`, open the old Loader once more. It puts your saves back.
- **Save a map you hadn't saved.** If the old folder has an `area-recovery-....json`, open the area editor once more. It offers you the map.

**When you copy your files**, take `area-test-saves` too, and the maps that you made in `areas/sl` and `areas/wotr`. Leave the Grey Isles' and Draj's
maps there: the new version has its own.

**After you update**, press Play and look for a line that begins with **Started without**. It names each map that was left out. If the mod uses that map's
number now, open the map in the new area editor, which gives it a free one. If your save is from 2.21.7 or older, and the party stands on a map you
made, or on one with a door to it, walk to another map and come back.

## Compatibility with older saves

An older save loads, and gets all the current rules and fixes. The fixes work from then on, and don't undo what a bug has already
done in that save. For kits, the
full starting gear and all the new content, start a new game. In an older save, new gear appears only in areas that the party
hasn't visited yet. Don't open a newer save with an older version of the mod.

**Shattered Lands story spoilers.** The road to the Grey Isles starts on the Elven Slavers' map, and the City of Draj opens
after the final battle. If you saved on the Elven Slavers' map, in Teaquetzl, in the fields, in the sewers or in the slave
pens, leave that map and come back first.

## Uninstalling

1. Close the game and the Loader.
2. Keep the Loader's files that [step 4 of Updating](#updating) lists, and back up your game saves from every folder in [where
   your saves are](#where-your-saves-are).
3. If you played Wake of the Ravager from the Loader and want to play it without the mod, **convert
   its saves back now**, while the Loader is there to do it ([your sequel saves are
   converted](RAVAGER.md#your-sequel-saves-are-converted)). This removes your characters' [weapon specs and weapon expertise](WEAPON-SPECS.md).
   The Loader first copies each file as `NAME.48H`. (The `NAME.42H` copies are older: they were made before the files were converted for the mod.)
   Then start the sequel without the mod, and check that the party and the save you want are there.
4. Keep a copy of the saves somewhere else as well, because a later start from the Loader converts them again, and
   its `.42H` copies replace the older ones.
5. Then delete the Loader's folder.
6. In the sequel's folder, you can delete some copies once your saves load: the files that end in `.42H` or `.48H`, and `CHARSAVE.GFF.BAK`, `.BAK-2` and so on.
   If you don't play the sequel on Dark Sun Recompiled, you can also delete the folder `cd` (90 MB), which Recompiled unpacked there.

Shattered Lands' saves need no converting: see [what the mod writes](#what-the-mod-writes) for which
of them the original game reads.

## When something goes wrong

### Troubleshooting

**On Dark Sun Recompiled:**

- **A game stays "Not found yet".** Click it. Choose **Pick folder** and show the program the folder with GOG's `DSUN.EXE`, or choose **Pick
  installer** for GOG's installer.
- **"The build stopped".** The program must be in a folder you can write to, not in `Program Files`. The `builder` folder must be beside `dsun.exe`. If it
  isn't, unzip the download again, whole.
- **The window opens and closes at once.** Unzip the download again, whole.
- **The game stops with an error.** Start it again. If you can make it happen again, [report it](#reporting-a-problem) with `dsun.log`, which is beside
  `dsun.exe`. Copy the log first, because the next start writes a new one.
- **Anything else:** the program's guide has [a longer
  list](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#when-something-goes-wrong).

**In the Loader or in DOSBox:**

- **A security warning.** See [the setup](#one-time-setup). If your antivirus program names a threat, stop. [Tell us](#reporting-a-problem)
  its name, where you downloaded the mod and which version it is.
- **A slot is empty or holds an old save.** Don't save over it. Close the game, [find the right folder](#where-your-saves-are) and back up
  both copies. **Show Save.bat** shows you the party in each. Then put the right file back, or use
  [Put a save in a slot](LOADER.md#named-saves).
- **The game ends at once, or says that copying DARKSAVE.GFF to DARKRUN.GFF failed.** `DARKSAVE.GFF` and `CHARSAVE.GFF` must be beside
  `DSUN.EXE`. If one is missing, copy it from the game's `__support\save` folder. Don't replace a file that is already
  there. You must be able to write to the game's folder.
- **An error about permission or a path.** Put the games and the mod in folders that you can write to, with no accented letters in
  their names. On Linux choose the DOSBox-X you installed in [step 6](#linux).
- **The party walks in jerks.** See [Steady pace](PLAYING-WITH-THE-MOD.md#steady-pace).
- **The mouse can't leave the game's window.** In DOSBox, Ctrl+F10 lets it go. A click in the window catches it again.
- **The Loader shows no party or no rolls.** Start the game from the Loader or one of its batch files. The Loader needs
  [64-bit Python with Tk](#requirements).
- **The Loader starts the wrong copy of the game.** Open a command prompt in the Loader's folder and type
  `py -3-64 -m dsloader launch --game-dir "D:\Games\Dark Sun Shattered Lands"`, with the path to your game. Or delete the `"game_dir"`
  line from `settings.json`, and the Loader searches again.
- **Started without ...** The Loader couldn't add some part of the mod, and tells you which and why. Close the game without saving,
  because such a save may not load later. Fix the cause and start again. Often a file is missing, or is open in another program.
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
page](https://github.com/daaki85/darksun-obsidian-edition/issues), and tell us:

- what you were doing,
- which version you have (the Loader's title bar shows it).

If there is a crash, freeze or item report in `crash-logs`, attach it. A save
from just before the problem helps most of all. You need a free GitHub account to write there.

## Version, licence and credits

**Version:** the Loader's title bar shows it, and the release's folder is named for it
(`Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>`). What each version changed is in its
release notes, on [the Releases page](https://github.com/daaki85/darksun-obsidian-edition/releases).

**Licence:** the GNU General Public License v3.0 (`LICENSE`, in this folder) covers Obsidian Edition's work, the Loader's art with it. It gives you no
rights to the original games or to the original art, text or code that the mod's redrawn figures, outfits and patches build on. The mod includes none of the
games' files, so you need your own copy of each game. Obsidian Edition is a fan project, not affiliated with or endorsed by the owners of Dark Sun or
Dungeons & Dragons, whose names and trademarks are theirs.

**Credits:** daaki85 directs the mod and tests it. Claude, Anthropic's AI model, wrote the code and these pages and drew the new maps. Codex, OpenAI's AI
coding model, drew most of the other art and reviews the work. The games are by Strategic Simulations, Inc., under licence from TSR, Inc., and the Dark
Sun setting by Troy Denning and Timothy B. Brown. [The full
credits](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/CREDITS.md) name the projects, books and tools that the mod learned from.
