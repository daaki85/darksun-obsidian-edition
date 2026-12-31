# Obsidian Edition: development

Start here to build, test or release Obsidian Edition. The [glossary](#glossary) gives the words
these pages use; [Build](#build), [Tests](#tests) and [Making a release](#making-a-release) the steps;
the [contributor checklist](#contributor-checklist) what to do when adding to the mod. To find the
code behind a part of the [README](README.md) or the [features page](FEATURES.md), follow [How each
part works](#how-each-part-works); if you know the Python module, use the [module map](#module-map).

To make a map for either game, see [Editing an area](DEVELOPMENT-AREAS.md).

**The parts, in the classic case** (Shattered Lands in GOG's DOSBox 0.74). The game is a 16-bit
real-mode Borland C++ program (`DSUN.EXE`). Obsidian Edition is two programs and a set of data files
around it, and the two programs talk through DSCLOG's header in the game's memory:

- **The Loader** (`dsloader/`, Python, tkinter for its window) writes a patched copy of the game and
  copies of its data files, starts DOSBox, and then reads and writes the game's memory from outside,
  through DOSBox's process.
- **DSCLOG** (`dos/dsclog.asm`, NASM, built to `DSCLOG.EXE`) is a small DOS program that stays in
  upper memory beside the game and answers the interrupts the patched game calls: it records the dice,
  draws the in-game additions and makes the rule changes count.

The program and data patches go into copies. The Loader also changes two things in place: the
roster's sound preferences, and, for Wake of the Ravager, the roster and saves, which it converts
after backing them up.

The engine is chosen in this order (`launch.recompiled_now`, `dosboxx.engine`): a Dark Sun Recompiled
program named for this start (`--recompiled`, as its picker's OBSIDIAN EDITION buttons hand it over);
else the emulator chosen on the Options tab; with none chosen, a Dark Sun Recompiled program
remembered or found beside the mod (unless `--dosbox` set it aside), else DOSBox-X whenever the Loader
finds a usable one (it comes with the Windows release; on Linux and macOS it is the player's own;
`dosboxx.py`), else GOG's DOSBox 0.74 ([which engine starts](ENGINES.md#which-engine-starts)). Under DOSBox-X the Loader writes it a configuration of its own and reads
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
  the party transfer's `RAVITEMS.GFF`, in `dos/PREPCACHE.JSON`. A copy made without a game file that couldn't be
  read (`files.unread`) isn't kept, and the player is told.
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
  for the window; no other package to play. On Debian and Ubuntu tkinter is `python3-tk`, and the commands
  below are `python3`, not `python`. `dsloader/find-python.bat` looks for one and offers to
  install it. The workflows test on Windows with Python 3.12, x64.
- **NASM 2.16.01** to rebuild DSCLOG and the other DOS programs: the committed files are built with
  it and the workflows install it (NASM 3 encodes DSCLOG otherwise, so the rebuild checks fail and
  the emulated tests read the wrong symbols). `DSUN_REQUIRE_NASM=1` makes its absence a failure
  rather than a skip. The sources must also assemble, to the same bytes, with NASM 2.15.05, which Dark Sun
  Recompiled's Linux download carries: no `%strlen()` and the like (2.16's), only the directives. The `older-nasm`
  job checks it.
- **unicorn 2.1.4** (`pip install unicorn==2.1.4`) for the tests that run DSCLOG's code in a CPU
  emulator.
- **Pillow and numpy** (`pip install pillow numpy`) for the area editor (Pillow alone, with its `ImageTk`: on Debian
  and Ubuntu `python3-pil.imagetk`), `docoutfits` and the tests that draw pictures or whole regions.
- **The GOG release** of the game (`DSUN.EXE` of 611,408 bytes) to play, and for the tests that
  read its files ([Tests](#tests)). Never from a public link: see the playtest kit's rule.

## The folders

| Folder or file | What it holds |
|---|---|
| `dsloader/` | the Loader: one module for each part ([Module map](DEVELOPMENT-MODULES.md)) |
| `dsloader/find-python.bat` | what every `.bat` calls first: finds a 64-bit Python 3.8+ with tkinter (`PY`, `PYW`) or offers to install it with winget |
| `dsloader/fonts/` | the Latin sets of the web pages' fonts, with their licences (`pagefonts.py`) |
| `dsloader/sound-data/` | the samples of the sounds for hiding and picking pockets (`hide.wav`, `pick.wav`), and `make.py`, which made them (`sounds.py`) |
| `dsloader/pagestyle.css` | the web pages' look, the manual's and the patch notes' |
| `dos/` | DSCLOG (`dsclog.asm`, built to `DSCLOG.EXE`), DSCLOG2 (`dsclog2.asm`, `DSCLOG2.EXE`), the `.inc` files they include (`shared_routines.inc` the routines both have), `umbplus.asm` (`UMBPLUS.COM`), `gameend.asm` (`GAMEEND.COM`), `least_scores.asm`, the sequel's `rav_least_scores.asm` and their table (assembled into a patch of each game); the Loader writes DSUNLOG.EXE and its copies of the game's files here |
| `art/` | pictures that ship with the mod, made for it: `art/celgor/` (`celgorart.py`), `art/item-icons/` (`itemart.py`), `art/world-map/` (`worldmapart.py`) and `art/grey-isles/`, the area editor's Grey Isles figures, tiles, scenery and worn layers (`isles.py`, `islesart.py`; [its README](art/grey-isles/README.md)) |
| `grey-isles/`, `areas/` | the Grey Isles' writing style guide and a place to stage a map until it is ready (not in the release zip), and the layouts the Loader builds (`areas/sl/`, `areas/wotr/`): the Grey Isles' twelve and the City of Draj's nine in `areas/sl/`, which ship ([The Grey Isles](DEVELOPMENT-AREAS.md#the-grey-isles), [The City of Draj](DEVELOPMENT-AREAS.md#the-city-of-draj)) |
| `layouts/` | the game's memory layout (`shattered_lands.json`), for the Loader's window and Memory tools |
| `tests/` | the unit tests, and `make_fake_party.py` for [practising without the game](DEVELOPMENT-INTERNALS.md#practising-without-the-game) (not in the release zip) |
| `docs/` | the screenshots the documentation shows; `docs/items/`, the item icons (`docicons.py`), `docs/creatures/`, the creatures' figures (`doccreatures.py`), and `docs/outfits/`, the class outfits and paintings (`docoutfits.py`) ([Generated pages](#generated-pages)); `docs/class-outfits/`, the outfits' review galleries (not in the release zip) |
| `*.bat` | what players double-click: `Start Obsidian Edition.bat` runs `view`, `Play Shattered Lands (no Loader window).bat` `play` (no console), `Play Wake of the Ravager (no Loader window).bat` `play --ravager`, `Show Save.bat` `save` on the file dropped on it, `Area Editor.bat` the [area editor](DEVELOPMENT-AREAS.md) (`python -m dsloader.editor`; it installs Pillow first if missing) |
| `README.md`, `FIRST-EVENING.md`, `ENGINES.md`, `RECOMPILED.md`, `LOADER.md`, `PLAYER-GUIDE.md`, `CHARACTERS.md`, `MAGIC.md`, `PLAYING-WITH-THE-MOD.md`, `FEATURES.md`, `OUTFITS.md`, `KITS.md`, `RAVAGER.md`, `WEAPON-SPECS.md`, `ITEMS.md`, `ITEMS-RAVAGER.md`, `PEOPLE.md`, `CREATURES.md`, `DICE-LOG.md` | the player's pages (made into the manual's web pages; `CREATURES.md` by `doccreatures.py`) |
| `DEVELOPMENT*.md` | these pages (not in the release zip) |
| `AREA-EDITOR.md`, `GAME-BUGS.md`, `HOW-THE-GAME-WORKS.md` | references for map makers and developers outside the manual |
| `manual/` | the manual: the player's pages as web pages, made by `manual.py` ([Build](#build)); the Loader's **Help** opens it (`manual.HELP`) |
| `../PATCH-NOTES.md`, `../patch-notes.html`, `../CHANGELOG.md`, `../CHANGELOG-archive.md`, `../release-notes/` | the repository's root: the patch notes and their web page, the record of every pull request (#94 and older in the archive), and each release's notes |
| `../.github/workflows/` | `tests.yml` (the tests on Windows at every push and pull request, and again on Linux with both games' files: [Tests](#tests)), `release.yml` ([Making a release](#making-a-release)), `pages.yml` (the online manual: [Build](#build)) and `test-package.yml` (a pull request's test download: the release's zip with DOSBox-X, as a run artifact) and `branch-cleanup.yml` (deletes merged and stale branches); `../.github/scripts/add_dosbox_x.py` is the step both put DOSBox-X in with |
| `../playtest/` | the in-game test kit: tools that drive the game in DOSBox, saves, logs and [its guide](../playtest/PLAYTESTING.md); outside this folder, so never in the zip |
| `../reports/` | research and reviews, each with a status line; `reports/archive/` for the finished ones |
| `../prototypes/` | the scripts that designed and checked the class outfits and the races' bodies before the Loader drew them ([its README](../prototypes/README.md)); outside this folder, so never in the zip |

## Build

Every command on this page runs from `obsidian-edition/`.

After changing `dos/dsclog.asm`, `dos/dsclog2.asm` or a `.inc` file they include, rebuild both with NASM 2.16.01:

```
nasm -f bin -I dos/ -o dos/DSCLOG.EXE dos/dsclog.asm
nasm -f bin -I dos/ -o dos/DSCLOG2.EXE dos/dsclog2.asm
```

Both include files of `dos/` (`save_bands.inc`, the saving throws' code and tables; `shared_routines.inc`), hence
`-I dos/`. A build with no change gives the committed files byte for byte. The build fails if DSCLOG outgrows its 64 KB segment or the room it has in upper memory ([Room
and memory](DEVELOPMENT-INTERNALS.md#room-and-memory)). The header's signature (`DSCLOGvf` now:
after Z, lowercase) goes up whenever DSCLOG and the Loader must change together (`HDR_SIG` in
`dsloader/dicelog.py`), so a Loader never talks to an older DSCLOG.

The creation screen's least scores routine is assembled into `gamepatch.py`'s `least_scores` patch
bytes from `dos/least_scores.asm` and its table `dos/least_scores_table.inc` (`test_least_scores`
and `test_audit_builds` check the bytes match); Wake of the Ravager's is `dos/rav_least_scores.asm`, in
`ravager.PATCHES`. After a change, assemble it from `dos/` (`nasm -f bin -o OUT least_scores.asm`) and copy the bytes
into the patch. The post-game check that keeps an error on screen
for the crash report, and the program that moves upper memory down before DSCLOG loads, are built
the same way:

```
nasm -f bin -o dos/GAMEEND.COM dos/gameend.asm
nasm -f bin -o dos/UMBPLUS.COM dos/umbplus.asm
```

`dos/ns_cmp_table.inc` is generated: the new spells' compares in Wake of the Ravager's program, read from the patched
`DSUN.EXE`. After a change to `ravspells.py`'s sites or a patch near one, make it again (`test_ravspells` fails until
then), rebuild DSCLOG2 and delete `x.exe`:

```
python -c "from dsloader import ravager, ravspells; ravager.write_patched('WOTR_FOLDER', 'x.exe'); open('dos/ns_cmp_table.inc', 'w').write(ravspells.cmp_table_asm(open('x.exe', 'rb').read()))"
```

The web pages are made from Markdown. Edit the Markdown, then run the module:

- **The manual**, `manual/` (`python -m dsloader.manual`): nineteen pages from the Markdown files in
  `manual.PAGES`. The Loader's **Help** opens the section on the part of its window you are in
  (`manual.HELP`, `viewer._where`), through a small page, `help-PART.html`, because Windows opens a file's address without its `#part`. Elsewhere it opens
  `index.html`, made from `README.md`. The editor's
  **F1** opens the local area editor guide. The release notes page stays separate from the manual. Each page has a bar
  of all of them (the spoiler pages marked), the search box (`manualsearch.py` writes every section's
  text and the script that searches it, `manualsearch.js`, into `manual/search.js`) and an index
  of its own sections. The bar stays at the window's top as the page scrolls, one row at every width (the menus'
  short names on a narrow screen are `manual.SHORT`), and the script measures it so a heading a link goes to stops under it; the pages share `manual/manual.css` (`pagestyle.css` and the fonts). The
  generator rewrites the links, not the Markdown: a link to another of the pages (`KITS.md#x`,
  `README.md` or its GitHub address) goes to its HTML file with the same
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

The manual build also writes `area-editor.html` beside `AREA-EDITOR.md`. F1 opens this local copy outside the player manual.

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
`cahulaks.why_not`, what it carries from the copies a start with every switch at its default makes
(`doccarried`, which makes both games' in a folder of its own), and where a name more than one kind of creature has is met from
`doccreatures.NOTES` (found from the regions' ETAB and named as the clue book names the regions): run
it again after changing any of them, or anybody's pack (`tests/test_doccarried.py` holds the page to the games' files).
The Grey Isles' and Draj's tables come from the layouts in `areas/sl` and the objects a start builds from them
(`doccarried.Carried.places`): run it again after changing anyone in a layout, their loot, stock or what their talk
gives. A person placed twice, with a pack in one place alone, needs a line in `doccarried.WITHOUT`. Give it the sequel's folder too: it writes the whole page, and without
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

`python ../.github/scripts/run_tests.py`, with the same variables, runs the same tests faster: each file in a
process of its own, one a core, each on a screen for itself where Xvfb is installed. Read its last line: without the games' files over a thousand tests are skipped,
and the run still passes.

Some tests need more, and are skipped without it (each skip says what it needs, which is the list
to trust when a test file is added):

- **unicorn**: the tests that run DSCLOG's interrupt handlers in a CPU emulator (`test_dsclog`,
  `test_gamepatch`, `test_shadows`, `test_dsclog_drawing`, `test_squares_drawing`, `test_cahulaks`, `test_sizes`,
  `test_held`, `test_least_scores`, `test_manual_spells`, `test_manual_group3`, `test_group4`,
  `test_interrupt_hygiene`, `test_quicksave`'s `QS_KEY` and `SAVE_TICK` among them).
- **NASM**: the rebuild checks (`test_audit_builds`, `test_header_offsets`, `test_least_scores`,
  `test_dsclog_drawing`, `test_squares_drawing`, `test_scroll_interrupts`, `test_interrupt_hygiene`).
- **tkinter**: the window's tests (`test_theme`, `test_partyview`, `test_find`,
  `test_viewer_options` (What runs the game among them), `test_journal`'s and `test_quests`' tab, and `test_compiles`' window part; `test_viewer_settings` also needs a
  display, so run it under `xvfb-run` on a machine without one). Linux's Python often lacks it.
- **Pillow** (`test_celgor_figure`, `test_ravportraits`, `test_codex_967`; with its `ImageTk`, `test_areaeditpages`,
  `test_areahours` and `test_areaways`) and **numpy** with it (`test_regionmap`). `test_party_zoom_reset` and the tests
  that import the area editor (`test_areaeditpages`, `test_areatalk`, most of `test_draj_*` and some twenty more) end in
  an import error, not a skip, on a Python without tkinter.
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
whatever it touches (the tests read the playtest kit, the reports and the root's pages too). Where the secret below is set, the same
job also opens `Area Editor.bat` on Windows and builds an area in each game (`.github/scripts/windows_editor.py`). Its `game-files-part` jobs run them again on Linux, shared between three machines, with both games'
files, every variable above and `DSUN_SL`, `DSUN_EXE` and `DSUN_WOTR` set: it unpacks the owner's
GOG installers from the private installation-files repository (`.github/scripts/ci_games.sh`),
which it checks out with the `INSTALL_FILES_TOKEN` secret (a fine-grained token that can only read
that repository). The job's green tick means the tests ran, but
for a pull request from a fork, which gets no secret: the job then skips its steps, passing, and its
log says "the tests with the games' files are skipped". A push or a run by hand with no secret
fails, so a secret gone or expired can't leave `obsidian-edition` green with these tests unrun.
The `game-files` job adds the three up: it fails when a test file ran in none of them, or when more than two
tests were skipped. `.github/scripts/test-times.txt` keeps the three about as long as each other.
Nothing made from a game goes into an artifact.

`python -m unittest discover -s tests` is the command that counts the tests (more than 5,000). pytest counts more, because it also runs the tests a class inherits from another
file's class and the imported classes that the files' own `load_tests` leave out. A page gives the
first command's count in round figures, so that it needn't change with every test added.

Tests that guard the whole project rather than one module:

| Test | What it checks |
|---|---|
| `test_doclinks` | every relative link and anchor in the Markdown pages goes somewhere; what the release zip leaves out; and developer links, including the [feature notes](#feature-notes), reach their explanations; every module of `dsloader/` has a row in the [module map](DEVELOPMENT-MODULES.md) |
| `test_compiles` | every module of the Loader compiles, the window's too |
| `test_flagrange` | the Loader's game flags are in 756-807 and no two share one ([the table](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags)) |
| `test_audit_flags` | every module constant from 756 up, Alagorn's overflow flags and aging's count among them, found by itself: no two share a number, and (with `DSUN_GPLDATA`) the scripts copy uses no flag the modules don't have |
| `test_audit_objects` | each object and picture the Loader adds to its SEGOBJEX copy is made by one module only |
| `test_scriptnumbers` | the Loader's scripts have a number each, their calls land inside them, and each fits the game's script buffer |
| `test_dsclog`'s `test_fits_upper_memory` | what DSCLOG puts in upper memory fits the room DOSBox gives it |
| `test_dsclog_room`, `test_dsclog2_room` | each helper keeps a margin in its segment and in upper memory, and [DEVELOPMENT-INTERNALS' limits](DEVELOPMENT-INTERNALS.md#the-limits) give the committed builds' figures: a helper changed without its page fails, and the message says what to write |
| `test_header_offsets` | every field of DSCLOG's header is at the offset its comment gives, in a fresh build; every `TSR_*` constant of the Loader's is a field's; the spell arrows' table and names are `spellarrows.ARROWS`' and the names' room `names.EXTRA` |
| `test_interrupt_hygiene` | DSCLOG's handlers leave interrupts as their caller had them, INT 33h's handler forgotten when the game removes it, the timer's tick with the direction flag clear, the scenes' arrow off the screen during a latch copy, A20 turned on again |
| `test_version` | the version is the same in `__init__.py`, the patch notes and the front page, and its release notes exist and link to none of their own headings |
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
`obsidian-edition/.gitattributes` marks `export-ignore`. Left out are the developer pages (`DEVELOPMENT*.md`),
`tests/`, `docs/viewer.png`, `docs/class-outfits/` and the developers' tools `dsloader/questdraft.py`
and `dsloader/docoutfits.py` (no module that ships imports them: `test_release` checks `questdraft`'s).
These stay in the repository and are linked from the manual at the release's tag (and from the
Markdown pages at `obsidian-edition`). Also left out are git's own `.gitattributes` and `.gitignore`,
`grey-isles/` (the writing style guide and any staged map), and the notes and trial script beside the layouts
(`areas/sl/README.md`, `areas/sl/DRAJ.md`, `areas/sl/trial.py`). It holds the Isles' twelve layouts and Draj's nine in `areas/sl/`, the player's pages, the manual, the Loader, `dos/`,
`layouts/`, `docs/`, `art/` and the .bat files. The top-level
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
   are. Don't link the notes to their own headings (`#...`): GitHub's release page has no anchors to
   jump to, so 3.0.0's two such links went nowhere.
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
   log](../playtest/logs/2026-11-29-release-pictures.md) is an example).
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
7. Merge to `main`, then push the tag `v<version>`, or run the workflow by hand on `main` (Actions → Release
   → Run workflow; on another branch it does nothing), which makes the tag.

**The changelog's archive.** `CHANGELOG.md` keeps the unreleased work and the newest releases. An older
release's sections go to `CHANGELOG-archive.md` whole, their headings (and so their anchors) unchanged:
2.20.0 and older are there. When moving more, point the release list's links at
`CHANGELOG-archive.md#...` and change the line in each file's first paragraph that says where the split
is. Then run `test_doclinks` (it reads both files).

The zip's pages link to what stays outside it (the root's patch notes, CHANGELOG and release
notes, these pages) by their GitHub address.

## From a command prompt

What the `.bat` files do, from a command prompt in `obsidian-edition/` (`dsloader` is the program's internal name):

```
python -m dsloader launch                        # the game with the dice log, and the Loader's window
python -m dsloader launch --ravager [FOLDER]     # Wake of the Ravager, and the Loader's window
python -m dsloader view                          # the Loader's window only, game not started
python -m dsloader play                          # the game with the in-game additions, no window
python -m dsloader play --ravager [FOLDER]       # Wake of the Ravager so, no window
python -m dsloader dicelog                       # the dice log in the command prompt
python -m dsloader checks                        # the scripts' thief skill and ability checks (spoilers)
python -m dsloader save C:\path\to\SAVE01.SAV   # the party stored in a save
python -m dsloader transfer                      # Take the party to Wake of the Ravager..., no Loader window
python -m dsloader processes                     # is DOSBox found?
```

After `launch` or `play`, `--window-scale 1` to `4`, `--fullscreen` or `--windowed` choose the
game's window as **Game window** does, for either game (with `--ravager` too), and `--recompiled PROGRAM` runs Dark Sun Recompiled for that start whatever engine is chosen, and
remembers it for later starts with no engine chosen on the Options tab (`--dosbox` sets it aside: [which
engine starts](ENGINES.md#which-engine-starts)).
`--game-dir` names the game's folder (for `launch`, `play` and `checks`; remembered by `launch` and
`play`). A folder that isn't the game is refused with a message, never replaced by the remembered one. `dicelog --all` also shows the rolls the log can't label (as **Show unlabelled rolls**), and
`dicelog --raw` records every `rand()` call, not just rolls. If more than one DOSBox is running,
add `--pid <number>` (from `processes`; a DOSBox-X beside a DOSBox 0.74 is told from it by the
Options tab's engine, and `processes` says which is read through its memory file). The memory tools (`find-text`, `dump`, `search`, `next`)
are in [Command-line mapping tools](DEVELOPMENT-INTERNALS.md#command-line-mapping-tools).

## Module map

The Loader is the `dsloader/` package. Its modules fall into ten groups, each with a table of its own in
[the module map](DEVELOPMENT-MODULES.md): each module's first docstring line and the section that explains it.

- Core: starting the game, DSCLOG's side, memory
- Game data: the game's files and records
- Rules
- Kits
- Content: items, people, scripts
- Graphics and sound
- UI: controls and the Loader's window
- Wake of the Ravager: the sequel's side
- The area editor and the Grey Isles
- Docs generation

Every module opens with a docstring saying what it does. A new module gets a row there, in its group.

## Contributor checklist

**A probe or a site** (a new place in the game that calls DSCLOG):

1. In `dsloader/gamepatch.py`, a `Patch(name, offset, original, replacement)` in `PATCHES`: the
   DSUN.EXE file offset, the bytes there, and an `INT` the same length (`_interrupt(VEC_X, n)`,
   NOPs after it), or, as every new one since the vectors ran out, a site of the shared one (`_site(X_SITE, n)`: the
   `INT`, the site's number, NOPs). Keep the game's far calls and their relocations where they are:
   `gamepatch.patched` refuses a patch over a word DOS relocates or one the overlay manager fixes up.
2. In `dos/dsclog.asm`: a new vector's handler in `ALL_VECTORS` (`vector VEC_X, probe_x`), or a
   site's routine in `site_tab` (`site X_SITE, x_site`, in number order: the build fails
   otherwise), with the number as an `equ` beside the Python constant of the same name. A new
   site takes the next number (`NS_IMAGE + 160` and on). The numbers from `gamepatch.LIGHT_SITE`
   (244) up are the lantern square's, which `RL_SITES` sends past the table; the build fails if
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
`dos/dsclog.asm` with its offset in the comment (the next is `+1906`, after `CASTS_OFF` at `+1904`), so
the others never move; name it `TSR_*` in the module that reads it (`test_header_offsets` checks both:
the field at the offset its comment says, the constant a field's offset). If both sides must change
together, take the signature up (`sig` in `dsclog.asm` and `HDR_SIG` in `dicelog.py`). See
[DSCLOG's header](DEVELOPMENT-INTERNALS.md#dsclogs-header).

### Documentation rules

1. Give each fact one home. Link to it from other pages.
2. Give each new feature one line in the list of changes. Change a manual page only if the player
   must do something differently or make a different choice.
3. Set a word guideline for each section after you rewrite it. The report shows which sections
   exceed their guidelines and by how many words.
4. Put technical details and bug history in the developer notes.
5. At the weekly documentation review, run `python3 tools/manual_length.py` from the repository root.
   Trim, rewrite or move sections over their guidelines. Cut repeats and shorten long sentences.

The report is advice only. Copy the section name it prints into
[`manual_guidelines.txt`](../tools/manual_guidelines.txt) and add the word count after it.
Each heading starts a section that ends at the next heading. The opening text counts separately.

**A page of the manual**: a row in `manual.PAGES` (its HTML name, its Markdown, its name in the
bar, and "spoilers" if it has them), `test_manual`'s count of pages, a link to it from the README,
and `python -m dsloader.manual`. A page that should not ship goes in `.gitattributes` with
`export-ignore` instead (and in `test_doclinks`' list of them).

**A section a player's page explains**: its explanation goes under a `##` heading of the same name
on a DEVELOPMENT page, and the player's section links to it. For Features, put the link in [Feature notes](#feature-notes) (`test_doclinks` checks).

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
  [module map](DEVELOPMENT-MODULES.md#module-map) under "Wake of the Ravager: the sequel's side". The helper's parts and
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
  pages it lists; what the sequel has only in part, and why, is on the
  player's page ([the mod in the sequel](RAVAGER.md#the-mod-in-the-sequel)).

What was checked in the game, and how, is in the [playtest logs](../playtest/logs);
the pages link the log where one was kept ("Verified: log").

### Feature notes

These notes follow the [player list](FEATURES.md) in order.

- [The combat log in the game](DEVELOPMENT-SCREENS.md#the-combat-log-in-the-game)
- [What hurts a monster (the Look box)](DEVELOPMENT-SCREENS.md#what-hurts-a-monster-the-look-box)
- [Names over figures](DEVELOPMENT-SCREENS.md#names-over-figures)
- [The chance to hit before the attack](DEVELOPMENT-SCREENS.md#the-chance-to-hit-before-the-attack)
- [Squares in reach](DEVELOPMENT-SCREENS.md#squares-in-reach)
- [F10 takes a whole move back](DEVELOPMENT-SCREENS.md#f10-takes-a-whole-move-back)
- [Showing what can be used: Alt](DEVELOPMENT-SCREENS.md#showing-what-can-be-used-alt)
- [Class restrictions](DEVELOPMENT-RULES.md#class-restrictions)
- [Multiclass hit points](DEVELOPMENT-RULES.md#multiclass-hit-points)
- [Hit dice: the better of two](DEVELOPMENT-RULES.md#hit-dice-the-better-of-two)
- [Scores and hit points as rolled](DEVELOPMENT-RULES.md#scores-and-hit-points-as-rolled)
- [AD&D's class tables](DEVELOPMENT-RULES.md#adds-class-tables)
- [CON as in AD&D](DEVELOPMENT-RULES.md#con-as-in-add)
- [Ages and magical aging](DEVELOPMENT-RULES.md#ages-and-magical-aging)
- [Dual-classing as the manual has it](DEVELOPMENT-RULES.md#dual-classing-as-the-manual-has-it)
- [Level cap by XP](DEVELOPMENT-CHARACTERS.md#level-cap-by-xp)
- [Two weapons](DEVELOPMENT-RULES.md#two-weapons)
- [Half-giants' two-handed weapons](DEVELOPMENT-RULES.md#half-giants-two-handed-weapons)
- [Cahulaks](DEVELOPMENT-RULES.md#cahulaks)
- [Gythka](DEVELOPMENT-RULES.md#the-gythkas-piercing-attack)
- [Trikal](DEVELOPMENT-RULES.md#lotulis-double-spear-and-trikal)
- [Staff sling stinkpots](DEVELOPMENT-RULES.md#staff-sling-stinkpots)
- [Polearm reach](DEVELOPMENT-RULES.md#polearm-reach)
- [Creature size](DEVELOPMENT-RULES.md#creature-size)
- [Held targets](DEVELOPMENT-RULES.md#held-targets)
- [Bleeding and Raise Dead](DEVELOPMENT-RULES.md#bleeding-and-raise-dead)
- [Attacks of opportunity](DEVELOPMENT-RULES.md#attacks-of-opportunity)
- [Rings and cloaks of protection](DEVELOPMENT-RULES.md#rings-and-cloaks-of-protection)
- [Helms give AC 1](DEVELOPMENT-RULES.md#helms-give-ac-1)
- [Items saving against acid](DEVELOPMENT-RULES.md#items-saving-against-acid)
- [Wyverns in flight](DEVELOPMENT-RULES.md#the-monsters)
- [Rangers' casting level](DEVELOPMENT-RULES.md#rangers-casting-level)
- [Preservers' INT](DEVELOPMENT-RULES.md#preservers-int)
- [Spells saved against with the spell save](DEVELOPMENT-RULES.md#spells-saved-against-with-the-spell-save)
- [Fire, cold and electricity](DEVELOPMENT-RULES.md#fire-cold-and-electricity-dex-instead-of-a-doubled-d20)
- [Enlarge multiplies the weapon's dice only](DEVELOPMENT-RULES.md#enlarge-multiplies-the-weapons-dice-only)
- [Spells and psionics as the manual describes them](DEVELOPMENT-RULES.md#spells-and-psionics-as-the-manual-describes-them)
- [Spells roll to hit](DEVELOPMENT-RULES.md#spells-roll-to-hit)
- [The enemies' strongest spells](DEVELOPMENT-RULES.md#the-enemies-strongest-spells)
- [Resting as in AD&D](DEVELOPMENT-RULES.md#resting-as-in-add)
- [Weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization)
- [Kits](DEVELOPMENT-KITS.md)
- [The people's kits](DEVELOPMENT-KITS.md#the-peoples-kits)
- [Species enemies](DEVELOPMENT-CHARACTERS.md#species-enemies)
- [Proficiencies](DEVELOPMENT-CHARACTERS.md#proficiencies)
- [STORE and RECALL on the creation screen](DEVELOPMENT-CHARACTERS.md#store-and-recall-on-the-creation-screen)
- [Fuller starting gear](DEVELOPMENT-CHARACTERS.md#fuller-starting-gear)
- [The ready-made party](DEVELOPMENT-CHARACTERS.md#the-ready-made-party)
- [New wizard spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)
- [Nine high-level wizard spells (Wake of the Ravager)](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)
- [6th-level priest spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)
- [Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show)
- [Semyon](DEVELOPMENT-CONTENT.md#semyon)
- [The cooked vulture](DEVELOPMENT-CONTENT.md#the-cooked-vulture)
- [Defilers' scrolls](DEVELOPMENT-CONTENT.md#defilers-scrolls)
- [New items](DEVELOPMENT-CONTENT.md#new-items)
- [The champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout)
- [New creatures in the arena](DEVELOPMENT-CONTENT.md#our-creatures-in-the-arena)
- [Uses for leftover items](DEVELOPMENT-CONTENT.md#the-games-script-bugs)
- [Festivals](DEVELOPMENT-CONTENT.md#festivals)
- [Make your own area](DEVELOPMENT-AREAS.md)
- [The Grey Isles](DEVELOPMENT-AREAS.md#the-grey-isles)
- [The engine: GOG's DOSBox or DOSBox-X](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x)
- [Game speed](DEVELOPMENT-SCREENS.md#game-speed)
- [Day and night](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights)
- [Travel time and waiting](DEVELOPMENT-RULES.md#travel-time-and-waiting)
- [Travel by the world map](DEVELOPMENT-SCREENS.md#travel-by-the-world-map)
- [The Merchants' Calendar](DEVELOPMENT-RULES.md#natural-aging)
- [Picture and music](DEVELOPMENT-SCREENS.md#picture-and-music)
- [More saves](DEVELOPMENT-SCREENS.md#more-saves)
- [Quick save, quick load and autosave](DEVELOPMENT-SCREENS.md#quick-save-quick-load-and-autosave)
- [Saves under their names](DEVELOPMENT-SCREENS.md#more-saves)
- [The ADD list shows the character](DEVELOPMENT-SCREENS.md#the-add-lists-card)
- [More characters](DEVELOPMENT-SCREENS.md#more-characters)
- [The leader's CHA at shops](DEVELOPMENT-CHARACTERS.md#the-leaders-cha-at-shops)
- [Buying back magical items](DEVELOPMENT-CHARACTERS.md#buying-back-magical-items)
- [Shapeshift](DEVELOPMENT-KITS.md#shapeshift-and-the-druid-kits)
- [Thief skills from AD&D's table](DEVELOPMENT-CHARACTERS.md#thief-skills-from-adds-table)
- [Hiding in shadows to backstab](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab)
- [Picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets)
- [Reading old writing](DEVELOPMENT-CHARACTERS.md#thief-skills-from-adds-table)
- [Elves and half-elves](DEVELOPMENT-GRAPHICS.md#elves-and-half-elves)
- [What the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears)
- [The people's weapons](DEVELOPMENT-CONTENT.md#the-games-peoples-gear)
- [Shadows](DEVELOPMENT-GRAPHICS.md#shadows)
- [Dust](DEVELOPMENT-GRAPHICS.md#dust)
- [See-through figures](DEVELOPMENT-GRAPHICS.md#see-through-figures)
- [Choosing an enemy: Tab, Enter and the rings](DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings)
- [Scrolling the map](DEVELOPMENT-SCREENS.md#scrolling-the-map)
- [The view in fights](DEVELOPMENT-SCREENS.md#the-view-in-fights)
- [Looking round in the enemies' turns](DEVELOPMENT-SCREENS.md#looking-round-in-the-enemies-turns)
- [The pointer in scenes, and where it starts](DEVELOPMENT-SCREENS.md#the-pointer-in-scenes-and-where-it-starts)
- [The whole party in view](DEVELOPMENT-SCREENS.md#the-whole-party-in-view)
- [Spells on the Effects screen](DEVELOPMENT-SCREENS.md#spells-on-the-effects-screen)
- [THAC0, saves and thief skills](DEVELOPMENT-SCREENS.md#thac0-saves-and-thief-skills)
- [The creation screen](DEVELOPMENT-SCREENS.md#the-creation-screen)
- [Spell slots on the USE screen](DEVELOPMENT-SCREENS.md#spell-slots-on-the-use-screen)
- [Charges in item boxes](DEVELOPMENT-SCREENS.md#charges-in-item-boxes)
- [The Effects screen](DEVELOPMENT-CONTENT.md#the-games-spells)
- [What a scroll says](DEVELOPMENT-RULES.md#preservers-int)
- [No manual check](DEVELOPMENT-SCREENS.md#no-manual-check)
- [Preservers' first spells](DEVELOPMENT-CHARACTERS.md#preservers-first-spells)
- [Psionic powers at creation](DEVELOPMENT-CHARACTERS.md#psionic-powers-at-creation)
- [Psionic defence modes](DEVELOPMENT-CHARACTERS.md#psionic-defence-modes)
- [The game menu](DEVELOPMENT-SCREENS.md#the-game-menu)
- [Looting a body: T and Shift+T](DEVELOPMENT-SCREENS.md#looting-a-body-t-and-shiftt)
- [Selling plain gear: S](DEVELOPMENT-SCREENS.md#selling-plain-gear-s)
- [A key opens a screen and closes it again](DEVELOPMENT-SCREENS.md#a-key-opens-a-screen-and-closes-it-again)
- [Magic items' icons](DEVELOPMENT-CONTENT.md#new-items)
- [Spells on the ground](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)

## Unverified

Read from the game's code and held by unit tests, but not yet seen in play (checked against the
playtest logs and HISTORY, 2026-12-25):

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
  stack price bug ([OpenDS issue #33](https://github.com/VirInvictus/opends/issues/33)), and its author worked out the GFF files' free list and header on our saves (`dsloader/gff.py`). The
  author's Preserver Decomp, which matches the games' routines one by one, found [three limits in the games'
  code](DEVELOPMENT-CONTENT.md#three-limits-in-the-games-code) (none of its code used).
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

## Loader files and recovery reference

The first rows are in the Loader's own folder. From **your saves** on they are in the games' folders:

| File or folder | What it holds |
|---|---|
| `settings.json` | your options, and what the Loader remembers (who has had their pockets picked, speakers' names); if it is ever damaged, it is kept as `settings.json.bad` (then `settings.json.bad-2` and on, none written over) and the defaults used |
| `crash-logs` | crash, freeze and item reports |
| `Named saves` and `Named saves (Wake of the Ravager)` | a copy of each save under the name you gave it, made while the Loader's window is open or a game started with no Loader window runs: one a slot. In it, `Earlier saves` has what the slots held before, by date. The Loader deletes none of them: delete the ones you don't need yourself. Copies from before 3.0.0 can be there as `Replaced - ...` |
| `Journal` | the journal: everything said and every reward, for every game played, and the quests as last read from the game ([the Journal tab](LOADER.md#the-journal-tab)) |
| `dosbox_dicelog.conf` | DOSBox's settings for the game the Loader starts, written at each start |
| `dosbox-x` | [DOSBox-X](FEATURES.md#the-engine-gogs-dosbox-or-dosbox-x): on Windows the program itself (`dosbox-x.exe`, with its licence `COPYING.txt` and `SOURCE.txt`, where its source is); with it as the engine, its settings for the game (`obsidian.conf`), what it printed (`dosbox-x.log`) and anything it writes itself; and, while the game runs, a 32 MB file `obsidian-edition-....mem` in `/dev/shm` or the temp folder, removed when the game ends |
| `area-test-saves` | only from the area editor's **Test from here**: your saves while a test runs, put back when it ends (or at the next start, if it was cut short). `made-in-test` in it keeps what was saved during your tests, and `from-before` your saves from before one, by name, if the Loader can't be sure the folder is still the tested game's or one of the kept copies is damaged |
| `area-recovery-....json` | only from the area editor: a copy of a map not saved yet, offered at its next start if the editor was cut off; and beside it a small `area-editor-....lock`, by which the Loader knows that the editor still runs |
| `play.log` | what went wrong, when the game was started with `Play Shattered Lands (no Loader window).bat` or `Play Wake of the Ravager (no Loader window).bat` |
| `dos` | the Loader's helpers, and the patched copy of the game (`DSUNLOG.EXE`) with copies of its data; `PREPCACHE.JSON` notes what each copy was made from, so a copy whose game files, options and mod version are unchanged is kept for the next start instead of being made again. Some files in it are yours ([updating](README.md#updating)): `RAVITEMS.GFF`, the items made for Wake of the Ravager when a party is taken across, and `sl-area-items.json` and `wotr-area-items.json`, the numbers of the items you made for maps of your own |
| `game.lock`, `settings.lock` | the first keeps a second window of this Loader off the game being played, the second keeps two of them from saving your options at once. They stay there, empty |
| `layouts`, `.dsloader-search.json` | only from the Memory tools ([DEVELOPMENT-INTERNALS.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/obsidian-edition/DEVELOPMENT-INTERNALS.md#mapping-memory)) |
| your saves, in the game folder and its `cloud_saves` if it has one | page 1 in the game's own `SAVE` files, pages 2 to 4 as `SAVB`, `SAVC` and `SAVD`, the quick saves and autosaves as `SAVQ` |
| `CHARSAVE.GFF`, beside them | your characters. The Loader sets two volumes in it at each start. The sound effects' goes a notch up for DOSBox-X and back for GOG's DOSBox and Dark Sun Recompiled; one you chose in the game stays. A music volume above the game's own 100 goes back to 100: an earlier Loader left 159 there, which played as 100 but spoiled the game's music bar |
| `sl-area-numbers.json`, in the game folder | only if you made maps of your own: the numbers your saves know those maps' people and things by. Keep it there: a new version of the Loader reads it |
| `quick-saves.json`, beside the saves of either game | the order the quick saves and autosaves were made in |
| `obsidian-edition.lock`, there too | tells a Loader from another folder to leave the game alone while this one or its game runs. It stays there afterwards, empty; you can delete it once no Loader and no game is open |
| `obsidian-edition.area-test-...`, there too | only while an area editor's test runs or its saves wait to be put back: by it the Loader knows the folder again if you move it |
| Wake of the Ravager's folder | its roster (`CHARSAVE.GFF`, where the sound effects' starting volume is set to full, a volume you chose staying; the same in a `CHARSAVE.GFF` in its `cloud_saves`, with no copy kept), `DARKRUN.GFF`, `DARKSAVE.GFF` and saves, converted for the mod at each start from the Loader, each kept first as `NAME.42H`; `CHARSAVE.GFF.BAK`, `.BAK-2` and on, the roster from before each party transfer ([your sequel saves are converted](RAVAGER.md#your-sequel-saves-are-converted)); `RAVITEMS.GFF`, the items the Loader made for a party taken there (a damaged one is kept as `RAVITEMS.GFF.damaged-1`); `cloud-saves.json` and `copied-saves.json`, which saves were copied here from `cloud_saves`, and an older copy of such a save as `NAME.BAK`; and, for your own maps, `wotr-area-numbers.json`, as Shattered Lands' above |

## Contents of saved diagnostic reports

| Report | When | What else it holds |
|---|---|---|
| **Crash** (`crash-2026-10-04-213012.txt`) | the game stops with an error, or DOSBox closes while the game still runs | how DOSBox closed (its exit code), what the game left on the screen and the message it last wrote, with the calls that led to it; how long the game ran and the game speed; DOSBox's own `stdout.txt` and `stderr.txt`, if it wrote them (with DOSBox-X, the end of its `dosbox-x.log`; with Dark Sun Recompiled, of its `dsun.log`); any writes into the game the Loader refused as unsafe; the game's memory at the last reading and at its lowest |
| **Freeze** (`freeze-2026-10-16-213012.zip`) | you press **Freeze report**; with Dark Sun Recompiled, also by itself when its window stops answering for 8 seconds or the game's code stops for 15 | where the game was running for the last few seconds (the helper notes it about 4 times a second; with Dark Sun Recompiled, the last functions the game entered, whether its window and the game still run, and the end of its `dsun.log`), whether the game's timer and the map still move, the helper's own state, and a copy of the game's memory (about 1 MB: the party, the map and the fight, nothing outside the game); and, to play the freeze again, the game's running files (`DARKRUN.GFF`, `DARKSAVE.GFF`, `CHARSAVE.GFF`), your five newest saves (autosaves and quick saves too), the Loader's `settings.json` and the logs (`dsun.log` and `dsun-previous.log` with Dark Sun Recompiled, DOSBox-X's log, and `play.log` with the no-Loader-window `.bat` files) |
| **Item** (`item-2026-10-18-213012.txt`) | an item vanishes from the party | the item, who had it and where, what its record in the game's item table says now (freed, or reused for another item), the game's time, the region, whether a fight was on and whose turn, the item's record when last seen and now, and its type's record, and the owner's and the party's items |
