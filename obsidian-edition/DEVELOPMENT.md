# Obsidian Edition: development

Start here to build, test, change or release Obsidian Edition.

- **Build, test, release**: [Build](#build), [Tests](#tests) and [Making a release](#making-a-release).
- **Add to the mod**: the [contributor checklist](#contributor-checklist) and the [documentation rules](#documentation-rules).
- **Find the code behind a feature**: [How each part works](#how-each-part-works) follows the [README](README.md) and the
  [features page](FEATURES.md). If you know the Python module, use the [module map](DEVELOPMENT-MODULES.md).
- **Make a map for either game**: [Editing an area](DEVELOPMENT-AREAS.md).
- **Look up a word** these pages use: the [glossary](#glossary).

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
  - [A new place in the game that calls DSCLOG](#a-new-place-in-the-game-that-calls-dsclog)
  - [State that a save keeps](#state-that-a-save-keeps)
  - [A header field](#a-header-field)
  - [A page or a section of the documentation](#a-page-or-a-section-of-the-documentation)
  - [Documentation rules](#documentation-rules)
- [How each part works](#how-each-part-works)
  - [Feature notes](#feature-notes)
- [Loader files and recovery reference](#loader-files-and-recovery-reference)
- [Contents of saved diagnostic reports](#contents-of-saved-diagnostic-reports)
- [Unverified](#unverified)
- [Acknowledgements](#acknowledgements)

## Architecture

The game is a 16-bit real-mode Borland C++ program (`DSUN.EXE`). Obsidian Edition is two programs and a set of data files
around it. The two programs talk through a block of fields in the game's memory, DSCLOG's header.

- **The Loader** (`dsloader/`, Python, tkinter for its window) writes a patched copy of the game and
  copies of its data files, and starts DOSBox. Then it reads and writes the game's memory from outside,
  through DOSBox's process.
- **DSCLOG** (`dos/dsclog.asm`, NASM, built to `DSCLOG.EXE`) is a small DOS program that stays in
  upper memory beside the game and answers the interrupts the patched game calls. It records the dice,
  draws the in-game additions and makes the rule changes count.

The patches go into copies, never into the player's program or data files. What the Loader does change in place is the
roster (its sound volumes) and saves: [every place that writes a
save](DEVELOPMENT-INTERNALS.md#every-place-that-writes-a-save).

The diagram shows Shattered Lands in GOG's DOSBox 0.74, the engine the mod was built and measured on. Where these pages
say "DOSBox" alone they mean 0.74. Elsewhere this differs:

- **DOSBox-X**: the Loader writes it a configuration of its own, and reads and writes the game's memory through DOSBox-X's
  memory file, not its process. DSCLOG and the patched game are the same. It has been played with both games on Linux and
  Windows; on macOS it is unit-tested only.
- **Dark Sun Recompiled**: the patched game and DSCLOG are built into the program
  ([its settings](DEVELOPMENT-INTERNALS.md#dark-sun-recompileds-settings)).
- **Wake of the Ravager** has a pair of its own, `DSUNLOG2.EXE` (`ravager.PATCHES`) and `DSCLOG2.EXE`, and the copies
  `RESOURC2.GFF`, `GPLDAT2.GFF` and `OBJEX2.GFF`. `ravlog.RavDiceLog` reads its memory (`launch --ravager`).

[The engine](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x) tells how the Loader picks one of them and runs
it, and [How the dice log works](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works) the steps of the diagram in full.

```
 the Loader (dsloader/, Python)
   |  writes, before DOSBox starts (launch.py, gamepatch.py, icons.py, dataitems.py ...):
   |    dos/DSUNLOG.EXE    the game's DSUN.EXE with over 800 patches (PATCHES), half of them INTs to DSCLOG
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
  script repairs. DSCLOG's `INT 21h` hook opens it in place of the game's. The game folder's own
  files are never changed. Copies that are slow to make are kept from one start to the next while
  nothing they are made from changes (`prepcache.py`, whose docstring lists what that is). A copy made without a
  game file that couldn't be read (`files.unread`) isn't kept, and the player is told.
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
- **The helper**: DSCLOG or DSCLOG2, whichever the running game has; "both helpers" are the two.

## Requirements

- **Python 3.8 or later, 64-bit** (32-bit Python can't read 64-bit DOSBox's memory), with tkinter
  for the window. Playing needs no other package. On Debian and Ubuntu tkinter is `python3-tk`, and the commands
  below are `python3`, not `python`. `dsloader/find-python.bat` looks for one and offers to
  install it. The workflows test with Python 3.12.
- **NASM 2.16.01** to rebuild DSCLOG and the other DOS programs. The committed files are built with
  it: NASM 3 encodes DSCLOG otherwise, so the rebuild checks fail and the emulated tests read the wrong symbols.
  `DSUN_REQUIRE_NASM=1` makes its absence a failure rather than a skip. The sources must also assemble, to the
  same bytes, with NASM 2.15.05, which Dark Sun Recompiled's Linux download carries: use no `%strlen()` or other
  function of 2.16's, only the directives. The `older-nasm` job checks it.
- **unicorn 2.1.4** (`pip install unicorn==2.1.4`) for the tests that run DSCLOG's code in a CPU
  emulator.
- **Pillow and numpy** (`pip install pillow numpy`) for the area editor (Pillow alone, with its `ImageTk`: on Debian
  and Ubuntu `python3-pil.imagetk`), `docoutfits` and the tests that draw pictures or whole regions.
- **The GOG release** of the game (`DSUN.EXE` of 611,408 bytes) to play, and for the tests that
  read its files ([Tests](#tests)). Never take the game from a public link, and never put one in the repository.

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
| `areas/` | the maps the mod adds, as layouts the Loader builds at a start: `areas/sl/` has the Grey Isles' twelve and the City of Draj's nine, which ship ([The Grey Isles](DEVELOPMENT-AREAS.md#the-grey-isles), [The City of Draj](DEVELOPMENT-AREAS.md#the-city-of-draj)). One for Wake of the Ravager would go in `areas/wotr/`; there is none yet |
| `grey-isles/` | the [writing style guide](grey-isles/WRITING-STYLE.md) for every line a player reads in the games, and a place to stage a map until it is ready (not in the release zip) |
| `layouts/` | the game's memory layout (`shattered_lands.json`), for the Loader's window and Memory tools |
| `tests/` | the unit tests, and `make_fake_party.py` for [practising without the game](DEVELOPMENT-INTERNALS.md#practising-without-the-game) (not in the release zip) |
| `docs/` | the screenshots the documentation shows; `docs/items/`, the item icons (`docicons.py`), `docs/creatures/`, the creatures' figures (`doccreatures.py`), and `docs/outfits/`, the class outfits and paintings (`docoutfits.py`) ([Generated pages](#generated-pages)); `docs/class-outfits/`, the outfits' review galleries, and `docs/developers/`, the pictures of the developers' pages (neither is in the release zip) |
| `*.bat` | what players double-click: `Start Obsidian Edition.bat` runs `view`, `Play Shattered Lands (no Loader window).bat` `play` (no console), `Play Wake of the Ravager (no Loader window).bat` `play --ravager`, `Show Save.bat` `save` on the file dropped on it, `Area Editor.bat` the [area editor](DEVELOPMENT-AREAS.md) (`python -m dsloader.editor`; it installs Pillow first if missing) |
| `README.md`, `FIRST-EVENING.md`, `ENGINES.md`, `RECOMPILED.md`, `LOADER.md`, `PLAYER-GUIDE.md`, `CHARACTERS.md`, `MAGIC.md`, `PLAYING-WITH-THE-MOD.md`, `SAVES.md`, `FEATURES.md`, `OUTFITS.md`, `KITS.md`, `RAVAGER.md`, `ISLES-AND-DRAJ.md`, `WEAPON-SPECS.md`, `ITEMS.md`, `ITEMS-RAVAGER.md`, `PEOPLE.md`, `CREATURES.md`, `DICE-LOG.md` | the player's pages (made into the manual's web pages; `CREATURES.md` by `doccreatures.py`) |
| `DEVELOPMENT*.md` | these pages (not in the release zip) |
| `AREA-EDITOR.md`, `GAME-BUGS.md`, `HOW-THE-GAME-WORKS.md` | references for map makers and developers outside the manual |
| `manual/` | the manual: the player's pages as web pages, made by `manual.py` ([Build](#build)); the Loader's **Help** opens it (`manual.HELP`) |
| `../PATCH-NOTES.md`, `../patch-notes.html`, `../CHANGELOG.md`, `../CHANGELOG-archive.md`, `../release-notes/` | the repository's root: the patch notes and their web page, the record of every pull request (#94 and older in the archive), and each release's notes |
| `../.github/workflows/` | `tests.yml` ([Tests](#tests)); `release.yml` ([Making a release](#making-a-release)); `pages.yml` (the online manual: [Build](#build)); `test-package.yml` (a pull request's test download: the release's zip with DOSBox-X, as a run artifact); `branch-cleanup.yml` (deletes merged and stale branches) |
| `../.github/scripts/` | what the workflows run: among them `run_tests.py` ([Tests](#tests)) and `add_dosbox_x.py`, which puts DOSBox-X in the release's zip and the test download's |
| `../tools/` | `manual_length.py` and its word guidelines ([Documentation rules](#documentation-rules)) |
| `../playtest/` | the in-game test kit: tools that drive the game in DOSBox, saves, logs and [its guide](../playtest/PLAYTESTING.md); outside this folder, so never in the zip |
| `../reports/` | research and reviews, each with a status line; `reports/archive/` for the finished ones |
| `../prototypes/` | the scripts that designed and checked the class outfits and the races' bodies before the Loader drew them ([its README](../prototypes/README.md)); outside this folder, so never in the zip |

## Build

Every command on this page runs from `obsidian-edition/`.

**DSCLOG and DSCLOG2.** After changing `dos/dsclog.asm`, `dos/dsclog2.asm` or a `.inc` file they include, rebuild both
with NASM 2.16.01 (`-I dos/` is for the `.inc` files):

```
nasm -f bin -I dos/ -o dos/DSCLOG.EXE dos/dsclog.asm
nasm -f bin -I dos/ -o dos/DSCLOG2.EXE dos/dsclog2.asm
```

- A build with no change gives the committed files byte for byte.
- The build fails if DSCLOG outgrows its 64 KB segment or the room it has in upper memory ([Room
  and memory](DEVELOPMENT-INTERNALS.md#room-and-memory)).
- The header's signature (`DSCLOGvf` now: after Z, lowercase) goes up whenever DSCLOG and the Loader must change
  together (`HDR_SIG` in `dsloader/dicelog.py`), so a Loader never talks to an older DSCLOG.

**The two small DOS programs.** `GAMEEND.COM` keeps an error on screen after the game, for the crash report.
`UMBPLUS.COM` moves upper memory's start down before DSCLOG loads.

```
nasm -f bin -o dos/GAMEEND.COM dos/gameend.asm
nasm -f bin -o dos/UMBPLUS.COM dos/umbplus.asm
```

**The creation screen's least scores** are a routine assembled into a patch's bytes, one for each game:
`dos/least_scores.asm` (with its table, `dos/least_scores_table.inc`) for `gamepatch.py`'s `least_scores`, and
`dos/rav_least_scores.asm` for `ravager.PATCHES`. After a change, assemble it from `dos/` (`nasm -f bin -o OUT
least_scores.asm`) and copy the bytes into the patch. `test_least_scores` and `test_audit_builds` check that they match.

**`dos/ns_cmp_table.inc`** is generated: the new spells' compares in Wake of the Ravager's program, read from the patched
`DSUN.EXE`. After a change to `ravspells.py`'s sites or a patch near one, make it again (`test_ravspells` fails until
then), rebuild DSCLOG2 and delete `x.exe`:

```
python -c "from dsloader import ravager, ravspells; ravager.write_patched('WOTR_FOLDER', 'x.exe'); open('dos/ns_cmp_table.inc', 'w').write(ravspells.cmp_table_asm(open('x.exe', 'rb').read()))"
```

**The web pages** are made from Markdown. Edit the Markdown, then run the module:

| Page | Made by | From |
|---|---|---|
| the manual, `manual/` | `python -m dsloader.manual` | the twenty-one Markdown files in `manual.MENUS` |
| the area editor's guide, `area-editor.html` | the same command | `AREA-EDITOR.md` |
| the patch notes, `../patch-notes.html` | `python -m dsloader.patchnotes` | `../PATCH-NOTES.md` |

- **Help in the Loader** opens the manual at the part of the window you are in (`manual.HELP`, `viewer._where`), else at
  `index.html`, made from `README.md`. It goes through a small page, `help-PART.html`, because Windows opens a file's
  address without its `#part`. **F1** in the area editor opens its guide, which stands outside the manual.
- **Each page** has a bar of all the pages (the spoiler pages marked), a search box and an index of its sections. The bar
  stays at the window's top as the page scrolls, in one row (two on a phone): `manual.MENUS` has the six menus, their names for a
  narrow screen and their pages, and the eight tables of `FEATURES.md` stand in the **Mod features** menu (`manual.OPENED`).
  `manualsearch.py` writes every section's text and the script that searches it into `manual/search.js`. A table's row that
  starts with an anchor, as a feature's does, is an entry of its own.
- **Links.** The generator rewrites them, not the Markdown: a link to another page of the manual goes to its HTML file, a
  picture to `../docs/`, and anything else of the repository to its GitHub address at the release's tag. Headings keep
  GitHub's anchors (a repeated one `-1`, `-2`). `<a id="NAME"></a>` in a line or at a row's start is an anchor too. When a
  section moves or changes its name, leave its old anchor on the line that points to the new place, so old links still work.
- **Markdown the generator doesn't know** shows raw. `tests/test_manual.py` looks for that, and for links that don't land.
- **The patch notes' page** is one file to share, with a button that copies the Markdown. It goes to the release as an
  asset of its own.

The pages carry their fonts (`pagefonts.py`), so they load nothing from the internet and work opened
straight from the unzipped folder.

**The online manual** ([daaki85.github.io/darksun-obsidian-edition](https://daaki85.github.io/darksun-obsidian-edition/))
is the same files, published from the branch `obsidian-edition` by `.github/workflows/pages.yml` on every
push that changes `manual/`, `docs/`, the root's `index.html` or `patch-notes.html`. So a page made again
and pushed is online within minutes, ahead of the release; the zip's copy is the release's.

### Generated pages

Three sets of pictures and one page are made from the games' files, so these commands need the game's folder (the one
holding `DSUN.EXE`):

```
python -m dsloader.docicons GAME_FOLDER [--ravager WOTR_FOLDER]  # docs/items/*.png, the icons in ITEMS.md
python -m dsloader.doccreatures GAME_FOLDER [WOTR_FOLDER]       # CREATURES.md and docs/creatures/*.png
python -m dsloader.docoutfits GAME_FOLDER [WOTR_FOLDER]         # docs/outfits/, OUTFITS.md's pictures (needs Pillow)
```

**`docicons`**: run it after adding an item, which needs a line in `docicons.ICONS` ([New
items](DEVELOPMENT-CONTENT.md#new-items)). It says which icons it couldn't draw.

- It reads the Loader's copy of `SEGOBJEX.GFF` in `dos/` and the game's palette. Start the game from the Loader once
  first, where the Loader finds Wake of the Ravager too, so that the copy has the sequel's weapon pictures.
- For the sequel's icons, WOTR_FOLDER is a folder of your own making, not the game's: the Loader's copy of the sequel's
  objects under the name `OBJEX.GFF` (`dos/OBJEX2.GFF`), beside the sequel's `RESOURCE.GFF`
  ([why](DEVELOPMENT-CONTENT.md#new-items)).

**`doccreatures`**: run it after a change to a creature, its size, what anybody carries or sells, or what a layout's
people give in a talk. `tests/test_doccarried.py` holds the page to the games' files.

- Give it both folders. It writes the whole page, and without the sequel's folder the page loses Wake of the Ravager's tables.
- Sizes come from `sizes.py`, and whether a creature can be tangled from `cahulaks.why_not`.
- What a creature carries comes from the copies that a start with every switch at its default makes (`doccarried`, which
  makes both games' in a folder of its own). The Grey Isles' and Draj's tables come from the layouts in `areas/sl`
  (`doccarried.Carried.places`).
- Where several kinds of creature share a name, `doccreatures.NOTES` says where each is met. A person placed twice, with a
  pack in one place alone, needs a line in `doccarried.WITHOUT`.
- The sequel's figures are the mod's redrawn ones (`ravfigures`). The Tarrasque's fight figure is two map things, so the
  page shows its front half (`RAV_FIGHT_DRAWN`).

**`docoutfits`**: run it after a change to an outfit or a painting. It draws each one with the Loader's own code
(`sprites.Pictures`, `inventoryart`) from the game's `SEGOBJEX.GFF`, `RESOURCE.GFF` and palette. With the sequel's own
folder it draws the humans in the sequel's colours too. `tests/test_docoutfits.py` holds OUTFITS.md's counts and pictures
to `classoutfits` and `inventory-garments.zip`.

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
process of its own, one a core, each on a screen for itself where Xvfb is installed. Read its last line, which counts the
skips: without the games' files over a thousand tests are skipped, and the run still passes.

**What a test may need.** One without what it needs is skipped, and the skip says what was missing:

- **unicorn**: the tests that run DSCLOG's and the games' code in a CPU emulator.
- **NASM**: the checks that a fresh build gives the committed bytes, and the tests that find a routine in one.
- **tkinter**: the window's tests. Linux's Python often lacks it. `test_viewer_settings` also needs a display: run it under
  `xvfb-run` on a machine without one. The tests that import the area editor (`test_areaeditpages`, `test_areatalk`, most
  of `test_draj_*` and some twenty more) end in an import error, not a skip, on a Python without tkinter.
- **Pillow** (some also its `ImageTk`) and **numpy**: the tests that draw pictures or whole regions.
- **The games' files**, named by environment variables:

| Variable | What it names |
|---|---|
| `DSUN_SL`, `DSUN_WOTR` | the folders of Shattered Lands and Wake of the Ravager. Most tests that need a game ask for these. `test_start_files` makes both games' copies as a start does: run it with both before any change to the Loader goes in |
| `DSUN_GPLDATA` | Shattered Lands' `GPLDATA.GFF`. A few of its tests read `RESOURCE.GFF` or `DSUN.EXE` beside it |
| `DSUN_OBJECTS` | its `SEGOBJEX.GFF`, with `GPLDATA.GFF` beside it |
| `DSUN_RESOURCE` | its `RESOURCE.GFF` |
| `DSUN_EXE` | its `DSUN.EXE`. Without it, `test_gamepatch` looks for the playtest kit's |

**On GitHub** the **Obsidian Edition tests** workflow (`.github/workflows/tests.yml`) runs at every push to
`obsidian-edition` and every pull request, whatever it touches: the tests read the playtest kit, the reports and the
root's pages too.

| Job | What it does |
|---|---|
| `test` | the tests on Windows without the games, with unicorn 2.1.4 and NASM 2.16.01. Where the secret below is set, it also opens `Area Editor.bat` and builds an area in each game (`windows_editor.py`) |
| `older-nasm` | assembles the DOS programs with NASM 2.15.05 |
| `game-files-part` | the tests on Linux with both games' files and every variable above, shared between three machines. `test-times.txt` keeps the three about as long as each other |
| `game-files` | adds the three up. It fails when a test file ran in none of them, or when more than 13 tests were skipped (the ones that want something other than a game) |

The games come from the owner's private repository of GOG installers, which the job checks out with the secret
`INSTALL_FILES_TOKEN` (a token that can only read that repository) and unpacks (`ci_games.sh`). A pull request from a fork
gets no secret: the jobs then skip their steps and pass, and the log says "the tests with the games' files are skipped". A
push or a run by hand with no secret fails, so an expired secret can't leave `obsidian-edition` green with these tests
unrun. Nothing made from a game goes into an artifact.

**How many tests.** `python -m unittest discover -s tests` is the command that counts them: more than 8,500. pytest counts
more, because it also runs the tests a class inherits from another file's class. A page gives the first command's count in
round figures, so that it needn't change with every test added.

Tests that guard the whole project rather than one module:

| Test | What it checks |
|---|---|
| `test_doclinks` | every link and anchor in the Markdown pages goes somewhere; the pages that ship link only to what the release zip holds; a player's section and its explanation here share a name and are linked ([feature notes](#feature-notes)); every module of `dsloader/` has a row in the [module map](DEVELOPMENT-MODULES.md) |
| `test_compiles` | every module of the Loader compiles, the window's too |
| `test_flagrange` | the Loader's game flags are in 756-807 (one is 396) and no two share one ([the table](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags)) |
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

**What the zip holds** is the `obsidian-edition` folder as `git archive` makes it, less what
`obsidian-edition/.gitattributes` marks `export-ignore`:

- the developer pages (`DEVELOPMENT*.md`) and `tests/`;
- `docs/viewer.png` and `docs/class-outfits/`;
- the developers' tools `dsloader/questdraft.py` and `dsloader/docoutfits.py`, which no module that ships imports;
- `grey-isles/`, and the notes and trial script beside the layouts (`areas/sl/README.md`, `DRAJ.md` and `trial.py`);
- git's own `.gitattributes` and `.gitignore`.

These stay in the repository. The manual links to them at the release's tag, the Markdown pages at `obsidian-edition`.

Before it:

1. Set the version in `dsloader/__init__.py` (`__version__`), the patch notes' "Current version"
   and the version in their italic status line ("These notes describe version X; ... not yet in a
   release"), and the front page's "**Obsidian Edition ...** is out". `test_version` checks the first, the second and the
   last, and that the release notes exist. No test checks the version in the status line.
2. Finish `release-notes/v<version>.md` and the CHANGELOG's entry, and rebuild `DSCLOG.EXE` if its
   source changed, and the web pages (`python -m dsloader.manual` and `python -m
   dsloader.patchnotes`) if their Markdown did; `test_manual` and `test_patchnotes` fail until they
   are. Don't link the notes to their own headings (`#...`): GitHub's release page has no anchors to
   jump to (`test_version` checks).
3. Run the tests with both games' files too, with [Tests](#tests)' command that sets every variable. The folders are
   unmodded GOG installs: the playtest kit's `setup_game.sh` and `setup_ravager.sh` make them at
   `/tmp/playtest/inst` and `/tmp/playtest/rav`. The `game-files` job's limit of 13 skipped tests holds here too.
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

| Option | After | What it does |
|---|---|---|
| `--game-dir FOLDER` | `launch`, `play`, `checks`, `transfer` | the game's folder. `launch` and `play` remember it. A folder that isn't the game is refused with a message, never replaced by the remembered one |
| `--window-scale 1` to `4`, `--fullscreen`, `--windowed` | `launch`, `play` | the game's window, as **Game window** on the Options tab sets it |
| `--recompiled PROGRAM` | `launch`, `play` | runs Dark Sun Recompiled for this start, whatever engine is chosen, and remembers it for later starts with no engine chosen |
| `--dosbox` | `launch`, `play` | sets Dark Sun Recompiled aside again ([which engine starts](ENGINES.md#which-engine-starts)) |
| `--all` | `dicelog` | also shows the rolls the log can't label, as **Show unlabeled rolls** does |
| `--raw` | `dicelog` | records every `rand()` call, not just rolls |
| `--pid NUMBER` | `launch`, `view`, `dicelog`, the memory tools | which DOSBox to read, when more than one runs (`processes` lists them, and says which is read through a memory file). A DOSBox-X beside a DOSBox 0.74 is told apart by the Options tab's engine |

The memory tools (`find-text`, `dump`, `search`, `next`) are in [Command-line mapping
tools](DEVELOPMENT-INTERNALS.md#command-line-mapping-tools).

## Module map

The Loader is the `dsloader/` package. [The module map](DEVELOPMENT-MODULES.md) lists its modules by subject: what each
does, and the section that explains it. Every module opens with a docstring that says more. A new module gets a row in
the map (`test_doclinks` checks).

## Contributor checklist

### A new place in the game that calls DSCLOG

The free interrupt vectors have run out, so every new one is a **site** of the shared vector ([the glossary](#glossary)).

1. **The patch**, in `dsloader/gamepatch.py`: a `Patch(name, offset, original, replacement)` in `PATCHES`, with the
   DSUN.EXE file offset, the bytes there, and `_site(X_SITE, n)`: the `INT`, the site's number, and NOPs to the same
   length. Keep the game's far calls and their relocations where they are: `gamepatch.patched` refuses a patch over a
   word DOS relocates or one the overlay manager fixes up.
2. **The number**: the next after the highest `NS_IMAGE + n` in `gamepatch.py` (174 now, so 175). Give it an `equ` of the
   same name in `dos/dsclog.asm`. The numbers from `gamepatch.LIGHT_SITE` (244) up are the lantern square's.
3. **The routine**, in `dos/dsclog.asm`, with a line in `site_tab` (`site X_SITE, x_site`). The build fails when the lines
   aren't in number order, or reach 244. Say in the routine's comment what it replaces, at which address, and what it keeps.
   Then mind these:
   - Code in overlays that can move needs its way back in a frame the overlay manager fixes up (`OVR_BACK`).
   - The INT turns interrupts off. A handler that ends with `RETF 2` (keeping its flags for the caller) or calls the game's
     code starts with `call if_frame`, which sets them as the caller had them. Don't use `STI`: DSCLOG's own drawing
     calls the game's routines with them off (`DRAW_MASKED`). One that ends with `IRET` gets the caller's back anyway.
   - Code that copies with string instructions from the timer, the mouse or a site of the game's unknown state clears the
     direction flag first (`CLD`; `PROBE_TICK`, `RECORD` and `STUB` do).
   - A site's code reads `RL_SITE` before anything turns interrupts on ([RL_SITES' comment](dos/dsclog.asm)).
4. **A test** in `tests/test_dsclog.py` that runs it in the emulator (`run_vector` or a site run).
5. **A rebuild** with NASM 2.16.01 within [the limits](DEVELOPMENT-INTERNALS.md#the-limits), then a check
   in the game with the build in place (the playtest kit's `buildcheck.py`).
6. **The sequel's twin.** Every rule holds in both games: a `Patch` in `ravager.PATCHES` (its offset
   in the sequel's DSUN.EXE, read against Shattered Lands' twin) and a routine in `dos/dsclog2.asm`
   ([DSCLOG2's segment](DEVELOPMENT-INTERNALS.md#dsclog2s-segment-tail-and-install)). A routine that is the same in
   both goes in `dos/shared_routines.inc`.

A change near one of [the game's bugs left alone](DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone),
or one that could reach one of them, fixes that bug first. The list says, for each, what a change would
have to do to reach it.

### State that a save keeps

All 808 game flags are in use in Shattered Lands. Keep new state in one of the saved numbers instead, or free a flag first:
[the Loader's game flags](DEVELOPMENT-INTERNALS.md#the-loaders-game-flags) lists both, and the tests and tables to add a
new one to.

### A header field

A field that DSCLOG and the Loader share goes at the end of `hdr:` in `dos/dsclog.asm`, with its offset in the comment, so
the others never move. The next is `+1922`, after `over` (+1914, four words). Name it `TSR_*` in the module that reads it.
`test_header_offsets` checks both: the field at the offset its comment says, the constant a field's offset. If both
sides must change together, take the signature up (`sig` in `dsclog.asm` and `HDR_SIG` in `dicelog.py`). See
[DSCLOG's header](DEVELOPMENT-INTERNALS.md#dsclogs-header).

### A page or a section of the documentation

- **A page of the manual** needs a row in `manual.MENUS`, in its menu (its HTML name, its Markdown, its name in the
  bar, and "spoilers" if it has them), `test_manual`'s count of pages, a link to it from the README,
  and `python -m dsloader.manual`. A page that should not ship goes in `.gitattributes` with
  `export-ignore` instead, and in `test_doclinks`' list of them.
- **A feature** is a row in one of the tables of `FEATURES.md`: an anchor of its name (`<a id="cahulaks"></a>**Cahulaks**`), what you get with
  a link to the page that tells more, what the original games did, the game, and whether it can be turned off. Keep each cell to a line or two.
- **A section a player's page explains** has its explanation under a `##` heading of the same name
  on a DEVELOPMENT page, and [Feature notes](#feature-notes) links to it (`test_doclinks` checks). A player's
  page has such links at its foot at most.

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

## How each part works

These pages say how each part of the [features page](FEATURES.md) and the [README](README.md) is done. Each page's
Contents lists its sections.

| Page | What it explains |
|---|---|
| [Internals](DEVELOPMENT-INTERNALS.md) | the dice log and labelling rolls, DSCLOG's header, room and memory, the crash, freeze and item-watch reports, the engine, whose a save is, reading and writing memory, the records, the game's flags |
| [Screens, controls and saves](DEVELOPMENT-SCREENS.md) | the combat log, the game menu, the pointer and keys, choosing an enemy, the saves, the Journal |
| [The rules](DEVELOPMENT-RULES.md) | each rule change, the spells and psionics, the monsters |
| [Characters, gear and thieving](DEVELOPMENT-CHARACTERS.md) | weapon specialization, proficiencies, what is chosen at creation, the starting gear, the ready-made party, shops, thief skills, hiding and picking pockets |
| [The kits](DEVELOPMENT-KITS.md) | the kit's byte, choosing a kit, multiclass kits, where each effect goes, spell arrows, Shapeshift |
| [Spells, items, people and the game's bugs](DEVELOPMENT-CONTENT.md) | the new spells and items, the people and quests, the script repairs |
| [Graphics](DEVELOPMENT-GRAPHICS.md) | item shine and pictures, what the party wears, elves and half-elves, shadows, dust, see-through figures, day and night and lights |
| [Editing an area](DEVELOPMENT-AREAS.md) | the area editor, the Grey Isles, the City of Draj |

**Wake of the Ravager** has no page of its own. Most sections say what the sequel does differently. Start here:

- its modules: [Wake of the Ravager: the sequel's side](DEVELOPMENT-MODULES.md#wake-of-the-ravager-the-sequels-side) in the module map;
- its helper: [DSCLOG2's segment, tail and install](DEVELOPMENT-INTERNALS.md#dsclog2s-segment-tail-and-install);
- its characters: [kits](DEVELOPMENT-KITS.md#kits-in-wake-of-the-ravager), [weapon
  specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization-in-wake-of-the-ravager),
  [ages](DEVELOPMENT-RULES.md#ages-in-wake-of-the-ravager) and [a thief's
  gear](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab);
- its items and spells: [weapons](DEVELOPMENT-RULES.md#wake-of-the-ravagers-weapons), [item
  weights](DEVELOPMENT-CHARACTERS.md#item-weights-in-wake-of-the-ravager), [the new
  spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest) and [magic items' shine and item
  pictures](DEVELOPMENT-GRAPHICS.md#magic-items-shine-and-item-pictures);
- its program's addresses, records and screens, and the party transfer: the playtest guide's [Wake of the Ravager
  recipes](../playtest/RESEARCH-RAVAGER.md) and the three pages it lists;
- what the sequel has only in part, and why: the player's page, [the mod in the sequel](RAVAGER.md#the-mod-in-the-sequel).

What was checked in the game, and how, is in the [playtest logs](../playtest/logs);
the pages link the log where one was kept ("Verified: log").

### Feature notes

These notes follow the [player list](FEATURES.md) in order, and every feature on it has one (`test_doclinks` checks). Of the Loader's page,
[the Journal tab](DEVELOPMENT-SCREENS.md#the-journal-tab) has one too.

**Screens and controls**

- [The game menu](DEVELOPMENT-SCREENS.md#the-game-menu)
- [The combat log in the game](DEVELOPMENT-SCREENS.md#the-combat-log-in-the-game)
- [What hurts a monster (the Look box)](DEVELOPMENT-SCREENS.md#what-hurts-a-monster-the-look-box)
- [Names over figures](DEVELOPMENT-SCREENS.md#names-over-figures)
- [The chance to hit before the attack](DEVELOPMENT-SCREENS.md#the-chance-to-hit-before-the-attack)
- [Squares in reach](DEVELOPMENT-SCREENS.md#squares-in-reach)
- [F10 takes a whole move back](DEVELOPMENT-SCREENS.md#f10-takes-a-whole-move-back)
- [Choosing an enemy: Tab, Enter and the rings](DEVELOPMENT-SCREENS.md#choosing-an-enemy-tab-enter-and-the-rings)
- [Showing what can be used: Alt](DEVELOPMENT-SCREENS.md#showing-what-can-be-used-alt)
- [Scrolling the map](DEVELOPMENT-SCREENS.md#scrolling-the-map)
- [The view in fights](DEVELOPMENT-SCREENS.md#the-view-in-fights)
- [Looking round in the enemies' turns](DEVELOPMENT-SCREENS.md#looking-round-in-the-enemies-turns)
- [The whole party in view](DEVELOPMENT-SCREENS.md#the-whole-party-in-view)
- [The pointer in scenes, and where it starts](DEVELOPMENT-SCREENS.md#the-pointer-in-scenes-and-where-it-starts)
- [W, A, S and D walk](DEVELOPMENT-SCREENS.md#a-key-opens-a-screen-and-closes-it-again)
- [A key opens a screen and closes it again](DEVELOPMENT-SCREENS.md#a-key-opens-a-screen-and-closes-it-again)
- [Looting a body: T and Shift+T](DEVELOPMENT-SCREENS.md#looting-a-body-t-and-shiftt)
- [Selling plain gear: S](DEVELOPMENT-SCREENS.md#selling-plain-gear-s)
- [Answers by key](DEVELOPMENT-SCREENS.md#keys-that-close-a-box-and-replies-by-number)
- [THAC0, saves and thief skills](DEVELOPMENT-SCREENS.md#thac0-saves-and-thief-skills)
- [Spell slots on the USE screen](DEVELOPMENT-SCREENS.md#spell-slots-on-the-use-screen)
- [Charges in item boxes](DEVELOPMENT-SCREENS.md#charges-in-item-boxes)
- [The Effects screen](DEVELOPMENT-CONTENT.md#the-games-spells)
- [Spells on the Effects screen](DEVELOPMENT-SCREENS.md#spells-on-the-effects-screen)
- [What a scroll says](DEVELOPMENT-RULES.md#preservers-int)
- [No manual check](DEVELOPMENT-SCREENS.md#no-manual-check)

**Fights and weapons**

- [Weapon specialization](DEVELOPMENT-CHARACTERS.md#weapon-specialization)
- [The people's kits](DEVELOPMENT-KITS.md#the-peoples-kits)
- [Two weapons](DEVELOPMENT-RULES.md#two-weapons)
- [Attacks of opportunity](DEVELOPMENT-RULES.md#attacks-of-opportunity)
- [Hiding in shadows to backstab](DEVELOPMENT-CHARACTERS.md#hiding-in-shadows-to-backstab)
- [Held targets](DEVELOPMENT-RULES.md#held-targets)
- [Bleeding and Raise Dead](DEVELOPMENT-RULES.md#bleeding-and-raise-dead)
- [Creature size](DEVELOPMENT-RULES.md#creature-size)
- [Missile weapons](DEVELOPMENT-CHARACTERS.md#weapon-specialization)
- [Polearm reach](DEVELOPMENT-RULES.md#polearm-reach)
- [Cahulaks](DEVELOPMENT-RULES.md#cahulaks)
- [Gythka](DEVELOPMENT-RULES.md#the-gythkas-piercing-attack)
- [Lotulis and double spear](DEVELOPMENT-RULES.md#lotulis-double-spear-and-trikal)
- [Trikal](DEVELOPMENT-RULES.md#lotulis-double-spear-and-trikal)
- [Staff sling stinkpots](DEVELOPMENT-RULES.md#staff-sling-stinkpots)
- [Helms give AC 1](DEVELOPMENT-RULES.md#helms-give-ac-1)
- [Rings and cloaks of protection](DEVELOPMENT-RULES.md#rings-and-cloaks-of-protection)
- [Items saving against acid](DEVELOPMENT-RULES.md#items-saving-against-acid)
- [Movement by the books](DEVELOPMENT-RULES.md#movement-by-the-books)
- [Wyverns in flight](DEVELOPMENT-RULES.md#the-monsters)

**Characters**

- [Kits](DEVELOPMENT-KITS.md)
- [Proficiencies](DEVELOPMENT-CHARACTERS.md#proficiencies)
- [Species enemies](DEVELOPMENT-CHARACTERS.md#species-enemies)
- [Class restrictions](DEVELOPMENT-RULES.md#class-restrictions)
- [AD&D's class tables](DEVELOPMENT-RULES.md#adds-class-tables)
- [Level cap by XP](DEVELOPMENT-CHARACTERS.md#level-cap-by-xp)
- [Experience for everyone alive](DEVELOPMENT-RULES.md#a-kills-experience-and-aids-end)
- [Hit dice: the better of two](DEVELOPMENT-RULES.md#hit-dice-the-better-of-two)
- [Multiclass hit points](DEVELOPMENT-RULES.md#multiclass-hit-points)
- [CON as in AD&D](DEVELOPMENT-RULES.md#con-as-in-add)
- [Scores and hit points as rolled](DEVELOPMENT-RULES.md#scores-and-hit-points-as-rolled)
- [STORE and RECALL on the creation screen](DEVELOPMENT-CHARACTERS.md#store-and-recall-on-the-creation-screen)
- [The creation screen](DEVELOPMENT-SCREENS.md#the-creation-screen)
- [Preservers' first spells](DEVELOPMENT-CHARACTERS.md#preservers-first-spells)
- [Psionic powers at creation](DEVELOPMENT-CHARACTERS.md#psionic-powers-at-creation)
- [Fuller starting gear](DEVELOPMENT-CHARACTERS.md#fuller-starting-gear)
- [The ready-made party](DEVELOPMENT-CHARACTERS.md#the-ready-made-party)
- [Dual-classing as the manual has it](DEVELOPMENT-RULES.md#dual-classing-as-the-manual-has-it)
- [Ages and magical aging](DEVELOPMENT-RULES.md#ages-and-magical-aging)
- [Half-giants' two-handed weapons](DEVELOPMENT-RULES.md#half-giants-two-handed-weapons)
- [Elves' weapons](DEVELOPMENT-KITS.md#where-each-effect-goes)
- [Shapeshift](DEVELOPMENT-KITS.md#shapeshift-and-the-druid-kits)
- [Thief skills from AD&D's table](DEVELOPMENT-CHARACTERS.md#thief-skills-from-adds-table)
- [Picking pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets)
- [Reading old writing](DEVELOPMENT-CHARACTERS.md#thief-skills-from-adds-table)
- [The ADD list shows the character](DEVELOPMENT-SCREENS.md#the-add-lists-card)
- [More characters](DEVELOPMENT-SCREENS.md#more-characters)

**Magic and psionics**

- [New wizard spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)
- [6th-level priest spells](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)
- [Nine high-level wizard spells (Wake of the Ravager)](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)
- [Four great cleric spells (Wake of the Ravager)](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)
- [The enemies' strongest spells](DEVELOPMENT-RULES.md#the-enemies-strongest-spells)
- [Resting as in AD&D](DEVELOPMENT-RULES.md#resting-as-in-add)
- [Rangers' casting level](DEVELOPMENT-RULES.md#rangers-casting-level)
- [Preservers' INT](DEVELOPMENT-RULES.md#preservers-int)
- [Spells roll to hit](DEVELOPMENT-RULES.md#spells-roll-to-hit)
- [Spells saved against with the spell save](DEVELOPMENT-RULES.md#spells-saved-against-with-the-spell-save)
- [Fire, cold and electricity](DEVELOPMENT-RULES.md#fire-cold-and-electricity-dex-instead-of-a-doubled-d20)
- [Turn Undead by AD&D's table](DEVELOPMENT-RULES.md#turn-undead-minute-meteors-and-flame-arrow)
- [Enlarge multiplies the weapon's dice only](DEVELOPMENT-RULES.md#enlarge-multiplies-the-weapons-dice-only)
- [Spells and psionics as the manual describes them](DEVELOPMENT-RULES.md#spells-and-psionics-as-the-manual-describes-them)
- [Psionic defence modes](DEVELOPMENT-CHARACTERS.md#psionic-defence-modes)
- [Spells on the ground](DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)

**Items and shops**

- [New items](DEVELOPMENT-CONTENT.md#new-items)
- [Carried lights](DEVELOPMENT-GRAPHICS.md#lights-that-are-carried)
- [Wake's lost items](DEVELOPMENT-WAKE.md#wakes-lost-items-and-the-names-of-its-keys)
- [Defilers' scrolls](DEVELOPMENT-CONTENT.md#defilers-scrolls)
- [The leader's CHA at shops](DEVELOPMENT-CHARACTERS.md#the-leaders-cha-at-shops)
- [What shops pay](DEVELOPMENT-CHARACTERS.md#the-leaders-cha-at-shops)
- [Buying back magical items](DEVELOPMENT-CHARACTERS.md#buying-back-magical-items)
- [Leaving things in a body](DEVELOPMENT-CONTENT.md#the-champions-bout)

**World and travel**

- [Day and night](DEVELOPMENT-GRAPHICS.md#day-and-night-and-lights)
- [Travel time and waiting](DEVELOPMENT-RULES.md#travel-time-and-waiting)
- [Travel by the world map](DEVELOPMENT-SCREENS.md#travel-by-the-world-map)
- [The Merchants' Calendar](DEVELOPMENT-RULES.md#natural-aging)
- [Festivals](DEVELOPMENT-CONTENT.md#festivals)
- [A count for each place you search](DEVELOPMENT-INTERNALS.md#searching-junk-hay-and-wardrobes)
- [On into Wake of the Ravager](DEVELOPMENT-CONTENT.md#what-a-party-brings-into-the-sequel)
- [Wake's deadlines](DEVELOPMENT-WAKE.md#wakes-deadlines-on-the-games-clock)

**Saves, graphics and sound**

- [More saves](DEVELOPMENT-SCREENS.md#more-saves)
- [Saves under their names](DEVELOPMENT-SCREENS.md#more-saves)
- [Quick save, quick load and autosave](DEVELOPMENT-SCREENS.md#quick-save-quick-load-and-autosave)
- [A full disk or a damaged save](DEVELOPMENT-SCREENS.md#quick-save-quick-load-and-autosave)
- [The engine: GOG's DOSBox or DOSBox-X](DEVELOPMENT-INTERNALS.md#the-engine-gogs-dosbox-or-dosbox-x)
- [Picture and music](DEVELOPMENT-SCREENS.md#picture-and-music)
- [Game speed](DEVELOPMENT-SCREENS.md#game-speed)
- [What the party wears](DEVELOPMENT-GRAPHICS.md#what-the-party-wears)
- [Elves and half-elves](DEVELOPMENT-GRAPHICS.md#elves-and-half-elves)
- [The people's weapons](DEVELOPMENT-CONTENT.md#the-games-peoples-gear)
- [Magic items' icons](DEVELOPMENT-CONTENT.md#new-items)
- [Shadows](DEVELOPMENT-GRAPHICS.md#shadows)
- [Dust](DEVELOPMENT-GRAPHICS.md#dust)
- [See-through figures](DEVELOPMENT-GRAPHICS.md#see-through-figures)
- [Figures that move while they stand](DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand)
- [The sequel redrawn](DEVELOPMENT-WAKE.md#wakes-figures-and-furniture-redrawn)
- [Shattered Lands' screens and icons in the sequel](DEVELOPMENT-WAKE.md#shattered-lands-screens-and-icons-in-wake)

**New places and stories**

- [The Grey Isles](DEVELOPMENT-AREAS.md#the-grey-isles)
- [The City of Draj](DEVELOPMENT-AREAS.md#the-city-of-draj)
- [House Gazit's quest](DEVELOPMENT-CHARACTERS.md#house-gazits-second-half)
- [Celgor](DEVELOPMENT-CONTENT.md#celgor-in-the-arenas-opening-show)
- [Semyon](DEVELOPMENT-CONTENT.md#semyon)
- [The cooked vulture](DEVELOPMENT-CONTENT.md#the-cooked-vulture)
- [Life in the slave pens](DEVELOPMENT-CONTENT.md#the-games-script-bugs)
- [New creatures in the arena](DEVELOPMENT-CONTENT.md#our-creatures-in-the-arena)
- [The champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout)
- [Uses for leftover items](DEVELOPMENT-CONTENT.md#the-games-script-bugs)
- [Conversations brought back](DEVELOPMENT-CONTENT.md#restored-people-and-answers)
- [Make your own area](DEVELOPMENT-AREAS.md)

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
| `dos` | the Loader's helpers, and the patched copy of the game (`DSUNLOG.EXE`) with copies of its data; `PREPCACHE.JSON` notes what each copy was made from, so a copy whose game files, options and mod version are unchanged is kept for the next start instead of being made again. Some files in it are yours ([updating](SAVES.md#updating)): `RAVITEMS.GFF`, the items made for Wake of the Ravager when a party is taken across, and `sl-area-items.json` and `wotr-area-items.json`, the numbers of the items you made for maps of your own |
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

## Unverified

Read from the game's code and held by unit tests, but not yet seen in play. Take a line out once a
[playtest log](../playtest/logs) shows it.

- The script repairs past the slave pens taken from OpenDS's darkfix: Darkhold's triggers, the Lava
  Rifts ranger, Linara ([script bugs](DEVELOPMENT-CONTENT.md#the-games-script-bugs)).
- Script 46's "Who are you?" menu: Goodbye returning rather than arresting (from OpenDS's triage).
- Pehtucl's ambush making its five guards one by one, and the fountain's alarm zone taking in the
  passage (the save `fountain-user` loads with the ambush about to fire).
- Pick Pockets' timeout falling while the Loader is already moving the item ([picking
  pockets](DEVELOPMENT-CHARACTERS.md#picking-pockets)): a known race, not seen.
- An item deleted at 67401h (675B4h) when a new class can't use a piece and the pack is full ([the
  item watch](DEVELOPMENT-INTERNALS.md#the-item-watch)).
- A weapon that breaks: the check and its rolls are read from the game's code ([what the dice log can't
  tell](DEVELOPMENT-INTERNALS.md#how-the-dice-log-works)).
- The arena's 1000th trip ([the champions' bout](DEVELOPMENT-CONTENT.md#the-champions-bout)): as
  its script reads; the 5000th was played with the count set in memory.

## Acknowledgements

The project's credits are in [CREDITS.md](../CREDITS.md).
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
