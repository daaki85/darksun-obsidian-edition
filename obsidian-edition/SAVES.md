# Obsidian Edition: saves, updating and trouble

Look here to find or back up your saves, to go to a newer version, or to get help when something goes wrong. To save and load in the game, see
[Saving and loading](PLAYING-WITH-THE-MOD.md#saving-and-loading).

## Contents

- [Back up first](#back-up-first)
- [Troubleshooting](#troubleshooting)
- [Known issues](#known-issues)
- [Reporting a problem](#reporting-a-problem)
- [Crash, freeze and item reports](#crash-freeze-and-item-reports)
- [Updating](#updating)
  - [If you made maps](#if-you-made-maps)
- [Compatibility with older saves](#compatibility-with-older-saves)
- [Where your saves are](#where-your-saves-are)
- [What the mod writes](#what-the-mod-writes)
- [Uninstalling](#uninstalling)

## Back up first

**Back up before you switch engines, update or uninstall.** Copy both games' whole folders, with the folder `cloud_saves` if there is one. If you
play through RecompLauncher or with `--data`, your saves are in [a data folder](#where-your-saves-are). Copy that too.

**Once you have started Wake of the Ravager from the Loader**, keep playing it that way, on any engine. The Loader converts Wake's saves, and the original
game can't read them until you [convert them back](RAVAGER.md#your-sequel-saves-are-converted).

## Troubleshooting

**On Dark Sun Recompiled:**

- **A game stays "Not found yet".** Click it. Choose **Pick folder** and show the program the folder with GOG's `DSUN.EXE`, or choose **Pick
  installer** for GOG's installer.
- **"The build stopped".** The program must be in a folder you can write to, not in `Program Files`. The `builder` folder must be beside `dsun.exe`. If it
  isn't, unzip the download again, whole.
- **The window opens and closes at once.** Unzip the download again, whole.
- **The game stops with an error.** Copy the log, [`dsun.log`](#dsun-log), and start again. If you can make it happen again, [report
  it](#reporting-a-problem) and attach the log.
- <a id="dsun-log"></a>**Where is `dsun.log`?** On Windows it is beside `dsun.exe`, or in the `TEMP` folder if the program can't write there. With
  RecompLauncher or `--data` it is in the data folder. Each start writes a new log and keeps the last one as `dsun-previous.log`. On Linux without a data
  folder there is no file, and the lines appear in the terminal you started from.
- **Anything else:** the program's guide has [a longer
  list](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#when-something-goes-wrong).

**In the Loader or in DOSBox:**

- **A security warning.** See [the setup](README.md#one-time-setup). If your antivirus program names a threat, stop. [Tell us](#reporting-a-problem)
  its name, where you downloaded the mod and which version it is.
- **A slot is empty or holds an old save.** Don't save over it. Close the game, [find the right folder](#where-your-saves-are) and back up
  both copies. **Show Save.bat** shows you the party in each. Then put the right file back, or use
  [Put a save in a slot](LOADER.md#named-saves).
- **The game ends at once, or says that copying DARKSAVE.GFF to DARKRUN.GFF failed.** `DARKSAVE.GFF` and `CHARSAVE.GFF` must be beside
  `DSUN.EXE`. If one is missing, copy it from the game's `__support\save` folder. Don't replace a file that is already
  there. You must be able to write to the game's folder.
- **An error about permission or a path.** Put the games and the mod in folders that you can write to, with no accented letters in
  their names. On Linux choose the DOSBox-X you installed in [step 6](README.md#linux).
- **The party walks in jerks.** See [Steady pace](PLAYING-WITH-THE-MOD.md#steady-pace).
- **The mouse can't leave the game's window.** In DOSBox, Ctrl+F10 lets it go. A click in the window catches it again.
- **The Loader shows no party or no rolls.** Start the game from the Loader or one of its batch files. The Loader needs
  [64-bit Python with Tk](README.md#requirements).
- **The Loader starts the wrong copy of the game.** Open a command prompt in the Loader's folder and type
  `py -3-64 -m dsloader launch --game-dir "D:\Games\Dark Sun Shattered Lands"`, with the path to your game. Or delete the `"game_dir"`
  line from `settings.json`, and the Loader searches again.
- **Started without ...** The Loader couldn't add some part of the mod, and tells you which and why. Close the game without saving,
  because such a save may not load later. Fix the cause and start again. Often a file is missing, or is open in another program.
- **Could not remove the game data override.** Another program has a file in the Loader's `dos` folder open. The message names
  it. Close that program, check that you can delete the file, and start again.
- **settings.json can't be read just now.** A backup or a virus scan may have the file open. Start the game again in a little while.

## Known issues

- **The game can stop with an error after a fight in the arena.** Load your last save to go on. We don't know the cause yet.
- **In a long session, figures can vanish from the screen and the game then freezes.** This is rare now. If it happens,
  press **Freeze report** in the Loader before you close the game.
- **The game can run out of memory in a long session.** The dice log warns you when little is left. Then save and start the
  game again.
- **DOSBox-X is untried on macOS** ([what has been tried](ENGINES.md#what-has-been-tried)). If the game won't start or goes wrong in
  DOSBox-X, open the Loader's **Options** tab. Under **What runs the game**, choose **DOSBox 0.74, which comes with the game**. Then tell us
  what happened.

## Reporting a problem

Open an issue on [the project's Issues
page](https://github.com/daaki85/darksun-obsidian-edition/issues), and tell us:

- what you were doing,
- which version you have (the Loader's title bar shows it).

If there is a crash, freeze or item report in `crash-logs`, attach it. A save
from just before the problem helps most of all. You need a free GitHub account to write there.

## Crash, freeze and item reports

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
  that acid or Detonate destroys is reported too. If most of your items vanish at once, there may be no report. Please tell us all the same.

## Updating

1. Close the game and the Loader, and [back up both games](#back-up-first). Did you make maps? Then read [the steps for your
   maps](#if-you-made-maps) first.
2. Unzip the new version into a new, empty folder. Keep the old folder for now. With Dark Sun Recompiled, copy `dsun.ini` from beside the old program to
   beside the new one before you start it. It holds the games' folders and your music and window settings. If it is in a data folder, leave it there.
3. **With Dark Sun Recompiled**, start the new one and click a game marked **OBSIDIAN EDITION**. If it finds your old folder, it asks. Choose **New
   version**, and it copies your options, Journal, named saves and the maps you made. It looks inside the new program's folder, beside it and one folder
   further up.
4. **In DOSBox, or if it didn't ask**, copy these from the old folder to the same places in the new one, if they are there:
   - `settings.json`, your options
   - both **Named saves** folders
   - the **Journal** folder
   - `RAVITEMS.GFF`, `sl-area-items.json` and `wotr-area-items.json` from the `dos` folder. Without them you can lose items, or they can turn into others.
     Leave the rest of `dos` alone.
   - the maps you made and the folder `area-test-saves`, as [the steps for your maps](#if-you-made-maps) tell
5. Start the new version. Dark Sun Recompiled first builds the games again. The Loader's title bar shows which version you are playing.
6. Load a save you know. Look at its Journal, your named saves and any gear you took to Wake. If all is there, you can delete the old folder.

From then on use only the new version.

### If you made maps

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
full starting gear and all the new content, start a new game. In an older save, look for new gear in the areas that the party
hasn't visited yet. In Wake, a shop that you know gets its new goods too, once. Don't open a newer save with an older version of the mod.

**Shattered Lands story spoilers.** The road to the Grey Isles starts on the Elven Slavers' map, and the City of Draj opens
after the final battle. If you saved on the Elven Slavers' map, in Teaquetzl, in the fields, in the sewers or in the slave
pens, leave that map and come back first.

## Where your saves are

It depends on how you start the game. **The game's folder** is the one with `DSUN.EXE`.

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

<a id="which-program-can-load-them"></a>**Which program can load them?**

- **Shattered Lands' saves** load with the mod on any program. The original game loads only page 1 of the save window (`SAVE*`), and only
  saves without any of the new items.
- **Wake of the Ravager's saves** are converted each time you start it from the Loader. After that only the Loader's game can load them, until
  you [convert them back](RAVAGER.md#your-sequel-saves-are-converted) or restore a backup.

`Show Save.bat` shows the party in any of these files ([other ways to start](README.md#other-ways-to-start)).

## What the mod writes

- **In the Loader's folder:** your options, Journal and named saves ([the files worth keeping](#updating)), and [reports](#crash-freeze-and-item-reports) in
  `crash-logs`.
- **In the games' folders:** the list of your characters (`CHARSAVE.GFF`), your saves and the order of the quick saves (`quick-saves.json`). The
  extra pages of the save window are the files `SAVB*`, `SAVC*`, `SAVD*` and, for QUICK, `SAVQ*`. Only the mod reads those.
- **If you make maps**, keep the file `sl-area-numbers.json` beside your saves of Shattered Lands, and `wotr-area-numbers.json` beside those of Wake. With
  them your saves find the people and things on your maps. The folder `area-test-saves`, in the Loader's folder, holds your saves while you try a map from
  the area editor. Don't delete it until they are back.

## Uninstalling

1. Close the game and the Loader.
2. **Did you make or test a map?** Your maps are in the Loader's folder, and so are your saves if a test was cut short. Follow [If you made
   maps](#if-you-made-maps) first, and copy your maps and the folder `area-test-saves` to another place.
3. Keep the Loader's files that [step 4 of Updating](#updating) lists, and back up your game saves from every folder in [where
   your saves are](#where-your-saves-are).
4. If you played Wake of the Ravager from the Loader and want to play it without the mod, **convert
   its saves back now**, while the Loader is there to do it ([your sequel saves are
   converted](RAVAGER.md#your-sequel-saves-are-converted)). This removes your characters' [weapon specs and weapon expertise](WEAPON-SPECS.md).
   The Loader first copies each file as `NAME.48H`. (The `NAME.42H` copies are older: they were made before the files were converted for the mod.)
   Then start the sequel without the mod, and check that the party and the save you want are there.
5. If you want to go on with the original Shattered Lands, read [which program can load your saves](#which-program-can-load-them).
   Its saves need no converting, but a save that holds any of the mod's items won't load.
6. Keep a copy of the saves somewhere else as well, because a later start from the Loader converts Wake's again, and
   its `.42H` copies replace the older ones.
7. Then delete the Loader's folder.
8. In the sequel's folder, you can delete some copies once your saves load: the files that end in `.42H` or `.48H`, and `CHARSAVE.GFF.BAK`, `.BAK-2` and so on.
   If you don't play the sequel on Dark Sun Recompiled, you can also delete the folder `cd` (90 MB), which Recompiled unpacked there.
