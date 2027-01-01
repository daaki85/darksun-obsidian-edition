# Obsidian Edition: credits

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
  weapon spec window's crossed swords; Celgor's figure and face; the Merchants' Calendar's picture; and the Loader's carved stone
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
    Dark Sun Recompiled's HD-2D view is by ElWardoLoco, Preserver Engine project (MIT licence): the code that draws it and
    the tool that cuts the games' areas for it.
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
