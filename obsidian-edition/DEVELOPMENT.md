# Obsidian Edition: development

The developer's entry point: what the mod is inside, the words these pages use, how to build, test
and release it, every module of the Loader with the section that explains it, and what to do when
adding to it. How each part of the [README](README.md) and the [features page](FEATURES.md) is done
is on the pages under [How each part works](#how-each-part-works).

Technically, Obsidian Edition is two programs and a set of data files around the GOG release of
*Dark Sun: Shattered Lands*, a 16-bit real-mode Borland C++ program (`DSUN.EXE`) run in DOSBox
0.74. **The Loader** (`dsloader/`, Python, tkinter for its window) writes a patched copy of the
game and copies of its data files, starts DOSBox, and then reads and writes the game's memory from
outside, through DOSBox's process. **DSCLOG** (`dos/dsclog.asm`, NASM, built to `DSCLOG.EXE`) is
a small DOS program that stays in upper memory beside the game and answers the interrupts the
patched game calls: it records the dice, draws the in-game additions and makes the rule changes
count. The two talk through DSCLOG's header in the game's memory. The program and data patches go into copies. The Loader also updates roster sound preferences and converts the sequel's roster and saves in place after backing them up.

The engine is chosen in this order (`launch.recompiled_now`, `dosboxx.engine`): a Dark Sun Recompiled
program named for this start (`--recompiled`, as its picker's OBSIDIAN EDITION buttons hand it over);
else the emulator chosen on the Options tab; with none chosen, a Dark Sun Recompiled program
remembered or found beside the mod (unless `--dosbox` set it aside), else DOSBox-X whenever the Loader
finds a usable one (it comes with the Windows release; on Linux and macOS it is the player's own;
`dosboxx.py`), else GOG's DOSBox 0.74 ([which engine starts](README.md#which-engine-starts)). Under DOSBox-X the Loader writes it a configuration of its own and reads
and writes the game's memory through DOSBox-X's memory file, not its process; DSCLOG and the patched
game are the same under both ([the engine](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x)).
Where these pages say "DOSBox" alone they mean 0.74, the engine the mod was built and measured on.
DOSBox-X has been played with both games on Linux and Windows; on macOS it is unit-tested only
([Windows and macOS](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x)).

## Contents

- [Architecture](#architecture)
- [Glossary](#glossary)
- [Requirements](#requirements)
- [The folders](#the-folders)
- [Build](#build)
  - [Generated pages](#generated-pages)
- [Tests](#tests)
- [Making a release](#making-a-release)
- [From a command prompt](#from-a-command-prompt)
- [Module map](#module-map)
- [Contributor checklist](#contributor-checklist)
- [How each part works](#how-each-part-works)
- [Unverified](#unverified)
- [Acknowledgements](#acknowledgements)

## Architecture

The steps are told in full in [How the dice log works](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works).
The diagram is the path through GOG's DOSBox 0.74. Under DOSBox-X the Loader writes its own
configuration and goes through its memory file, not its process ([the
engine](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x)); on Dark Sun Recompiled the
patched game and the helper are built into the program ([its
settings](DEVELOPMENT-INTERNALS.md#dark-sun-recompileds-settings)).
Wake of the Ravager runs the same way with its own pair: DSUNLOG2.EXE (`ravager.PATCHES`) and
DSCLOG2.EXE, the copies `RESOURC2.GFF`, `GPLDAT2.GFF` and `OBJEX2.GFF`, and `ravlog.RavDiceLog` reading
them (`launch --ravager`).

```
 the Loader (dsloader/, Python)
   |  writes, before DOSBox starts (launch.py, gamepatch.py, icons.py, dataitems.py ...):
   |    dos/DSUNLOG.EXE    the game's DSUN.EXE with a few hundred INTs in place of its code (PATCHES)
   |    the Loader's copies of SEGOBJEX.GFF, RESOURCE.GFF, GPLDATA.GFF and some regions' files
   |    the DOSBox config: EMS off, then UMBPLUS.COM, then lh DSCLOG.EXE, then DSUNLOG.EXE, GAMEEND.COM
   v
 DOSBox 0.74 (GOG's)
   |  UMBPLUS.COM     moves upper memory's start down to CA00h
   |  DSCLOG.EXE      loads into upper memory and stays: its 64 KB segment, its tail, its far block (HMA)
   |  DSUNLOG.EXE     the game: each patched place calls DSCLOG (INT 60h-65h, 80h-FFh, sites of INT 98h);
   |                  DSCLOG also hooks INT 21h (the Loader's copies of files), 33h (mouse), 16h (keys)
   |  GAMEEND.COM     after the game: an error kept on screen for the crash report
   v
 DSCLOG's header (found by its signature, HDR_SIG) in the game's memory
   |  DSCLOG -> Loader: the dice ring, the text buffer, requests (pick a pocket, a stats update ...)
   |  Loader -> DSCLOG: answers, the combat log's picture, labels, kit bytes, switches (RULES words)
   v
 the Loader again, every 20-50 ms (dicelog.DiceLog)
      reads: the ring and the game's records (guestmem.GuestMemory over process.py)
      writes: the game's records; any write to the item lists through the item gate (itemgate.py),
              which waits until the game leaves them be and holds DOSBox still while it writes
```

## Glossary

- **The Loader**: the Python program in `dsloader/` (its window, the dice log, the command line);
  "the Dark Sun Obsidian Edition Loader" in full. `dsloader` is its package's name.
- **DSCLOG**: the DOS program in `dos/dsclog.asm`, built to `DSCLOG.EXE`, which stays in memory
  beside the game. Its routines and variables are named in capitals on these pages (`SC_FIND`,
  `FAR_SEG`); in `dos/dsclog.asm` their labels are lower case (`sc_find`, `far_seg`). Its constants
  (`equ`) are in capitals in both.
- **DSCLOG2**: Wake of the Ravager's helper, `dos/dsclog2.asm` built to `DSCLOG2.EXE`, DSCLOG's
  twin for the sequel (its header's signature `DSCLOGR1`; the routines both have the same are shared,
  [the helpers' shared routines](DEVELOPMENT-INTERNALS.md#the-helpers-shared-routines)). It runs
  beside **DSUNLOG2.EXE**, the sequel's `DSUN.EXE` with `ravager.PATCHES`, and the Loader's side of
  the sequel is `ravager.py` and the `rav*.py` modules ([Module map](#module-map)).
- **DSUNLOG.EXE**: the patched game, written by the Loader into `dos/` at each start
  (`gamepatch.py`'s `PATCHES` applied to the player's `DSUN.EXE`).
- **The Loader's copy**: a game data file (`SEGOBJEX.GFF`, `RESOURCE.GFF`, `GPLDATA.GFF`, a
  region's file) as the Loader writes it into `dos/`, with the mod's items, pictures, texts and
  script repairs; DSCLOG's `INT 21h` hook opens it in place of the game's. The game folder's own
  files are never changed. The slow copies (Shattered Lands' `SEGOBJEX.GFF` and `RESOURCE.GFF`, the
  sequel's `RESOURC2.GFF`, `GPLDAT2.GFF` and `OBJEX2.GFF`) are kept from one start to the next while
  nothing they are made from changes: `prepcache.py` keys each by the mod's own files, the game folders'
  data files (size and time; the roster and saves left out), the switches and, for the sequel's objects,
  the party transfer's `RAVITEMS.GFF`, in `dos/PREPCACHE.JSON`.
- **Probe**: a patched place in DSUNLOG.EXE that calls DSCLOG through an interrupt vector of its
  own (`PROBE_X`, `VEC_X`).
- **Site**: a patched place that shares a vector (`INT 98h`, `VEC_CR_SPELLS`) with a site number
  after the `INT`; DSCLOG finds the routine in `site_tab`.
- **The far block**: DSCLOG's big buffers (the dice ring, the text buffer, the panel's picture,
  the shadows' tables), in the HMA above 1 MB: [the far block](DEVELOPMENT-INTERNALS.md#the-far-block).
- **The tail**: the part of `DSCLOG.EXE` after its 64 KB segment, loaded and kept with it, for
  tables only one routine reads: [DSCLOG's segment](DEVELOPMENT-INTERNALS.md#dsclogs-segment).
- **The header**: the fields DSCLOG and the Loader share, at the start of DSCLOG's image:
  [DSCLOG's header](DEVELOPMENT-INTERNALS.md#dsclogs-header).
- **The item gate**: the one way the Loader writes to the game's item lists (`itemgate.py`):
  [the item gate](DEVELOPMENT-INTERNALS.md#the-item-gate).
- **The dice log**: the Loader's account of every roll and what it was for (`dicelog.py`); the
  player's page is [DICE-LOG.md](DICE-LOG.md).
- **A helper**, on these pages, is a helper function; the DOS program is always DSCLOG.

## Requirements

- **Python 3.8 or later, 64-bit** (32-bit Python can't read 64-bit DOSBox's memory), with tkinter
  for the window; no other package to play. `dsloader/find-python.bat` looks for one and offers to
  install it. The workflows test on Windows with Python 3.12, x64.
- **NASM 2.16.01** to rebuild DSCLOG and the other DOS programs: the committed files are built with
  it and the workflows install it (NASM 3 encodes DSCLOG otherwise, so the rebuild checks fail and
  the emulated tests read the wrong symbols). `DSUN_REQUIRE_NASM=1` makes its absence a failure
  rather than a skip.
- **unicorn 2.1.4** (`pip install unicorn==2.1.4`) for the tests that run DSCLOG's code in a CPU
  emulator.
- **The GOG release** of the game (`DSUN.EXE` of 611,408 bytes) to play, and for the tests that
  read its files ([Tests](#tests)). Never from a public link: see the playtest kit's rule.

## The folders

| Folder or file | What it holds |
|---|---|
| `dsloader/` | the Loader: one module for each part ([Module map](#module-map)) |
| `dsloader/find-python.bat` | what every `.bat` calls first: finds a 64-bit Python 3.8+ with tkinter (`PY`, `PYW`) or offers to install it with winget |
| `dsloader/fonts/` | the Latin sets of the web pages' fonts, with their licences (`pagefonts.py`) |
| `dsloader/sound-data/` | the samples of the sounds for hiding and picking pockets (`hide.wav`, `pick.wav`), and `make.py`, which made them (`sounds.py`) |
| `dsloader/pagestyle.css` | the web pages' look, the manual's and the patch notes' |
| `dos/` | DSCLOG (`dsclog.asm`, built to `DSCLOG.EXE`), `umbplus.asm` (`UMBPLUS.COM`), `gameend.asm` (`GAMEEND.COM`), `least_scores.asm` and its table (assembled into a patch); the Loader writes DSUNLOG.EXE and its copies of the game's files here |
| `layouts/` | the game's memory layout (`shattered_lands.json`), for the Loader's window and Memory tools |
| `tests/` | the unit tests, and `make_fake_party.py` for [practising without the game](DEVELOPMENT-INTERNALS.md#practising-without-the-game) (not in the release zip) |
| `docs/` | the screenshots the documentation shows; `docs/items/`, the item icons (`docicons.py`), `docs/creatures/`, the creatures' figures (`doccreatures.py`), and `docs/outfits/`, the class outfits and paintings (`docoutfits.py`) ([Generated pages](#generated-pages)); `docs/class-outfits/`, the outfits' review galleries (not in the release zip) |
| `*.bat` | what players double-click: `Start Obsidian Edition.bat` runs `view`, `Start Game with Dice Log.bat` `launch`, `Play Dark Sun (in-game rolls).bat` `play` (no console), `Play Wake of the Ravager (in-game rolls).bat` `play --ravager`, `Play Wake of the Ravager.bat` `launch --ravager`, `Show Save.bat` `save` on the file dropped on it |
| `README.md`, `LOADER.md`, `PLAYER-GUIDE.md`, `CHARACTERS.md`, `MAGIC.md`, `PLAYING-WITH-THE-MOD.md`, `FEATURES.md`, `OUTFITS.md`, `KITS.md`, `RAVAGER.md`, `WEAPON-SPECS.md`, `ITEMS.md`, `ITEMS-RAVAGER.md`, `PEOPLE.md`, `CREATURES.md`, `GAME-BUGS.md`, `DICE-LOG.md`, `HOW-THE-GAME-WORKS.md` | the player's pages (made into the manual's web pages; `CREATURES.md` by `doccreatures.py`) |
| `DEVELOPMENT*.md` | these pages (not in the release zip) |
| `manual/` | the manual: the player's pages and the patch notes as web pages, made by `manual.py` ([Build](#build)); the Loader's **Help** opens `manual/index.html` |
| `../PATCH-NOTES.md`, `../patch-notes.html`, `../CHANGELOG.md`, `../CHANGELOG-archive.md`, `../release-notes/` | the repository's root: the patch notes and their web page, the record of every pull request (#94 and older in the archive), and each release's notes |
| `../.github/workflows/` | `tests.yml` (the tests on Windows at every push and pull request, and again on Linux with both games' files: [Tests](#tests)), `release.yml` ([Making a release](#making-a-release)), `pages.yml` (the online manual: [Build](#build)) and `test-package.yml` (a pull request's test download: the release's zip with DOSBox-X, as a run artifact) and `branch-cleanup.yml` (deletes merged and stale branches); `../.github/scripts/add_dosbox_x.py` is the step both put DOSBox-X in with |
| `../playtest/` | the in-game test kit: tools that drive the game in DOSBox, saves, logs and [its guide](../playtest/PLAYTESTING.md); outside this folder, so never in the zip |
| `../reports/` | research and reviews, each with a status line; `reports/archive/` for the finished ones |
| `../prototypes/` | the scripts that designed and checked the class outfits and the races' bodies before the Loader drew them ([its README](../prototypes/README.md)); outside this folder, so never in the zip |

## Build

After changing `dos/dsclog.asm`, rebuild DSCLOG with NASM 2.16.01:

```
nasm -f bin -I dos/ -o dos/DSCLOG.EXE dos/dsclog.asm
nasm -f bin -I dos/ -o dos/DSCLOG2.EXE dos/dsclog2.asm
```

Both include `dos/save_bands.inc` (the saving throws' code and tables), hence `-I dos/`. The build fails if DSCLOG outgrows its 64 KB segment or the room it has in upper memory ([Room
and memory](DEVELOPMENT-INTERNALS.md#room-and-memory)). The header's signature (`DSCLOGvf` now:
after Z, lowercase) goes up whenever DSCLOG and the Loader must change together (`HDR_SIG` in
`dsloader/dicelog.py`), so a Loader never talks to an older DSCLOG.

The creation screen's least scores routine is assembled into `gamepatch.py`'s `least_scores` patch
bytes from `dos/least_scores.asm` and its table `dos/least_scores_table.inc` (`test_least_scores`
and `test_audit_builds` check the bytes match). The post-game check that keeps an error on screen
for the crash report, and the program that moves upper memory down before DSCLOG loads, are built
the same way:

```
nasm -f bin -o dos/GAMEEND.COM dos/gameend.asm
nasm -f bin -o dos/UMBPLUS.COM dos/umbplus.asm
```

The web pages are made from Markdown. Edit the Markdown, then run the module:

- **The manual**, `manual/` (`python -m dsloader.manual`): nineteen pages, each from its Markdown, which
  stays the source and reads the same on GitHub. `index.html`, the start page the Loader's
  **Help** button opens, is made from `README.md`; then `loader.html`, `player-guide.html`, `characters.html`, `magic.html`,
  `playing-with-the-mod.html`, `features.html`,
  `outfits.html`, `kits.html`, `ravager.html`, `weapon-specs.html`, `items.html`, `items-ravager.html`, `creatures.html`, `people.html`,
  `game-bugs.html`, `dice-log.html`, `how-the-game-works.html` and `changes.html`
  (`../PATCH-NOTES.md`, read by `patchnotes.py`). `manual.PAGES` lists them (every player's page
  of `obsidian-edition/`, the DEVELOPMENT pages aside: `test_manual` checks). Each page has a bar
  of all nineteen (the spoiler pages marked) and an index
  of its own sections; the pages share `manual/manual.css` (`pagestyle.css` and the fonts). The
  generator rewrites the links, not the Markdown: a link to another of the pages (`KITS.md#x`,
  `README.md`, `../PATCH-NOTES.md` or its GitHub address) goes to its HTML file with the same
  anchor, a picture to `../docs/`, and anything else of the repository (these pages, the
  changelog) to its GitHub address at the release's tag. Headings keep GitHub's anchors (a
  repeated one `-1`, `-2`), so the Markdown's own links land. A page needing Markdown the generator
  doesn't know shows it raw: `tests/test_manual.py` looks for that, and for links that don't land.
- **The patch notes' page**, `../patch-notes.html`, from `../PATCH-NOTES.md`
  (`python -m dsloader.patchnotes`): one page to share, with a button that copies the Markdown,
  attached to the release.

Both carry their fonts (`pagefonts.py`), so they load nothing from the internet and work opened
straight from the unzipped folder.

**The online manual** ([daaki85.github.io/darksun-obsidian-edition](https://daaki85.github.io/darksun-obsidian-edition/))
is the same files, published from the branch `obsidian-edition` by `.github/workflows/pages.yml` on every
push that changes `manual/`, `docs/`, the root's `index.html` or `patch-notes.html`. So a page made again
and pushed is online within minutes, ahead of the release; the zip's copy is the release's.

### Generated pages

Three more are made from the game's own data, so they need its folder (the one holding `DSUN.EXE`):

```
python -m dsloader.docicons GAME_FOLDER [--ravager WOTR_FOLDER]  # docs/items/*.png, the icons in ITEMS.md
python -m dsloader.doccreatures GAME_FOLDER [WOTR_FOLDER]       # CREATURES.md and docs/creatures/*.png
python -m dsloader.docoutfits GAME_FOLDER [WOTR_FOLDER]         # docs/outfits/, OUTFITS.md's pictures (needs Pillow)
```

`docicons` reads the Loader's copy of `SEGOBJEX.GFF` in `dos/` (start the game from the Loader once
first with Wake of the Ravager discoverable, so this copy includes the sequel's weapon pictures) and the game's palette; it says which icons it
couldn't draw (a new item needs its line in `docicons.ICONS`: [New
items](DEVELOPMENT-CONTENT.md#new-items)). For the sequel's, WOTR_FOLDER is a folder holding the Loader's copy
of its objects as `OBJEX.GFF` (`dos/OBJEX2.GFF`) beside the sequel's `RESOURCE.GFF`, not the game's own folder
([why](DEVELOPMENT-CONTENT.md#new-items)). `doccreatures` reads the game's `SEGOBJEX.GFF` and
palette, and takes each creature's size from `sizes.py`, whether it can be tangled from
`cahulaks.why_not`, and where a name more than one kind of creature has is met from
`doccreatures.NOTES` (found from the regions' ETAB and named as the clue book names the regions): run
it again after changing any of them. Give it the sequel's folder too: it writes the whole page, and without
that folder the page loses Wake of the Ravager's tables (its `OBJEX.GFF`, drawn with the mod's redrawn
figures, `ravfigures`; the Tarrasque's fight figure is two map things, so the page shows its front half:
`RAV_FIGHT_DRAWN`). (CREATURES.md itself says nothing of how it is made.) `docoutfits` reads the game's
`SEGOBJEX.GFF`, `RESOURCE.GFF` and palette and draws every outfit and painting with the Loader's own code
(`sprites.Pictures`, `inventoryart`), and with WOTR_FOLDER (the sequel's own folder) the humans' in the sequel's
colours: run it again after changing an outfit or a painting. `tests/test_docoutfits.py` holds OUTFITS.md's counts
and pictures to the rosters in `classoutfits` and `inventory-garments.zip`.

## Tests

From `obsidian-edition/`, all of them, or one module, class or test:

```
python -m unittest discover -s tests
python -m unittest tests.test_kits
python -m unittest tests.test_kits.KitEffectTests
```

With the games' files (the Loader's patched copies are made from them; game folders such as the
ones the playtest kit's `setup_game.sh` and `setup_ravager.sh` install), every variable of the list
below set, as the workflow's `game-files` job has them:

```
G=/path/to/shattered-lands; W=/path/to/wake-of-the-ravager
DSUN_SL=$G DSUN_EXE=$G/DSUN.EXE DSUN_GPLDATA=$G/GPLDATA.GFF DSUN_OBJECTS=$G/SEGOBJEX.GFF \
    DSUN_RESOURCE=$G/RESOURCE.GFF DSUN_WOTR=$W python -m unittest discover -s tests
```

Some tests need more, and are skipped without it (each skip says what it needs, which is the list
to trust when a test file is added):

- **unicorn**: the tests that run DSCLOG's interrupt handlers in a CPU emulator (`test_dsclog`,
  `test_gamepatch`, `test_shadows`, `test_dsclog_drawing`, `test_squares_drawing`, `test_cahulaks`, `test_sizes`,
  `test_held`, `test_least_scores`, `test_manual_spells`, `test_manual_group3`, `test_group4`,
  `test_interrupt_hygiene`, `test_quicksave`'s `QS_KEY` and `SAVE_TICK` among them).
- **NASM**: the rebuild checks (`test_audit_builds`, `test_header_offsets`, `test_least_scores`,
  `test_dsclog_drawing`, `test_squares_drawing`, `test_scroll_interrupts`, `test_interrupt_hygiene`).
- **tkinter**: the window's tests (`test_theme`, `test_partyview`, `test_find`,
  `test_viewer_options` (the Engine section among them), `test_journal`'s and `test_quests`' tab, and `test_compiles`' window part; `test_viewer_settings` also needs a
  display, so run it under `xvfb-run` on a machine without one). Linux's Python often lacks it.
- **The game's files**, named by environment variables: `DSUN_GPLDATA` (its `GPLDATA.GFF`:
  `test_scriptnumbers`, `test_scriptfixes`, `test_pehtuclchest`, `test_champions`,
  `test_audit_flags`, `test_journal` (no script uses the journal's numbers), `test_quests` (the quest table held to
  the scripts), `test_sounds`, which reads the `RESOURCE.GFF` beside it, and `test_reach` and
  `test_stinkpots`, which read the `DSUN.EXE` beside it), `DSUN_OBJECTS` (its `SEGOBJEX.GFF`, with
  `GPLDATA.GFF` beside it: `test_figures`, `test_pehtuclchest`, `test_worldgear`,
  `test_audit_objects`, `test_cahulaks`, `test_sizenames`, `test_icons`, `test_scriptfixes`,
  `test_group4`, which falls back to `/tmp/playtest/inst/SEGOBJEX.GFF`, the playtest kit's game)
  and `DSUN_RESOURCE` (its `RESOURCE.GFF`: `test_kitpages`, `test_spelltexts_fit`,
  `test_spellgrid`, `test_hitchance`'s header fit, `test_hover`'s label fit). And the games' folders:
  `DSUN_WOTR` (Wake of the Ravager's: `test_ravager` and the other `test_rav` files, `test_shopstock`,
  `test_item_weights`, `test_inventoryart` and more) and `DSUN_SL` (Shattered Lands': what the sequel takes
  from it in those tests, `test_slsaves`, and `test_start_files`, which makes both games' copies as a start
  does: run it with both before any change to the Loader goes in); `DSUN_EXE` names the game's
  `DSUN.EXE` for `test_gamepatch`'s scan of the patched program (else the playtest kit's).

The **Obsidian Edition tests** workflow (`.github/workflows/tests.yml`) runs them on Windows, with
unicorn 2.1.4 and NASM 2.16.01, on every push to `obsidian-edition` and every pull request,
whatever it touches (the tests read the playtest kit, the reports and the root's pages too). Its `game-files` job runs them again on Linux with both games'
files, every variable above and `DSUN_SL`, `DSUN_EXE` and `DSUN_WOTR` set: it unpacks the owner's
GOG installers from the private installation-files repository (`.github/scripts/ci_games.sh`),
which it checks out with the `INSTALL_FILES_TOKEN` secret (a fine-grained token that can only read
that repository). The job's green tick means the tests ran, but
for a pull request from a fork, which gets no secret: the job then skips its steps, passing, and its
log says "the tests with the games' files are skipped". A push or a run by hand with no secret
fails, so a secret gone or expired can't leave `obsidian-edition` green with these tests unrun.
Nothing made from a game goes into an artifact.

`python -m unittest discover -s tests` is the command that counts the tests (more than 3,400 with
both games' files). pytest counts more, because it also runs the tests a class inherits from another
file's class and the imported classes that the files' own `load_tests` leave out. A page gives the
first command's count in round figures, so that it needn't change with every test added.

Tests that guard the whole project rather than one module:

| Test | What it checks |
|---|---|
| `test_doclinks` | every relative link and anchor in the Markdown pages goes somewhere; what the release zip leaves out; and each section of the player's pages that a DEVELOPMENT page explains links to its explanation |
| `test_compiles` | every module of the Loader compiles, the window's too |
| `test_flagrange` | the Loader's game flags are in 756-807 and no two share one ([the table](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags)) |
| `test_audit_flags` | every module constant from 756 up, Alagorn's overflow flags and aging's count among them, found by itself: no two share a number, and (with `DSUN_GPLDATA`) the scripts copy uses no flag the modules don't have |
| `test_audit_objects` | each object and picture the Loader adds to its SEGOBJEX copy is made by one module only |
| `test_scriptnumbers` | the Loader's scripts have a number each, their calls land inside them, and each fits the game's script buffer |
| `test_dsclog`'s `test_fits_upper_memory` | what DSCLOG puts in upper memory fits the room DOSBox gives it |
| `test_dsclog_room`, `test_dsclog2_room` | each helper keeps a margin in its segment and in upper memory, and [DEVELOPMENT-INTERNALS' limits](DEVELOPMENT-INTERNALS.md#the-limits) give the committed builds' figures: a helper changed without its page fails, and the message says what to write |
| `test_header_offsets` | every field of DSCLOG's header is at the offset its comment gives, in a fresh build; every `TSR_*` constant of the Loader's is a field's; the spell arrows' table and names are `spellarrows.ARROWS`' and the names' room `names.EXTRA` |
| `test_interrupt_hygiene` | DSCLOG's handlers leave interrupts as their caller had them, INT 33h's handler forgotten when the game removes it, the timer's tick with the direction flag clear, the scenes' arrow off the screen during a latch copy, A20 turned on again |
| `test_version` | the version is the same in `__init__.py`, the patch notes and the front page, and its release notes exist |
| `test_release` | the Release workflow zips and publishes as below, what the zip leaves out (and that nothing shipped imports it), and the patch notes' page's links work |
| `test_manual`, `test_patchnotes` | the web pages are up to date with their Markdown (every player's page of `obsidian-edition/` one of the manual's), and their links work: each of the manual's lands on a file in the zip and an anchor its page has, with no link to a Markdown file and no id twice; Help opens the manual's start page |

The unit tests don't play the game. For anything DSCLOG or a script touches, check it in the game
too: [the playtesting guide](../playtest/PLAYTESTING.md)
has the tools and how to use them.

## Making a release

The **Release** workflow (`.github/workflows/release.yml`) runs the tests on Windows, zips the
`obsidian-edition` folder as `Dark-Sun-Shattered-Lands-Obsidian-Edition-<version>.zip` with `git
archive` (so only what is committed goes in), and publishes the zip and `../patch-notes.html` with
`release-notes/v<version>.md` as its notes (`tests/test_release.py` checks it does). It adds
DOSBox-X's own 64-bit Windows program to the zip's `dosbox-x` folder, with its licence and a
`SOURCE.txt`, and puts DOSBox-X's source archive beside the zip
([DOSBox-X in the release](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x)).

The release zip is the `obsidian-edition` folder as `git archive` makes it, less what
`obsidian-edition/.gitattributes` marks `export-ignore`: the developer pages (`DEVELOPMENT*.md`),
`tests/`, `docs/viewer.png`, `docs/class-outfits/` and the developers' tools `dsloader/questdraft.py`
and `dsloader/docoutfits.py` (no module that ships imports them: `test_release` checks `questdraft`'s), which stay in the repository and are linked from the manual at
the release's tag (and from the Markdown pages at `obsidian-edition`), and git's own `.gitattributes` and
`.gitignore`. It holds the player's pages, the manual (whose `changes.html` is the zip's copy of
the patch notes), the Loader, `dos/`, `layouts/`, `docs/` and the .bat files. The top-level
`patch-notes.html` is not in the zip; it is attached to the release as an asset of its own.

Before it:

1. Set the version in `dsloader/__init__.py` (`__version__`), the patch notes' "Current version"
   and the version in their italic status line ("These notes describe version X, … not yet in a
   release": `test_patchnotes` needs "not yet in a release"), and the front page's "**Obsidian
   Edition ...** is out"; `tests/test_version.py` checks they agree and that the release notes
   exist.
2. Finish `release-notes/v<version>.md` and the CHANGELOG's entry, and rebuild `DSCLOG.EXE` if its
   source changed, and the web pages (`python -m dsloader.manual` and `python -m
   dsloader.patchnotes`) if their Markdown did; `test_manual` and `test_patchnotes` fail until they
   are.
3. Run the tests with both games' files too (CI runs them in the tests workflow's `game-files`
   job alone, and not for a pull request from a fork: the games aren't in the repository), from
   `obsidian-edition/`, with [Tests](#tests)' command that sets every variable, the folders unmodded
   GOG installs (the playtest kit's `setup_game.sh` and `setup_ravager.sh` make them at
   `/tmp/playtest/inst` and `/tmp/playtest/rav`). Then the number claims, the patched copies, the
   script repairs and the sequel's tests run against the real bytes, and only the window's tests may
   be skipped (tkinter).
4. Check in the game anything DSCLOG or a script touches ([the playtesting
   guide](../playtest/PLAYTESTING.md)).
   Retake the docs pictures that the release's changes made out of date: what the outfits and paintings
   change is in the guide's "Pictures for the docs" ([the 2.20.0 round's
   log](../playtest/logs/2026-11-29-release-pictures.md) is an example). Still to retake for the next
   release: `docs/bonescale.png` (the inventory without the lantern square below the waist,
   `lightslot.POSITION`, and the half-giant painting's holes that #733 filled);
   `docs/default-party-gerakis.png` and `docs/dicelog.png`'s Characters cards (the paintings before #733);
   `docs/backstab-see-through.gif` and the fountain fight's pictures (`combat-log.png`, `combat-log-live.gif`,
   `combat-log-expanded.png`, `hit-chance-hover.png`): the old Thief hoods, before #752.
5. Trim the CHANGELOG's unreleased section to its own rule (entries of a few lines: what changed
   and why), keeping every pull request's line; the detail stays in the commits, the DEVELOPMENT
   pages and `reports/`.
6. As the last commit before the merge, rename the CHANGELOG's "## Unreleased (branch
   `obsidian-edition`)" to "## Pull request #N (merged DATE)", with the release pull request's
   number, the day it is merged, and "merged DATE" a link to the pull request, as the other headings
   have it. Start a release's entry with the line "Obsidian
   Edition X", its release notes (`release-notes/vX.md`) linked after it in brackets, and use only
   the section labels New, Changed, Fixed, Docs and Dev. Point the release's link in the list of
   releases at the top of the CHANGELOG to the new heading's anchor (`#pull-request-N-merged-DATE`;
   `test_doclinks` fails otherwise).
7. Merge to `main`, then push the tag `v<version>`, or run the workflow by hand (Actions → Release
   → Run workflow), which makes the tag.

**The changelog's archive.** `CHANGELOG.md` keeps the unreleased work and the newest releases; an older
release's sections go to `CHANGELOG-archive.md` whole, their headings (and so their anchors) unchanged:
2.17.1 and older are there. When moving more, point the release list's links at
`CHANGELOG-archive.md#...`, change the line in each file's first paragraph that says where the split
is, and run `test_doclinks` (it reads both files).

The zip's pages link to what stays outside it (the root's patch notes, CHANGELOG and release
notes, these pages) by their GitHub address.

## From a command prompt

What the `.bat` files do, from a command prompt (`dsloader` is the program's internal name):

```
python -m dsloader launch                        # the game with the dice log, and the Loader's window
python -m dsloader launch --ravager [FOLDER]     # Wake of the Ravager, and the Loader's window
python -m dsloader view                          # the Loader's window only, game not started
python -m dsloader play                          # the game with the in-game additions, no window
python -m dsloader play --ravager [FOLDER]       # Wake of the Ravager so, no window
python -m dsloader dicelog                       # the dice log in the command prompt
python -m dsloader checks                        # the scripts' thief skill and ability checks (spoilers)
python -m dsloader save C:\path\to\SAVE01.SAV   # the party stored in a save
python -m dsloader processes                     # is DOSBox found?
```

After `launch` or `play`, `--window-scale 1` to `4`, `--fullscreen` or `--windowed` choose the
game's window as **Game window** does, for either game (with `--ravager` too), and `--recompiled PROGRAM` runs Dark Sun Recompiled for that start whatever engine is chosen, and
remembers it for later starts with no engine chosen on the Options tab (`--dosbox` sets it aside: [which
engine starts](README.md#which-engine-starts)).
`--game-dir` names the game's folder (for `launch`, `play` and `checks`; remembered by `launch` and
`play`). A folder that isn't the game is refused with a message, never replaced by the remembered one. `dicelog --all` also shows the rolls the log can't label (as **Show unlabelled rolls**), and
`dicelog --raw` records every `rand()` call, not just rolls. If more than one DOSBox is running,
add `--pid <number>` (from `processes`; a DOSBox-X beside a DOSBox 0.74 is told from it by the
Options tab's engine, and `processes` says which is read through its memory file). The memory tools (`find-text`, `dump`, `search`, `next`)
are in [Command-line mapping tools](DEVELOPMENT-INTERNALS.md#command-line-mapping-tools).

## Module map

Every module of `dsloader/` opens with a docstring saying what it does; this is its first line,
and the section that explains it. INTERNALS, RULES, CHARACTERS, KITS, CONTENT, GRAPHICS and SCREENS are
the `DEVELOPMENT-*.md` pages.

**Core: starting the game, DSCLOG's side, memory**

| Module | What it does | Section |
|---|---|---|
| `__init__.py` | the package, its `__version__` | [Making a release](#making-a-release) |
| `__main__.py` | the command line, `python -m dsloader <command>` | [From a command prompt](#from-a-command-prompt) |
| `launch.py` | starts the GOG release in DOSBox with the dice log: the config, the copies, the crash report | [INTERNALS: crash report](DEVELOPMENT-INTERNALS.md#the-crash-report) |
| `widesheet.py` | Dark Sun Recompiled's selected-party sheet text (`DSS1`: four rows, the natural attacks' THAC0, then each row's birthday and birth year, 24 + 40 bytes) and the wide item parchment's rows (`DSI4`: each item with a blurb, a weapon's kind, hands and trait), a private folder for each start | [README: Dark Sun Recompiled](README.md#dark-sun-recompiled) |
| `creationinfo.py` | Dark Sun Recompiled's wide creation screen's information panel, read from CHARACTERS.md, PLAYER-GUIDE.md (the psionic disciplines) and KITS.md at run time (the class lines, "How it plays", kit, race and sphere text and the multiclass table: reword those with this module beside you) | [README: Dark Sun Recompiled](README.md#dark-sun-recompiled) |
| `prepcache.py` | the start's slow copies kept from one start to the next while nothing they are made from changes (both games) | [Glossary: the Loader's copy](#glossary) |
| `midiout.py` | the music device: where DOSBox sends the game's General MIDI music (the picture's lines are `launch.display_lines`) | [SCREENS: picture and music](DEVELOPMENT-SCREENS.md#picture-and-music) |
| `gamepatch.py` | the patched game, DSUNLOG.EXE: `PATCHES` | [INTERNALS: the dice log](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works) |
| `dicelog.py` | the dice log: reads DSCLOG's ring and labels each roll; each pass's steps | [INTERNALS: the dice log](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works) |
| `immunity.py` | why a spell cast at one creature does nothing (the game's immunity tests, asked again of memory at the cast; both games): the module's docstring has each test's address | [SCREENS: spell immunities in the dice log](DEVELOPMENT-SCREENS.md#spell-immunities-in-the-dice-log) |
| `textlog.py` | the dialogue and message boxes DSCLOG copies | [SCREENS: the Dialogue tab](DEVELOPMENT-SCREENS.md#the-dialogue-tab) |
| `speakers.py` | who each dialogue portrait is, both games (`SL_NAMED`, `SL_SHARED`, `RAV_NAMED`, `RAV_SHARED`) | [SCREENS: the Dialogue tab](DEVELOPMENT-SCREENS.md#the-dialogue-tab) |
| `journal.py` | the journal: what was said and done in a game, kept on disk and following the game's saves | [SCREENS: the Journal tab](DEVELOPMENT-SCREENS.md#the-journal-tab) |
| `quests.py` | the game's quests, for the Journal tab: which are open and which are finished in the game being played | [SCREENS: the quests](DEVELOPMENT-SCREENS.md#the-quests) |
| `questdraft.py` | a draft of the quest table, read from the game's scripts: for developers (`python -m dsloader.questdraft`; not in the release zip) | [SCREENS: the quests](DEVELOPMENT-SCREENS.md#the-quests) |
| `guestmem.py` | finds DOSBox's guest memory in its process | [INTERNALS: reading and writing memory](DEVELOPMENT-INTERNALS.md#reading-and-writing-memory) |
| `process.py` | reads, writes and pauses another process's memory (Windows, Linux); `FileMemory`, the same through DOSBox-X's memory file | [INTERNALS: reading and writing memory](DEVELOPMENT-INTERNALS.md#reading-and-writing-memory) |
| `dosboxx.py` | DOSBox-X as the game's engine: its configuration, its memory file, its version | [INTERNALS: the engine](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x) |
| `itemgate.py` | the Loader's item-list writes, only while the game leaves the lists be | [INTERNALS: the item gate](DEVELOPMENT-INTERNALS.md#the-item-gate) |
| `itemwatch.py` | the party's items watched, a report when one goes missing | [INTERNALS: the item watch](DEVELOPMENT-INTERNALS.md#the-item-watch) |
| `heapcheck.py` | the game's far heap and DOS memory, for crash reports and the low-memory warning | [INTERNALS: low memory in play](DEVELOPMENT-INTERNALS.md#low-memory-in-play) |
| `freeze.py` | the freeze report, from DSCLOG's notes of the timer (Dark Sun Recompiled: its status record, and `Watch`'s report by itself when it stops) | [INTERNALS: the freeze report](DEVELOPMENT-INTERNALS.md#the-freeze-report) |
| `unblock.py` | takes Windows' "downloaded from the internet" mark off the Loader's files | [README](README.md#one-time-setup) |
| `namedsaves.py` | the game's saves kept a second time under their names in the game | [SCREENS: more saves](DEVELOPMENT-SCREENS.md#more-saves) |

**Game data: the game's files and records**

| Module | What it does | Section |
|---|---|---|
| `game.py` | where the game keeps things in memory: offsets, tables, `GameData` | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `files.py` | a game's files found by name, whatever their case (`find_file`) | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `gff.py` | reads SSI's GFF files (the game's data and saves) | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `gpl.py` | reads and decodes the game's scripts (GPLDATA.GFF) | [INTERNALS: ability checks](DEVELOPMENT-INTERNALS.md#ability-checks-in-the-scripts-conditions) |
| `savefile.py` | the party stored in a save (`Show Save.bat`) | [INTERNALS: what's known](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `layout.py` | the memory layout files (`layouts/`) | [INTERNALS: mapping memory](DEVELOPMENT-INTERNALS.md#mapping-memory) |
| `values.py` | the value types layouts and searches use (u8 to s32, str) | [INTERNALS: mapping memory](DEVELOPMENT-INTERNALS.md#mapping-memory) |
| `search.py` | the Memory tools' value search | [INTERNALS: command-line mapping tools](DEVELOPMENT-INTERNALS.md#command-line-mapping-tools) |
| `monsters.py` | what the game knows of a monster but never shows (what hurts it) | [SCREENS: the Look box](DEVELOPMENT-SCREENS.md#what-hurts-a-monster-the-look-box) |
| `sizes.py` | AD&D's size for each creature | [RULES: creature size](DEVELOPMENT-RULES.md#creature-size) |
| `tracker.py` | kills, XP and level-ups noted | [DICE-LOG](DICE-LOG.md) |
| `searches.py` | searching junk, hay and wardrobes: the rolls' lines | [INTERNALS: searching](DEVELOPMENT-INTERNALS.md#searching-junk-hay-and-wardrobes) |
| `bowyer.py` | the Bowyer's archery target: each shot's line | [INTERNALS: the Bowyer](DEVELOPMENT-INTERNALS.md#the-bowyers-archery-target) |
| `scriptchecks.py` | the scripts' ability checks made with the random command | [INTERNALS: ability checks](DEVELOPMENT-INTERNALS.md#ability-checks-in-the-scripts-conditions) |
| `itemtables.py` | the game's item types and names, with the Loader's after them, in its copy of GPLDATA.GFF | [INTERNALS: the limits](DEVELOPMENT-INTERNALS.md#the-limits) |

**Rules**

| Module | What it does | Section |
|---|---|---|
| `restrict.py` | class restrictions: what a character's classes may not equip | [RULES: class restrictions](DEVELOPMENT-RULES.md#class-restrictions) |
| `tables.py` | AD&D's class tables: XP, priests' THAC0, spell slots | [RULES: AD&D's class tables](DEVELOPMENT-RULES.md#adds-class-tables) |
| `aging.py` | ages and magical aging | [RULES: ages](DEVELOPMENT-RULES.md#ages-and-magical-aging) |
| `tyrcalendar.py` | the Calendar of Tyr: year names, months, each character's birthday and birth year | [RULES: natural aging](DEVELOPMENT-RULES.md#natural-aging) |
| `greyhair.py` | grey hair on the map figures as they age | [RULES: grey hair](DEVELOPMENT-RULES.md#grey-hair-on-the-map) |
| `cahulaks.py` | the cahulaks' tangle, and who is too big for it | [RULES: cahulaks](DEVELOPMENT-RULES.md#cahulaks) |
| `intlearn.py` | a preserver's INT and the spells it learns | [RULES: preservers' INT](DEVELOPMENT-RULES.md#preservers-int) |
| `specialize.py` | weapon specialization: the kinds and the item types in each | [CHARACTERS: weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization) |
| `weaponchoice.py` | new characters' weapon kinds and starting weapon | [CHARACTERS: weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization) |
| `weaponpages.py` | the weapon window and the creation panel's lettering | [CHARACTERS: weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization) |
| `startgear.py` | new characters' starting gear filled out | [CHARACTERS: fuller starting gear](DEVELOPMENT-CHARACTERS.md#fuller-starting-gear) |
| `defaultparty.py` | the games' own parties made ready for the rules (Shattered Lands' four, and the sequel's: `RAV_PARTY`) | [CHARACTERS: the game's own party](DEVELOPMENT-CHARACTERS.md#the-games-own-party) |
| `rollstore.py` | STORE and RECALL on the creation screen | [CHARACTERS: STORE and RECALL](DEVELOPMENT-CHARACTERS.md#store-and-recall-on-the-creation-screen) |
| `prices.py` | the leader's CHA and shop prices | [CHARACTERS: CHA at shops](DEVELOPMENT-CHARACTERS.md#the-leaders-cha-at-shops) |
| `buyback.py` | magical items sold kept, to buy back | [CHARACTERS: buying back](DEVELOPMENT-CHARACTERS.md#buying-back-magical-items) |
| `stealth.py` | hiding in shadows and moving silently in a fight, by night and day | [CHARACTERS: hiding to backstab](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab) |
| `haysneak.py` | sneaking past Merzol to his hay | [CHARACTERS: hiding to backstab](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab) |
| `locks.py` | a failed lock out of reach until the thief's next level | [CHARACTERS: another try a level later](DEVELOPMENT-CHARACTERS.md#a-lock-or-a-pocket-failed-another-try-a-level-later) |
| `pickpocket.py` | picking pockets, and giving and moving the party's items | [CHARACTERS: picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets) |
| `tools.py` | the thieving tools older Loaders gave, taken back | [CHARACTERS: picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets) |
| `sounds.py` | the mod's sounds for hiding and picking pockets | [CHARACTERS: sounds](DEVELOPMENT-CHARACTERS.md#sounds-for-hiding-and-picking-pockets) |
| `savemend.py` | the party's saving throws worked out again when a game is loaded (both games) | [RULES: AD&D's class tables](DEVELOPMENT-RULES.md#adds-class-tables) |

**Kits**

| Module | What it does | Section |
|---|---|---|
| `kitpages.py` | the creation panel's KIT page, the kit byte and the kits' names | [KITS: choosing one](DEVELOPMENT-KITS.md#choosing-one) |
| `kits.py` | the kits' effects, as DSCLOG makes them | [KITS: where each effect goes](DEVELOPMENT-KITS.md#where-each-effect-goes) |
| `dance.py` | a Battle Dancer's dance, rolled and counted down | [KITS: multiclass kits](DEVELOPMENT-KITS.md#multiclass-kits) |
| `wild.py` | Wild Fighting, a Wild Fury's and Gerakis's | [KITS: multiclass kits](DEVELOPMENT-KITS.md#multiclass-kits) |
| `spellarrows.py` | the Spellarcher's spell arrows and starting gear | [KITS: spell arrows](DEVELOPMENT-KITS.md#spell-arrows) |

**Content: items, people, scripts**

| Module | What it does | Section |
|---|---|---|
| `daynight.py` | the day and the night's rules: undead at night, attacks in the dark (moonlight, starlight), fire priests in the sun | [CHARACTERS: day and night rules](DEVELOPMENT-CHARACTERS.md#day-and-night-rules) |
| `nighttint.py` | day and night on the map: the map's colours for the hour (DSCLOG's `NIGHT_PASS`) | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `lightslot.py` | the inventory's light square and the worn places that light a carrier | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `torchfuel.py` | a torch's minutes left, kept in the item's charges byte | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `lightart.py` | the carried lights' pictures (both games use Shattered Lands' drawings) | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `worldlights.py` | the light of things on the map, by the picture the game is drawing; which combatants stand in a light at night (`lit_things`, for the shot rule `NIGHT_HIT`) | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `npclights.py` | the people who carry a light, by the region's placement number and stock object | [GRAPHICS: day and night, and lights](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights) |
| `dataitems.py` | the new items written into the game's objects (SEGOBJEX) | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `worldgear.py` | new weapons and bracers in merchants' stock and people's packs | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `npcitems.py` | the Loader's items on people in the slave pens | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `arms.py` | two plain weapons made magic | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `ring.py` | the Ring +1 on the arena's prisoner; the item-list helpers the other modules use (`Items`, `unlink`, `free`, a list emptied given back: `release_list`, `mend_empty_lists`) | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items); [INTERNALS: the save and records](DEVELOPMENT-INTERNALS.md#whats-known-of-the-save-and-records) |
| `names.py` | names for the Loader's items past the game's 322 | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `alagorn.py` | Alagorn tells of the Loader's magic items | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `elvenleader.py` | the Elven Leader's gift, the Cloak of Elvenkind | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `garyn.py` | Father Garyn's gift, the Tome of Understanding | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `tome.py` | the Tome of Understanding, +1 WIS | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `haystash.py` | Merzol's hay stash, Hayneedle | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `bonescale.py` | the rest of the bone scale armour, in the chest with its chest piece | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `robes.py` | two magic robes for those who go without armour | [CONTENT: robes](DEVELOPMENT-CONTENT.md#robes) |
| `pehtuclchest.py` | Pehtucl's chest, locked and trapped | [CONTENT: Pehtucl's chest](DEVELOPMENT-CONTENT.md#pehtucls-chest) |
| `kalzith.py` | the pens' defiler (Celgor; Kalzith in the code, the defiler before him) | [CONTENT: The pens' defiler](DEVELOPMENT-CONTENT.md#the-pens-defiler) |
| `kalzithface.py` | the pens' defiler's old face (portrait 101, unused since Celgor's own) | [CONTENT: The pens' defiler](DEVELOPMENT-CONTENT.md#the-pens-defiler) |
| `celgor.py` | Celgor in the arena's opening show (stronger, his win told, his walk to the pens) and in the slave pens | [CONTENT: Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show) |
| `celgorart.py` | Celgor's own map figure (pictures 3150, 3151) and talk portrait (121), Codex's pictures | [CONTENT: Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show) |
| `semyon.py` | Semyon in the slave pens after his fight | [CONTENT: Semyon](DEVELOPMENT-CONTENT.md#semyon) |
| `pensasks.py` | Dinos and the Trustee asked about Celgor and Semyon; the Trustee's script fixes | [CONTENT: Dinos and the Trustee](DEVELOPMENT-CONTENT.md#what-dinos-and-the-trustee-say-about-them) |
| `champions.py` | the champions' bout after Scar | [CONTENT: the champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout) |
| `bodyart.py` | the dead Tohr-kreen champion's picture | [CONTENT: the champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout) |
| `vulture.py` | the cooked vulture, a meal at last | [CONTENT: the cooked vulture](DEVELOPMENT-CONTENT.md#the-cooked-vulture) |
| `defilerscrolls.py` | defilers' scrolls, dropped where they die | [CONTENT: defilers' scrolls](DEVELOPMENT-CONTENT.md#defilers-scrolls) |
| `people.py` | the game's people wearing their gear from the start | [CONTENT: the game's people's gear](DEVELOPMENT-CONTENT.md#the-games-peoples-gear) |
| `scriptfixes.py` | bugs in the game's scripts, mended in the Loader's copy | [CONTENT: script bugs](DEVELOPMENT-CONTENT.md#the-games-script-bugs) |
| `kurzak.py` | Kurzak notices Legcrusher is gone; Legcrusher at the fountain | [CONTENT: script bugs](DEVELOPMENT-CONTENT.md#the-games-script-bugs) |
| `kurzakdoor.py` | Kurzak's door, open but barring the way, opened on the walk map too | [GAME-BUGS](GAME-BUGS.md#scripts-that-stuck-or-ran-twice) (its docstring) |
| `stuckwalk.py` | people whose scripted walk stopped for good set walking again | [GAME-BUGS](GAME-BUGS.md#scripts-that-stuck-or-ran-twice) (its docstring) |
| `psiblast.py` | Psionic Blast's imagined wounds healed as the fight ends | [CONTENT: Psionic Blast](DEVELOPMENT-CONTENT.md#worn-items-the-gladiators-armour-and-psionic-blast) |
| `quiver.py` | a party archer's arrows left, over its figure | [CONTENT: an archer's last arrow](DEVELOPMENT-CONTENT.md#an-archers-last-arrow-and-a-dry-quiver) |
| `manualcheck.py` | no manual check: the copy protection's question taken out | [SCREENS: no manual check](DEVELOPMENT-SCREENS.md#no-manual-check) |
| `spelltexts.py` | the descriptions the game reads from RESOURCE.GFF for what the mod adds | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |

**Graphics and sound**

| Module | What it does | Section |
|---|---|---|
| `icons.py` | inventory and spell icons of the Loader's own; writes its RESOURCE.GFF copy | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `namedicons.py` | inventory pictures drawn pixel by pixel in the source | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |
| `wotrart.py` | Wake of the Ravager's spell icons, from the player's copy | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `sequelicons.py` | Wake of the Ravager's weapon and great axe icons, from the player's copy | [CONTENT: new items](DEVELOPMENT-CONTENT.md#new-items) |
| `whirlart.py` | Whirlwind's picture on the ground | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `sprites.py` | the party's map figures with what each wears | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `spriteparts.py` | where each part of a figure is, frame by frame | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `spritegear.py` | worn gear drawn on the figures | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `spritegrips.py`, `spritegiantgrips.py`, `spritehips.py`, `spritehipcover.py`, `spritebelts.py`, `spritebracers.py`, `spritegreaves.py`, `spritemissiles.py` | where the gear sits on each figure, frame by frame: the hands (the half-giants' apart), the hips and what covers a weapon there, belts, wristbands, leg armour, missile gear | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `classoutfits.py` | the class outfits' layers on the human, dwarf, elf and half-elf map poses | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `dwarfarmordye.py`, `elfarmordye.py`, `elfclericplate.py`, `halfelfgarments.py`, `humanpriestplate.py` | `classoutfits`' pixel data: the dwarf's and the elf's garment details and insignia that keep their own dye under armour, the elf cleric's and the human priest's plate, the garment under each half-elf multiclass drawing | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `humanarmordye.py`, `dwarfarmordye.py`, `elfarmordye.py`, `humanpriestplate.py`, `elfclericplate.py`, `halfelfgarments.py` | the outfits' details kept under dyed armour, two plate panels, and the garment under each half-elf multiclass drawing (the `*_outfit_layers.zip` files beside them are the layers) | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `creationfigure.py` | the creation screen's figure in the outfit of the class chosen | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `inventoryart.py` | every race's inventory painting dressed for the character's classes (`inventory-garments.zip`) | [GRAPHICS: what the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears) |
| `figures.py` | the elves' ears and the half-elves' own figures | [GRAPHICS: elves and half-elves](DEVELOPMENT-GRAPHICS.md#elves-and-half-elves) |
| `halfelf.py` | half-elves' own colours on the map | [GRAPHICS: elves and half-elves](DEVELOPMENT-GRAPHICS.md#elves-and-half-elves) |
| `shadows.py` | shadows under the figures | [GRAPHICS: shadows](DEVELOPMENT-GRAPHICS.md#shadows) |
| `dust.py` | dust raised by walking figures | [GRAPHICS: dust](DEVELOPMENT-GRAPHICS.md#dust) |
| `ghost.py` | see-through figures | [GRAPHICS: see-through figures](DEVELOPMENT-GRAPHICS.md#see-through-figures) |
| `labels.py` | names floating over figures | [SCREENS: names over figures](DEVELOPMENT-SCREENS.md#names-over-figures) |
| `rings.py` | the ring under the enemy chosen with Tab, and the gold ones under what can be used | [SCREENS: choosing an enemy](DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings) |
| `combatlog.py` | the combat log's panel in the game | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#the-panel) |
| `smallfont.py` | the panel's small font | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#the-panel) |
| `art.py` | the game's portraits and font, read from the installed game | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#what-the-game-allows) |
| `spellgrid.py` | CHOOSE A SPELL's icons in a centred grid | [SCREENS: CHOOSE A SPELL](DEVELOPMENT-SCREENS.md#choose-a-spells-grid) |
| `scenepointer.py` | the game's own pointer in the scenes | [SCREENS: the pointer](DEVELOPMENT-SCREENS.md#the-pointer-in-scenes-and-where-it-starts) |
| `sfxvolume.py` | the game menu's SOUND EFFECT VOLUME where both games start it, loud enough under the emulators; Shattered Lands' music volume and its bar's top kept at the game's 100 in the roster | [GAME-BUGS: the sequel's own bugs](GAME-BUGS.md#the-sequels-own-bugs) |

**UI: controls and the Loader's window**

| Module | What it does | Section |
|---|---|---|
| `targeting.py` | Tab and Enter: choosing an enemy and attacking it | [SCREENS: choosing an enemy](DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings) |
| `hitchance.py` | the chance to hit shown before the swing, worked out as the game's attack does | [SCREENS: the chance to hit](DEVELOPMENT-SCREENS.md#the-chance-to-hit-before-the-swing) |
| `hover.py` | the chance to hit floating over the enemy under the game's pointer, on a party member's turn | [SCREENS: under the pointer](DEVELOPMENT-SCREENS.md#under-the-pointer) |
| `squares.py` | squares in reach: in a fight, a mark on each square the party member whose turn it is can still walk to, counted by the game's rules | [SCREENS: squares in reach](DEVELOPMENT-SCREENS.md#squares-in-reach) |
| `keywatch.py` | the keys pressed in the game, read from the BIOS keyboard buffer: R, which shows and hides the squares in reach, at no cost to DSCLOG | [SCREENS: squares in reach](DEVELOPMENT-SCREENS.md#squares-in-reach) |
| `moveback.py` | F10 after the last step: the move taken back can be walked again | [SCREENS: F10 takes a whole move back](DEVELOPMENT-SCREENS.md#f10-takes-a-whole-move-back) |
| `usable.py` | showing what can be used: while Alt is held, a ring under every door, container, body, item and person in view, and the nearest ones' names | [SCREENS: showing what can be used](DEVELOPMENT-SCREENS.md#showing-what-can-be-used-alt) |
| `scrolling.py` | scrolling the map with the mouse | [SCREENS: scrolling the map](DEVELOPMENT-SCREENS.md#scrolling-the-map) |
| `wheel.py` | the mouse wheel, for the combat log's panel | [SCREENS: the combat log](DEVELOPMENT-SCREENS.md#the-panel) |
| `loot.py` | T and Shift+T: looting a body in one go | [SCREENS: looting](DEVELOPMENT-SCREENS.md#looting-a-body-t-and-shiftt) |
| `sell.py` | S: selling plain gear in one go | [SCREENS: selling](DEVELOPMENT-SCREENS.md#selling-plain-gear-s) |
| `savepages.py` | PAGE 1 to PAGE 4 and QUICK in the save window | [SCREENS: more saves](DEVELOPMENT-SCREENS.md#more-saves) |
| `quicksave.py` | quick save, quick load and autosave: the QUICK page that fills itself | [SCREENS: quick save](DEVELOPMENT-SCREENS.md#quick-save-quick-load-and-autosave) |
| `viewer.py` | the Loader's window | [INTERNALS: practising without the game](DEVELOPMENT-INTERNALS.md#practising-without-the-game) |
| `partyview.py` | the Characters tab's cards | [README](LOADER.md#the-characters-tab) |
| `spellbook.py` | the Spells tab: what each spell really does | [RULES: spells as the manual describes them](DEVELOPMENT-RULES.md#spells-and-psionics-as-the-manual-describes-them) |
| `ledger.py` | the dice log's lines laid out for reading | [DICE-LOG](DICE-LOG.md) |
| `fighttally.py` | a fight's tally as it ends | [DICE-LOG](DICE-LOG.md) |
| `theme.py` | the window's look | `test_theme` |
| `palette.py` | the Loader's colours, sampled from the game's screens | `test_theme` |

**Wake of the Ravager: the sequel's side**

| Module | What it does | Section |
|---|---|---|
| `ravager.py` | the sequel's side of the Loader: `PATCHES` (DSUNLOG2.EXE), the spell and object fixes, the copies of its files, its DOSBox lines | [the playtest guide's Ravager notes](../playtest/RESEARCH-RAVAGER.md); [RAVAGER: the mod in the sequel](RAVAGER.md#the-mod-in-the-sequel) |
| `ravlog.py` | the sequel's dice log, `RavDiceLog`, on DSCLOG2's header | [the playtest guide's Ravager notes](../playtest/RESEARCH-RAVAGER.md) |
| `ravtransfer.py` | the party's way from a Shattered Lands save into the sequel's roster, as SSI's CHARTRAN.EXE makes it, and each member's share of the party's ceramic pieces (the Loader's `CERA` chunk; the dice log's `_ceramics_pass` pays it) | [RAVAGER: taking the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) |
| `ravitems.py` | the transfer's items the sequel lacks, made as the Loader's own objects | [RAVAGER: taking the party](RAVAGER.md#taking-the-party-to-wake-of-the-ravager) |
| `ravgear.py` | the mod's new items in the sequel: plain weapons, the Bone Helm, magic weapons for the weapon specs | [RAVAGER: the mod's gear](RAVAGER.md#the-mods-gear-in-the-sequel) |
| `shopstock.py` | the sellers' new items in a sequel game saved before the Loader had them | [RAVAGER: the mod's gear](RAVAGER.md#the-mods-gear-in-the-sequel) |
| `ravkitstart.py` | new characters' starting gear fitted to their kits | [KITS: kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager) |
| `ravfirstweapon.py` | a new warrior's +1 weapon of its first weapon-spec pick | [CHARACTERS: weapon specialization in Wake of the Ravager](DEVELOPMENT-CHARACTERS.md#weapon-specialization-in-wake-of-the-ravager) |
| `ravarrows.py` | the Spellarcher's spell arrows in the sequel | [KITS: kits in Wake of the Ravager](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager) |
| `ravspells.py` | the mod's six new wizard spells, Whirlwind and Restore Youth: records, icons and descriptions in RESOURC2.GFF | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `ravhigh.py` | the mod's nine 8th- and 9th-level wizard spells, the sequel's alone: records, icons and descriptions in RESOURC2.GFF (DSCLOG2's HIGH SPELLS) | [CONTENT: new spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) |
| `ravquests.py` | the sequel's quests, for the Journal tab | [SCREENS: the quests](DEVELOPMENT-SCREENS.md#the-quests) |
| `ravscripts.py` | the sequel's own script bugs, mended in GPLDAT2.GFF, and Helmine's gift of one Net +1 (`helmine_net`) | [GAME-BUGS: the sequel's own bugs](GAME-BUGS.md#the-sequels-own-bugs) |
| `ravobjects.py` | the sequel's own slips in its objects (OBJEX.GFF), mended in OBJEX2.GFF | [GAME-BUGS: the sequel's own bugs](GAME-BUGS.md#the-sequels-own-bugs) |
| `ravui.py` | Shattered Lands' interface in the sequel: its screens' pictures and icons, from the player's SL copy | [RAVAGER: Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| `ravfigures.py` | the sequel's figures redrawn in Shattered Lands' style (`ravager-figures.zip`) | [RAVAGER: Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| `ravdress.py` | the class outfits on the sequel's party | [RAVAGER: Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| `ravportraits.py` | the sequel's talk portraits at Shattered Lands' size: the touched-up 32×32 faces bundled in `ravager-talk-faces.zip` (a picture chunk a PORT, named by its number, as `inventory-garments.zip`'s layers; `python -m dsloader.ravportraits import PICTURES` puts 32×32 indexed PNGs in; a face not in it made smaller at the start) | [RAVAGER: Shattered Lands' look](RAVAGER.md#shattered-lands-look-in-the-sequel) |
| `ravshine.py` | the sequel's magic items' shine | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |
| `ravicons.py` | the sequel's item pictures made to match Shattered Lands' (`ravager-item-icons.txt`, its redraws) | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |
| `ravglow.py` | magic items glowing alike in both games | [GRAPHICS: magic items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures) |

**Docs generation**

| Module | What it does | Section |
|---|---|---|
| `manual.py` | the manual's web pages | [Build](#build) |
| `patchnotes.py` | the patch notes' web page | [Build](#build) |
| `pagefonts.py` | the web pages' fonts, inside the pages | [Build](#build) |
| `aoo.py` | threatened squares and the move's attack count | [Attacks of opportunity](DEVELOPMENT-RULES.md#attacks-of-opportunity) |
| `docoutfits.py` | generates the outfit and portrait galleries (not in the release zip) | [Generated pages](#generated-pages) |
| `docicons.py` | the items' icons for ITEMS.md | [Generated pages](#generated-pages) |
| `doccreatures.py` | the creatures' table, CREATURES.md | [Generated pages](#generated-pages) |

## Contributor checklist

**A probe or a site** (a new place in the game that calls DSCLOG):

1. In `dsloader/gamepatch.py`, a `Patch(name, offset, original, replacement)` in `PATCHES`: the
   DSUN.EXE file offset, the bytes there, and an `INT` the same length (`_interrupt(VEC_X, n)`,
   NOPs after it), or, with every vector taken, a site of the shared one (`_site(X_SITE, n)`: the
   `INT`, the site's number, NOPs). Keep the game's far calls and their relocations where they are.
2. In `dos/dsclog.asm`: a new vector's handler in `ALL_VECTORS` (`vector VEC_X, probe_x`), or a
   site's routine in `site_tab` (`site X_SITE, x_site`, in number order: the build fails
   otherwise), with the number as an `equ` beside the Python constant of the same name. A new
   site takes the next number (`NS_IMAGE + 149` and on); the numbers from `gamepatch.LIGHT_SITE`
   (244) up are the lantern square's, which `RL_SITES` sends past the table, and the build fails if
   the table reaches them. Say in the
   routine's comment what it replaces, at which address, and what it keeps. Code in overlays that
   can move needs its way back in a frame the overlay manager fixes up (`OVR_BACK`). The INT turns
   interrupts off: a handler that ends with `RETF 2` (keeping its flags for the caller) or calls
   the game's code starts with `call if_frame`, which sets them as the caller had them (not `STI`:
   DSCLOG's own drawing calls the game's routines with them off, `DRAW_MASKED`); one that ends
   with `IRET` gets the caller's back anyway. Code that copies with string instructions from the
   timer, the mouse or a site of the game's unknown state clears the direction flag first (`CLD`;
   `PROBE_TICK`, `RECORD` and `STUB` do). A site's code reads `RL_SITE` before anything turns
   interrupts on ([RL_SITES' comment](dos/dsclog.asm)).
3. A test in `tests/test_dsclog.py` that runs it in the emulator (`run_vector` or a site run), a
   rebuild with NASM 2.16.01 within [the limits](DEVELOPMENT-INTERNALS.md#the-limits), then a check
   in the game with the build in place (the playtest kit's `buildcheck.py`).
4. Every rule holds in both games: the sequel's twin is a `Patch` in `ravager.PATCHES` (its offset
   in the sequel's DSUN.EXE, read against Shattered Lands' twin) and a routine in `dos/dsclog2.asm`,
   whose segment `tests/test_dsclog2_room.py` keeps 2 KB short of full ([DSCLOG2's
   segment](DEVELOPMENT-INTERNALS.md#dsclog2s-segment-tail-and-install)). A routine the same in
   both goes in `dos/shared_routines.inc`.
5. A change near one of [the game's bugs left alone](DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone),
   or one that could reach one of them, fixes that bug first: the list says, for each, what a change would
   have to do to reach it.

**A game flag** (state a save keeps): all of 0-807 are in use, so find room first (a flag freed, or
the save's flags made longer, if the game allows it). Then a module constant, a row in [the flags'
table](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags), and `tests/test_flagrange.py`'s `FLAGS`
(or `_ranges`); `test_audit_flags` finds it by itself.

**A header field** (shared by DSCLOG and the Loader): add it at the end of `hdr:` in
`dos/dsclog.asm` with its offset in the comment (the next is `+1904`, after `FIRE_SUNS` at `+1903`), so
the others never move; name it `TSR_*` in the module that reads it (`test_header_offsets` checks both:
the field at the offset its comment says, the constant a field's offset). If both sides must change
together, take the signature up (`sig` in `dsclog.asm` and `HDR_SIG` in `dicelog.py`). See
[DSCLOG's header](DEVELOPMENT-INTERNALS.md#dsclogs-header).

**A page of the manual**: a row in `manual.PAGES` (its HTML name, its Markdown, its name in the
bar, and "spoilers" if it has them), `test_manual`'s count of pages, a link to it from the README,
and `python -m dsloader.manual`. A page that should not ship goes in `.gitattributes` with
`export-ignore` instead (and in `test_doclinks`' list of them).

**A section a player's page explains**: its explanation goes under a `##` heading of the same name
on a DEVELOPMENT page, and the player's section links to it (`test_doclinks` checks).

## How each part works

How each part of the [features page](FEATURES.md) and the [README](README.md) is done, on pages of
its own:

- [Internals](DEVELOPMENT-INTERNALS.md): the dice log and labelling rolls, DSCLOG's header, room and
  memory, the crash, freeze and item-watch reports, the engine (GOG's DOSBox or DOSBox-X), reading
  and writing memory, the records
- [Screens, controls and saves](DEVELOPMENT-SCREENS.md) (its Contents lists each section)
- [The rules](DEVELOPMENT-RULES.md) (its Contents lists each section)
- [Characters, gear and thieving](DEVELOPMENT-CHARACTERS.md): weapon specialization, what is chosen
  at creation, the starting gear, the game's own party, shops, thief skills, hiding and picking
  pockets (its Contents lists each section)
- [The kits](DEVELOPMENT-KITS.md) (the kits, the kit's byte, choosing one, multiclass kits, where
  each effect goes, spell arrows, how they're checked)
- [Spells, items, people and the game's bugs](DEVELOPMENT-CONTENT.md) (its Contents lists each
  section)
- [Graphics](DEVELOPMENT-GRAPHICS.md): item shine and pictures, what the party wears, elves and
  half-elves, shadows, dust, see-through figures, day and night and lights
- **Wake of the Ravager's side** has no page of its own; start here. The Loader's modules are in the
  [module map](#module-map) under "Wake of the Ravager: the sequel's side". The helper's parts and
  room: [DSCLOG2's segment, tail and install](DEVELOPMENT-INTERNALS.md#dsclog2s-segment-tail-and-install).
  The rules that differ: [its kits](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager), [weapon
  specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization-in-wake-of-the-ravager), [its
  weapons](DEVELOPMENT-RULES.md#wake-of-the-ravagers-weapons), [ages](DEVELOPMENT-RULES.md#ages-in-wake-of-the-ravager),
  [item weights](DEVELOPMENT-CHARACTERS.md#item-weights-in-wake-of-the-ravager), [a thief's
  gear](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab) and [the new
  spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest). The pictures: [magic
  items' shine and item pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures). What
  the port found in the program (its addresses, records, screens, the transfer and the audit's checks) is
  in the playtest guide's [Wake of the Ravager recipes](../playtest/RESEARCH-RAVAGER.md) and the three
  pages it lists; what the sequel still lacks is on the player's [gap
  list](RAVAGER.md#not-in-the-sequel-yet).

What was checked in the game, and how, is in the [playtest logs](../playtest/logs);
the pages link the log where one was kept ("Verified: log").

## Unverified

Read from the game's code and held by unit tests, but not yet seen in play (checked against the
playtest logs and HISTORY, 2026-11-17):

- The script repairs past the slave pens taken from OpenDS's darkfix: Darkhold's triggers, the Lava
  Rifts ranger, Linara ([script bugs](DEVELOPMENT-CONTENT.md#the-games-script-bugs)).
- Script 46's "Who are you?" menu: Goodbye returning rather than arresting (from OpenDS's triage).
- Pehtucl's ambush making its five guards one by one, and the fountain's alarm zone taking in the
  passage (the save `fountain-user` loads with the ambush about to fire).
- Kurzak's own lines once Legcrusher is dead and the party is late for a fight (`kurzak.py`; the
  fountain scene itself is verified).
- Pick Pockets' timeout falling while the Loader is already moving the item ([picking
  pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets)): a known race, not seen.
- An item deleted at 67401h (675B4h) when a new class can't use a piece and the pack is full ([the
  item watch](DEVELOPMENT-INTERNALS.md#the-item-watch)).
- A weapon breaking in a fight: the check's rolls are logged, but none has broken in testing.
- The arena's 1000th trip ([the champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout)): as
  its script reads; the 5000th was played with the count set in memory.

## Acknowledgements

The project's credits are in [the root README](../README.md#credits).
What these pages owe to others:

- **[yuan-ti](https://github.com/CalvinRodo/yuan-ti)**, CalvinRodo's new engine for the game (facts
  only, each checked in DSUN.EXE; none of its code is used): most of the [script
  repairs](DEVELOPMENT-CONTENT.md#the-games-script-bugs) (the halfling's greeting, the ranger's
  tracking, the sewer grate, the Rebel Mindhome, region 9's messenger; the pages mark each
  "yuan-ti's"), the thief skill routine's Slowed test, Scare's resist fear, the party's thief skill pick among [the
  game's spells](DEVELOPMENT-CONTENT.md#the-games-spells) and its bugs, Psionic Blast (its issue
  #129), the priest's tending of the party at a rest, and the names of the scripts' requests
  (`REQUEST_NAMES`).
- **[OpenDS](https://github.com/VirInvictus/opends)**: the darkfix script repairs (Darkhold, the
  Lava Rifts ranger, Linara), its triage's rows (script 46, region 9's messenger), and [worn
  items](DEVELOPMENT-CONTENT.md#worn-items-the-gladiators-armour-and-psionic-blast).
- **[Dark Sun Shattered Lands Enhanced](https://github.com/Arkana-Mechanika-Studios/dark-sun-shattered-lands-enhanced)**,
  Arkana-Mechanika-Studios' rewrite of the game (leads only, each read again in DSUN.EXE and in the
  sequel's program; none of its code or text is used): the list it keeps of the original's bugs it
  reproduces on purpose gave the leads for nine of [the game's bugs, fixed](GAME-BUGS.md) (their rows
  say "found by Shattered Lands Enhanced"), and the ones the mod leaves are [the game's bugs left
  alone](DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone). [The
  report](../reports/enhanced-kept-bugs-2026-11-29.md) has every entry of the list and what was done
  with it.
- **The Preserver Engine**, a new engine for the game written from scratch in C# (not yet public; its
  author shared a test build with daaki85, 2026-12-14): the list of the original's quirks it reproduces on
  purpose gave the lead for [dwarves' and halflings' saves](GAME-BUGS.md#saving-throws) (its
  `DwarfSaveBonusByGroup`; read again in both games' code, none of its code used), and it found the shop's
  stack price bug ([OpenDS issue #33](https://github.com/VirInvictus/opends/issues/33)).
- **SSI's note 2712** for Wake of the Ravager (the same engine): [graphics disappearing in a busy
  area](DEVELOPMENT-CONTENT.md#graphics-disappearing-in-a-busy-area).
- **[dsun_music](https://github.com/JohnGlassmyer/dsun_music)**, John Glassmyer's tools for the games' files
  (MIT licence): the play kit's `regionmap.py` is a port of its region-tool (how a region's ground, walls
  and objects are read and drawn, and the sequel's PLAN/PLNR picture forms), its notice in the tool's header.
- **The X11 misc-fixed 5x7 font** (public domain): the combat log panel's lines (`smallfont.py`).
- **DOSBox 0.74's source**, which comes with the game: [where DOSBox's memory
  is](DEVELOPMENT-INTERNALS.md#where-dosboxs-memory-is).
- **Codex**, the coding agent daaki85 runs beside Claude: most of the redrawn art (the class outfits,
  the inventory paintings, the sequel's figures redrawn in Shattered Lands' style and its talk faces,
  the named items', bracers', Chitinward's and lights' icons, the weapon window's crossed swords,
  Celgor's figure and face: [OUTFITS: the pictures](OUTFITS.md#the-pictures-on-this-page)),
  and many of the issues, reviews and tests that found the Loader's and the helpers' bugs (the pages and
  the changelog mark each "Codex's #N").
- **The user**, daaki85: the designs credited "the user's" on these pages (Legcrusher at the
  fountain, the grate's weapon search, looting and selling, the sounds chosen).
