# Obsidian Edition

Obsidian Edition is a mod for **Dark Sun: Shattered Lands** and its sequel, **Wake of the Ravager**. It adds adventures and choices for your
characters, mends the games' faults and shows you every roll of the dice. You start the games from its window, the **Loader**.

- **Install it.** The simplest way is [Dark Sun Recompiled](#dark-sun-recompiled), which has the mod in it and plays the games in widescreen. You can also
  play in DOSBox, on [Windows](#running-it-windows) or [Linux](#linux).
- **Play.** The [quick start guide](FIRST-EVENING.md) takes you from the title menu to your first fight, rest and save, click by click. Start with Shattered
  Lands: you can [take your party into Wake](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) later.
- **Something is wrong?** See [Troubleshooting](SAVES.md#troubleshooting).
- **You have an older version?** See [Updating](SAVES.md#updating).

Press **Help** in the Loader to read this manual offline, and **/** to search it. What you find can give away parts of the story. The [online
manual](https://daaki85.github.io/darksun-obsidian-edition/) describes the newest work, so it can mention things that your version doesn't have yet.

## The pages of this manual

**Getting started**

- This page: what you need, and how to install the mod.
- [Quick start guide](FIRST-EVENING.md): your first hour.
- [Dark Sun Recompiled](RECOMPILED.md): the program that plays both games in widescreen.
- [The Loader](LOADER.md): the mod's window, and [every option](LOADER.md#the-options-tab-at-a-glance).
- [Saves, updating and trouble](SAVES.md): <a id="where-your-saves-are"></a>[where your saves are](SAVES.md#where-your-saves-are),
  <a id="files-backups-and-recovery"></a>[backups](SAVES.md#back-up-first), <a id="what-the-mod-writes"></a>[the files the mod writes](SAVES.md#what-the-mod-writes),
  <a id="updating"></a>[updating](SAVES.md#updating), <a id="compatibility-with-older-saves"></a>[older saves](SAVES.md#compatibility-with-older-saves),
  <a id="uninstalling"></a>[uninstalling](SAVES.md#uninstalling), <a id="when-something-goes-wrong"></a><a id="troubleshooting"></a>[troubleshooting](SAVES.md#troubleshooting),
  <a id="known-issues"></a>[known issues](SAVES.md#known-issues), <a id="crash-freeze-and-item-reports"></a>[reports](SAVES.md#crash-freeze-and-item-reports) and
  <a id="reporting-a-problem"></a>[how to report a problem](SAVES.md#reporting-a-problem).
- [DOSBox](ENGINES.md): its picture and its music.

**How to play**

- [Player's guide](PLAYER-GUIDE.md): walking, talking, fighting, the [keys](PLAYER-GUIDE.md#the-games-keys) and a [glossary](PLAYER-GUIDE.md#glossary).
- [Playing with the mod](PLAYING-WITH-THE-MOD.md): travel, day and night, the calendar, [saving](PLAYING-WITH-THE-MOD.md#saving-and-loading) and shops.
- [The dice log](DICE-LOG.md): what its lines mean.

**Your characters**

- [Characters](CHARACTERS.md): races, classes and [which party to make](CHARACTERS.md#making-a-party).
- [Magic](MAGIC.md): every spell, and how casting, resting and learning spells work.
- [Kits](KITS.md) and [weapon specs](WEAPON-SPECS.md): what makes two fighters different.
- [Outfits and portraits](OUTFITS.md): the clothes of every class.

**Mod features**

- [Mod features](FEATURES.md): all that the mod adds or changes, and what the original games did.
- [The Grey Isles and Draj](ISLES-AND-DRAJ.md): the two new journeys in Shattered Lands.

**Wake of the Ravager**

- [Wake of the Ravager](RAVAGER.md): what is different in the sequel.
- [Wake of the Ravager's items](ITEMS-RAVAGER.md) (spoilers).

**Spoilers**

- [Items](ITEMS.md), [creatures](CREATURES.md) and [people](PEOPLE.md).

**For developers and map makers**

- [How the game works](HOW-THE-GAME-WORKS.md), the [bug fixes](GAME-BUGS.md) (spoilers), the [area editor guide](AREA-EDITOR.md) and the
  [development notes](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT.md).

## On this page

- [Requirements](#requirements)
- [Dark Sun Recompiled](#dark-sun-recompiled)
- [Running it (Windows)](#running-it-windows): [the setup](#one-time-setup), [every time you play](#every-time-you-play) and [other ways to
  start](#other-ways-to-start)
- [Linux](#linux)
- [Version, licence and credits](#version-licence-and-credits)

## Requirements

- **Both games**, whichever one you play, because the mod uses pictures from each. The one you play must be GOG's. The other can be GOG's, Steam's
  or the original disc. The Loader needs them installed. Dark Sun Recompiled can also take them from GOG's installers.
- **Folders you can write to**, both for the games and for the mod.
- **Windows:** the release brings DOSBox-X, and it can install Python for you.
- **Linux:** you install both of these [yourself](#linux). The Loader needs 64-bit Python 3.8 or later with Tk, and nothing else.
- **macOS:** nobody has [tried the mod there](ENGINES.md#what-has-been-tried) yet.

With any other version of `DSUN.EXE` than GOG's, the Loader starts the original game without the mod, and tells you why.

## Dark Sun Recompiled

[Dark Sun Recompiled](RECOMPILED.md#the-program-and-the-mod) runs both games in widescreen, without DOSBox. It's still an alpha, so keep your backups.

Its download has the mod in it. [Start here](https://github.com/daaki85/darksun-obsidian-edition#start-here) takes you through the setup on Windows, up to the
game's title menu. On Linux, follow [these steps](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#installing-on-linux). You need [both
games](#requirements). **The mod converts your saves of Wake when it starts that game**, so [read about that](RAVAGER.md#your-sequel-saves-are-converted) first.

If you already have the Loader, you can keep using it. Unpack `darksun-recompiled-windows-x64.zip`, or the `.tar.gz` on Linux, beside
`Start Obsidian Edition.bat`. The Loader then starts the games with Recompiled, unless you choose otherwise.

![Shattered Lands in Dark Sun Recompiled's 16:9 wide view: a fight in the opening arena. The thri-kreen has just killed a slig, and the combat log at the bottom right shows the rolls](docs/recompiled-wide-view.png)

## Running it (Windows)

<a id="dosbox-x-or-gogs-dosbox"></a><a id="what-it-does"></a>These steps are for the mod's own download, which plays the games in DOSBox-X. If you have Dark Sun Recompiled, [you have the mod already](#dark-sun-recompiled).

### One-time setup

1. Install [both games](#requirements). Before you start anything, **copy both games' whole folders somewhere safe**. They are the folders with `DSUN.EXE` in them, and your saves are
   in them too. The mod changes only copies of the games' programs and data, but your saves are the real files.
2. Download `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip` from [Releases](https://github.com/daaki85/darksun-obsidian-edition/releases/latest).
   Extract the whole zip to a writable folder outside `C:\Program Files`. Open the folder named after the release.
   If you used **Code → Download ZIP**, open `obsidian-edition` instead.
3. Double-click **Start Obsidian Edition.bat**. If Windows says "The publisher could not be verified", make sure that you downloaded the zip from the page above, then click **Run**.
   To avoid the question, tick **Unblock** in the zip's Properties before you extract it. If your antivirus program names a threat, [stop](SAVES.md#troubleshooting).
4. If a window asks to install Python, answer **Y**. Windows installs it for your account, and then the setup goes on by itself.
   If the window says it can't see the new Python, close it and start the batch file again.
5. If Windows can't install it because it has no winget, get [64-bit Python](https://www.python.org/downloads/) yourself. In its setup,
   tick **Add python.exe to PATH** and leave **tcl/tk and IDLE** selected. Then start the batch file again.

### Every time you play

1. Open **Start Obsidian Edition.bat**. The **Start here** panel shows whether the Loader found both games.
2. Keep the options as they are, or [change them](LOADER.md#the-options-tab-at-a-glance). The first section, **What runs the game**, lets you choose [DOSBox-X, GOG's DOSBox or Dark Sun
   Recompiled](ENGINES.md).
3. Click **Play Shattered Lands**. Before you click **Play Wake of the Ravager** for the first time, [read what happens to its
   saves](RAVAGER.md#your-sequel-saves-are-converted): the Loader converts them, and the original game can't read them after that.
4. If the Loader can't find a game, it asks. Answer **Yes** and choose the folder with that game's `DSUN.EXE`, and it will remember the place.
5. Start a new game to see everything the mod adds, or [load an older save](SAVES.md#compatibility-with-older-saves). The Loader shows your party under **Characters** and the rolls under **Dice log**.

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
7. Click **Play Shattered Lands**. Before you click **Play Wake of the Ravager**, [read what happens to its saves](RAVAGER.md#your-sequel-saves-are-converted).
   When the Loader asks for a game, choose the folder that contains that game's `DSUN.EXE`.
   It may find the other game beside it.

Three things more:

- For music you need a soundfont, a `.sf2` file of instrument sounds. Choose it under **Options**, [in the **DOSBox** section](ENGINES.md#why-dosbox-x).
- With X11, install `xdotool` too. It gives the mouse back to DOSBox when you close one of the mod's pages.
- While a game runs, the Loader keeps a 32 MB file in `/dev/shm`, or in your temporary folder.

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
