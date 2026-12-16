# Obsidian Edition

**[Read the Obsidian Edition manual](https://daaki85.github.io/darksun-obsidian-edition/)**

Obsidian Edition is a mod for **Dark Sun: Shattered Lands** (the GOG release)
in DOSBox (DOSBox-X, which comes with the mod on Windows, or GOG's own) or on
[Dark Sun Recompiled](obsidian-edition/README.md#dark-sun-recompiled), the game made a program of its own: rules
closer to AD&D, kits, new spells, items and people, the party dressed for its classes and its gear
drawn on the map, and every roll shown as it happens. You start
the game with the **Dark Sun Obsidian Edition Loader**, which loads the mod
with your options and keeps the full dice log while you play. Most of it is
always on; the new content and a few rules have a switch on the Loader's Options
tab ([each one, its default and when it takes effect](obsidian-edition/LOADER.md#the-options-tab-at-a-glance)).
If you have **Wake of the Ravager** too, the Loader starts the sequel with most of the mod, and
your party can go on into it ([Wake of the Ravager](obsidian-edition/RAVAGER.md)).

![Round 2 of Pehtucl's ambush at the slave pens' fountain, the party in its class outfits at grips with the Arena Guards: Jenna's turn, with the combat log over the map's lower right, in short and its small font: an Arena Guard's miss on Seneca (9 vs 17+), and Jenna unable to hide in shadows with a Guard right beside her](obsidian-edition/docs/combat-log.png)

## Getting started

1. Check the [requirements](obsidian-edition/README.md#requirements): Windows, the GOG release of
   the game, and a 64-bit Python, which the `.bat` files offer to install.
2. Download the latest release from the
   [Releases page](https://github.com/daaki85/darksun-obsidian-edition/releases) and unzip it
   anywhere.
3. Double-click **`Start Obsidian Edition.bat`**, pick your options and press **Play Shattered Lands**
   ([running it](obsidian-edition/README.md#running-it-windows), step by step).

## Documentation

- [The full documentation](obsidian-edition/README.md): installing, running, troubleshooting, and
  [the full list of pages](obsidian-edition/README.md#contents) (features, kits, items, creatures, the
  dice log and more)
- [The Loader](obsidian-edition/LOADER.md): its window and tabs, the dice log, named saves and every
  switch of the Options tab
- [The player's guide](obsidian-edition/PLAYER-GUIDE.md), without spoilers, with a
  [glossary](obsidian-edition/PLAYER-GUIDE.md#glossary) of THAC0, AC, PSP and the rest, and its other pages:
  [characters](obsidian-edition/CHARACTERS.md), [magic](obsidian-edition/MAGIC.md) and
  [playing with the mod](obsidian-edition/PLAYING-WITH-THE-MOD.md)
- [Class outfits on the map](obsidian-edition/docs/class-outfits/README.md), with animated galleries of the female and male figures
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

**Obsidian Edition 2.21.6** is out: no Kalzith anywhere, Celgor is the slave pens' only defiler, old games included;
characters age on Athas's 375-day year;
thirteen fixes from Codex's review so that no item, year of age or creature's numbers are lost half way; the manual shows
Dark Sun Recompiled's wide view ([release notes](release-notes/v2.21.6.md)).
**2.21.5** brought weapon specialties a window of their own; Celgor, the opening show's Defiler,
able to win and become the slave pens' defiler; Wake of the Ravager's dice log reading ability checks, Dispel Magic, Abjure and Turn Undead right;
with Dark Sun Recompiled 0.2.5, the sound as loud as in DOSBox ([its notes](release-notes/v2.21.5.md)).
**2.21.4** brought the Loader naming every face in a talk; your ceramic pieces going on into Wake of the
Ravager; new Thief hoods and the women Fighters' shoulder caps; the non-human inventory paintings repaired; the Journal
and the quests working from the start of a new game ([its notes](release-notes/v2.21.4.md)). **2.21.3** brought
*Combat & Tactics*' moonlight and starlight at night (an attacker without
infravision is 1 or 3 worse to hit an unlit foe, and can't shoot at one by starlight); Guard strikes again; one in three of a band
of people carries a torch or lantern, and more shops sell them; RESTART is back in Wake of the Ravager's game menu
([its notes](release-notes/v2.21.3.md)). **2.21.2** brought brighter, wider lights at night, no -2 to shoot
at a target standing in a light, and the dice log saying why a spell does nothing to an immune target
([its notes](release-notes/v2.21.2.md)). **2.21.1** brought Scar's three henchmen
back to his bout, and the dice log saying why Hold Person or Charm Person does nothing to a thri-kreen
([its notes](release-notes/v2.21.1.md)). **2.21.0** brought day and night on the map, with torches, a hooded lantern and the
Eternal Light Coin to carry and fires and people that light the dark; hiding and fights that change with the
hour; psionic defence modes as the manuals have them; elves 1 better to hit with bows and long and short swords;
the main hand swinging first; S in a shop asks first; the combat log shown from the first start; and the Loader's 16:9 window sizes for Dark
Sun Recompiled's wide view ([its notes](release-notes/v2.21.0.md)). **2.20.4** brought a creature's AC in a
fight right again and four dice-log fixes ([its notes](release-notes/v2.20.4.md)).
**2.20.3** brought a stack sold in a shop offered at its whole price, Reflected Image's chance and the
sequel's saves shown as the game rolls them, the sequel's powers past 255 named by their damage, and saves
kept by the engine that runs the game ([its notes](release-notes/v2.20.3.md)). **2.20.2** brought the party through doors behind its leader again, no pointer pictures left on the map,
a purse on the pointer while a pick is ready, O no longer opening the map and safer save restores,
party transfers and backups ([its notes](release-notes/v2.20.2.md)). **2.20.1** brought two fixes to attacks of opportunity, the human inventory paintings repainted, new
pictures for the Chitinward, a dwarf champion in the arena, Cilla redrawn and the sequel's talk faces
touched up ([its notes](release-notes/v2.20.1.md)). **2.20.0** brought Wake of the
Ravager played from the Loader with Shattered Lands' rules, spells, screens and controls, and your
party carried across; class outfits, worn gear and a painted inventory picture for every class in
both games; the sequel's six weapons in Shattered Lands; attacks of opportunity; DOSBox-X as the
engine, bundled on Windows; and both games on Dark Sun Recompiled ([its notes](release-notes/v2.20.0.md); earlier releases' in
[`release-notes`](release-notes)).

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
  faces touched up; the weapon specialty window's crossed swords; and Celgor's
  figure and face.
- **Reviews and bug reports:** Codex also reviews the pull requests and files
  issues: dozens of the Loader's and the dice log's fixes come from its
  reports (the changelog marks each "Codex's #N").
- **Direction and testing:** daaki85, who asked for the features, chose
  between the options and played the game to find what was wrong.
- **The game:** Dark Sun: Shattered Lands (1993), by Strategic Simulations,
  Inc., under licence from TSR, Inc.; Dark Sun and Dungeons & Dragons are now
  Wizards of the Coast's. The Dark Sun setting was created by Troy Denning and
  Timothy B. Brown. GOG keeps the game on sale, and in DOSBox.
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
  quieter after each fight).
- **Rules:** AD&D 2nd Edition's *Player's Handbook*, *Demihuman Deities*,
  *Player's Option: Combat & Tactics* and *Skills & Powers*, and the
  *Complete* handbooks (*Ranger's*, *Fighter's*, *Thief's* and *Barbarian's*,
  the *Book of Dwarves*), and *Dragon* #214's "The Complete Half-Elf" (the
  half-elves' Spellarcher, Shadowblade, Military Scout, Wilderness Avenger and Rescuer),
  where the mod's rule changes and its kits come from; the Dark Sun rules (the
  races' ages and infravision), *Thri-Kreen of Athas* (the gythka's piercing
  attack, the chatkcha's rate), *Defilers and Preservers* and the *Tome of
  Magic* (new spells), the *Dungeon Master's Guide* and *Monstrous Manual*;
  [a Dark Sun weapons guide](https://www.geocities.ws/danach.geo/guide_1.html),
  for the sequel's weapons' traits and some weapons' dice; Baldur's Gate, for
  keeping a creation roll (STORE and RECALL) and Charisma's shop prices.
- **Tools:** [DOSBox](https://www.dosbox.com/) and [DOSBox-X](https://dosbox-x.com) (which comes with the mod on
  Windows, under the GNU GPL, version 2), [NASM](https://www.nasm.us/),
  [Python](https://www.python.org/) and
  [Unicorn](https://www.unicorn-engine.org/) (the CPU emulator the helper's
  tests run in); the web pages' fonts, Marcellus SC, Alegreya Sans and IBM Plex
  Mono (SIL Open Font License), carried inside the pages; and the X11
  misc-fixed 5x7 font (public domain), drawn in the combat log's panel.
