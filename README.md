# Obsidian Edition

**[Read the Obsidian Edition manual](https://daaki85.github.io/darksun-obsidian-edition/)**

Obsidian Edition brings **Dark Sun: Shattered Lands** (the GOG release) closer to the rules of
AD&D. Take a kit, follow every roll as it happens and see your party on the map in clothes for
their classes, carrying the gear they hold. The mod also adds spells, items and people to meet, the Grey Isles, an expansion SSI planned and dropped,
and a last chapter in the City of Draj.

Start the game with the **Dark Sun Obsidian Edition Loader**: it loads the mod with your options and
keeps the full dice log while you play. Most of the mod is always on. The new content and a few rules
have a switch on the Loader's Options tab ([each switch, its default and when it takes
effect](obsidian-edition/LOADER.md#the-options-tab-at-a-glance)).

You can play in DOSBox-X (it comes with the mod on Windows), in GOG's own DOSBox, or on [Dark Sun
Recompiled](obsidian-edition/RECOMPILED.md), a separate program, still an alpha, that runs
the game with no DOSBox. If you have **Wake of the Ravager** too, the Loader starts the sequel with most of
the mod, and your party can go on into it ([Wake of the Ravager](obsidian-edition/RAVAGER.md)).

![Round 4 of the ambush at the slave pens' fountain: Lex hits an Arena Guard for 9; on Jenna's turn the combat log, small at the map's lower right, says she can't hide in shadows with an Arena Guard right beside her. The party wears its class outfits, its weapons in hand.](obsidian-edition/docs/combat-log.png)

## Getting started

