# Module map

Part of the [developer's guide](DEVELOPMENT.md). Each Python module of `dsloader/` has a row here: what it
does, in short, and the notes that explain it. The docstring a module opens with says more.

In the **Section** column, a name in capitals is a developers' page: INTERNALS is
[DEVELOPMENT-INTERNALS.md](DEVELOPMENT-INTERNALS.md), RULES is [DEVELOPMENT-RULES.md](DEVELOPMENT-RULES.md), and so on for
CHARACTERS, KITS, CONTENT, GRAPHICS, SCREENS and AREAS.

## Contents

- [Core: starting the game, DSCLOG's side, memory](#core-starting-the-game-dsclogs-side-memory)
- [Game data: the games' files and records](#game-data-the-games-files-and-records)
- [Rules](#rules)
- [Kits](#kits)
- [Content: items, people, scripts](#content-items-people-scripts)
- [Graphics, light and sound](#graphics-light-and-sound)
- [Screens: the game's screens and controls, and the Loader's window](#screens-the-games-screens-and-controls-and-the-loaders-window)
- [Dark Sun Recompiled: what the Loader writes for it](#dark-sun-recompiled-what-the-loader-writes-for-it)
- [Wake of the Ravager: the sequel's side](#wake-of-the-ravager-the-sequels-side)
- [The area editor and the Grey Isles](#the-area-editor-and-the-grey-isles)
- [Docs generation](#docs-generation)

## Core: starting the game, DSCLOG's side, memory

| Module | What it does | Section |
|---|---|---|
| `__init__.py` | the package, its `__version__` | [Making a release](DEVELOPMENT.md#making-a-release) |
| `__main__.py` | the command line, `python -m dsloader <command>` | [From a command prompt](DEVELOPMENT.md#from-a-command-prompt) |
| `launch.py` | starts the GOG release in DOSBox with the dice log: the settings, the config, the copies, the game's lock | [Glossary: the Loader's copy](DEVELOPMENT.md#glossary) |
| `gamereports.py` | how a started game ended and what is told and kept of it: the log's lines, a first-start build's progress, the crash report | [INTERNALS: crash report](DEVELOPMENT-INTERNALS.md#the-crash-report) |
| `bothgames.py` | both games needed, whichever is started: the missing one asked for before a start, and its folder remembered | [INTERNALS: both games](DEVELOPMENT-INTERNALS.md#both-games-needed) |
| `askwindow.py` | a question before a start, over the Loader's window or, with none, on a hidden one | [INTERNALS: both games](DEVELOPMENT-INTERNALS.md#both-games-needed) |
| `earlystart.py` | Dark Sun Recompiled started before the slow copies are made, so that it asks and builds meanwhile; it waits for the Loader's word to start the game | [INTERNALS: Build both](DEVELOPMENT-INTERNALS.md#dark-sun-recompileds-settings) |
| `oldrecompiled.py` | a warning before a start on a Dark Sun Recompiled older than 0.3.0, with the download page; the player can start anyway | [RECOMPILED](RECOMPILED.md) |
| `releasecheck.py` | asks GitHub for the newest release's number, with nothing about the player; the same file as Dark Sun Recompiled's `tools/release_check.py`, to be changed in both | [LOADER: new versions](LOADER.md#new-versions) |
| `newrelease.py` | the line in the Loader's window that a new version is out, its two buttons, and which download it names | [LOADER: new versions](LOADER.md#new-versions) |
| `prepcache.py` | the start's slow copies kept from one start to the next while nothing they are made from changes (both games) | [Glossary: the Loader's copy](DEVELOPMENT.md#glossary) |
| `midiout.py` | the music device: where DOSBox sends the game's General MIDI music (the picture's lines are `launch.display_lines`) | [SCREENS: picture and music](DEVELOPMENT-SCREENS.md#picture-and-music) |
| `gamepatch.py` | the patched game, DSUNLOG.EXE: `PATCHES` | [INTERNALS: the dice log](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works) |
| `dicelog.py` | the dice log: reads DSCLOG's ring and labels each roll; each pass's steps | [INTERNALS: the dice log](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works) |
| `immunity.py` | why a spell cast at one creature does nothing (the game's immunity tests, asked again of memory at the cast; both games): the module's docstring has each test's address | [SCREENS: spell immunities in the dice log](DEVELOPMENT-SCREENS.md#spell-immunities-in-the-dice-log) |
| `textlog.py` | the dialogue and message boxes DSCLOG copies | [SCREENS: dialogue and speakers' names](DEVELOPMENT-SCREENS.md#dialogue-and-speakers-names) |
| `speakers.py` | who each dialogue portrait is, both games (`SL_NAMED`, `SL_SHARED`, `RAV_NAMED`, `RAV_SHARED`), and which of a shared face's people says a line (`SL_PEOPLE`, `RAV_PEOPLE`) | [SCREENS: dialogue and speakers' names](DEVELOPMENT-SCREENS.md#dialogue-and-speakers-names) |
| `journal.py` | the journal: what was said and done in a game, kept on disk and following the game's saves | [SCREENS: the Journal tab](DEVELOPMENT-SCREENS.md#the-journal-tab) |
| `quests.py` | the game's quests, for the Journal tab: which are open and which are finished in the game being played | [SCREENS: the quests](DEVELOPMENT-SCREENS.md#the-quests) |
| `questdraft.py` | a draft of the quest table, read from the game's scripts: for developers (`python -m dsloader.questdraft`; not in the release zip) | [SCREENS: the quests](DEVELOPMENT-SCREENS.md#the-quests) |
| `guestmem.py` | finds DOSBox's guest memory in its process | [INTERNALS: reading and writing memory](DEVELOPMENT-INTERNALS.md#reading-and-writing-memory) |
| `process.py` | reads, writes and pauses another process's memory (Windows, Linux); `FileMemory`, the same through DOSBox-X's memory file | [INTERNALS: reading and writing memory](DEVELOPMENT-INTERNALS.md#reading-and-writing-memory) |
| `dosboxx.py` | DOSBox-X as the game's engine: its configuration, its memory file, its version | [INTERNALS: the engine](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x) |
| `itemgate.py` | the Loader's item-list writes, only while the game leaves the lists be | [INTERNALS: the item gate](DEVELOPMENT-INTERNALS.md#the-item-gate) |
| `itemwatch.py` | the party's items watched, a report when one goes missing | [INTERNALS: the item watch](DEVELOPMENT-INTERNALS.md#the-item-watch) |
| `purchases.py` | what the party buys in a shop, a line with the price paid | [INTERNALS: the item watch](DEVELOPMENT-INTERNALS.md#the-item-watch) |
| `heapcheck.py` | the game's far heap and DOS memory, for crash reports and the low-memory warning | [INTERNALS: low memory in play](DEVELOPMENT-INTERNALS.md#low-memory-in-play) |
| `freeze.py` | the freeze report, from DSCLOG's notes of the timer (Dark Sun Recompiled: its status record, and `Watch`'s report by itself when it stops) | [INTERNALS: the freeze report](DEVELOPMENT-INTERNALS.md#the-freeze-report) |
| `unblock.py` | takes Windows' "downloaded from the internet" mark off the Loader's files | [README](README.md#one-time-setup) |
| `following.py` | following a game that runs, the steps the window, the start with no window and `dicelog` share: the dice log attached and let go, the saves copied under their names, how the game ended | [SCREENS: more saves](DEVELOPMENT-SCREENS.md#more-saves) |
| `namedsaves.py` | the game's saves kept a second time under their names in the game | [SCREENS: more saves](DEVELOPMENT-SCREENS.md#more-saves) |
| `folderlock.py` | one Loader at a time on a game, whichever Obsidian Edition folder it runs from (`obsidian-edition.lock` beside the saves) | [INTERNALS: whose a save is](DEVELOPMENT-INTERNALS.md#whose-a-save-is-and-who-may-change-it) |
| `look.py` | looks at the player's files that tell "not there" from "couldn't look" (a disk or drive that fails for a moment) | [INTERNALS: whose a save is](DEVELOPMENT-INTERNALS.md#whose-a-save-is-and-who-may-change-it) |
| `ownfiles.py` | reads, lists and deletes the player's own files that aren't saves (maps, settings, the Journal), tried again for a moment | the module's note |
| `ownsaves.py` | the mod's saves in a folder of their own, for Dark Sun Recompiled started by RecompLauncher (`DS_LOADER_SAVES`) | the module's note |

## Game data: the games' files and records

| Module | What it does | Section |
|---|---|---|
| `game.py` | where the game keeps things in memory: offsets, tables, `GameData` | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `files.py` | a game's files found by name, whatever their case (`find_file`) | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `gff.py` | reads SSI's GFF files (the game's data and saves), and changes the Loader's copies while the game runs (`CopyIndex`) | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `loadgate.py` | the party's pictures changed in the copy only while the game isn't loading one of them | [GRAPHICS: a picture changed while the game runs](DEVELOPMENT-GRAPHICS.md#a-picture-changed-while-the-game-runs) |
| `gpl.py` | reads and decodes the game's scripts (GPLDATA.GFF) | [INTERNALS: ability checks](DEVELOPMENT-INTERNALS.md#ability-checks-in-the-scripts-conditions) |
| `loadedsave.py` | whether the party in memory came from a save file: a load that the dice log missed, where the clock can't tell | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `savefile.py` | the party stored in a save (`Show Save.bat`) | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `layout.py` | the memory layout files (`layouts/`) | [INTERNALS: mapping memory](DEVELOPMENT-INTERNALS.md#mapping-memory) |
| `values.py` | the value types layouts and searches use (u8 to s32, str) | [INTERNALS: mapping memory](DEVELOPMENT-INTERNALS.md#mapping-memory) |
| `search.py` | the Memory tools' value search | [INTERNALS: command-line mapping tools](DEVELOPMENT-INTERNALS.md#command-line-mapping-tools) |
| `monsters.py` | what the game knows of a monster but never shows (what hurts it) | [SCREENS: the Look box](DEVELOPMENT-SCREENS.md#what-hurts-a-monster-the-look-box) |
| `tracker.py` | kills, XP and level-ups noted | [DICE-LOG](DICE-LOG.md) |
| `searches.py` | searching junk, hay and wardrobes: the rolls' lines | [INTERNALS: searching](DEVELOPMENT-INTERNALS.md#searching-junk-hay-and-wardrobes) |
| `pilesearches.py` | a count for each pile, wardrobe and temple hole searched | [INTERNALS: searching](DEVELOPMENT-INTERNALS.md#searching-junk-hay-and-wardrobes) |
| `bowyer.py` | the Bowyer's archery target: each shot's line | [INTERNALS: the Bowyer](DEVELOPMENT-INTERNALS.md#the-bowyers-archery-target) |
| `scriptchecks.py` | the scripts' ability checks made with the random command | [INTERNALS: ability checks](DEVELOPMENT-INTERNALS.md#ability-checks-in-the-scripts-conditions) |
| `itemtables.py` | the game's item types and names, with the Loader's after them, in its copy of GPLDATA.GFF | [INTERNALS: the limits](DEVELOPMENT-INTERNALS.md#the-limits) |

## Rules

| Module | What it does | Section |
|---|---|---|
| `restrict.py` | class restrictions: what a character's classes may not equip | [RULES: class restrictions](DEVELOPMENT-RULES.md#class-restrictions) |
| `tables.py` | AD&D's class tables: XP, priests' THAC0, spell slots | [RULES: AD&D's class tables](DEVELOPMENT-RULES.md#adds-class-tables) |
| `deathrules.py` | the fallen bleeding, wounds bound, and Raise Dead by the book | [RULES: bleeding](DEVELOPMENT-RULES.md#bleeding-and-raise-dead) |
| `aging.py` | ages and magical aging | [RULES: ages](DEVELOPMENT-RULES.md#ages-and-magical-aging) |
| `tyrcalendar.py` | the Merchants' Calendar: year names, months, each character's birthday and birth year | [RULES: natural aging](DEVELOPMENT-RULES.md#natural-aging) |
| `festivals.py` | the Merchants' Calendar's festivals: the day's festival in a game number, Shattered Lands' arena on a festival day (its words in the Loader's script 225, twice the purses, the first year's prizes, the king's gifts) | [CONTENT: festivals](DEVELOPMENT-CONTENT.md#festivals) |
| `greyhair.py` | grey hair on the map figures as they age | [RULES: grey hair](DEVELOPMENT-RULES.md#grey-hair-on-the-map) |
| `cahulaks.py` | the cahulaks' tangle, and who is too big for it | [RULES: cahulaks](DEVELOPMENT-RULES.md#cahulaks) |
| `intlearn.py` | a preserver's INT and the spells it learns | [RULES: preservers' INT](DEVELOPMENT-RULES.md#preservers-int) |
| `specialize.py` | weapon specialization: the kinds and the item types in each | [CHARACTERS: weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization) |
| `weaponchoice.py` | new characters' weapon kinds and starting weapon | [CHARACTERS: weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization) |
| `weaponpages.py` | the weapon window and the creation panel's lettering | [CHARACTERS: weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization) |
| `oldclass.py` | a human's old class resting after a change of class: the games' level routine | [RULES: dual-classing](DEVELOPMENT-RULES.md#dual-classing-as-the-manual-has-it) |
| `startgear.py` | new characters' starting gear filled out | [CHARACTERS: fuller starting gear](DEVELOPMENT-CHARACTERS.md#fuller-starting-gear) |
| `defaultparty.py` | the ready-made parties brought up to the mod's rules (Shattered Lands' four, and the sequel's: `RAV_PARTY`) | [CHARACTERS: the ready-made party](DEVELOPMENT-CHARACTERS.md#the-ready-made-party) |
| `rollstore.py` | STORE and RECALL on the creation screen | [CHARACTERS: STORE and RECALL](DEVELOPMENT-CHARACTERS.md#store-and-recall-on-the-creation-screen) |
| `prices.py` | the leader's CHA and shop prices | [CHARACTERS: CHA at shops](DEVELOPMENT-CHARACTERS.md#the-leaders-cha-at-shops) |
| `buyback.py` | magical items sold kept, to buy back | [CHARACTERS: buying back](DEVELOPMENT-CHARACTERS.md#buying-back-magical-items) |
| `stealth.py` | hiding in shadows and moving silently in a fight, by night and day | [CHARACTERS: hiding to backstab](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab) |
| `haysneak.py` | sneaking past Merzol to his hay | [CHARACTERS: hiding to backstab](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab) |
| `locks.py` | a failed lock out of reach until the thief's next level | [CHARACTERS: another try a level later](DEVELOPMENT-CHARACTERS.md#a-lock-or-a-pocket-failed-another-try-a-level-later) |
| `pickpocket.py` | picking pockets, and giving and moving the party's items | [CHARACTERS: picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets) |
| `fasttalk.py` | fast-talking: a thief caught picking a pocket rolls against CHA to talk the way out of the fight (both games) | [CHARACTERS: picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets) |
| `tools.py` | the Thieves' Tools older Loaders gave: kept, with today's name and picture | [CHARACTERS: picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets) |
| `sounds.py` | the mod's sounds for hiding and picking pockets | [CHARACTERS: sounds](DEVELOPMENT-CHARACTERS.md#sounds-for-hiding-and-picking-pockets) |
| `savemend.py` | the party's saving throws worked out again when a game is loaded (both games) | [RULES: AD&D's class tables](DEVELOPMENT-RULES.md#adds-class-tables) |
| `aoo.py` | the threatened squares: a walk that draws an attack of opportunity, marked among the squares in reach and counted over the member | [RULES: attacks of opportunity](DEVELOPMENT-RULES.md#attacks-of-opportunity) |
| `sizes.py` | AD&D's size for each creature | [RULES: creature size](DEVELOPMENT-RULES.md#creature-size) |
| `acidbreath.py` | the braxat's acid breath: its power's numbers, the fire breath's burst in green | [RULES: the braxat's acid breath](DEVELOPMENT-RULES.md#the-braxats-acid-breath) |
| `bookpowers.py` | the books' attacks of the Isles' creatures: paralysis, thrown rocks, the obsidian golem's smash | [RULES: the attacks of the Isles' creatures](DEVELOPMENT-RULES.md#the-attacks-of-the-isles-creatures) |
| `enemyspells.py` | the strongest spells of the games' own enemies, which the games never let them cast (the Options tab's box) | [RULES: the enemies' strongest spells](DEVELOPMENT-RULES.md#the-enemies-strongest-spells) |
| `resistance.py` | the magic resistance a spell meets, for the dice log and the Look box | [SCREENS: the Look box](DEVELOPMENT-SCREENS.md#what-hurts-a-monster-the-look-box) |
| `proficiencies.py` | what each class learns by level: the checks, their rolls, the helpers' rows and the log's parts | [CHARACTERS: proficiencies](DEVELOPMENT-CHARACTERS.md#proficiencies) |
| `twoheads.py` | the double spear's twirl, and the lotulis' and a Swashbuckler's dagger's parry: who is too dull, who parries, who is affected now, for the helpers, the dice log and the chance to hit | [RULES: lotulis, double spear and trikal](DEVELOPMENT-RULES.md#lotulis-double-spear-and-trikal) |
| `mindskills.py` | the psionicist's proficiencies: the rolls after a rest and a fight, the focus kept in the sheet, the games' code they change | [CHARACTERS: the psionicist's](DEVELOPMENT-CHARACTERS.md#the-psionicists-proficiencies) |
| `psionicbook.py` | nine psionic powers by *The Complete Psionics Handbook*, both programs' patches | [RULES: nine psionic powers by the book](DEVELOPMENT-RULES.md#nine-psionic-powers-by-the-book) |
| `psiblast.py` | Psionic Blast's imagined wounds healed as the fight ends | [CONTENT: Psionic Blast](DEVELOPMENT-CONTENT.md#worn-items-the-gladiators-armour-and-psionic-blast) |
| `daynight.py` | the day and the night's rules: undead at night, attacks in the dark (moonlight, starlight), fire priests in the sun | [CHARACTERS: day and night rules](DEVELOPMENT-CHARACTERS.md#day-and-night-rules) |
| `nightvision.py` | the party's thieves and rangers who see in the dark: the Shinobi, the Assassin, the Shadowblade and the Stalker always, the others by a roll as a fight starts | [CHARACTERS: day and night rules](DEVELOPMENT-CHARACTERS.md#day-and-night-rules) |
| `camp.py` | the fire ring's question: the night's rest, or only a wait (both games) | [RULES: travel time and waiting](DEVELOPMENT-RULES.md#travel-time-and-waiting) |
| `speciesenemy.py` | a ranger's species enemy: the nine kinds and which creature is of each, where the choice is kept, the helpers' table, the map's question | [CHARACTERS: species enemies](DEVELOPMENT-CHARACTERS.md#species-enemies) |
| `specieswindow.py` | the window a ranger picks it on, in both games' copies of RESOURCE.GFF | [CHARACTERS: species enemies](DEVELOPMENT-CHARACTERS.md#species-enemies) |

## Kits

| Module | What it does | Section |
|---|---|---|
| `kitpages.py` | the creation panel's KIT page, the kit byte and the kits' names | [KITS: choosing one](DEVELOPMENT-KITS.md#choosing-one) |
| `kits.py` | the kits' effects, as DSCLOG makes them | [KITS: where each effect goes](DEVELOPMENT-KITS.md#where-each-effect-goes) |
| `dance.py` | a Battle Dancer's dance, rolled and counted down | [KITS: multiclass kits](DEVELOPMENT-KITS.md#multiclass-kits) |
| `wild.py` | Wild Fighting, a Wild Fury's and Gerakis's | [KITS: multiclass kits](DEVELOPMENT-KITS.md#multiclass-kits) |
| `shapekits.py` | the druid's Shapeshift: the forms by level, the day's changes, the healing, and what each druid kit makes of them | [KITS: Shapeshift and the druid kits](DEVELOPMENT-KITS.md#shapeshift-and-the-druid-kits) |
| `shapeshift.py` | the druid's Shapeshift button: the beast's numbers written over the druid's, and the way back | [KITS: how a druid becomes a beast](DEVELOPMENT-KITS.md#how-a-druid-becomes-a-beast) |
| `shapeanim.py` | the frames of a druid's change into each beast and back (`shape-change.zip`), and their pictures for the games' copies | [KITS: how a druid becomes a beast](DEVELOPMENT-KITS.md#how-a-druid-becomes-a-beast) |
| `beastforms.py` | the beasts' pictures, and which of them the game's copy has | [KITS: how a druid becomes a beast](DEVELOPMENT-KITS.md#how-a-druid-becomes-a-beast) |
| `druidicons.py` | the button's two green icons | [KITS: how a druid becomes a beast](DEVELOPMENT-KITS.md#how-a-druid-becomes-a-beast) |
| `spellarrows.py` | the Spellarcher's spell arrows and starting gear | [KITS: spell arrows](DEVELOPMENT-KITS.md#spell-arrows) |

## Content: items, people, scripts

| Module | What it does | Section |
|---|---|---|
| `housegazit.py` | Wake of the Ravager: the second half of House Gazit's quest | [CHARACTERS: House Gazit's second half](DEVELOPMENT-CHARACTERS.md#house-gazits-second-half) |
| `tyrfeyrs.py` | Wake of the Ravager: the common feyr, and the packs of feyrs in Tyr's streets at night | [CHARACTERS: feyrs in Tyr's streets](DEVELOPMENT-CHARACTERS.md#feyrs-in-tyrs-streets) |
| `arantnight.py` | Arant's guards by the hour: ten of the twelve off the map at night, two on watch, all back by day | [CHARACTERS: Arant's camp by night](DEVELOPMENT-CHARACTERS.md#arants-camp-by-night) |
| `elvenevenings.py` | the elves' evenings, 18:00 to 06:00: the Elven Caravan's in Shattered Lands, Shadow Square's in the sequel | [CHARACTERS: elven evenings](DEVELOPMENT-CHARACTERS.md#elven-evenings) |
| `messengers.py` | Shattered Lands' four messengers, each with a letter of his own, and which letters the party stopped | [CONTENT: the four messengers](DEVELOPMENT-CONTENT.md#the-four-messengers) |
| `nighthunters.py` | Shattered Lands' wandering foes by the hour: script 98's chance doubled at night, the Rampager only then | [CHARACTERS: hunters after dark](DEVELOPMENT-CHARACTERS.md#hunters-after-dark) |
| `moonlight.py` | Moonlight, the sword of Draj's high templar: +2 by day, +4 and a second damage die at night, kept in the game's records for the hour (both games) | [AREAS: the City of Draj](DEVELOPMENT-AREAS.md#the-city-of-draj) |
| `dataitems.py` | the new items written into the game's objects (SEGOBJEX) | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `worldgear.py` | new weapons and bracers in merchants' stock and people's packs | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `npcgear.py`, `npcloadouts.py` | weapon and shield pictures by creature and pack in both games (`npcgear.zip`), and empty hands for a new area's people (`npcunarmed.zip`) | [CONTENT: the game's people's gear](DEVELOPMENT-CONTENT.md#the-games-peoples-gear) |
| `kraxis.py` | Kraxis' new pack paired with the ending that leaves his sword on the body (flag 396) | [CONTENT: the game's people's gear](DEVELOPMENT-CONTENT.md#the-games-peoples-gear) |
| `bookmoves.py` | how far people and creatures walk in a round, by the 2e books: both games' objects and the party | [RULES: movement by the books](DEVELOPMENT-RULES.md#movement-by-the-books) |
| `npckits.py` | classes, weapon specs, kits, scores and hit points of the people of both games, by object | [KITS: the people's kits](DEVELOPMENT-KITS.md#the-peoples-kits) |
| `npcitems.py` | the Loader's items on people in the slave pens | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `arms.py` | two plain weapons made magic | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `ring.py` | the Ring +1 on the arena's prisoner; the item-list helpers the other modules use (`Items`, `unlink`, `free`, `release_list`, `mend_empty_lists`) | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items); [INTERNALS: the save and records](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `names.py` | names for the Loader's items past the game's 322 | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `alagorn.py` | Alagorn tells of the Loader's magic items | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `elvenleader.py` | the Elven Leader's gift, the Cloak of Elvenkind | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `garyn.py` | Father Garyn's gift, the Tome of Understanding | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `gifts.py` | people's gifts tried on every member's pack before they fall to the ground, both games | [CONTENT: gifts](DEVELOPMENT-CONTENT.md#gifts) |
| `tome.py` | the Tome of Understanding, +1 WIS | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `haystash.py` | Merzol's hay stash, Hayneedle | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `bonescale.py` | the rest of the bone scale armour, in the chest with its chest piece | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `greyscale.py` | Grey's Scale, Arant's arm and leg armour, made the +2 pieces the cluebook names | [GAME-BUGS](GAME-BUGS.md#characters-and-items) (its docstring) |
| `itemprices.py` | the prices set right in both games: each before and now, by item type and plus | [ITEMS](ITEMS.md#prices) (its docstring) |
| `robes.py` | the magic robes for those who go without armour | [CONTENT: robes](DEVELOPMENT-CONTENT.md#robes) |
| `pehtuclchest.py` | Pehtucl's chest, locked and trapped | [CONTENT: Pehtucl's chest](DEVELOPMENT-CONTENT.md#pehtucls-chest) |
| `kalzith.py` | the pens' defiler, Celgor (the code still has the name of Kalzith, the defiler before him) | [CONTENT: The pens' defiler](DEVELOPMENT-CONTENT.md#the-pens-defiler) |
| `celgor.py` | Celgor in the arena's opening show (stronger, his win told, his walk to the pens) and in the slave pens | [CONTENT: Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show) |
| `ownsheet.py` | a creature on a character sheet of its own, where the game would share one: the pens' defiler, the Tari | [CONTENT: Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show) |
| `celgorart.py` | Celgor's own map figure (pictures 3150, 3151) and talk portrait (121), Codex's pictures | [CONTENT: Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show) |
| `kalzithface.py` | the talk face of the defiler before Celgor (portrait 101), unused | [CONTENT: The pens' defiler](DEVELOPMENT-CONTENT.md#the-pens-defiler) |
| `semyon.py` | Semyon in the slave pens after his fight | [CONTENT: Semyon](DEVELOPMENT-CONTENT.md#semyon) |
| `storyitems.py` | missing Shattered Lands objects found by ElWardoLoco (Preserver Engine), built in the Loader's copy only (Katura's record and figure, a quirri feather, the ceramic sacks) | [CONTENT: restored people and answers](DEVELOPMENT-CONTENT.md#restored-people-and-answers) |
| `pensasks.py` | Dinos and the Trustee asked about Celgor and Semyon; the Trustee's script fixes: his busy line said once, no walk after a dropped key, his key given before the way to Dinos, a fight when a failed pick is noticed | [CONTENT: Dinos and the Trustee](DEVELOPMENT-CONTENT.md#what-dinos-and-the-trustee-say-about-them) |
| `champions.py` | the champions' bout after Scar | [CONTENT: the champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout) |
| `arenafoes.py` | the Isles' creatures in the arena's fights | [CONTENT: our creatures in the arena](DEVELOPMENT-CONTENT.md#our-creatures-in-the-arena) |
| `bodyart.py` | the pictures of what a dead Tohr-kreen champion, Draj's golem and a braxat leave | [CONTENT: the champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout) |
| `vulture.py` | the cooked vulture, a meal at last | [CONTENT: the cooked vulture](DEVELOPMENT-CONTENT.md#the-cooked-vulture) |
| `defilerscrolls.py` | defilers' scrolls, dropped where they die | [CONTENT: defilers' scrolls](DEVELOPMENT-CONTENT.md#defilers-scrolls) |
| `wornpower.py` | an effect put on a creature as the game keeps its own: Celgor's spells in the opening show, a Grey Isles item's spell on someone the Loader dresses | [AREAS: named items and placement sheets](DEVELOPMENT-AREAS.md#named-items-and-placement-sheets) |
| `people.py` | the game's people wearing their gear from the start | [CONTENT: the game's people's gear](DEVELOPMENT-CONTENT.md#the-games-peoples-gear) |
| `scriptfixes.py` | bugs in the game's scripts, mended in the Loader's copy | [CONTENT: script bugs](DEVELOPMENT-CONTENT.md#the-games-script-bugs) |
| `kurzak.py` | Kurzak notices Legcrusher is gone; Legcrusher at the fountain, and his way home | [CONTENT: script bugs](DEVELOPMENT-CONTENT.md#the-games-script-bugs) |
| `kurzakdoor.py` | Kurzak's door, open but barring the way, opened on the walk map too | [GAME-BUGS](GAME-BUGS.md#scripts-that-stuck-or-ran-twice) (its docstring) |
| `kurzakweapons.py` | Kurzak, once bribed, sells a party with a broken weapon another | [CONTENT: Kurzak's weapons](DEVELOPMENT-CONTENT.md#the-games-script-bugs) |
| `mirlon.py` | Mirlon once Pehtucl is dead or Semyon free | [CONTENT: Mirlon](DEVELOPMENT-CONTENT.md#the-games-script-bugs) |
| `leftovers.py` | uses for the Sword Blank, a skull and Degula's Tear | [CONTENT: leftover items](DEVELOPMENT-CONTENT.md#the-games-script-bugs) |
| `stuckwalk.py` | people whose scripted walk stopped for good set walking again | [GAME-BUGS](GAME-BUGS.md#scripts-that-stuck-or-ran-twice) (its docstring) |
| `spelltexts.py` | the descriptions the game reads from RESOURCE.GFF for what the mod adds | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |

## Graphics, light and sound

| Module | What it does | Section |
|---|---|---|
| `icons.py` | inventory and spell icons of the Loader's own; writes its RESOURCE.GFF copy | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `namedicons.py` | inventory pictures drawn pixel by pixel in the source | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |
| `itemart.py` | item icons drawn for the mod, one picture for each game (`art/item-icons/`) | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |
| `wotrart.py` | Wake of the Ravager's spell icons, from the player's copy | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `sequelicons.py` | Wake of the Ravager's weapon and great axe icons, from the player's copy | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `ashart.py` | Wall of Ash in Wake of the Ravager | [CONTENT: spell areas](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `whirlart.py` | Whirlwind's picture on the ground | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `priestart.py` | the four high priest spells' pictures (`priest-graphics.zip`), as the areas' objects 8435-8437, and their icons' frames | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `sprites.py` | the party's map figures with what each wears | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `spriteparts.py` | where each part of a figure is, frame by frame | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `spritegear.py` | worn gear drawn on the figures | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `spritegrips.py`, `spritegiantgrips.py`, `spritehips.py`, `spritehipcover.py`, `spritebelts.py`, `spritebracers.py`, `spritegreaves.py`, `spritemissiles.py` | where the gear sits on each figure, frame by frame: the hands (the half-giants' apart), the hips and what covers a sling or a chatkcha there, belts, wristbands, leg armour, missile gear | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `partyweapons.py`, `spriteshields.py`, `spriterelease.py` | what the party holds: the weapons lifted from the games' own people (`party-weapons.txt`), the shields, and the missile in the three shooting frames | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `spriteskin.py` | bare skin under an outfit, shaded as the game's figure of that race | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `classoutfits.py` | the class outfits' layers on the human, dwarf, elf and half-elf map poses | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `outfitrepairs.py` | the class outfits' repairs by the pixel: stray dots, holes, pieces a pose left out | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `humanarmordye.py`, `dwarfarmordye.py`, `elfarmordye.py`, `humanpriestplate.py`, `elfclericplate.py`, `halfelfgarments.py` | `classoutfits`' pixel data: the garment details that keep their dye under armour, two plates, and the garment under each half-elf multiclass drawing (the `*_outfit_layers.zip` files beside them are the layers) | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `creationfigure.py` | the creation screen's figure in the outfit of the class chosen | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `inventoryart.py` | every race's inventory painting dressed for the character's classes (`inventory-garments.zip`) | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `figures.py` | the elves' ears and the half-elves' own figures | [GRAPHICS: elves and half-elves](DEVELOPMENT-GRAPHICS.md#elves-and-half-elves) |
| `idle.py` | the figures that move while they stand, on Dark Sun Recompiled: their frames (the wyvern's wing beat by `wing-beats.zip`), their scripts and the games' step routine | [GRAPHICS: figures that move while they stand](DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand) |
| `idlebreath.py` | a standing person's breath, made from the picture of them standing | [GRAPHICS: a person's breath](DEVELOPMENT-GRAPHICS.md#a-persons-breath) |
| `idlepeople.py` | what else a standing person does: looks about, bows the head, shifts their weight; who rests longer and who breathes slower | [GRAPHICS: what comes next](DEVELOPMENT-GRAPHICS.md#what-comes-next-is-left-to-chance) |
| `idlewhole.py` | a standing figure kept in one piece while parts of it move by a dot: a plume, a feeler, a thong | [GRAPHICS: a person's breath](DEVELOPMENT-GRAPHICS.md#a-persons-breath) |
| `idlerounds.py` | what a standing figure does next, left to chance, so that two of a kind don't move as one | [GRAPHICS: what comes next](DEVELOPMENT-GRAPHICS.md#what-comes-next-is-left-to-chance) |
| `facing.py` | the turned heads of standing figures, made from their front, side and back views by the shapes in `facing.json` | [GRAPHICS: what comes next](DEVELOPMENT-GRAPHICS.md#what-comes-next-is-left-to-chance) |
| `idlebeasts.py` | creatures with a movement of their own while they stand: a beetle's jaws, a floater's hover, flames that burn | [GRAPHICS: creatures with a movement of their own](DEVELOPMENT-GRAPHICS.md#creatures-with-a-movement-of-their-own) |
| `idlecrowds.py` | creatures that come in numbers, each in its own time: a soldier kank's feelers, a spider's hind part, a Sand Howler's eyes | [GRAPHICS: what comes next](DEVELOPMENT-GRAPHICS.md#what-comes-next-is-left-to-chance) |
| `idledrawn.py` | the eight creatures drawn after the books, and their drawings for moving while they stand | [GRAPHICS: creatures with a movement of their own](DEVELOPMENT-GRAPHICS.md#creatures-with-a-movement-of-their-own) |
| `arenabox.py` | the arena's callers move in their stone box: the old Announcer, whom the game painted into it, and Papan | [the arena's box](art/grey-isles/README.md#papan-in-the-arenas-box) |
| `picturelimit.py` | no picture larger than its game draws: frames nobody sees left out, or the figure as it was | [GRAPHICS: how large a picture may be](DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand) |
| `halfelf.py` | half-elves' own colours on the map | [GRAPHICS: elves and half-elves](DEVELOPMENT-GRAPHICS.md#elves-and-half-elves) |
| `shadows.py` | shadows under the figures | [GRAPHICS: shadows](DEVELOPMENT-GRAPHICS.md#shadows) |
| `dust.py` | dust raised by walking figures | [GRAPHICS: dust](DEVELOPMENT-GRAPHICS.md#dust) |
| `ghost.py` | see-through figures | [GRAPHICS: see-through figures](DEVELOPMENT-GRAPHICS.md#see-through-figures) |
| `art.py` | the game's portraits and font, read from the installed game | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#what-the-game-allows) |
| `sfxvolume.py` | the sound volumes and the sequel's difficulty a game starts with, in the roster file | [GAME-BUGS: the sequel's own bugs](GAME-BUGS.md#the-sequels-own-bugs) |
| `nighttint.py` | day and night on the map: the map's colours for the hour (DSCLOG's `NIGHT_PASS`) | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `areapalette.py` | an area's own palette from the game's files, for the hour's colours and the combat log while the area loads | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `gearlight.py` | magic weapons and gear that give light (weapons of fire, the Fire Ruby, the Light of Dawn, the Crystal Sword) and how far | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `lightslot.py` | the inventory's light square and the worn places that light a carrier | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `torchfuel.py` | a torch's minutes left, kept in the item's charges byte | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `lightart.py` | the carried lights' pictures (both games use Shattered Lands' drawings) | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `worldlights.py` | the light of things on the map, by the picture the game is drawing; which combatants stand in a light at night (`lit_things`) and which in magical darkness (`dark_things`) | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `npclights.py` | the people who carry a light, by the region's placement number and stock object | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `ravglow.py` | magic items glowing alike in both games | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |
| `stillshine.py` | a shine for the magic items that lay still in the games: scrolls, fruits, psionic rings, a few more | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |

## Screens: the game's screens and controls, and the Loader's window

| Module | What it does | Section |
|---|---|---|
| `targeting.py` | Tab and Enter: choosing an enemy and attacking it | [SCREENS: choosing an enemy](DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings) |
| `foeways.py` | the squares beside a foe that whoever's turn it is can't get to, which a walk to strike it passes over | [SCREENS: choosing an enemy](DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings) |
| `formation.py` | the party standing still after a saved game is loaded: the way the leader faces worked out from where the party stands (both games) | [SCREENS: the whole party in view](DEVELOPMENT-SCREENS.md#the-whole-party-in-view) |
| `hitchance.py` | the chance to hit shown before the attack, worked out as the game's attack does | [SCREENS: the chance to hit](DEVELOPMENT-SCREENS.md#the-chance-to-hit-before-the-attack) |
| `hover.py` | the chance to hit floating over the enemy under the game's pointer, on a party member's turn | [SCREENS: under the pointer](DEVELOPMENT-SCREENS.md#under-the-pointer) |
| `squares.py` | squares in reach: in a fight, a mark on each square the party member whose turn it is can still walk to, counted by the game's rules | [SCREENS: squares in reach](DEVELOPMENT-SCREENS.md#squares-in-reach) |
| `keywatch.py` | the keys pressed in the game, read from the BIOS keyboard buffer: R, which shows and hides the squares in reach, at no cost to DSCLOG | [SCREENS: squares in reach](DEVELOPMENT-SCREENS.md#squares-in-reach) |
| `computercontrol.py` | Computer Control kept as the player set it when an effect ends | [SCREENS: the computer's turn](DEVELOPMENT-SCREENS.md#the-computers-turn-and-the-pointer) |
| `moveback.py` | F10 after the last step: the move taken back can be walked again | [SCREENS: F10 takes a whole move back](DEVELOPMENT-SCREENS.md#f10-takes-a-whole-move-back) |
| `unreached.py` | spells cast in a fight that did nothing or left somebody out (Bless and Aid beside an enemy, a cone that ends short of everyone), for the dice log | the module's docstring |
| `wards.py` | attacks a script turns away (the Announcer's ward, Dagolar's mirror, Wake's iron gate and Elder Brain), for the dice log | the module's docstring |
| `usable.py` | showing what can be used: while Alt is held, a ring under every door, container, body, item and person in view, and the nearest ones' names | [SCREENS: showing what can be used](DEVELOPMENT-SCREENS.md#showing-what-can-be-used-alt) |
| `covered.py` | a held thing used on a small item behind somebody (Balkazar's mixing bowl): an empty label over the item that takes the click | [SCREENS: a thing used on what is covered](DEVELOPMENT-SCREENS.md#a-thing-used-on-what-is-covered) |
| `labels.py` | names floating over figures | [SCREENS: names over figures](DEVELOPMENT-SCREENS.md#names-over-figures) |
| `quiver.py` | a party archer's arrows left, over its figure | [CONTENT: an archer's last arrow](DEVELOPMENT-CONTENT.md#an-archers-last-arrow-and-a-dry-quiver) |
| `rings.py` | the red ring under the enemy chosen with Tab, and the gold ones under what can be used | [SCREENS: choosing an enemy](DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings) |
| `combatlog.py` | the combat log's panel in the game | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#the-panel) |
| `smallfont.py` | the panel's small font | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#the-panel) |
| `spellgrid.py` | CHOOSE A SPELL's icons in a centred grid | [SCREENS: CHOOSE A SPELL](DEVELOPMENT-SCREENS.md#choose-a-spells-grid) |
| `scenepointer.py` | the game's own pointer in the scenes | [SCREENS: the pointer](DEVELOPMENT-SCREENS.md#the-pointer-in-scenes-and-where-it-starts) |
| `clicknear.py` | small things on the floor taken by their rings, where the game's finder finds nothing, and the door a held key is used on behind a member | [SCREENS: showing what can be used](DEVELOPMENT-SCREENS.md#showing-what-can-be-used-alt) |
| `scrolling.py` | scrolling the map with the mouse | [SCREENS: scrolling the map](DEVELOPMENT-SCREENS.md#scrolling-the-map) |
| `wheel.py` | the mouse wheel, for the combat log's panel | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#the-panel) |
| `loot.py` | T and Shift+T: looting a body in one go | [SCREENS: looting](DEVELOPMENT-SCREENS.md#looting-a-body-t-and-shiftt) |
| `sell.py` | S: selling plain gear in one go | [SCREENS: selling](DEVELOPMENT-SCREENS.md#selling-plain-gear-s) |
| `seamless.py` | one of the games' stone or parchment pictures made bigger out of its own pieces, with no line where they meet | [SCREENS: the board](DEVELOPMENT-SCREENS.md#the-merchants-calendar-from-the-date) |
| `menuwindow.py` | the bigger game menu: its window, frame and buttons in the copies of RESOURCE.GFF | [SCREENS: the game menu](DEVELOPMENT-SCREENS.md#the-game-menu) |
| `keysscreen.py` | the game menu's Keys page: the keys and what they do | [SCREENS: the game menu](DEVELOPMENT-SCREENS.md#the-keys-page) |
| `calendarboard.py` | the Merchants' Calendar's pages (each month, today marked), drawn from the player's copy of the game, for the paused game and Dark Sun Recompiled's own window | [SCREENS: the Merchants' Calendar](DEVELOPMENT-SCREENS.md#the-merchants-calendar-from-the-date) |
| `calendarscreen.py` | the calendar opened from a click on the combat log's date: its pages and their buttons | [SCREENS: the Merchants' Calendar](DEVELOPMENT-SCREENS.md#the-merchants-calendar-from-the-date) |
| `pagescreen.py` | pages of ours over the paused game (the calendar, the world map, the Journal, the keys): a window over DOSBox, or a packet for Dark Sun Recompiled | [SCREENS: pages over the paused game](DEVELOPMENT-SCREENS.md#pages-over-the-paused-game) |
| `buttonlook.py` | how a button of those pages looks under the pointer and pressed | [SCREENS: pages over the paused game](DEVELOPMENT-SCREENS.md#pages-over-the-paused-game) |
| `worldmap.py` | the world map's places, their areas, and which of them the party has been to (the running file's `RGxx` chunks) | [SCREENS: the world map](DEVELOPMENT-SCREENS.md#the-world-map) |
| `worldmapart.py` | the world map's drawing for a party, from our own pictures in `art/world-map/` | [SCREENS: the world map](DEVELOPMENT-SCREENS.md#the-world-map) |
| `worldmapscreen.py` | the world map's pages: the stone board, its bars and buttons | [SCREENS: the world map](DEVELOPMENT-SCREENS.md#the-world-map) |
| `travel.py` | travel by the world map: the roads, their scripts, what refuses a trip, and the trip itself | [SCREENS: travel by the world map](DEVELOPMENT-SCREENS.md#travel-by-the-world-map) |
| `saidin.py` | which of the game's scripts a line of talk is from, by its words | [SCREENS: dialogue and speakers' names](DEVELOPMENT-SCREENS.md#dialogue-and-speakers-names) |
| `journalscreen.py` | the game menu's Journal: the quests and the talks as a list beside a page, and its buttons | [SCREENS: the game menu's Journal](DEVELOPMENT-SCREENS.md#the-game-menus-journal) |
| `journalboard.py` | the drawing of it: its sheets, tabs, faces and text, in the player's own copy's art | [SCREENS: the game menu's Journal](DEVELOPMENT-SCREENS.md#the-game-menus-journal) |
| `savepages.py` | PAGE 1 to PAGE 4 and QUICK in the save window | [SCREENS: more saves](DEVELOPMENT-SCREENS.md#more-saves) |
| `addlist.py` | the ADD list's window and pictures, with room for the chosen character's card | [SCREENS: the ADD list's card](DEVELOPMENT-SCREENS.md#the-add-lists-card) |
| `quicksave.py` | quick save, quick load and autosave: the QUICK page that fills itself | [SCREENS: quick save](DEVELOPMENT-SCREENS.md#quick-save-quick-load-and-autosave) |
| `viewer.py` | the Loader's window | [INTERNALS: practising without the game](DEVELOPMENT-INTERNALS.md#practising-without-the-game) |
| `partyview.py` | the Characters tab's cards | [LOADER: the Characters tab](LOADER.md#the-characters-tab) |
| `startpanel.py` | the Start here panel over the cards until a game runs | [LOADER: the Characters tab](LOADER.md#the-characters-tab) |
| `spellbook.py` | what each spell really does, read from its record; the dice log names damage kinds with it | [RULES: spells as the manual describes them](DEVELOPMENT-RULES.md#spells-and-psionics-as-the-manual-describes-them) |
| `ledger.py` | the dice log's lines laid out for reading | [DICE-LOG](DICE-LOG.md) |
| `fighttally.py` | a fight's tally as it ends | [DICE-LOG](DICE-LOG.md) |
| `theme.py` | the window's look | `test_theme` |
| `palette.py` | the Loader's colours, sampled from the game's screens | `test_theme` |
| `manualcheck.py` | no manual check: the copy protection's question taken out | [SCREENS: no manual check](DEVELOPMENT-SCREENS.md#no-manual-check) |

## Dark Sun Recompiled: what the Loader writes for it

| Module | What it does | Section |
|---|---|---|
| `widesheet.py` | for the wide view: the selected member's sheet text (`DSS1`) and the item parchment's rows (`DSI4`, and `TXT1` for two things of one name), written to a folder made for each start | [RECOMPILED](RECOMPILED.md) |
| `itempowers.py` | what each item does, as rows of a label and a few words for the item parchment (`PWR1`), read from the item's record as the games read it | [Dark Sun Recompiled: the item box](RECOMPILED.md#the-inventory-and-shops-in-the-wide-view) |
| `creationinfo.py` | the wide creation screen's information panel, read at run time from CHARACTERS.md, PLAYER-GUIDE.md (the psionic disciplines) and KITS.md: change their class lines, "How it plays", kit, race and sphere texts and the multiclass table with this module beside you | [RECOMPILED](RECOMPILED.md) |
| `owncolors.py` | the colours of Shattered Lands for the sequel's party (`OWNCOLOR.DAT`) and windows (`OWNSCRN.DAT`), and colours neither game has (`OURS`; Shattered Lands' file of them is `OWNHOME.DAT`) | [RAVAGER: Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| `shines.py` | the magic items' livelier shine: which items, which way (`SHINES.DAT`, `SHINES2.DAT`) | [Recompiled: the wide view](RECOMPILED.md#the-inventory-and-shops-in-the-wide-view) |
| `paints.py` | talk faces and inventory paintings in more colours than a palette holds (`PAINTS.DAT`, `PAINTS2.DAT`, made from the player's files and `paints.zip`); `python -m dsloader.paints export` or `import` turns them to PNGs and back | [Recompiled: the wide view](RECOMPILED.md#the-inventory-and-shops-in-the-wide-view) |
| `colors.py` | the same for any other picture: figures, spells, icons, windows, scenes, films (`COLORS.DAT`, `COLORS2.DAT`); `python -m dsloader.colors export` or `import` | [Recompiled: the wide view](RECOMPILED.md#the-inventory-and-shops-in-the-wide-view) |
| `sunshade.py` | what lets the shadows follow the clock: `SUNSHADE.DAT` (the sequel's `SUNSHAD2.DAT`) and the hour's record | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |

## Wake of the Ravager: the sequel's side

| Module | What it does | Section |
|---|---|---|
| `ravager.py` | the sequel's `gamepatch.py` and more: `PATCHES` (DSUNLOG2.EXE), the spell and object fixes, the copies of its files, its DOSBox lines | [the playtest guide's Ravager notes](../playtest/RESEARCH-RAVAGER.md); [RAVAGER: the mod in the sequel](RAVAGER.md#the-mod-in-the-sequel) |
| `ravlog.py` | the sequel's dice log, `RavDiceLog`, on DSCLOG2's header | [the playtest guide's Ravager notes](../playtest/RESEARCH-RAVAGER.md) |
| `ravview.py` | Wake of the Ravager's view put back on the party after a load or a move that left it elsewhere | [GAME-BUGS](GAME-BUGS.md#in-wake-of-the-ravager) |
| `ravtransfer.py` | the party's way from a Shattered Lands save into the sequel's roster, as SSI's CHARTRAN.EXE makes it, and each member's share of the party's ceramic pieces | [RAVAGER: taking the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) |
| `carried.py` | Wake of the Ravager: the story, the letters' words and the changed items a party brings from Shattered Lands, and the tests maps ask for them with | [CONTENT: what a party brings](DEVELOPMENT-CONTENT.md#what-a-party-brings-into-the-sequel) |
| `ravitems.py` | the transfer's items the sequel lacks, made as the Loader's own objects | [RAVAGER: taking the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) |
| `ravgear.py` | the mod's new items in the sequel: plain weapons, the Bone Helm, magic weapons for the weapon specs, and the sequel's lost items | [WAKE: the lost items](DEVELOPMENT-WAKE.md#wakes-lost-items-and-the-names-of-its-keys) |
| `shopstock.py` | the sellers' new items in a sequel game saved before the Loader had them | [RAVAGER: the mod's gear](RAVAGER.md#the-mods-gear-in-the-sequel) |
| `ravkitstart.py` | new characters' starting gear fitted to their kits | [KITS: kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager) |
| `ravfirstweapon.py` | a new warrior's +1 weapon of its first weapon-spec pick | [CHARACTERS: weapon specialization in Wake of the Ravager](DEVELOPMENT-CHARACTERS.md#weapon-specialization-in-wake-of-the-ravager) |
| `ravarrows.py` | the Spellarcher's spell arrows in the sequel | [KITS: kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager) |
| `ravspells.py` | the mod's six new wizard spells, Whirlwind and Restore Youth: records, icons and descriptions in RESOURC2.GFF | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `ravpriest.py` | the mod's four 9th- and 10th-level priest spells, the sequel's alone: records, icons and descriptions in RESOURC2.GFF, the storm's stages (DSCLOG2's HIGH PRIEST SPELLS) | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `ravhigh.py` | the mod's nine 8th- and 9th-level wizard spells, the sequel's alone: records, icons and descriptions in RESOURC2.GFF (DSCLOG2's HIGH SPELLS) | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `prismatic.py` | Prismatic Spray's seven rays in the sequel: the table DSCLOG2's PRISMATIC SPRAY casts by, and the dice log's lines | [CONTENT: Prismatic Spray's seven rays](DEVELOPMENT-CONTENT.md#prismatic-sprays-seven-rays) |
| `ravfist.py` | Bigby's Clenched Fist's own figure, original pixels in the sequel's palette | [CONTENT: the sequel's own high spells](DEVELOPMENT-CONTENT.md#the-sequels-own-high-spells) |
| `ravtexts.py` | descriptions for the sequel's own spells (SPIN, the spell + 1, in RESOURC2.GFF): Shattered Lands' mended texts where the rules were ported, and the 8th- to 10th-level spells' own | [CONTENT: the sequel's own high spells](DEVELOPMENT-CONTENT.md#the-sequels-own-high-spells) |
| `ravquests.py` | the sequel's quests, for the Journal tab | [SCREENS: the quests](DEVELOPMENT-SCREENS.md#the-quests) |
| `ravscripts.py` | the sequel's own script bugs, mended in GPLDAT2.GFF, and Helmine's gift of one Net +1 (`helmine_net`) | [GAME-BUGS: the sequel's own bugs](GAME-BUGS.md#the-sequels-own-bugs) |
| `ravobjects.py` | the sequel's own slips in its objects (OBJEX.GFF), mended in OBJEX2.GFF | [GAME-BUGS: the sequel's own bugs](GAME-BUGS.md#the-sequels-own-bugs) |
| `ravmaps.py` | the sequel's area maps that are larger than their frame, made to fit it | [GAME-BUGS: the sequel's own bugs](GAME-BUGS.md#the-sequels-own-bugs) |
| `ravui.py` | Shattered Lands' interface in the sequel: its screens' pictures and icons, from the player's SL copy | [WAKE: the screens and icons](DEVELOPMENT-WAKE.md#shattered-lands-screens-and-icons-in-wake) |
| `ravfigures.py` | the sequel's figures redrawn in Shattered Lands' style (`ravager-figures.zip`) | [WAKE: the figures and furniture](DEVELOPMENT-WAKE.md#wakes-figures-and-furniture-redrawn) |
| `ravdress.py` | the class outfits on the sequel's party | [RAVAGER: Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| `ravportraits.py` | the sequel's talk portraits at Shattered Lands' size, from `ravager-talk-faces.zip`; `python -m dsloader.ravportraits import PICTURES` puts PNGs in | [WAKE: the screens and icons](DEVELOPMENT-WAKE.md#shattered-lands-screens-and-icons-in-wake) |
| `ravshine.py` | the sequel's magic items' shine | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |
| `ravicons.py` | the sequel's item pictures made to match Shattered Lands' (`ravager-item-icons.txt`, its redraws) | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |

## The area editor and the Grey Isles

| Module | What it does | Section |
|---|---|---|
| `editor.py` | the area editor's window (`python -m dsloader.editor [game folder]`, `Area Editor.bat`); Pillow only to edit | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `editormenu.py` | the editor's menu, its bitmaps, lettering and textures from the open game | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areaeditmenus.py` | the editor's menus, the keys that do the same, and the short bar of buttons | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areaeditmaps.py` | the games' maps by name, and the window that picks one by its picture | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areaeditsquares.py` | squares, a box or lanes chosen on a picture of any map, for a box of numbers or a script's line | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areaeditplace.py` | doors and triggers drawn on the map | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areaeditstory.py` | the editor's script pages and their line-by-line editing format | [AREAS: area scripts](DEVELOPMENT-AREAS.md#area-scripts) |
| `areaeditadd.py` | the Add window of a script box: every step by what it does (`STEPS`), with boxes, and the line it makes | [AREAS: area scripts](DEVELOPMENT-AREAS.md#area-scripts) |
| `areaeditready.py` | Ready-made on Placement (`KINDS`): a talk, script, flags and quest from a few boxes | [AREAS: area scripts](DEVELOPMENT-AREAS.md#area-scripts) |
| `areaeditflags.py` | flags and counters made where they are first named, and the ones nothing names yet | [AREAS: area scripts](DEVELOPMENT-AREAS.md#area-scripts) |
| `areaeditstock.py` | the story window's pages on the game's own scripts: Read scripts and Original scenes | [AREAS: linked maps and the clock](DEVELOPMENT-AREAS.md#linked-maps-and-the-clock) |
| `areaeditpages.py` | the story window's pages for a whole map: its sky, neighbours and shared flags, its visits, nightfall and people's hours, and a merchant's talk | [AREAS: linked maps and the clock](DEVELOPMENT-AREAS.md#linked-maps-and-the-clock) |
| `layoutfile.py` | the one format a layout's JSON is saved in; `python -m dsloader.layoutfile FILE...` rewrites files in it | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |
| `areaeditview.py` | the editor's What's here switch: the marks over the game's own maps, and the panel | [AREAS: What's here](DEVELOPMENT-AREAS.md#whats-here) |
| `areaview.py` | what is on one of the game's own maps: its triggers, exits, people, chests and things, and their events | [AREAS: What's here](DEVELOPMENT-AREAS.md#whats-here) |
| `areaexplain.py` | the game's own scripts in plain words, with no Tk | [AREAS: What's here](DEVELOPMENT-AREAS.md#whats-here) |
| `areas.py` | the layouts: the free areas, reading and checking a layout, building the map and its doorway at start-up | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |
| `areastory.py` | compiles a layout's scripts (talks, triggers, loot, flags and counters) to GPL, with no Tk or Pillow at game start | [AREAS: game commands and saves](DEVELOPMENT-AREAS.md#game-commands-and-saves) |
| `areaanswers.py` | a layout's `questions`: new replies added to a stock Shattered Lands menu without moving the stock addresses | [AREAS: linked maps and the clock](DEVELOPMENT-AREAS.md#linked-maps-and-the-clock) |
| `areahooks.py` | a layout's `hooks`, and `questions` that read its flags: additions to stock scripts in either game | [AREAS: linked maps and the clock](DEVELOPMENT-AREAS.md#linked-maps-and-the-clock) |
| `areaweather.py` | a Shattered Lands layout's `sky` (open or roofed) and its `night flag`, read by the clock pass | [AREAS: linked maps and the clock](DEVELOPMENT-AREAS.md#linked-maps-and-the-clock) |
| `areamap.py` | the overhead map's picture (M) for a layout in a free Shattered Lands slot | [AREAS: the overhead map](DEVELOPMENT-AREAS.md#the-overhead-map) |
| `areablank.py` | New map's Start blank: a game map's plain ground from edge to edge, with nothing on it | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areacheck.py` | Check area's advisory checks on a layout | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `areatry.py` | Try the talk: a conversation run as the compiled script would run it, with the story and the party as ticks and numbers | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `areaedittry.py` | its window: the words, five replies and MORE, and what the talk asks about | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `areatalk.py` | Check area's look at a talk's shape: crowded lists, single replies, questions that close the others | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `arealook.py` | a map's empty borders, symmetry, repeated shapes and spread of scenery, held against the games' own maps | [AREAS: does it look like the game?](DEVELOPMENT-AREAS.md#does-it-look-like-the-game) |
| `areaways.py` | the ways round a scene the party should walk into, and gates that open only from inside | [AREAS: Check area](DEVELOPMENT-AREAS.md#check-area-and-dos-limits) |
| `areapiece.py` | a house, ruin or cliff of a stock map copied onto a layout, as references | [AREAS: pieces of the games' own maps](DEVELOPMENT-AREAS.md#pieces-of-the-games-own-maps) |
| `areaeditpiece.py` | the editor's Copy a piece window, and the piece on the pointer | [AREAS: pieces of the games' own maps](DEVELOPMENT-AREAS.md#pieces-of-the-games-own-maps) |
| `areacliffs.py`, `arearecast.py` | the rules the game lays cliffs by, and its rocks in a layout's own colours and grounds | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |
| `areacoast.py`, `areaeditcliff.py` | cliffs drawn on a layout as an outline or a line, and the editor's Cliffs window | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |
| `areawalls.py`, `areadungeon.py`, `arearuins.py`, `areahouses.py` | walls drawn on a layout with the games' own kits: dungeon rooms and passages (area 28's rules), ruined brick walls (area 31's), a town's cut-away houses, floors and streets (area 11's) | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |
| `areaeditsteps.py`, `areaeditrecovery.py` | the editor's Undo and Redo, and its copy of an unsaved map for after a crash | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areaeditwalls.py` | the editor's Walls window | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |
| `areascatter.py`, `areaeditscatter.py` | plants, stones and bones thrown down in clumps, as the games' own maps have them, and the editor's Scatter window | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |
| `areaeditcompare.py` | the editor's Compare window: the open map beside one of the games' own, with figures for each | [AREAS: does it look like the game?](DEVELOPMENT-AREAS.md#does-it-look-like-the-game) |
| `areashadows.py` | static floor shadows and dark tints, stored as choices and made into tiles | [AREAS: floor shadows](DEVELOPMENT-AREAS.md#floor-shadows) |
| `wallshade.py` | the walls' shade in Wake of the Ravager's own areas, read from `dos/wall_shade.inc` for the editor's picture | [AREAS: Wake of the Ravager's own areas](DEVELOPMENT-AREAS.md#wake-of-the-ravagers-own-areas) |
| `terrain.py` | the editor's ground brushes; the result is stored as ordinary tile edits | [AREAS: terrain brushes](DEVELOPMENT-AREAS.md#terrain-brushes) |
| `areatiles.py` | the likest ground pictures put together on a map that shows more than the game's page holds, 240 | [AREAS: the ground pictures' page](DEVELOPMENT-AREAS.md#the-ground-pictures-page) |
| `arearenumber.py` | free area and flag numbers for an older map whose own the mod's maps have taken since | [AREAS: the editor and its files](DEVELOPMENT-AREAS.md#the-editor-and-its-files) |
| `areaset.py` | Check all maps: the shipped and staged layouts built and checked together, with flags and moves between them | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `areatest.py` | Test from here: the plan the editor writes, its script in the copy, the step that runs it, the saves put back | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `arealimits.py` | the area budgets measured on the compiled region | [AREAS: check area and DOS limits](DEVELOPMENT-AREAS.md#check-area-and-dos-limits) |
| `areanumbers.py` | the numbers saves know a map's parts by, kept from start to start (`areas/sl-numbers.json` for the maps that ship: the Grey Isles and Draj) | [AREAS: game commands and saves](DEVELOPMENT-AREAS.md#game-commands-and-saves) |
| `areaitems.py` | an area's named items, their build numbers reserved across starts | [AREAS: named items and placement sheets](DEVELOPMENT-AREAS.md#named-items-and-placement-sheets) |
| `areamade.py`, `areaeditpicker.py` | the mod's own items for a layout, read from the finished objects file, and the editor's item list with pictures | [AREAS: named items and placement sheets](DEVELOPMENT-AREAS.md#named-items-and-placement-sheets) |
| `areanames.py`, `areaeditnames.py` | what the numbers in a sheet, an item and a script stand for, by name, and the editor's lists that show the name and keep the number | [AREAS: named items and placement sheets](DEVELOPMENT-AREAS.md#named-items-and-placement-sheets) |
| `areaeditmedia.py`, `areasounds.py` | the editor's choosers for a talk's face, a script's sound and a map's music: where the game's scripts and spells play each sound, and playing one | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `arealights.py` | the torch or lantern in a placed person's hand: an actor's `light`, kept in the installed maps' marker for `npclights.py` | [AREAS: what goes in a layout](DEVELOPMENT-AREAS.md#what-goes-in-a-layout) |
| `areaquests.py` | a map's own Journal quests, from its layout to `quests.py`'s table, and the maps' names for the Journal's headings | [AREAS: talks and checks](DEVELOPMENT-AREAS.md#talks-and-checks) |
| `areamusic.py` | a map's own song or CD tracks, from its layout to the copies of `RESOURCE.GFF` or `DJ.DAT`, and the songs in words for the editor | [AREAS: the maps' music](DEVELOPMENT-AREAS.md#the-maps-music) |
| `areacasts.py`, `areaeditspells.py` | a placed creature's own spells: which it can have, how the computer picks them, the lists written to the helpers; and the editor's window for them | [AREAS: a creature's own spells](DEVELOPMENT-AREAS.md#a-creatures-own-spells) |
| `areasheet.py` | the editable fields of a placement's own RDFF | [AREAS: named items and placement sheets](DEVELOPMENT-AREAS.md#named-items-and-placement-sheets) |
| `areaeditsheet.py` | the sheet's window: one box for each thing a player knows, the rest under More (`FOLLOWS`) | [AREAS: named items and placement sheets](DEVELOPMENT-AREAS.md#named-items-and-placement-sheets) |
| `areapowers.py` | the NPC casting lists, read from the installed program | [AREAS: NPC spell selection](DEVELOPMENT-AREAS.md#npc-spell-selection) |
| `areaart.py` | art references resolved against the two installations | [AREAS: borrow pictures from the other game](DEVELOPMENT-AREAS.md#borrow-pictures-from-the-other-game) |
| `ssiart.py` | SSI's pictures with no stock placement, and the talk faces the editor offers | [AREAS: unused SSI art](DEVELOPMENT-AREAS.md#unused-ssi-art) |
| `isles.py` | the Grey Isles' figures and their own creature records | [AREAS: Grey Isles creatures](DEVELOPMENT-AREAS.md#grey-isles-creatures) |
| `islesart.py` | the Grey Isles' scenery and tile banks that ship in `art/grey-isles/` | [the tiles' README](art/grey-isles/tiles/README.md) |
| `islesrules.py` | the Grey Isles' creature defaults, AD&D second edition | [AREAS: Grey Isles creatures](DEVELOPMENT-AREAS.md#grey-isles-creatures) |
| `regionmap.py` | a region's ground, walls and objects drawn from the game's files, ported from John Glassmyer's region-tool (the editor's renderer) | [AREAS: what the layout records](DEVELOPMENT-AREAS.md#what-the-layout-records) |

## Docs generation

| Module | What it does | Section |
|---|---|---|
| `manual.py` | the manual's web pages | [Build](DEVELOPMENT.md#build) |
| `patchnotes.py` | the patch notes' web page | [Build](DEVELOPMENT.md#build) |
| `manualsearch.py` | the manual's search: every page's sections and the script that searches them (`manualsearch.js`), written into `manual/search.js` | [Build](DEVELOPMENT.md#build) |
| `pagefonts.py` | the web pages' fonts, inside the pages | [Build](DEVELOPMENT.md#build) |
| `docoutfits.py` | generates the outfit and portrait galleries (not in the release zip) | [Generated pages](DEVELOPMENT.md#generated-pages) |
| `docicons.py` | the items' icons for ITEMS.md | [Generated pages](DEVELOPMENT.md#generated-pages) |
| `doccarried.py` | what each creature in the creatures' table carries | [Generated pages](DEVELOPMENT.md#generated-pages) |
| `doccreatures.py` | the creatures' table, CREATURES.md | [Generated pages](DEVELOPMENT.md#generated-pages) |
