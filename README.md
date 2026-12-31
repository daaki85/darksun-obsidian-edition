# Obsidian Edition

**[Read the Obsidian Edition manual](https://daaki85.github.io/darksun-obsidian-edition/)**

Obsidian Edition is a mod for **Dark Sun: Shattered Lands** and its sequel, **Wake of the Ravager**. It brings them
closer to the rules of AD&D, logs every roll as it happens and dresses your party for their classes. It adds kits,
spells, items and people to meet and, in Shattered Lands, two new journeys: the Grey Isles, an expansion SSI planned and
dropped, and the City of Draj.

## Start here

**One download is enough: Dark Sun Recompiled.** It runs both games without DOSBox, in widescreen, with a mouse or a
game controller, and this mod is in it. It is **still an alpha**: only the opening areas of each game have been played
through on it, so it may stop with an error.

You need 64-bit Windows 10 or 11 and **both games** from GOG, installed. GOG sells them together.

1. **Back up both games.** Copy each game's whole folder, the one with `DSUN.EXE` and your saves in it, somewhere safe.
2. **Download**
   [`darksun-recompiled-windows-x64.zip`](https://github.com/daaki85/darksun-recompiled/releases/latest/download/darksun-recompiled-windows-x64.zip).
3. **Unzip it.** Right-click it, choose **Extract All...**, type `C:\Games` and click **Extract**.
4. **Start it.** Open `C:\Games\darksun-recompiled` and double-click `dsun`. If Windows says "Windows protected your
   PC", click **More info**, then **Run anyway**: the program isn't signed yet. (An antivirus alert that names a threat
   is something else. Don't override it: [report it](https://github.com/daaki85/darksun-recompiled/issues).)
5. **Click a game marked OBSIDIAN EDITION**, then **Build it**. The first start takes a few minutes. If a button says a
   game isn't found yet, click it, choose that game's folder, then click the game again.

**Then play:** the [quick start guide](obsidian-edition/FIRST-EVENING.md) takes you from the title menu to your first fight,
rest and save, click by click. Start a new game: an old save loads, but without some of the mod. [The steps with
pictures](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#on-windows) and [the steps for
Linux](https://github.com/daaki85/darksun-recompiled/blob/main/docs/PLAYING.md#installing-on-linux) are in the program's
guide.

**To play in DOSBox instead**, download [the mod
alone](https://github.com/daaki85/darksun-obsidian-edition/releases/latest), which brings DOSBox-X, and unzip it.
Double-click `Start Obsidian Edition.bat`. If Windows says "The publisher could not be verified", click **Run**. If the mod
offers to install Python, press **Y**. Do you have Dark Sun Recompiled too? Then first choose **DOSBox-X** on the
**Options** tab, under **What runs the game**. Press **Play Shattered Lands** ([step by
step](obsidian-edition/README.md#running-it-windows)).

You need only one of the two downloads, so nothing has to go inside anything else. **The mod in DOSBox and Dark Sun
Recompiled may read different copies of the same save slot** ([which copy each
reads](obsidian-edition/README.md#where-your-saves-are)). Back up both games again before you change from one to the
other.

**Updating?** Unzip the new version into a folder of its own, not over the old one: `C:\Games\Recompiled-0.3.8`, say,
with your old mod folder still in `C:\Games`. When you click a game marked OBSIDIAN EDITION, Dark Sun Recompiled asks
about the old folder. **New version** first copies your options, Journal, named saves and own maps over. If it doesn't
ask, or you play in DOSBox, [copy them yourself](obsidian-edition/README.md#updating). From 3.0.0 the mod needs Dark
Sun Recompiled 0.3.0 or newer. The Loader's title bar shows which version you are playing.

![Round 1 of a fight in the arena, in the wide view: a slig misses Gerakis once and hits once for 4. The combat log at the bottom right shows both rolls, and that it is Cermak's turn.](obsidian-edition/docs/combat-log.png)

## Documentation

Your download has these pages too: press the Loader's **Help** button.

- [Installing, running and troubleshooting](obsidian-edition/README.md), and [every
  page](obsidian-edition/README.md#contents)
- [Quick start guide](obsidian-edition/FIRST-EVENING.md): your first fight, rest and save, click by click
- [The player's guide](obsidian-edition/PLAYER-GUIDE.md), without spoilers: [characters](obsidian-edition/CHARACTERS.md),
  [magic](obsidian-edition/MAGIC.md), [playing with the mod](obsidian-edition/PLAYING-WITH-THE-MOD.md) and a
  [glossary](obsidian-edition/PLAYER-GUIDE.md#glossary)
- [The Loader](obsidian-edition/LOADER.md), the mod's window: the dice log, named saves and [every
  switch](obsidian-edition/LOADER.md#the-options-tab-at-a-glance)
- [Features and changes](obsidian-edition/FEATURES.md) for players and [detailed patch notes](PATCH-NOTES.md) for releases
- [Wake of the Ravager](obsidian-edition/RAVAGER.md): the sequel with most of the mod, and taking your party into it
- [DOSBox-X or GOG's DOSBox](obsidian-edition/ENGINES.md), and [Dark Sun Recompiled](obsidian-edition/RECOMPILED.md)
- [Outfits and portraits](obsidian-edition/OUTFITS.md), and [the outfits' design
  reviews](obsidian-edition/docs/class-outfits/README.md)
- For developers: [the development notes](obsidian-edition/DEVELOPMENT.md) and the [changelog](CHANGELOG.md), which has
  spoilers

## What's new

**Obsidian Edition 3.0.8** is out. In both games your characters learn new skills as they gain levels, and many of the
people you fight have kits and weapon specs too. The Grey Isles are harder
([release notes](release-notes/v3.0.8.md)).

3.0.7 fixed Shattered Lands' build on Dark Sun Recompiled over the folder of an older version ([release
notes](release-notes/v3.0.7.md)).

3.0.6 brought more. In both games, a fight shows what came of each spell over the figures, and the combat
log tells what you buy. On Dark Sun Recompiled, shadows move with the clock. Two talks can't lock the
game any more ([release notes](release-notes/v3.0.6.md)).

3.0.5 brought more. House Gazit's quest in Wake of the Ravager has its second half, and Semyon in Shattered
Lands rewards you for finding Thornwall. On Dark Sun Recompiled, every talk portrait and inventory painting has richer
colors. The mod's texts are in plain words, and the combat log shows experience more clearly
([release notes](release-notes/v3.0.5.md)).

3.0.4 brought species enemies for rangers, four great cleric spells for Wake of the Ravager, and richer colors and
softer light on Dark Sun Recompiled ([release notes](release-notes/v3.0.4.md)).

3.0.3 fixed the loss of a party member at Balkazar's temple in Shattered Lands ([release notes](release-notes/v3.0.3.md)).

3.0.2 changed more. In both games a fallen companion now bleeds until somebody helps, and Raise Dead can
fail. You can leave things in a body and come back for them, more keys work in talks, and many faults are fixed
([release notes](release-notes/v3.0.2.md)).

With 3.0.0 **the mod needs both games installed**, whichever one you play. Shattered Lands got two new journeys: the
Grey Isles, in four acts, and the City of Draj, once the game's last battle is won. In both games druids can fight in
a beast's shape, and Esc opens a bigger game menu, with the Journal and a world map to travel by. On Dark Sun
Recompiled 0.3.0 a game controller works too, and creatures and people move while they stand
([release notes](release-notes/v3.0.0.md)).

[Every earlier release](release-notes) has its notes too, also on the [Releases
page](https://github.com/daaki85/darksun-obsidian-edition/releases).

## About

Obsidian Edition is a fan project, not affiliated with or endorsed by the
owners of Dark Sun or Dungeons & Dragons, whose names and trademarks are
theirs. It includes none of the games' files: you need your own copies, from
GOG. Screenshots and item pictures in these pages are taken from the
games to show what the mod does.

The [GNU General Public License v3.0](LICENSE) covers Obsidian Edition's own
work. It gives you no rights to the original games or to the original art,
text or code that the mod's redrawn figures, outfits and patches build on.
You need your own copy of each game you play.

Problems and ideas: [the project's Issues
page](https://github.com/daaki85/darksun-obsidian-edition/issues).

## Credits

- **Code and documentation:** written by Claude, Anthropic's AI model, working
  in Claude Code: the patched game and its helper, the Loader, the tests and
  every page here. The project's commits name it as co-author. Codex, OpenAI's
  AI coding model, wrote some of the code too (the Eternal Light Coin shown in
  full, lit people known again after a load, large figures' inventory damage
  for Recompiled) and tests for many of the bugs it reported.
- **Art:** most of the mod's own pictures were drawn by Codex, at daaki85's
  direction, and reviewed and put into the game by Claude: the class outfits
  on the map and in a fight, Thief hoods and shoulder caps included; the
  inventory and creation-screen paintings for every race and class (Cilla's
  too); Wake of the Ravager's figures redrawn in Shattered Lands' style (its
  people and creatures, the Tarrasque and the drakes, and its furniture fitted
  to the steeper view); the icons of the druid's Shapeshift button, the mod's named magic items, the Bracers of
  Defense, the Chitinward, the torch, the Hooded Lantern and the Eternal Light
  Coin, and, with Claude, of the sequel's own items redrawn; the sequel's talk
  faces touched up; the talk portraits of the Grey Isles' and Draj's people; the
  weapon specialty window's crossed swords; Celgor's figure and face; the Merchants' Calendar's picture; and the Loader's carved stone
  look (its controls, borders, silver name plates and connection light). Claude drew the Grey Isles' and
  Draj's maps, most of their people and creatures on the map and the newest of their faces, the weapons in
  the party's hands, the silt skimmer, the world map (its title bar and marker after Codex's drawings) and
  the game menu's stone.
- **Reviews and bug reports:** Codex also reviews the pull requests and files
  issues: dozens of the Loader's and the dice log's fixes come from its
  reports (the changelog marks each "Codex's #N").
- **Direction and testing:** daaki85, who asked for the features, chose
  between the options and played the game to find what was wrong.
- **The games:** Dark Sun: Shattered Lands (1993) and Dark Sun: Wake of the
  Ravager (1994), by Strategic Simulations, Inc., under licence from TSR, Inc.;
  Dark Sun and Dungeons & Dragons are now Wizards of the Coast's. The Dark Sun
  setting was created by Troy Denning and Timothy B. Brown. Where
  the code leaves it open what a rule should do, the games' manuals and clue
  books tell. GOG still sells both games, and runs them in DOSBox.
- **Research:** the mod learned from these projects.
  - [yuan-ti](https://github.com/CalvinRodo/yuan-ti), CalvinRodo's new engine for the game. Its notes pointed to several
    of the original game's bugs. Each was checked in the game's own code, and none of yuan-ti's code is used.
  - The [OpenDS](https://github.com/VirInvictus/opends) project's notes, and its fixes to the game's scripts.
  - [Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced),
    Arkana-Mechanika-Studios' rewrite of the game. It keeps some of the original's bugs on purpose, and its list of them
    led to nine more fixes ([which, and how each was checked](reports/enhanced-kept-bugs-2026-11-29.md)). Each lead was
    read again in the game's own code, and none of its code or text is used.
  - [dsun_music](https://github.com/JohnGlassmyer/dsun_music), John Glassmyer's tools for the games' files (MIT licence).
    The play kit's region maps are ported from its region-tool.
  - The Preserver Engine, a rebuild of the game's engine from scratch, not yet public. It found the shop's stack price
    bug ([OpenDS issue #33](https://github.com/VirInvictus/opends/issues/33)). Its notes on the original's quirks, checked against the mod's, led to
    two more fixes: the dwarves' and halflings' saving throws, and the music that stayed 15 quieter after each fight. Its
    maker, ElWardoLoco, has since found many more faults in both games, [named where they are
    listed](obsidian-edition/GAME-BUGS.md): conversations and rewards that the party never got, spell effects that never
    ended, and talks that broke. The idea of one map of the whole land is ElWardoLoco's too.
- **Rules:** AD&D 2nd Edition's *Player's Handbook*, *Dungeon Master's Guide*
  and *Monstrous Manual*, *Demihuman Deities*, *Player's Option: Combat &
  Tactics* and *Skills & Powers*, and the *Complete* handbooks (*Ranger's*,
  *Fighter's*, *Thief's*, *Druid's* and *Barbarian's*, the *Book of Dwarves*), and
  *Dragon* #214's "The Complete Half-Elf" (the half-elves' Spellarcher,
  Shadowblade, Military Scout, Wilderness Avenger and Rescuer), where the mod's
  rule changes and its kits come from; the *Arms and Equipment Guide* (the
  staff sling's stinkpot) and the *Encyclopedia Magica* (the Boots of Speed's
  price, and some items' descriptions); *Player's Option: Spells & Magic*, the
  *Tome of Magic*, the Forgotten Realms books and *Defilers and Preservers*
  (new spells). Dark Sun's own: the boxed set (TSR, 1991: the races' ages,
  Athas's year of 375 days and the King's Ages' year names), the *Dark Sun
  Campaign Setting* (TSR, 1995: the dwarves' and halflings' saves), *The
  Ivory Triangle* (TSR, 1993: the Merchants' Calendar's months and festivals,
  and its name), *Earth, Air, Fire, and Water* (druids who take the shape of
  Athas's own beasts), *Thri-Kreen of Athas* (the gythka's piercing
  attack, the chatkcha's rate), and athas.org's "Dark Sun Races" (which races
  have infravision); [a Dark Sun weapons
  guide](https://www.geocities.ws/danach.geo/guide_1.html) and its
  Bloodletter's Armoury, for the sequel's weapons' traits, some weapons' dice
  and the weapons' and armour's descriptions; Baldur's Gate, for keeping a
  creation roll (STORE and RECALL) and Charisma's shop prices.
- **Tools:** [DOSBox](https://www.dosbox.com/) and [DOSBox-X](https://dosbox-x.com) (which comes with the mod on
  Windows, under the GNU GPL, version 2), [NASM](https://www.nasm.us/),
  [Python](https://www.python.org/) and
  [Unicorn](https://www.unicorn-engine.org/) (the CPU emulator the helper's
  tests run in); the web pages' fonts, Marcellus SC, Alegreya Sans and IBM Plex
  Mono (SIL Open Font License), carried inside the pages; and the X11
  misc-fixed 5x7 font (public domain), drawn in the combat log's panel.