1. Check the [requirements](obsidian-edition/README.md#requirements): Windows, the GOG release of
   the game, and a 64-bit Python, which the `.bat` files offer to install. On Linux, follow [its own
   steps](obsidian-edition/README.md#requirements).
2. Download the latest release from the
   [Releases page](https://github.com/daaki85/darksun-obsidian-edition/releases) and unzip it
   into any folder you can write to.
3. Double-click **`Start Obsidian Edition.bat`**, pick your options and press **Play Shattered Lands**
   ([running it](obsidian-edition/README.md#running-it-windows), step by step). Start a new game to get all of
   the mod: an old save loads, but without some of it.

## Documentation

- [The full documentation](obsidian-edition/README.md): installing, running, troubleshooting, and
  [the full list of pages](obsidian-edition/README.md#contents) (features, kits, items, creatures, the
  dice log and more)
- What runs the game: [DOSBox-X or GOG's DOSBox](obsidian-edition/ENGINES.md), and [Dark Sun
  Recompiled](obsidian-edition/RECOMPILED.md) with its 16:9 wide view
- [The Loader](obsidian-edition/LOADER.md): its window and tabs, the dice log, named saves and every
  switch of the Options tab
- [The player's guide](obsidian-edition/PLAYER-GUIDE.md), without spoilers, with a
  [glossary](obsidian-edition/PLAYER-GUIDE.md#glossary) of THAC0, AC, PSP and the rest, and its other pages:
  [characters](obsidian-edition/CHARACTERS.md), [magic](obsidian-edition/MAGIC.md) and
  [playing with the mod](obsidian-edition/PLAYING-WITH-THE-MOD.md)
- [Outfits and portraits](obsidian-edition/OUTFITS.md): every outfit and painting as the Loader draws them now, and
  [the outfits' design reviews](obsidian-edition/docs/class-outfits/README.md) of November 2026, with animated galleries
- [Features and rules](obsidian-edition/FEATURES.md): every switch of the Options tab and every
  change with none
- [The patch notes](PATCH-NOTES.md): what the mod adds and changes from the original game, in one
  page to share
- The manual: these pages as web pages, [online](https://daaki85.github.io/darksun-obsidian-edition/)
  (kept up with the work in progress) and in the release's `manual` folder (open
  `manual/index.html`, or press the Loader's **Help** button)
- For developers, [the development notes](obsidian-edition/DEVELOPMENT.md) and the
  [changelog](CHANGELOG.md)

## What's new

**Obsidian Edition 2.22.0** is out. Shattered Lands gets two new journeys: the Grey Isles, the expansion SSI planned
and dropped, in four acts, and a last chapter in the City of Draj, once the game's last battle is won. In both games
Esc opens a bigger game menu, with the Journal, the calendar, a page of the keys and a world map to travel by. The ADD
list shows a card of each saved character, and trips between maps take time ([release notes](release-notes/v2.22.0.md)).
Playing on Dark Sun Recompiled? Update it to 0.3.0 alpha with this release: 0.2.7 and older can't play 2.22.0.

**2.21.7** made the people you fight carry their own weapons and shields on the map, tidied the Loader's Options tab
and fixed many small faults with items, coins and the dice log ([its notes](release-notes/v2.21.7.md)).

Every earlier release has its notes in [`release-notes`](release-notes) and on the
[Releases page](https://github.com/daaki85/darksun-obsidian-edition/releases). Before you update, read
[Updating](obsidian-edition/README.md#updating): it lists the files to keep.

## About

Obsidian Edition is a fan project, not affiliated with or endorsed by the
owners of Dark Sun or Dungeons & Dragons, whose names and trademarks are
theirs. It includes none of the game's files: you need your own copy of the
GOG release. Screenshots and item pictures in these pages are taken from the
game to show what the mod does.

Obsidian Edition's own code and documentation are free software under the
[GNU General Public License v3.0](LICENSE). That doesn't extend to
the game's own art shown in these pages, which isn't the project's to license.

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
  to the steeper view); the icons of the mod's named magic items, the Bracers of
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
  setting was created by Troy Denning and Timothy B. Brown. The games' manuals
  and clue books tell what the games mean to do, where their code doesn't. GOG
  keeps both games on sale, and in DOSBox.
- **Research:** the notes of [yuan-ti](https://github.com/CalvinRodo/yuan-ti),
  CalvinRodo's new engine for the game, which pointed to several of the
  original game's bugs fixed here (facts only, each checked in the game's own
  code; none of its code is used), and the
  [OpenDS](https://github.com/VirInvictus/opends) project's notes and fixes to
  the game's scripts; and
  [Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced),
  Arkana-Mechanika-Studios' rewrite of the game, whose list of the original's
  bugs it reproduces on purpose gave the leads for nine more ([which, and how
  each was checked](reports/enhanced-kept-bugs-2026-11-29.md); leads only, each
  read again in the game's own code; none of its code or text is used); and
  [dsun_music](https://github.com/JohnGlassmyer/dsun_music), John Glassmyer's
  tools for the games' files, whose region-tool the play kit's region maps are
  ported from (MIT licence); and the Preserver Engine, its maker's
  from-scratch rebuild of the game's engine (not yet public), which found the
  shop's stack price bug fixed here ([OpenDS issue
  #33](https://github.com/VirInvictus/opends/issues/33)), and whose notes on
  the original's quirks were checked against the mod's (two of them fixed
  here: the dwarves' and halflings' saving throws, and the music left 15
  quieter after each fight). Its maker, ElWardoLoco, has since found many
  more of both games' own faults, [named where they are
  listed](obsidian-edition/GAME-BUGS.md): conversations and rewards the
  party never got, spell effects that never ended, talks that broke; and
  gave the idea of one map of the whole land.
- **Rules:** AD&D 2nd Edition's *Player's Handbook*, *Dungeon Master's Guide*
  and *Monstrous Manual*, *Demihuman Deities*, *Player's Option: Combat &
  Tactics* and *Skills & Powers*, and the *Complete* handbooks (*Ranger's*,
  *Fighter's*, *Thief's* and *Barbarian's*, the *Book of Dwarves*), and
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
  and its name), *Thri-Kreen of Athas* (the gythka's piercing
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
