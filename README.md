# Obsidian Edition

**[Read the Obsidian Edition manual](https://daaki85.github.io/darksun-obsidian-edition/)**

Obsidian Edition is a free mod for **Dark Sun: Shattered Lands** and its sequel, **Wake of the Ravager**. It brings them
closer to the rules of AD&D, shows every roll as it happens and dresses your party for their classes. It adds kits,
spells, items and people to meet. Shattered Lands also gets two new journeys: the Grey Isles, an expansion that SSI planned and
dropped, and the City of Draj.

![Round 1 of a fight in the arena, in the wide view: a slig misses Gerakis once and hits once for 4. The combat log at the bottom right shows both rolls, and that it is Cermak's turn.](obsidian-edition/docs/combat-log.png)

## Start here

**One download is enough: Dark Sun Recompiled.** It runs both games without DOSBox, in widescreen, with a mouse or a
game controller, and this mod is in it. It is **still an alpha**: only the opening areas of each game have been played
through on it, so it may stop with an error.

You need 64-bit Windows 10 or 11 and both games. The one you play must be GOG's. The other can be GOG's, Steam's or the original
disc. GOG sells the two together.

1. **Back up both games.** Copy each game's whole folder, the one with `DSUN.EXE` and your saves in it, somewhere safe. The mod [converts your saves of
   Wake](obsidian-edition/RAVAGER.md#your-sequel-saves-are-converted) when it starts that game, and the original game can't read them after that.
2. **Download**
   [`darksun-recompiled-windows-x64.zip`](https://github.com/daaki85/darksun-recompiled/releases/latest/download/darksun-recompiled-windows-x64.zip).
3. **Unzip it.** Right-click it, choose **Extract All...**, type `C:\Games` and click **Extract**.
4. **Start it.** Open `C:\Games\darksun-recompiled` and double-click `dsun`. If Windows says "Windows protected your
   PC", click **More info**, then **Run anyway**: the program isn't signed yet. (An antivirus alert that names a threat
   is something else. Don't override it: [report it](https://github.com/daaki85/darksun-recompiled/issues).)
5. **Click a game marked OBSIDIAN EDITION**, then **Build it**. The first start takes a few minutes. If a button says that a
   game isn't found yet, click it. Choose **Pick folder** and show the program the game's folder, or choose **Pick installer** if you
   have only GOG's installer. Then click the game again.

**Then play:** the [quick start guide](obsidian-edition/FIRST-EVENING.md) takes you from the title menu to your first fight,
rest and save, click by click. Start a new game: an old save loads, but without some of the mod. The program's guide has [these steps with
pictures](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#on-windows), [the steps for
Linux](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#installing-on-linux) and [what to do when something goes
wrong](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#when-something-goes-wrong).

**To play in DOSBox instead:**

1. Download [the mod alone](https://github.com/daaki85/darksun-obsidian-edition/releases/latest), which brings DOSBox-X, and unzip it.
2. Double-click `Start Obsidian Edition.bat`. If Windows says "The publisher could not be verified", click **Run**. If the mod
   offers to install Python, press **Y**.
3. Press **Play Shattered Lands**. If you have Dark Sun Recompiled too, that is what starts, unless you first choose **DOSBox-X** on the
   **Options** tab, under **What runs the game**.

[Installing and running](obsidian-edition/README.md#running-it-windows) has every step.

**Updating?** Unzip the new version into a folder of its own, not over the old one: `C:\Games\Recompiled-0.3.8`, say,
with your old folder still in `C:\Games`. Copy `dsun.ini`, which holds the program's settings, from the old folder to the new one. When you click a game marked OBSIDIAN EDITION, Dark Sun Recompiled asks
about the old folder. Choose **New version**, and it first copies your options, Journal, named saves and the maps you made. If it doesn't
ask, or you play in DOSBox, [copy them yourself](obsidian-edition/SAVES.md#updating).

**Do you change between DOSBox and Dark Sun Recompiled?** They may read [different copies of the same
save](obsidian-edition/SAVES.md#where-your-saves-are). [Back up](obsidian-edition/SAVES.md#back-up-first) both games before you
change, and the data folder too if you have one.

## Documentation

Your download has these pages too: press the Loader's **Help** button.

- [Installing, running and troubleshooting](obsidian-edition/README.md), and [every
  page](obsidian-edition/README.md#the-pages-of-this-manual)
- [Quick start guide](obsidian-edition/FIRST-EVENING.md): your first fight, rest and save, click by click
- [The player's guide](obsidian-edition/PLAYER-GUIDE.md), without spoilers: [characters](obsidian-edition/CHARACTERS.md),
  [magic](obsidian-edition/MAGIC.md), [playing with the mod](obsidian-edition/PLAYING-WITH-THE-MOD.md) and a
  [glossary](obsidian-edition/PLAYER-GUIDE.md#glossary)
- [The Loader](obsidian-edition/LOADER.md), the mod's window: the dice log, named saves and [every
  option](obsidian-edition/LOADER.md#the-options-tab-at-a-glance)
- [Features and changes](obsidian-edition/FEATURES.md) for players and [detailed patch notes](PATCH-NOTES.md)
- [Wake of the Ravager](obsidian-edition/RAVAGER.md): the sequel with most of the mod, and taking your party into it
- [DOSBox-X or GOG's DOSBox](obsidian-edition/ENGINES.md), and [Dark Sun Recompiled](obsidian-edition/RECOMPILED.md)
- [Outfits and portraits](obsidian-edition/OUTFITS.md), and [the outfits' design
  reviews](obsidian-edition/docs/class-outfits/README.md)
- For developers: [the development notes](obsidian-edition/DEVELOPMENT.md) and the [changelog](CHANGELOG.md), which has
  spoilers

## What's new

**Obsidian Edition 3.0.9** is out. Dark Sun Recompiled can show the map in 3D, in a view made by ElWardoLoco. In both games
dwarves, halflings, half-giants and thri-kreen move as far as the AD&D books say, and thieves learn two new proficiencies
([release notes](release-notes/v3.0.9.md)).

**3.0.0** was the last big one. The mod now needs both games, whichever one you play. Shattered Lands got two new journeys: the
Grey Isles, in four acts, and the City of Draj, once the game's last battle is won. In both games druids can fight in
a beast's shape, and Esc opens a bigger game menu, with the Journal and a world map to travel by ([release
notes](release-notes/v3.0.0.md)).

[Every other release](release-notes) has its notes too, also on the [Releases
page](https://github.com/daaki85/darksun-obsidian-edition/releases).

## About

Obsidian Edition is a fan project, not affiliated with or endorsed by the
owners of Dark Sun or Dungeons & Dragons, whose names and trademarks are
theirs. It includes none of the games' files: you need your own copies.
Screenshots and item pictures in these pages are taken from the
games to show what the mod does.

The [GNU General Public License v3.0](LICENSE) covers Obsidian Edition's own
work. It gives you no rights to the original games or to the original art,
text or code that the mod's redrawn figures, outfits and patches build on.
You need your own copy of each game you play.

Problems and ideas: [the project's Issues
page](https://github.com/daaki85/darksun-obsidian-edition/issues).

## Credits

- **Dark Sun: Shattered Lands** (1993) and **Dark Sun: Wake of the Ravager** (1994) are by Strategic Simulations, Inc., under licence from
  TSR, Inc. Troy Denning and Timothy B. Brown created the Dark Sun setting. GOG still sells both games.
- **daaki85** directs the mod and tests it.
- **Claude**, Anthropic's AI model, wrote the code and these pages, and drew the new maps. **Codex**, OpenAI's AI coding model, drew most of the
  other art and reviews the work.

[The full credits](CREDITS.md) name the projects, books and tools that the mod learned from.
