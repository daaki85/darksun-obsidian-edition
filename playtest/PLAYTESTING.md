# Playing the game for a test: read this before every in-game test

This is Claude's guide to playing Dark Sun: Shattered Lands in a DOSBox with no screen, so that an
in-game test (a fix seen working, a screenshot for the docs) doesn't stall. Every rule here comes
from a test that got stuck.

**How to use it:**

1. Before every in-game test, read [the startup procedure](#startup-procedure) in full and follow it
   in order.
2. Then open the recipe for the job in hand: the [recipes](#recipes) on this page;
   [PLAYTESTING-FIGHTS.md](PLAYTESTING-FIGHTS.md) and [PLAYTESTING-SPELLS.md](PLAYTESTING-SPELLS.md)
   for fights and spells; [the route](ROUTE.md) when the party has to get somewhere; and [the research
   recipes](RESEARCH.md) when a test needs memory written or the game looked into (memory edits for a
   test, sounds, the picture store, frame rate, the picture and the music device, the game's scripts,
   DOSBox-X, the recompiled program, Wake of the Ravager).
3. **After every play, add what you learned** ([after a play](#3-after-a-play)).

The guide and its tools live in `playtest/`, outside `obsidian-edition/`, so they never ship in a release zip. How things were found,
the incidents behind the rules and the ways given up are in [HISTORY.md](HISTORY.md), by topic and with dates.

[TOOLS.md](TOOLS.md) lists every tool with what it does (made from their headers by `tools_index.py`). Each finds its paths by itself
(`env.sh`, `paths.py`): the repository, a work folder for screenshots and logs (`PLAYTEST_WORK`, default `/tmp/playtest`) and the
extracted game (`DS_GAME`, default `$PLAYTEST_WORK/inst`). Nothing in the work folder is kept. This guide calls the work folder `$WORK`, as
the tools do. A shell you type in doesn't have that name: type `$PLAYTEST_WORK` there.

# Startup procedure

## 1. The rules

1. **Keep a test log the user can read, and send it as it fills.** Write it in the work folder as
   you go (what's under test, each step, what was seen), and send it at each milestone and when
   stopping (with SendUserFile, where the session has it). At the end copy it to
   `playtest/logs/DATE-what.md` and commit it ([the logs' index](logs/README.md)).
2. **Plan the route first.** Know where the thing under test is and how the party gets there:
   the cluebook (`Cluebook.PDF` in the game folder: `pdftotext -layout`), the walkthrough ([a
   walkthrough](#the-walkthrough)), the scripts (`dec.py`, the triggers in the region's MAS
   script), the region's entities (ETAB in `RGNxx.GFF`), and [the
   route](ROUTE.md#the-route-through-the-story). Don't assume a place is reachable from a new game:
   check what the story requires (the slave pens' sewer grate, for one, is behind the stalker pen's
   secret door).
3. **Start from a saved game past the parts you don't need**: `sh loadsave.sh NAME` loads one of
   `playtest/saves/`; [its README](saves/README.md) lists them all (`pens-after-arena`, the slave
   pens just after the arena, is the usual start). None came with the game. **Save at every
   milestone** ([saving](#saving-from-the-games-window)) and add the save to `playtest/saves/` with a line
   in its README, then commit: replaying the arena took most of a day.
4. **Never `pkill -f` or `pgrep -f | kill` a pattern your own command line contains**: it kills the
   shell running it (exit 144; [it happened twice](HISTORY.md#the-shell)). Kill by pid, found by a
   pattern your command line can't match (`pgrep -f "sh [l]eavearena.sh"`), then `kill PID` in a
   command of its own, with nothing else in it. And stopping a background task can leave its
   children running: check with pgrep afterwards.
5. **Never cut steps out of a bigger script with sed**: its header may restart the whole game.
   Use the small tools.
6. **Every step gets its own `timeout`**; long runs go in the background and are followed through
   the watchdog's Monitor, not by sleeping.
7. **Escape with nothing open brings the game menu** (in a game without the mod, EXIT: SAVE GAME?), and a click after that can open one of
   its screens: Escape again closes it ([keys](#keys)). **A script never presses a bare Escape**: `closescreen.py` (`closescreen.py rav` for
   the sequel) presses it only while a screen, window or menu is up, so it can follow any key that may have opened one.
8. **Never save after a memory edit made for a test** (levels, HP, Move, spells taught, items or
   classes written): restore anything raised in memory before saving or stopping. **The game now
   saves by itself** (an autosave 4 seconds after an area change or a fight's end, F5 a quick
   save): before a test that edits memory switch both off, or fight with `PT_NO_EDIT=1` ([quick
   saves and autosaves](#quick-saves-and-autosaves)).
9. **The look pointer pauses the game** (the user's): while the eye is the pointer, the game's time
   doesn't run (no Kurzak's call, no alarm, nobody moving). Put the walk arrow back (`pointer.py
   walk 60 150`) as soon as a look or a rest is done; a wait with the eye up waits for nothing.
10. **The game's and Wake of the Ravager's installers and the walkthrough are the user's own
    copies**: never fetched from a public link, never linked from or committed to this repository
    (it is public; a public link to them is piracy, the user's word, 2026-11-11). They come from
    the user's **private** repository `daaki85/darksun-installation-files`, checked out beside this
    one (`$INSTALL` in env.sh, default `../darksun-installation-files`; `PT_INSTALL_FILES` to name
    another; attach it with `add_repo` if the session lacks it); nothing from it is committed here
    ([why the links are gone](HISTORY.md#the-games-installer)).
11. **A DOSBox shared with another agent**:
    - **Take the lock for the whole session** (`/tmp/playtest/dosbox.lock`) with a background `flock ... -c 'while [ -e HELDFILE ]; do sleep
      2; done'`; removing HELDFILE releases it. Each Bash call is a new shell, so `exec 9>` doesn't last. Wait for a busy lock with one
      `flock -w 1500`, never a polling loop. **While your holder runs, don't take the lock again in a step**: the step would wait for your
      holder until its `timeout`.
    - **Start Xvfb before you take the lock.** Everything that `start.sh` or `ravstart.sh` starts inside it keeps it (Xvfb, DOSBox, the dice
      log: [an Xvfb once held it for an hour](HISTORY.md#the-shell)); `lslocks` and `ls -l /proc/PID/fd` show who has it. End a session by
      killing its DOSBox and dice log by pid.
    - **Stop only what you started.** Never kill a process that you can't prove is yours. The start scripts record their emulator and logger in
      the work folder and check them before they stop either.
    - **After a pause every lock holder is gone with DOSBox**, but their marker files stay (`*.held`, `*.locked` in the work folder): check
      `pgrep -a flock`, not the files.
    - **A dice log is not under the lock.** Another agent's can attach to your DOSBox and write other rules into the helper: check that the
      helper's rules word (header +170) is the one your run set before you trust a run of a rule.
    - Use a different work folder and display for [a second game](#a-second-game-beside-the-shared-one).

## 2. The checklist

Run these in order, from `playtest/`, at the start of every test and again after any pause.

1. **The environment.** `export PLAYTEST_WORK=/tmp/playtest DISPLAY=:55` (the kit's tools set `DISPLAY` themselves; a loose `xdotool`
   command without it says "Can't open display"). Check `command -v dosbox` and `$PLAYTEST_WORK/inst/DSUN.EXE`. If either is missing,
   [set the container up](#setting-up-a-container) first.

   **DOSBox dies when the session sits idle**, and a restart of the session takes Xvfb with it. After any pause run `pgrep -x dosbox` and
   `pgrep -x Xvfb` before the next step, and don't leave a test half done across a pause. `start.sh` starts a lost Xvfb again; by hand,
   `setsid nohup Xvfb :55 -screen 0 1024x768x24 &`. When something hangs: [a display or a DOSBox that hangs](#a-display-or-a-dosbox-that-hangs).
2. **Start the game: `sh start.sh`.** Xvfb `:55`, the Loader's patched game
   (`prepare_patched_game`, so a rebuild is a restart), DOSBox, and the Loader's dice log
   (`$WORK/dice.txt`). **It does not assemble the helpers**: after a change to `dsclog.asm` or
   `dsclog2.asm`, run nasm first (DEVELOPMENT.md's two lines) or the game runs the old `DSCLOG.EXE`
   (and `buildcheck.py` passes, comparing memory with the old EXE: [an hour
   lost](HISTORY.md#builds-and-tests)). It restarts the emulator and logger recorded for this work
   folder. `loadsave.sh` (next) runs it itself, so start.sh on its own is for a new game
   (`topartyfight.sh`) or the creation screen.
3. **Load a save: `sh loadsave.sh NAME`** ([loading and saving](#loading-and-saving); the saves:
   [saves/README.md](saves/README.md)). It clicks past the title, loads the save as slot 1 and
   prints `state.py` once loaded.
4. **Check the window is 320x240** (`xdotool getwindowgeometry`). The window is 640x400 until a
   save is loaded; with no `obsidian-edition/settings.json` the Loader's default is 960x720
   (window_scale 3). start.sh sets `window_scale` 1. The pixel checks (msgbox.sh, levelup.sh,
   panel.sh) go through pixmatch.py, which samples a bigger grab down to 320x240 first; what needs
   320x240 is the tools that read a raw grab at the game's coordinates (figcheck.py, walkprobe.py,
   figwatch.py, ghostturn.py), which at 960x720 read the wrong pixels ([the
   story](HISTORY.md#the-window-size-and-pixel-checks)).
5. **Check the build under test is in place**, after every restart (memory edits are lost on any restart). The game runs
   `obsidian-edition/dos/` (GPLDATA.GFF, DSUN.EXE's patched copy...).
   - For a DSCLOG change, **`python3 buildcheck.py`** ([what it compares](#what-buildcheckpy-compares)). With the Isles' and Draj's maps
     installed it ends "NOT THE BUILD" on a good build, because it doesn't count the maps' item types and names: look at its lines for the
     routines and the vectors.
   - For a DSCLOG2 change (Wake of the Ravager), **`python3 ravtail.py`** with the sequel running: the helper's tail where its header says, its
     tables as built, and what the Loader has written in its buffers ([DSCLOG2's segment, tail and
     install](../obsidian-edition/DEVELOPMENT-INTERNALS.md#dsclog2s-segment-tail-and-install)). The sequel's DOSBox runs
     `dos/DSCLOG2.EXE` as it was when DOSBox started: after a rebuild start it again (`ps -o lstart= -p $(cat $WORK/rav.pid)` against the
     EXE's time).
   - For a script change, decode the built copy (`GPLDATA=../obsidian-edition/dos/GPLDATA.GFF python3 dec.py SCRIPT LO HI`) and see the
     change there before you trust anything in play. `dec.py` stops with "unknown term" when LO falls inside a command: start it at a
     command, or decode the whole script with `dsloader.gpl.load_scripts` and `decode`.
   - Comparing two builds, and running changed Loader code: [builds, the Loader and the tests](#builds-the-loader-and-the-tests).
6. **Start the watchdog: `sh guard_start.sh`**, then a Monitor on `$WORK/guard.log` (grep
   `STUCK|GONE`, with `tail -n0 -F` so old lines don't fire) for the whole test. Stop it (`kill
   $(cat $WORK/guard.pid)`) before going idle. The log keeps earlier runs' lines: read the times
   before believing one. A level-up screen shows as STUCK ([level-ups](#messages-questions-and-level-ups)).
7. **Start the test log** in the work folder ([rule 1](#1-the-rules)): what is under test, the
   build, the save, and from here each step and what was seen.

## 3. After a play

**After every play, add everything learned to this guide** (the user's standing instruction), not only the stalls: every control, screen,
message, map position, route step, timing, script detail and tool change found while playing. Put each where it belongs, as current
practice, and the incident behind it with its date in [HISTORY.md](HISTORY.md). Then commit and push. Do it at each stop, not only at the
end: a pause can lose the container.

1. Stop the watchdog; restore anything raised in memory.
2. Send the test log; copy it to `playtest/logs/`, add its line to [logs/README.md](logs/README.md),
   and commit.
3. **Water**: whenever a play reaches a new area, note in the test log and in [ROUTE.md's water
   section](ROUTE.md#water-for-resting-an-idea-for-later) where water, jugs or waterskins are.
4. Add any new kind of stall to this guide (where it belongs, or a numbered rule in
   [Fights](#fights) for a fight stall, with the test), and any new tool to this folder (a header
   comment whose first sentence says what it does, then `python3 tools_index.py`), then commit and
   push both. Edit these files at a unique anchor (assert one match, or cut at the last one): a cut
   at the first of two like lines [once lost a test log's last
   parts](HISTORY.md#the-guide-and-the-kit).
5. **Other sessions push to `obsidian-edition` too**: `git fetch origin obsidian-edition` and `git
   rebase origin/obsidian-edition` before every push, read what changed in `playtest/`, and keep both
   sessions' lessons.

# Recipes

## Setting up a container

1. Packages: `dosbox Xvfb xdotool imagemagick innoextract poppler-utils nasm python3-tk
   python3-pil.imagetk`, and `pip install capstone unicorn numpy` (check with `command -v`; the environment's setup script installs
   most of them, below).
2. The game: `sh setup_game.sh` extracts the GOG installer with innoextract into `$DS_GAME`, from
   the private repository's checkout ([rule 10](#1-the-rules)): the scripts run its `join.sh`,
   which puts both installers in `$WORK/dl` (the Ravager's in three parts there, GitHub taking files
   up to 100 MB) and checks them against its SHA256SUMS. Without the checkout, put the installer at
   `$WORK/dl/sl.exe` (or name it in `PT_SL_INSTALLER`); the script stops with a message when it has
   neither. **A bare `innoextract` has no `DARKSAVE.GFF` in the game folder** (GOG's install puts
   `__support/save` in `cloud_saves`, which its DOSBox overlays on C:; Linux's DOSBox 0.74-3 has no
   overlay mount), and the game quits at START GAME with "DARKSAVE.GFF to DARKRUN.GFF failed" in
   `dos/GAMEEND.TXT` (and leaves DARKRUN.GFF empty): `setup_game.sh` copies `__support/save/*` into
   the game folder. Don't make a `cloud_saves` folder here: the Loader then writes the overlay
   mount, which this DOSBox refuses.
3. **The environment's setup script:** the user's cloud environment for this repository installs
   `innoextract nasm dosbox xdotool`, `pip install capstone unicorn`, and runs `setup_game.sh` and
   `setup_ravager.sh` when the container is built fresh; they find the installers in the private
   repository's checkout when the session has it (the environment's Repositories list must include
   it: a setup script can't fetch a private repository itself), and otherwise stop with a message.
   If the game is missing in a new session, attach that repository (`add_repo`), clone it beside
   this one and run `setup_game.sh`.
4. **A fresh container by hand**, if the setup script didn't run: `apt-get update`, then install
   `dosbox xdotool innoextract nasm` (`Xvfb`, ImageMagick, poppler were there). Then the private
   repository's checkout beside this one (or the installer at `$WORK/dl/sl.exe`, 22 MB) and
   `setup_game.sh`.
5. **No DOSBox to be had** (a cloud environment whose network policy blocks the Ubuntu archive:
   `apt-get` fails): try `apt-get install dosbox xvfb xdotool imagemagick` once more first, then play
   on a GitHub runner instead. A workflow on the work's own
   branch (`on: push`) checks out the private repository with `INSTALL_FILES_TOKEN`, installs the
   packages in a retry loop (the runner's mirror gave 503s), sets `kernel.yama.ptrace_scope=0` (the
   tools read DOSBox's memory), unpacks both games with `.github/scripts/ci_games.sh`, and drives the
   usual tools under Xvfb; it prints only the dice log and the helper's variables, and deletes the
   games at the end. Remove the workflow before the pull request merges. The gythka's
   [workflow](logs/files/2026-11-30-playcheck-gythka.yml) is the template (a fight in each game).

6. **The player's own start on Linux** (`python3 -m dsloader play --game-dir FOLDER --dosbox`, or the window's Play
   buttons: the real launch, locks, saves' copies and crash reports, which `start.sh` goes round): in a copy of the
   game's folder, put a copy of `/usr/bin/dosbox` at `DOSBOX/DOSBox.exe`. A script there that runs dosbox won't do: the
   process is then named otherwise than the lock file says, so the Loader takes the game as gone. On Dark Sun Recompiled
   `--recompiled .../build/cmake/dsun`, with a link `build/cmake/build` to `build/`, where it looks for its builds. A first
   start prepares the files for 20 to 60 seconds: wait for `play.log`'s "follows" line, not for a number of seconds.

## The walkthrough

`sh setup_guide.sh` makes the user's copy of the walkthrough (from the private repository's
`guide/`, or put at `$WORK/guide/kibbitz.html` by hand) into text, `kibbitz.txt`, to search (`grep
-n -i caravan`): where things are, who sells what, quest steps and talk choices ("2-4-2"), region
by region. Someone else's work: never commit it ([rule 10](#1-the-rules)). Weigh it with the
game's data: it is one player's account.

Wake of the Ravager's walkthrough (the user's copy, already text) comes the same way, from the
private repository's `guide/wake-of-the-ravager-walkthrough.txt` to `$WORK/guide/ravager.txt`. The
sequel itself: `sh setup_ravager.sh`, the user's GOG installer (from the private repository, or put at
`$WORK/dl/rav.exe`), into `$WORK/rav`; it plays in DOSBox by [its recipe](RESEARCH-RAVAGER.md#wake-of-the-ravager).

A second guide to each game, gibberishh's, comes with them: `$WORK/guide/sorcerers-sl.txt` and
`sorcerers-ravager.txt`. The private repository's `guide/sorcerers/` also has the guides' numbered maps
and their pages (open `darksun1/index.html` or `darksun2/index.html`): look there for where on a map
something is. A number in the text ("the door at 1") is a mark on that chapter's map.

## Loading and saving

### Loading a save

- **`sh loadsave.sh NAME`** loads a save from `playtest/saves/` into a game it starts. `loadquick.sh [ROW]` starts the game and
  loads a row of the QUICK page, with the folder's `CHARSAVE.GFF` and `DARKSAVE.GFF` as they are.
- **By hand**: two clicks on the title, then the main menu: START GAME, CREATE CHARACTERS, LOAD SAVED GAME (170, 109) and EXIT TO
  DOS. The LOAD screen lists the slots: click one (100, 46), then LOAD (253, 46). Check a shot before each click that the pointer
  is on the thing you mean: the 320x240 window stretches the game's 200 rows. In the sequel L opens the load list from the title
  menu ([a named save put back](logs/2026-12-01-named-save-restore.md)).
- **A wrong row**: in a game just started the window opens on its page's first row. A save in slot 2 alone therefore leaves LOAD grey
  until its row is chosen (a click at y 57, or Down). With a new helper, load from slot 2 once too.
- **While a map is read the party's records hold an older copy.** It takes some 6 seconds, and DS:0BC9h is then 4 (Wake of the
  Ravager: DS:0DABh). A tool that reads the sheets waits until it is 1 ([playthrough](logs/2026-12-24-playthrough-isles.md)).
- **A line in the log is not the change**: read the value back from the game's memory some seconds after the line. The game can
  put the party's sheets back as a map is read in (a birthday's new age was told, then lost, 2026-12-24).
- A save made in DOSBox loads on the recompiled program and the other way round ([the recompiled
  program](RESEARCH-CODE.md#the-recompiled-program-as-the-target)).
- **The stock game**, with no Loader and no dice log: [the unchanged game](RESEARCH-CODE.md#the-unchanged-game).
- A program that ends by itself (code 0, no error) seconds after a load is a build from before 3.0.0
  ([the exit mark](logs/2026-12-25-exit-save-mark.md)).

### Saving from the game's window

- **F1 opens the SAVE window, and the game goes on after the save**: the way to save in the middle of a test. Click a row (the
  first at 120, 46), type the name, click SAVE (253, 46), then click once for GAME SAVED. It works on the map with nothing else
  up. A key pressed with a message box up is lost, so run `dismiss.sh` first, and look at a shot before you click: a click with no
  window up walks the party.
- **F3, or Exit in the game menu, quits after the save.** It asks EXIT: SAVE GAME? (SAVE, QUIT, CANCEL). S opens the same SAVE
  screen, and after GAME SAVED the game ends: start again with `loadsave.sh`. QUIT ends DOSBox. The screen's EXIT (253, 66) closes
  it with nothing saved, and the game goes on.
- **The files**: slot 1 is `SAVE01.SAV` in the game folder (50 to 160 KB, by how far the game is), and `CHARSAVE.GFF` and
  `DARKSAVE.GFF` are written with it. Keep all three ([saves/README.md](saves/README.md)).
- **The places in the window**: the rows are 11 apart from y 46 (row 5 at 90, row 7 at 112). The page buttons are at x 253, from
  PAGE 1 at y 76-87 to QUICK at 165 (drawn 18 under their y in `savepages.PAGE_Y`). The window opens on the page and the row last
  used; after F9 the helper puts the earlier ones back on the map's next pass ([F9, then F1](logs/2026-12-26-f9-then-f1.md)).
- **Click there with `click.py` and type with plain `xdotool type`**, the window focused first (`xdotool windowfocus`).
  `xdotool mousemove --window W X Y click 1` closed the window instead of picking a row, and the keys typed after it went to the
  map ([typed %](logs/2026-12-28-typed-percent.md)).
- **The name field keeps the slot's old name**, and typing goes in front of it (KURZAK DOORPENS). Backspace does nothing from the
  start: press End, then Backspace enough times, then type. An empty row (the second, `click.py 120 57`; the sequel's
  `ravclick.py 127 57`) gives an empty field.

### Quick saves and autosaves

F5 on the map saves to `SAVQ01.SAV` to `SAVQ05.SAV`. F9 opens the LOAD window on the QUICK page, where Return loads the newest.
An autosave goes to `SAVQ06.SAV` to `SAVQ10.SAV` 4 seconds after an area change or a fight's end, but not for a fight that ends
within 60 seconds of the last autosave (`quicksave.AUTO_GAP`). The dice log does all three, so `start.sh`'s game has them.

**Before a test that edits memory, switch them off** (rule 8): they save the game as it stands.

- Put `"quick_save": false, "autosave": false` in `obsidian-edition/settings.json` after `start.sh` has written it, then restart
  the dice log. `startat.py` switches them off by itself: turn both on again before a test of F5.
- When the autosave after a fight is what you test, fight with `PT_NO_EDIT=1 sh fightout.sh`, which changes no foe's hit points.
- With `quick_save` off, F9's window opens on the ordinary saves and Return loads `SAVE01.SAV`: copy the wanted save there.

What to know when you test them:

- **They need the game's folder in the Loader's lock file.** `start.sh`, `ravstart.sh` and `start_dosboxx.sh` put it there
  (`notegame.py`). For a game started another way run `notegame.py PIDFILE FOLDER`, with `recompiled` after it for Dark Sun
  Recompiled (`start_recomp.sh` and `ravload_recomp.sh` do that).
- **Old files stay**: `loadsave.sh` copies only slot 1, so the folder keeps the last play's `SAVQ*` files. Delete them, and
  `quick-saves.json` beside them, for a test that counts them. That file holds their order, whatever their dates say.
- **DOSBox lists a folder once**: a save copied in while the game runs isn't in the LOAD window until DOSBox starts again.
- **A save to keep** in `saves/` is made with F1: a quick save or an autosave doesn't write `DARKSAVE.GFF`.
- F5 and F9 within one pass of the dice log (0.25 s): the F9 is dropped. Wait a second between them.
- F9's window opens about half a second after the key, once the combat log is off the screen. Look at it with the log shown
  (`panel.sh show`), and with the party on a long walk. DS:0BC9h stays 1 under it.
- End a test with the window shut (Escape). A dice log started with it still up draws the log and the map's tiles over it.
- A save takes 0.34 s, and the game stands still for it. A save in a fight is refused (`qsave.py`: "refused: a fight"). With a
  talk or a window up the request waits.
- A game saved on the skimmer lands by itself some 8 seconds after it is loaded.
- **The tools**: `qsave.py SLOT [NAME]` asks for a save on the QUICK page as the Loader does, and times it, and `qsave.py load` opens the LOAD window.
  `qsave.py state` prints the keys, the counts, the request, DS:0BC9h (1 on the map, 2 with a window, a talk or a screen up) and
  the game's memory. `qsave.py keys FFFF FFFF` gives F5 and F9 back to the game (`3F00 4300`: to the mod).
- **The arena with no memory edit**, for the autosave on an area change, and Scar's trip from a save: [into the arena from the
  pens](ROUTE.md#into-the-arena-from-the-pens).

### Comparing and changing saves

- `savediff.py A.SAV B.SAV [-v]` compares two saves chunk by chunk and prints each one's name and journal id (`SAVE` 30, words
  198-199).
- **Two saves of the same moment**: put the look pointer up (`pointer.py look`), so that the clock stands still, run
  `qsave.py 1 NAME`, then save with F1. The two differ only in `STXT` 1 and six words of `SAVE` 1 (the map objects' picture slots,
  which a window lets go of as it opens).
- **Other values in a save, with no save after a memory edit**: change a copy of its file in the work folder, never a file in
  `saves/`. Find the chunk's bytes in the file (`read_gff`, then `bytes.find`) and write the words with `struct.pack_into`. Copy it
  into the game folder with its `CHARSAVE.GFF` and `DARKSAVE.GFF`, and follow `loadsave.sh` from `start.sh` on. The global numbers
  are `SAVE` 30's 400 bytes.
- **The sequel's party** the same way: `SAVE` 5 (creatures), 6 (sheets), 20 (known spells, 15 bytes a member) and 23 (spell
  slots, 34 bytes a member, the wizard's level L at +11+L). [One made so](logs/files/2026-12-28-mislead-save.py) has spells and 600
  hit points, and may save in play.
- **The journal** writes `obsidian-edition/Journal/journal.jsonl` while the dice log runs: delete it before a test that counts its
  entries. `follow.py 29` from `pens-after-arena` makes Kurzak's two speeches at his stop, two entries.
- **The game's global numbers** (far pointer DS:1356h) could be read every time in the pens, out of a fight.

### A second game beside the shared one

For a play while the shared DOSBox is busy. It has a work folder, a copy of the game and a display that nobody else uses.

1. Make a scratch folder with a copy of the kit (`playtest/`) and the tree's `obsidian-edition` linked beside it. Make the copy
   again after every change to the tree.
2. Put a copy of the game in the new work folder (`$PLAYTEST_WORK/inst`, or set `DS_GAME`): `loadsave.sh` copies the save there.
3. Set `PT_DISPLAY` (`:56`), which `env.sh` and `paths.py` read.
4. `start.sh` then starts an Xvfb on that display, DOSBox and the dice log, and stops only what the work folder's pid files name.
   In the copy, have it start DOSBox under another name: a copy of the program (`dbq`), with `SDL_VIDEO_X11_WMCLASS=dosbox` so
   that xdotool finds its window. `helpervars.py --sl`, `onfeet.py`, `restvars.py` and `thingkinds.py` pick the newest process
   named dosbox, whichever game they are meant for.
5. Run the tools through a wrapper that sets `PLAYTEST_WORK` and `PT_DISPLAY` and changes to the copy's `playtest/`
   ([an example](logs/2026-11-18-integration.md)).

- `pgrep -a dosbox` also lists another agent's `dosbox-x`; `pgrep -x` tells them apart.
- `pacerec.sh`, `picstart.sh`, `start_stock.sh`, `ravstart.sh` and `ravmsgtime.py` name `:55` themselves: they are the shared
  game's only.
- **A switch on and off in one game**: a small script that starts only the copy's dice log again, by its pid file, with a setting
  changed ([squares in reach](logs/2026-11-18-squares-in-reach.md)).
- **The Loader's settings are one for each checkout** (`settings.json`, `dosbox_dicelog.conf`, `game.lock`): two games that need
  different settings, or quick saves in both, need an `obsidian-edition` each.
- **A control run with the old Loader**: link the kit's `obsidian-edition` to a detached `git worktree` of
  `origin/obsidian-edition`, which has its own patched files and `settings.json`, and take the same steps. Remove the worktree after
  ([an example](logs/2026-11-25-xp-held-at-cap.md)).
- Wake of the Ravager: [its recipe](RESEARCH-RAVAGER.md#its-loading-and-walking).

### Saves for special tests

- **Kraxis** ([log](logs/2026-12-18-kraxis.md)): `sh loadsave.sh kraxis`, then `python3 click.py 24 104` with the camera at 0,512,
  and answer Yes. The party starts with flag 270 set and 272 clear; the first wave sets 272 and the new commander sets 396.
  `kraxis-old` has the commander saved without the sword: check that 272 is set and 396 clear. For the ending without a fight set
  `python3 gameflags.py n49=3` before the click, with saving off. Wait until after the movie to read the item labels.
- **Saves that are only in the cloud**: build [this library](logs/files/2026-12-27-cloud-only-saves.c) with `gcc -shared -fPIC -o
  cloudoff.so FILE -ldl` and put it in the Loader's `LD_PRELOAD`, with `CLOUD_OFF` naming a list of the files. For the sequel fill
  the list after the start: it doesn't start with a save it can't read. The sequel has no `cloud_saves`, so put a save's
  `DARKRUN.GFF`, `CHARSAVE.GFF` and `DARKSAVE.GFF` in the game's folder yourself ([the
  play](logs/2026-12-27-quick-saves-and-old-map-names.md)).
- **A start as RecompLauncher makes it**: `RECOMPLAUNCHER_DATA` names its data folder and `DS_LOADER_SAVES` the `saves` folder in
  it. Recompiled holds on to the output of the shell that started it: send that to a file, or a pipe after it waits for ever.
- **A player's own map**: [this script](logs/files/2026-12-27-own-map.py) makes one. The sequel's area names hold 15 letters at
  most. Put its trigger on open floor on every side of the landing square, because the leader stops at the first pedestal.

## Reading the game

### Its state and the log

- `python3 state.py [FLAG...]` prints whether a fight is on, whose turn it is (0-3 the party), the region, the leader's place on the map,
  the camera, and any game flags (`state.py 11 505`).
- **`$WORK/dice.txt`, the dice log**, is the most reliable record of what happened: every roll, every line of talk and narration
  (`[Narration] ...`, `[The Announcer] ...`), menus with their choices, and "Message: NO PATH FROM HERE". Read its tail after each
  action. It doesn't repeat a `Message:` line that is the same as the last one.
- **A game flag reads as 0 while the flags have no place in memory** (their pointer, DS:1352h, is null at times, as in the arena outside
  a script's run). Check `gd.flags_ready()` before believing a 0; `state.py` prints `flags ?` then
  ([an example](HISTORY.md#flags-that-read-0)).
- **The parts of an AC**: run the dice log with `--all` in place of the one running. Each AC the game works out gets a line "AC of X
  against Y: 8 (base 10, armour -1, DEX -1, other +0)".
- **A dice log that writes nothing** (`rolog.py`): for trying changed dice-log code on a game whose Loader belongs to another session. Run
  it into a file of your own. Its pending rolls ("Dice: ...") and the Loader's come seconds after the lines around them, so read the
  order with care. `--d20` shows each 1d20's caller code and frame.
- **Every HP change with its time** ([the script](logs/2026-11-10-held-damage.md)): a loop that reads each fighter's HP every 10 ms shows
  falls that the dice log's lines merge or put in another order, such as a poison landing after the next attack's line.
- **A blow from outside a fight is struck before the fight begins** (`orderwatch.py` reads `fight_on` and the dice log every 10 ms).

### Pictures and pixels

- `sh shot.sh OUT.png` takes the game's 320x200 picture. Look at one before any key that could do harm, and whenever a step didn't do what
  it should.
- **Two picture sizes**: `shot.sh` saves 320x200, but a grab of the window (`import -window`, which msgbox.sh, panel.sh and levelup.sh use
  for speed) is 320x**240**. A pixel at y in the first is at y x 1.2 in the second. Take a pixel's place from the same kind of picture as
  the check uses ([panel.sh once read the wrong row](HISTORY.md#the-window-size-and-pixel-checks)). In a window of 960x720 divide x by
  3 and y by 3.6 for `click.py` or `ravclick.py`.
- **Grab the window, not the screen**: `import -window $(xdotool search --class dosbox | tail -1)`. The sequel's 640x480 window doesn't
  sit at the screen's corner after `ravload.sh`, and two games on one display cover each other's grabs.
- **Pixel checks** go through `pixmatch.py`, which allows 3 in each colour, and a row either way for the recompiled program. It uses PIL,
  or ImageMagick where PIL is broken.
- **One walking or fighting picture of an outfit, held still**: `outfitpose.py OBJECT=FIGURE:OUTFIT:POSE`, in both games, with `PT_CODE`
  for the build before a change. The party's close ranks hide some members (in the sequel object 300): put the figure to look at on 305
  or 308 ([log](logs/2026-12-22-outfit-pixels.md)).
- **A dressed figure against the Loader's copy**: `outfitlive.py`. In a crowded fight in Tyr check both banks in OBJEX2.GFF against
  `Sources.pictures` for the gear in `RavDresser.wanted()`. In the sequel `ravinvfig.py FIG C1 C2 C3 [RACE]` changes the figure and the
  classes of the member named in `$WHO`, and the Loader redraws them at once.

### Its memory and code

- `live.py`, which the Python tools run with `exec`, gives `g` (memory), `ds` and `gd` (the Loader's GameData), `CAMERA` (DS:1178h) and
  `POINTER` (DS:A133h). A script outside `playtest/` that runs it first needs `sys.path.insert(0, PLAYTEST)` and `__file__` set to
  live.py's path.
- `symread.py NAME...` reads DSCLOG's variables by name. It prints the first four bytes in memory order, not a number: `game_mask
  7f008102` is the word 007Fh.
- `rec.py [FIRST LAST]` prints creatures' combat records in hex, to find a field. More of the game's memory: [memory edits for a
  test](#memory-edits-for-a-test).
- **Which code reads or writes a value**: `python3 dbxdebug.py start /path/to/dosbox-x` runs the stock game in a DOSBox-X with a debugger,
  a game of its own on display :57 with no Loader. `dbxdebug.py cmd BPM SEG:OFF`, `cmd RUN`, then `cmd EV CS IP` stop it at the change and
  say where (`BPINT`, `BP` and `MEMDUMP` work too); `stop` ends it. The build and its traps: [a game in
  DOSBox-X](RESEARCH-CODE.md#a-game-in-dosbox-x).

## Builds, the Loader and the tests

### Running changed code

- **Changed Loader code in a running game: restart only the dice log.** Stop it by its pid, then run `python3 -u -m dsloader dicelog
  >> $PLAYTEST_WORK/dice.txt` from `obsidian-edition` under `setsid nohup` (`--pid PID` names the game's process when more than one
  runs).
- **Check that the old dice log is really gone** (`pgrep -af "dsloader dicelog"`). One started by `setsid nohup` inside a shell in the
  background runs on after the job shows Done. Two then write every line twice and both write the game's memory
  ([log](logs/2026-11-25-ravager-blast-log.md)).
- **Another session may be changing the helper**: assemble `dos/dsclog.asm` to a scratch file and `cmp` it with `dos/DSCLOG.EXE`
  before a run with the repository's Loader. If they are the same, the build is fine to run.
- **A scratch copy of the mod**: `git archive HEAD | tar -x -C DIR`, the game copied to a `PLAYTEST_WORK` for it, and the tools run from
  `DIR/playtest` (`start.sh` takes the Loader beside the kit). For a merged build a second worktree does the same (`git worktree add
  DIR HEAD --detach`).
- **A queue of runs**: never edit a shell script while it runs, because `sh` reads it as it goes. Write a new file. In a run script keep
  the arguments in variables before any `set --` in a loop, which replaces them.
- **A clean install from the release zip** ([log](logs/2026-11-10-pre-merge-checks.md)): make the zip as the Release workflow does (`git
  archive --format=zip ... HEAD:obsidian-edition`) and unpack it as `obsidian-edition/` beside a copy of the kit (`git archive HEAD
  playtest | tar -x`), with a fresh game in its `PLAYTEST_WORK/inst`. That kit's `start.sh` and `topartyfight.sh` run the zip's Loader.
- **A start with only one game in reach stops at a question**, because the mod needs both ([log](logs/2026-12-26-both-games.md)). Put the
  two folders side by side, or set `game_dir` and `wotr_dir` in `settings.json`. `start.sh` and a `--headless` run are not asked. To see
  the question, use copies in folders apart from each other. In Recompiled's message boxes move the pointer first, then hold the button
  for 0.2 s: a plain click is missed.
- **A DSCLOG routine tried on the live state**: read the memory (`g.read(0, 0x110000)`) into Unicorn, with CS the helper's segment (its
  header is found by `dicelog.HDR_SIG`, less the header's offset in the image), DS the game's, and a HLT at the return.
- The kit drives the recompiled program as well (`PT_TARGET=recomp`, `start_recomp.sh`): [the recompiled
  program](RESEARCH-CODE.md#the-recompiled-program-as-the-target). Wake of the Ravager: [its builds and
  tests](RESEARCH-RAVAGER.md#its-builds-and-tests).

### What buildcheck.py compares

- **The helper's code**: 40 bytes of a set of routines in memory against `dos/DSCLOG.EXE` (name others to compare them). It compares code, not
  the whole image, because the variables in it differ once the game runs. If one routine alone says DIFFERS with the EXE the same as a fresh
  build, [see HISTORY](HISTORY.md#builds-and-tests).
- **The vectors**: every hooked one in segment 0 points at its handler ([two probes on one vector](HISTORY.md#two-probes-on-one-vector-target-ac-255)
  once made every attack's AC 255).
- **The tail's segment and data**, from `kit_names` to `scr_to`.
- **The game's item types and names** in memory, against the Loader's copy of GPLDATA (`itemtables.py`).
- **Two differences that are none**: `label_put`, for its `panel_dirty` is a variable, and the tail's `kit_names`, which the Loader writes.

`ghostchk.py` shows that the see-through block is there. To read the helper by hand take the offsets from [its
segment](../obsidian-edition/DEVELOPMENT-INTERNALS.md#dsclogs-segment) and [the far
block](../obsidian-edition/DEVELOPMENT-INTERNALS.md#the-far-block): the far block's data read at the helper's segment are stale bytes. The
sequel's variables: `ravtail.symbols()`, its `image` section, at the INT F5h vector's segment.

### Comparing two builds

- **In play** the dice differ from run to run, even from the same save. Compare the dice log's lines by their form (the THAC0 and the
  damage parts), not roll by roll, or run both builds in the unit tests' emulator
  ([log](logs/2026-11-19-free-dsclog-room.md)).
- **Their memory or their screens**: write the old helper over the new one for one load (`git show
  origin/obsidian-edition:obsidian-edition/dos/DSCLOG.EXE`, or `DSCLOG2.EXE`, into `dos/`). Run `memaudit.py`, or make the same clicks and
  compare the grabs with `compare -metric AE`. Put the new EXE back and `cmp` it with a fresh build. Don't do this while the unit tests
  run: they read the same file. In Shattered Lands' inventory the dot on the bag icon (196,189) changes colour by itself, four pixels.
- **Memory at its tightest** ([log](logs/2026-11-19-final-audit-memory.md)): run `memaudit.py` with the map open, in `fountain-user`'s
  ambush (ten in the fight), with a USE screen up, 0.4 s into a spell's picture, with Kalzith's shop up (`openshop.sh`), and after it.
  Read the free piece, not the heap's free figure, which is 0 KB with the map open because the map has it. Earlier figures:
  [HISTORY.md](HISTORY.md#builds-and-tests).
- **The shadow cache**: `scwatch.py SECONDS` prints its slots every second. The fountain ambush fills all 80.
- **The party's figures on the map** ([log](logs/2026-12-21-skin.md)): compare `pens-after-arena` at camera (1512, 240) and
  `ravager-roost` on the rug, where the party overlaps and the half-giant stands above the others. Look at the picture after each load:
  on a busy machine `ravload.sh` can grab the slot menu. Use picture slots already in view in the save, and label any you swap.
- **How long the game stands still after the Loader moves items** (T, and S's TAKE IT; [log](logs/2026-12-07-loot-sell-pause.md)):
  `selltime.py` times the Loader's answers on a shop's screen. `holdprof.py PID SECONDS`, in place of the dice log, times each hold of the
  item gate. `stallwatch.py` watches the recompiled program for a stall, and `simloot.py THING` loots a body without clicking. In a
  player's video a hold cuts the sound to nothing: measure its level with ffmpeg in steps of 50 ms.

### The tests

How to run them, and what each needs, is in [Tests](../obsidian-edition/DEVELOPMENT.md#tests). In this container:

- Use `python3.12`, which has tkinter; `python3` is another version without it, and the window's tests then fail with "No module named
  'tkinter'". Install what is missing with `python3.12 -m pip install --break-system-packages unicorn numpy pillow pytest`.
- **The Journal, the calendar and the Keys page need tkinter too**: with the dice log under another python, J writes "The Journal needs Tk" in
  the log. Start the dice log with `python3.12`. On Recompiled the page is a window of its own: grab the root window ([log](logs/2027-01-01-mirlon-directions-check.md)).
- The games are at `$PLAYTEST_WORK/inst` and `$PLAYTEST_WORK/rav`. **Stop the test game and leave the checkout alone while the whole suite
  runs**: tests that start the Loader fail when a file changes under them or a running game has left its `DARKRUN.GFF`.
- **A run of `tests/test_dsclog.py` that drags has failures in it**: a passing run takes seconds, but each failing emulation runs to its
  limit.

### The Loader's window beside a game

One Loader follows a game, so start it with `PT_NO_LOADER=1 sh start.sh`, or stop the dice log first (`python3 session.py stop
$WORK/dice.pid`). Then, from `obsidian-edition`, on a second display (`Xvfb :77 -screen 0 1280x1024x24`):

```
DISPLAY=:77 python3.12 -m dsloader view --pid $(cat $WORK/dsun.pid)
```

(the sequel: `rav.pid`; without `--pid` it finds the game by itself). It reads the game through DOSBox's process, so it needs neither
DOSBox's display nor its mouse.

- **Pictures and clicks**: `import -window root` on that display, and `xdotool mousemove X Y click 1`. Read the tabs' places from a shot:
  they move with the window and the version.
- **A switch changed in play, as a player changes it** ([log](logs/2026-12-14-new-spells-mid-game.md)): with `"options_open":
  ["new_content"]` in `settings.json` only the Options tab's New content section is open. A click on a box saves `settings.json` and gives
  the running game the rule through the window's code, which a word written into the helper does not test. Read it back with
  `helpervars.py --sl rules` (the sequel: `helpervars.py rules`).
- **Look at the Characters tab once**: an error there shows only with a game attached, as "Loader error in the party table" in the dice
  log's pane.
- **When the game goes**, the status says "Disconnected (Read at ... failed ...). Waiting for the game...", or "process N has ended" after
  Reconnect. No party table error may follow.
- **A change to the window's looks** ([cards](../reports/loader-borders/README.md), [the banner](logs/2026-12-16-loader-ember.md),
  [the party's summaries](logs/2026-12-16-loader-character.md)): use the same running party for before and after, one window at a time.
  Take it at 1320x780, then at 2640x1560 with Text size 2x (`Viewer.zoom(2.0)` once, after the panes are laid out), and at 1080x640,
  where every tab's name and the Record bytes must still show. Open a card's Show details, then narrow the pane: the scores move below
  the portrait and the sheet stays open. Check the buttons' captions: a theme's border drawn last can cover them.
- **Help** finds no browser in this container, so nothing opens; the status line names the guide.
- The window copies the loaded save into the Loader's `Named saves` (ignored by git). Stop it by its pid when done; it takes a second or
  two to go.

### A display or a DOSBox that hangs

- **A display that won't start**: `start.sh` starts an Xvfb when `:55` doesn't answer, but a `/tmp/.X55-lock` left behind can stop it.
  Remove the file when no Xvfb has that number ([log](logs/2026-12-22-act-2-map-relief.md)).
- **A DOSBox that stays `<defunct>`** after you killed it has already exited, and no signal removes it: its parent has to collect it (`wait` in
  the shell that started it as a background job). Don't wait for it to go.
- **`xdotool search` hangs, or ravstart.sh says "no DOSBox window"**: the display doesn't answer. Kill only the Xvfb that you started, start
  Xvfb again and rerun.

## A game in DOSBox-X

The Options tab's DOSBox-X engine, the Loader's default, is always **a game of its own beside the
shared one**: its own display and work folder (`PT_DISPLAY` and `PLAYTEST_WORK` set), never `:55` or
`/tmp/playtest`. `start_dosboxx.sh /path/to/dosbox-x` starts it (or `dbxadopt.sh` for one the Loader
started); the tools find it by `$PLAYTEST_WORK/dsun.pid`. `start.sh`, `loadsave.sh` and the scripts
that call them are the shared game's. The whole recipe (building DOSBox-X, the tools that work, saves,
sound, upper memory, ending it): [a game in DOSBox-X](RESEARCH-CODE.md#a-game-in-dosbox-x).

## Controls

Places are in the game's pixels (320x200) unless a line says otherwise. Wake of the Ravager's: [its
controls](RESEARCH-RAVAGER.md#its-controls).

### Keys

What every key does is in [the game's keys](../obsidian-edition/HOW-THE-GAME-WORKS.md#the-games-keys) and [the mod's
keys](../obsidian-edition/PLAYING-WITH-THE-MOD.md#the-mods-keys). `python3 gamekeys.py` prints the game's three key tables from
DSUN.EXE, and `gamekeys.py dis START` disassembles a key's handler. What matters for a test:

| Key | On the map, with the Loader | Take care |
|---|---|---|
| Escape | opens the game menu, and closes whatever is open | [rule 7](#1-the-rules): a script calls `closescreen.py` instead |
| Tab, Return | in a fight: pick the nearest enemy, attack it | dead while a message box is up |
| M | opens and shuts the overhead map | O was the game's key for it |
| J, C, O, K | the Journal, the calendar, the world map, the Keys page | the Loader must be attached: after 5 seconds without it they are the game's again |
| I, U, V, E | the inventory, USE, the View Character screen, the Effects screen | I and U close what they opened. E doesn't end a turn, except in the END MOVE menu |
| W, A, S, D | walk, outside a fight | in a fight W is Wait and A does nothing |
| L, R | the combat log; the squares in reach, in a fight | both stay as the last test left them (`settings.json`) |
| F1, F2 | the SAVE and the LOAD window | |
| F3 | quits | never press it |
| F4 | music | |
| F6 | animations | since 2027-01-01 in Shattered Lands too, and A no more in a fight: the plain Shattered Lands has them on A alone, F6 only draws the view again |
| F5, F9 | quick save, quick load | |

- DOSBox's own keys are Ctrl with an F-key. `shot.sh` uses Ctrl+F5, its screenshot.
- **R's squares** are hidden until R first shows them. The Loader reads the key from the BIOS keyboard buffer, so `xdotool key r`
  works. The dice log says "Squares in reach: hidden (R shows them)". Check `squares_shown` before a test that looks for the
  crosses.
- **Alt marks what can be used** (`dsloader/usable.py`). `xdotool keydown --window $W Alt_L` holds it and `keyup` lets go. `altflag.py`
  prints the flag (0:0417h reads 08h) and whether the marks are up, `altflag.py latency N` times them, and `altflag.py watch SECONDS`
  follows the flag, the marks and the labels.
  - `shot.sh` takes no picture while Alt is held (Ctrl+F5 becomes Ctrl+Alt+F5). Grab the window instead (`import -window`), scaled
    200% for a picture in the docs: `-sample '320x200!'` drops rows through the names' letters.
  - Writing the flag in memory doesn't hold: the BIOS clears it within half a second.
  - Let go before `fightout.sh`: with Alt down, Tab and Return are Alt+Tab and Alt+Enter, and Alt+Enter is DOSBox's full screen.
  - DOSBox lets go of every key when its window loses the focus.

### Clicks and the pointer

- **Clicks**: `python3 click.py X Y [left|right|none]`. DOSBox captures the mouse, so the tool moves it until the game's pointer
  reads X,Y. Plain `xdotool mousedown/up` clicks where the pointer already is, which is enough to dismiss a message.
- **A slow press** works where a quick click is lost (a scroll's spell icon, a body, the USE screen's buttons): point with
  `click.py X Y none`, wait, `xdotool mousedown 1`, 0.15 s, `xdotool mouseup 1`.
- **In the recompiled program's wide view** `click.py` can miss in a fight, because the view scrolls while it moves the pointer.
  Press at a place in the window instead (`xdotool mousemove --window $N X Y`, then the slow press). In a 970x573 window the map's
  menu button is at 145,95 and USE's shield at 676,476. The game menu's middle column is at X 420: Journal Y 174, Calendar 221,
  Log 269, Area map 316, World map 363, Keys 411, in both games.
- **The pointer's three modes**: a right-click on the map goes from the arrow (walk; use or talk on a thing) to the sword (attack), then
  the eye (look; opens doors), then back. **`pointer.py walk|look|attack X Y`** reads the mode (DS:11B8h: 1 the arrow, 4 the sword, 2
  the eye) and right-clicks at X,Y until it is the one you want. Don't count right-clicks from shots: that [left the sword
  up](HISTORY.md#the-pointer).
- **Give `pointer.py` a point on empty floor** (`pointer.py look 60 150`). Its default, 250,185, is under the combat log's panel, where
  right-clicks change nothing. On a party member a right-click opens the USE screen (Escape closes it).
- **What the pointer shows**: over bare floor the sword and the eye are red with a bar (nothing to act on), and over a wall they are
  a red "no" sign. Over a door the eye is plain. Only walkable ground takes a walking click.
- The look pointer pauses the game ([rule 9](#1-the-rules)), and a walk tool that clicks with the eye up moves nobody.
- **The pointer in a scene** ([log](logs/2026-11-18-audit-fixes-2.md)): `click.py` reads the game's pointer, which a scene doesn't
  move. Use `xdotool mousemove_relative -- 25 8`. START GAME's first scene, the king's decree, plays to its end whatever you click; the
  arena's speech after it takes a click.
- **Ending a turn by hand**: [Fights rule 8](PLAYTESTING-FIGHTS.md#fights-for-a-test).

### Messages, questions and level-ups

- **Message boxes** (a speech box with a portrait at the top, or the grey message window) take a click to go away. While one is up
  Tab, Return, clicks on the map and drags do nothing. `msgbox.sh` tells whether one is up. **Click on the box itself** (`boxclick.sh`:
  160, 20), or use `dismiss.sh` for several: a click elsewhere [can leave it up](HISTORY.md#message-boxes-and-yesno-questions).
  Once a fight is on don't use `boxclick.sh`: with no box up its clicks walk the member whose turn it is.
- **Yes or no questions** look like a message box, but a click doesn't answer them: press **Y** or **N**. One is waiting only while the
  dice log's last line is `    2. No` (`    > No` follows the answer). A check of the last few lines takes an old, answered one for a
  new one. `dismiss.sh` stops at a question.
- **Level-up screens block everything**, and the watchdog reports them as STUCK. `levelup.sh` finds CHOOSE A SPELL by its scroll's
  rollers and clicks the first spell (113, 71: [the grid](#the-creation-screen)); `fightout.sh` runs it each turn. PICK A PSIONIC
  POWER is not its work: click a red power's icon (about 158, 62), then FINISHED (112, 139). If a page of all the powers comes up
  instead, one click on an icon (125, 62) takes it.
- **A new spell's pick is played for each class that learns it.** A spell written into a save skips CHOOSE A SPELL, so a page that
  never offers it goes unseen ([Mislead](logs/2026-12-28-mislead.md)).
- **`passto.sh` stands still on a member beside a wall** (the fountain yard's): its clicks can't open the END menu. `toturn.sh N` goes on.
- **A turn with nothing in reach stalls `toturn.sh`**: its E opened the Effects screen in the slave pens' ambush, and the turns
  stopped there. Close the screen with Escape and end the turn by hand ([log](logs/2026-11-26-sl-saves-scout.md)).

### The combat log's panel

- **It covers the bottom right** (from x 135, y 120). A click there lands on the panel, and a figure under it can't be clicked. Hide it
  before you walk near it with `sh panel.sh hide|show`, which checks the panel's pixels before it presses L. With no
  `combat_log_open` in the settings it is shown from the start.
- `panel.sh` works on the map, with the small panel. It says "hidden" when the panel is expanded, and when a window, a screen or an
  END MOVE menu is up (the Loader then puts the panel away). Look at a shot and press L yourself.
- **Expanded, the panel covers the right half from y 68.** Drag the view (`scroll.py -96 0`) to reach a figure under it. In
  `fountain-user`'s ambush the whole party stands under the docked panel: that no figure shows there is not a bug.
- **Its buttons** ([measured](logs/2026-11-17-ingame-doc-checks.md)) are at y 127 docked and 74 expanded, on the same x:

  | Button | x | What a click does |
  |---|---|---|
  | L | 245-254 | hides the panel, as the key does |
  | the level | 256-290 | Least, Short, Detail, then Least again |
  | - | 292-300 | smaller: docked, one line at y 191, where + is at 312 (a press anywhere from 292 to 302 does it) |
  | + | 302-310 | bigger; the expanded panel has none, but a press there counts |

  The expanded panel's filters are at y 84-92: All 142-157, Party 160-193, Damage 196-237, Saves 240-274. A filter stays as chosen,
  and Party leaves out the foes' attacks. The size and the level stay across loads (`combat_log_size`, `combat_log_level`).
  `combatlog.level_rect`, `key_rect` and `filter_rects` give the rectangles (add 136 to x and the panel's top to y).
- **The mouse wheel** doesn't reach the panel under DOSBox. A click on the scrollbar's track above the handle (309,140) pages up. On
  Linux stand in for the Loader's wheel by writing 1 to DSCLOG's `panel_new` with the pointer on the map
  ([log](logs/2026-12-01-log-panel-edge-scroll.md)).
- **The panel and the screen's edge**: the panel goes off at the first step of an edge scroll. It comes back when the pointer leaves the
  edge or the view stands still there (`EDGE_HOLD`). To check it, load `pens-after-arena` (its view has room to scroll left and
  right), show the panel, and hold the pointer at an edge for 3 seconds (`click.py 1 60 none`, 318, or y 1). No pointer may stay drawn
  on the map, and no doubled border may show left of the panel: record the window every 15 ms and look for frames with grey columns at
  x 112-135, y 145-235 in the 320x240 grab ([how, and the fault](logs/2026-12-20-log-panel-edge-hold.md)).
- The docs' pictures of the log: [their set-up](RESEARCH-PICTURES.md#the-docs-pictures-one-by-one).

## The game menu and its pages

The Loader's pages (the calendar, the world map, the Journal and the Keys page) are drawn over the paused game.

- **The game menu** ([log](logs/2026-12-25-game-menu.md)): Escape on the map, then `click.py` (`ravclick.py`) at x 100, 165 or 240 for the
  three columns, y 48, 67, 86, 105, 124 or 143 for the rows, and y 164 for Return. Saves is (240, 48), with LOAD, SAVE and RESTART at x
  145, y 92, 104 and 117. Options is (240, 67) and the Area map (165, 105). One Escape closes such a window and the menu together.
- **In a fight** open it from USE too: click 20, 15, then the shield at 236, 171.
- **The pages by key** ([log](logs/2026-12-31-page-keys-and-wasd.md)): J, C, O and K on the map open and close them. For a held key use
  `xdotool keydown` and `keyup`.
- **Take `-window root` for a picture**: a page's window hides from `import -window $W`. Left, Right and Escape reach the page with plain
  `xdotool key` while it has the focus. While a page is up the watchdog's STUCK is expected.
- **They need Tk in the dice log's Python**, and `DISPLAY` exported. `start.sh`'s `python3` has no Tk here: start the dice log again under
  `python3.12` (`session.py stop` and `start` on `$WORK/dice.pid`), or use `pagedice.py`.

### pagedice.py: any page, with no click

Stop the kit's dice log, because only one may follow a game from a folder, and run `python3.12 -u pagedice.py $WORK/dsun.pid`. Then `echo map
> $WORK/page` opens the world map, and `calendar`, `journal` and `keys` the others ([log](logs/2026-12-25-world-map.md)).

- Its panel takes about 8 seconds to come, and a key before that does nothing. An empty combat log panel means that it was given no game
  folder and so has no font: set `game_dir` in `settings.json` in a fresh worktree (Wake's folder is `$RAV`).
- **On Recompiled** start the program with `DS_CALENDAR=FILE`, a full path that ends in `/calendar` with `?` in the file, and give FILE as
  the second argument. Stop `pagedice.py` BEFORE a new Recompiled starts: a left-over one writes that file, and the program then opens no
  page.
- **How long a page takes to open** ([log](logs/2026-12-27-pages-own-pointer.md)): with the same set-up `dsun.log` has `[page] up N ms after the
  click` for each click in the game menu. Time one in the first seconds after a load too, while the Loader is still drawing ahead.
- **A party that has been to many places**, for the world map: run `startat.py` from area to area; each arrival is remembered as a walked one
  is. Allow 15 to 20 seconds an area on Recompiled.

### The calendar

- **Open it from the date**: with the log docked hold a press on its date for 0.3 seconds (`click.py 154 126`; expanded: 160, 127; Ravager:
  `ravclick.py`). On the full-screen page DONE is at (852, 636) of the root window and NEXT at (630, 636). Left and Right turn the pages,
  Home returns to today and Escape closes.
- **The Loader takes the focus and then pauses DOSBox**, so that the pointer can leave the game's window. After DONE press the same date
  again without moving the mouse: the second press must open the calendar too.
- **In Recompiled** at 960x540 the date is at (560, 361) in either game, NEXT (588, 495) and DONE (805, 495). The game's clock must stand
  still through NEXT and Today, and go on after DONE. The `DS_CALENDAR` file begins with `PAG1` while the page is up and reads `WP` again
  after ([log](logs/2026-12-19-calendar-click.md)).

### The Loader's start on Recompiled, and a controller

- **The Loader's own start, pages and all** ([log](logs/2026-12-27-controller-keys-page.md)): `python3 -m dsloader play --recompiled PROGRAM`
  (`--ravager FOLDER` for the sequel) in a copy of `obsidian-edition`, with `game_dir`, `wotr_dir` and `"autosave": false` in its
  `settings.json`. It needs no `pagedice.py`. PROGRAM's folder must hold `build/ds1o` and `build/ds2o` (links do). The first start of a copy
  takes a minute or two: wait for `xdotool search --name Recompiled`.
- **In a wide view `loadsave.sh`'s clicks miss**: click LOAD SAVED GAME at (960, 588) and LOAD at (1424, 276) of 1920x1080. Shattered Lands'
  title takes a click in the middle of the window for EXIT TO DOS, so click its corner.
- **A pretend controller**: `DS_PAD_PLAY="110:start 113:go=940,765 116:a"` in the environment. Its seconds count from the window's opening and
  run on through the title, so put the first step after the load (110 for Shattered Lands, 85 for Wake). The game has no controller before
  the first step. To try one button in many places give it the same press every 12 seconds, play on with xdotool, and grab the window at each
  `[pad]` line of the program's log ([log](logs/2026-12-27-controller-fps-button.md)).

## Walking, the view and doors

### The view and walking

- **Walking**: `python3 walkto.py X Y` (map units). Screen = map - camera, 1 unit a pixel. The camera scrolls in steps and does NOT keep the
  leader centred, so work from the camera, never from the screen's centre. A click on a wall or off the walkable ground only logs "NO PATH
  FROM HERE". `walkto.py` drags the view back to the leader when it falls behind, and stops after two clicks that don't move the leader.
- **The view can stop scrolling** with the leader at an edge, so nothing beyond it can be clicked. Resting the pointer on the edge doesn't
  scroll it then, and writing DS:1178h (`camera.py X Y`) changes the number but not the picture: drag it ([in the
  arena](HISTORY.md#the-view-and-scrolling)).
- **Scrolling the view: drag with the middle mouse button** (`python3 scroll.py DX DY`). It moves the map like grabbing it: dragging down shows more of the north (60 pixels
  moved the camera 48 map units, in steps of 16). **Keep the pointer off the screen's edges while
  dragging**: at an edge the view scrolls by itself the other way ([runaway
  drags](HISTORY.md#the-view-and-scrolling)). scroll.py starts each drag on the side it moves away
  from and caps it (270 x 150 pixels). Then click the spot and the party walks there, finding its
  own way round walls. **After a drag, release every button** (scroll.py does): the game took no
  clicks at all until they were. **A message box blocks drags too**: drags made under one did
  nothing, and the view later jumped. Clear boxes first.
- **The walkability grid**: each region has one, 128 x 98 squares of 16 map units (GMAP in RGNxx.GFF). 0 is floor, 192 a wall, 64 a thing
  (furniture, a button on a wall), and 1-31 and 64-95 wall edges and doorways. The game's live copy (far pointer at **DS:0556h**, `live_map()` in
  live.py) also has closed doors and gates (192, 193, 204, 205) and figures (96).
- **`route.py TX TY`** finds a path on the live grid and walks it in clicks near the leader. It prefers squares with floor all round and two
  deep to the south, because **walls are drawn with height**: a wall's face covers the floor squares north of it, and a click there is a click
  on the wall (NO PATH FROM HERE). It says NO ROUTE when a closed door cuts the way.
- **route.py** says NO ROUTE too from a wall's top row, where the party stands behind the wall: click open ground first
  (logs/2026-12-23-map-town-houses.md).
- **route.py** skips squares a figure stands on (96: a party member there takes the click and
  nobody walks), drops a square whose click moved nobody, and brings the view to the way ahead
  when nothing nearer the goal is on screen (the view on the leader can hide the way, as the hall
  south of Kurzak's stop). **It won't walk through a figure**: with someone standing in front of
  Kurzak's entryway it found no way south from his stop and gave up, though the live grid showed
  the doorway clear. Walk round with clicks, or wait for the figure to move.
- **Long walks: hop.** A click a few hundred map units away walks the party there, round walls
  (1672,344 to 1400,344 in the pens), but a click across a whole region says NO PATH FROM HERE,
  and the view snaps back to the party. Plan hops on a map picture (`mapshot.py`, next) and
  use `viewto.py X Y` to bring each hop's spot on screen before clicking it; clicks on walls or
  on the edge of the screen (often a wall) do nothing.
- **Timing a walk**: `walktime.py N X Y [DIR]` (about 0.07 s a step, see-through or not; for frames,
  crops of `import` grabs, 120,50 70x70, tiled with montage).

### The view in a fight

- **The view in a fight** barely drags in one place: two drags of 150 moved the camera from (1728, 768) to (1712, 832). Drag out of a fight to
  put a figure off the view. At the fountain and in the arena `viewto.py` did drag it 100 to 200 units on a member's turn, and it moved by
  itself when a member walked out of it ([log](logs/2026-11-18-squares-in-reach.md)).
- **In the enemies' turns the view follows the one acting** (`ghostturn.py`), and the move draws the whole view again: a test that needs a still
  view can't rely on it.
- **The mod's free look in the enemies' turns** (DSCLOG's `FREE_LOOK`, DSCLOG2's `FL_LOOK`; [log](logs/2026-12-17-free-look.md)) drags and
  edge-scrolls while a foe acts, and holds the game's moves of the view until Space or a party turn. The game alone never scrolls then. A test
  of the game's view in a foe's turn therefore moves no pointer to an edge and holds no wheel. Foes' turns are short, half a second to two in
  `fountain-user`: act on the turn's change at once. A long probe with G on every party turn loses the fight after about a minute and a
  half, so load again between runs.

### Pictures of a map

- **Map pictures**: `python3 mapshot.py OUT.png [W H]` steps the view across the region and
  pastes the captures at their cameras: one map unit a pixel, so a point's pixel is its map
  position. A region's picture worth keeping may go into the repository, in `playtest/maps/` (make the
  folder with the first): pictures of the game are fine there, the game's files never are.
- **A whole map from the running game**: `python3 mapfast.py OUT.png` (or `OUT.png X Y W H` for a part), under a minute
  for a whole region, people, fires and light with it: it moves the camera and has the helper draw the view again, with
  no walking. Close every talk and the combat log panel first (`l`), or they are in the picture. For a before and after,
  run two games side by side, each from its own checkout with its own `PT_DISPLAY` and `PLAYTEST_WORK`, and start them
  one after the other: two started at once can fight over one display. [The map shadows](logs/2026-12-23-map-shadows.md)
- **Region maps with no game running**: `python3 regionmap.py [--rav] [--grid] [--walls] REGION OUT.png` draws a whole region from the game's
  files in seconds (`all OUTDIR` for every region: 32 in Shattered Lands, 20 in the sequel), one map unit a pixel. `--grid` numbers the
  squares every 8, and `--walls` tints the walls, things and doorways. Use it to plan hops and jumps, to find water and chests, and to see an
  area before you walk there. It shows the region as its file places it, before the scripts: a door that a script opens or a story's foes can
  differ, so check the live grid (`doors.py`, `route.py`) before you trust a way.
- **Is the ground drawn as the editor shows it?** `python3 viewmatch.py [--rav] AREA SHOT.png` finds where on the map a picture of
  the window was taken and paints every pixel that differs from the editor's picture magenta (logs/2026-12-23-ravager-wall-shade.md).
  People, their shadows and the pointer always do; a patch of ground should not. For Dark Sun Recompiled add `--recomp`, and for
  its wide view `--view 640x360` with its window at 970x573.
- **Bars in the ground of a map of ours** (grey-blue or black, the lower half of a square): more than 240 ground
  pictures. `tilesheet.py` lists the page; which squares show them changes with the way walked. (Same log.)
- **Ground that brightens and dims all at once** (Shattered Lands): still ground with one of the moving colours, 224 to 239.
  `python3 groundfilm.py OUT [X Y]` films the view and says how many pixels change and whether they go up and down together. Look
  at 8 in the morning as well as at noon (`gameclock.py 8`): the light of the hour gives the ground other colours.
  [Still ground](logs/2026-12-23-still-ground.md)

### Doors and looking

- **Opening a door: the look pointer.** Cycle the pointer with right-clicks to the look
  cursor and click the door; then, with the walk arrow, click on the far side of the open door to
  move past it. The walk arrow on a door, or on the floor beyond a closed one, does nothing.
  **A look click on an open door closes it**: check a shot before clicking a door. `python3
  doors.py` lists the closed doors and gates on the edge of the area the party can reach (live
  grid 192+ where the file's grid has a doorway), with their map positions.
- **`doorpath.py TC TR`**: the shortest way to a square through closed doors too, listing the doors
  it crosses and its turns; `BLOCK="C,R C,R"` rules out squares (a locked door).
- **Using a thing on a map** (a switch, an altar, a glass): `viewto.py` to it first (a click near the screen's lower
  edge scrolls the view instead), `pointer.py look`, a click on the thing, then the box's third button. The box moves
  with the thing, so read the button's place from a shot (its y there times 200/240). The picture changes once the walk
  arrow is back. [The fear maze](logs/2026-12-22-fear-maze-layout.md)
- **Look needs line of sight**: "NO LINE OF SIGHT" from a party round a wall corner, and still
  from beside the pens' gold post at (1528, 456) (whatever part of it was clicked).
- **A look click must land on the thing's own pixels**: a click a pixel or two off a small thing (a
  wall wheel) gives the red "no" pointer, in DOSBox and on the program alike; try the middle of
  the picture or a few pixels around before calling it a difference (2026-11-29, the sewers'
  broken wheel). Some wheels give "no" wherever they are clicked (the temple gate's, in both).

### The party's figures on the map

- **Moving the party in memory** (for a check where the way is shut; to another area or square the scripts
  see, `startat.py`): `teleport.py X Y CX CY`
  writes each of map objects 0-3's x, y words at DS:669Dh + 32n (map units) and the camera at
  DS:1178h; then walk one step with `walkto.py`: the game redraws and makes the objects near the new
  place. Only for checks; the scripts see none of it.
- **Where the party's figures are**: `memberpos.py N` out of a fight gave the leader's place for
  every member: find the figure on a shot. In a fight it gives member N's figure on the screen, and
  can miss a figure in a crowd (about 12 pixels higher opened the END menu): check a shot first.
- **A member drawn into someone** ([log](logs/2026-11-29-party-formation-npc-feet.md)): out of a fight the members walk to squares worked out
  from the leader's, and every square under a creature's feet counts as taken
  ("Members kept off a creature's feet" in
  [DEVELOPMENT-SCREENS.md](../obsidian-edition/DEVELOPMENT-SCREENS.md#the-whole-party-in-view)). `onfeet.py [--rav] SECONDS` reports any member resting
  on one: walk the leader round the creature and run it after each leg.
- **A member walking back and forth between two squares** while the leader stands has a goal that keeps changing. Watch the goals (SL
  3972h:08A6h, Ravager 4759h:08A3h in a load-relative image; DS less 4356h-3972h, or DGROUP_GAP-3F49h in Ravager), 13h bytes a creature: x, y
  and the mode (0Fh: walking to it).
- **A door's pieces are drawn like figures** and stand where squares meet, so the marks skip things of kind 1 (objects) in the game's things
  table (`thingkinds.py [--rav]` lists the kinds; [log](logs/2026-12-01-party-through-doors.md)). To watch a door read the live grid at its
  squares while the party stands beside it: a 64 flickering on an open doorway is a mark.
- Wake of the Ravager's leader: [its recipe](RESEARCH-RAVAGER.md#its-loading-and-walking).

## Testing a map of ours

Maps the mod adds (the Grey Isles, Draj, the area editor's), and jumps to any map. What the layouts can say is in
[DEVELOPMENT-AREAS.md](../obsidian-edition/DEVELOPMENT-AREAS.md), and what each of the Isles' maps holds in [their
notes](../obsidian-edition/areas/sl/README.md) ([Draj's](../obsidian-edition/areas/sl/DRAJ.md)).

### Getting the party there: startat.py

`startat.py` moves the party to any area and square of the running game, from any save, in both games and both programs
([how it works](logs/2026-12-21-start-here.md)). Only for tests: nothing of it is in the player's game.

```
python3 startat.py tunnel               (a layout's name, or part of it: its first arrival square)
python3 startat.py far-sands 29 35      (a square of it)
python3 startat.py 0x0B 62 37           (a region's number and a square; --rav for the sequel)
python3 startat.py --list               (the layouts it knows; --shot FILE takes a picture on arrival)
```

It puts a one-square walk trigger in memory on each square round the leader, walks the leader into one with an arrow key,
and waits until the party is there (ARRIVED, or the nearest open square). Each jump uses the next of its 64 scripts (GPL
4000 to 4063), which every start script adds to the Loader's copy (`--prepare`).

**Before a jump:**

- Wait until the save has loaded (`gameflags.py n138` prints a number): a jump or a `gameclock.py` before that is lost.
- Nothing may be open, no talk, message or menu, and the walk arrow must be up (`pointer.py walk 60 150`). With the eye
  up the leader "did not step". A save can load into somebody's greeting: answer it first. A jump run with a talk open
  waits, and fires when the talk ends.
- It switches quick saves and autosaves off in `settings.json`. Turn both on again before you press F5.

**What a jump does not do:**

- **It skips the map's own exit**, which clears the visit flags of the map's `encounter` groups. So a group that was rolled stays
  rolled and never rolls again, and the day's people stand there at night. Leave by a real exit, or clear the flag: its name ends
  in "roll" in the layout's `flags`. Read the number first (`gameflags.py n229`) and write it back without that bit, as the
  story's flags share it. Between SL's wilderness maps `--clear` does this for the wandering foes
  ([hunters](logs/2026-12-22-hunters-after-dark.md)).
- **Inside the same area it runs no opening script**, so nobody is rolled again: jump to another map and back. The first time
  it can also say ARRIVED at the old square: jump again.
- **It leaves its triggers** round the square it started from until the party leaves the area. Walking over one runs the newest
  jump, or the newest `--run`, once more, even in a fight. Jump again rather than walk back across an old start, and load the
  save again before a walk ([Druid's isle](logs/2026-12-22-druids-isle-layout.md)).
- It doesn't set the layout's flags: for that see [Test from here](#the-editor-and-a-map-under-test).

**Where to land:**

- A few squares off anybody who speaks at once, or their talk is open and the next jump says "did not step": in Teaquetzl
  (62, 20), not (62, 37). On arrival in House Tsalaxa a guard speaks at once: choose "Goodbye.".
- Not by way of Draj's sewers (40): the Drajian messenger can come there with his slaads. The pens (41 99 57) are quiet
  ([craftsmen](logs/2026-12-24-craftsmen-talk.md)).
- In Wake, not `--rav 0x22 45 32` from the Roost: that ends the game.
- **Look at the picture after every arrival**, by day and by night: the game runs on behind a black screen, and what is read
  from memory looks right ([Elven evenings](logs/2026-12-22-elven-evenings.md)).

**When it fails:**

- "NOT MOVED" with nothing on the screen: two loads ran at once and the second lost the jump scripts. Load once more, alone. In
  the sequel, walk the leader a few squares and jump again.
- "The game stopped with an error": the layout was [left out](#the-editor-and-a-map-under-test).

**By a talk in the pens**, the older way, still used to put a script's commands into a talk (`kalprobe.py HEX`,
`ravprobe.py HEX`): load `selling-junk-celgor`, run the tool, then open the pens' defiler's Talk (the first steps of
`openshop.sh`, its lines 1 to 16). `kincheck.py 1000` gives his square as he wanders (98, 55 at load), and `viewto.py 1576 900`
brings him into view. Read his Look box's buttons from a shot, as the box moves with the camera.

### Running a part of a script

- **From anywhere**: `startat.py ... --run HEX`, HEX the script's commands. A call is 14h, the address and the script: `140efb0026`
  is the sequel's gift of Dariya's fruit, `140ac50057` its safe in Mines 3 ([log](logs/2026-12-27-log-lines-and-shop-key.md)).
- **A talk run that way** starts at the script's first line after its checks. Begun inside a part that is called and returns,
  the game stays busy after a reply and shows nothing more ([the Skull Elder](logs/2026-12-29-full-disk-and-clouds.md)).
- **See any talk page in the talk box** (both games, [log](logs/2026-12-30-talk-letters.md)): `stagetalk.py` makes the words of a game's own
  script, with a face and replies, into the hex for `startat.py --run`. The party need not find the person.
- **A talk face on the screen without its person** ([log](logs/2026-12-30-richer-paintings.md)): `--run` of the script that sets it (command 54h),
  begun at that command. Escape closes the inventory; **I** opens and closes it. A `54h` followed by `4Fh` shows the face with a
  line; one that asks for a reply stays up, so end the run with it ([log](logs/2026-12-30-all-paintings.md)).
- **Someone a script places, for a test** ([the lanterns](logs/2026-12-22-continual-lanterns.md)): 25h with the object, count,
  column, row, 6, 0. It says ARRIVED at once, and the person comes a step or two later. Read the creatures before you grab. Run it
  far from the test, then jump there: a step on an old trigger places him again. Several creatures at once:
  [put.py](logs/files/2026-12-26-own-idle-put.py) `AREA OBJECT,COLUMN,ROW ...`.
- **Someone taken off the map, as if dead** ([Mirlon and Pehtucl](logs/2027-01-01-mirlon-directions-check.md)): 5Eh with the object below 0, the area, 99, 99, 0. The game then
  says he is gone, and no alarm follows. Killing him, or clearing a flag in a later save, brings the guards.
- **A script that takes a magic item**: TAKE (5Ch) reads the item's +2 as a count, and a power put on by wielding stays after
  the item is taken from the hand. Check `effects.py` and the items after it. [Leftover items](logs/2026-12-23-leftover-items.md)
- **Never rewrite the whole GPLDATA.GFF while the game runs** (2026-12-21): a file opened for writing is emptied
  first, and the game reads scripts from it at any time: "BAD GPL EXIT" or "Memory is running low: 0 KB" and a
  crash follow, even with an unchanged script. Write a script's bytes in place (`startat.py`'s `write_jump`).
- For stationary dialogue tests on a throwaway build, use `gpl.put_jumps`
  from the wandering 6Fh registration to the following instruction.
  Keep the 6Eh talk registration. See the test log for the two addresses.

### Who is there: encounters, hours and crowds

- **A story's people come at an arrival only** (`encounter`). So try the wait as well: be on the map before the hour comes, then
  move the clock.
- **Fresh people on a map**: a save keeps the people of every map it has been to, with the sheets and gear of that day, and the
  triggers of the build that made it. Jump to an area the save hasn't been to, as `arena-celgor-user`'s pens (`startat.py 0x29
  104 25`), or put today's sheets in memory with `npcnow.py` ([log](logs/2026-12-31-npc-kits.md)).
- **Signs of an old build's people**: `whereis.py` prints object numbers. One name twice, one of them with a number that
  `areas/sl-numbers.json` doesn't have, is a leftover, and its old sight trigger prints "BAD GPL EXIT" at every step nearby. Take it
  off the map by script (5Eh, `startat.py --run`), leave and come back ([the count](logs/2026-12-23-draj-kalkin.md)).
- **Who comes at night, and goes at dawn, with the party on the map** (a map's `dusk` lanes): `startat.py` at one hour
  (`gameclock.py 12` first), `gameclock.py 20` (nobody changes yet), then `route.py` over a lane and `whereis.py` against a list
  taken before. The lanes' flag is `Night rolled` in the layout ([the village and the market](logs/2026-12-24-night-folk-arrive.md)).
- **An ambush whose line shows but nobody comes, or one person of a crowd missing**: count the kinds of people on the map
  at that hour. The game has 12 character sheets besides the party's, one for each kind (`tests/test_draj_people.py` counts
  them for Draj). [Draj](logs/2026-12-23-draj-endings.md)
- **Somebody with another creature's level or hit points**: creatures whose sheets have the same own word (+10h) share one sheet, and
  the first made gives it its numbers. A creature the mod changes needs a word of its own (`dsloader/ownsheet.py`). The show in
  the arena can be had either way by holding the Defiler or the Rampager at 1 hit point. [Celgor](logs/2026-12-27-celgor-own-sheet.md)
- **Names in the talk log on a new map** come from its layout in `areas/sl/` (Draj's and the Isles' live there): leave a staged
  map's copies there until the play is over, or the log names whoever has the face in the stock game. [Draj](logs/2026-12-23-draj-endings.md)
- **Does somebody carry what he is drawn with?** Read the figure, the pack, the sheet and the talk side by side from the built files
  (`arealimits.preview` gives the made objects), not from the layout: a person without `gear` keeps the borrowed body's own pack, class mark,
  spells and armour class. In a fight the game works the armour class out again from what is worn, so a number written on the body shows only in
  the Look box. [The count](logs/2026-12-23-draj-kalkin.md)
- **Is the narration box up on the first visit to a map?** Click it away before looking for anybody: the people are made after it.
- **Do the people here move?** Put the walk arrow up and run `whereis.py` every 3 seconds, five times: a
  figure whose place never changes stands still. Most do in stock towns too
  ([the counts](logs/2026-12-22-isles-content-check.md)).
- **A scene with a follower**: they walk only while the party walks. Go a few squares, wait three seconds, and check where they
  stand before the scene starts (the same log).
- **Walk after someone who leads the way** (the slavers' guard, 2026-12-27, [log](logs/2026-12-27-sl-playtest-faults.md)): start the
  follower before closing his box, and let it read his place and click his feet every 0.6 s. A tool started after the box closes is
  3 seconds late, and he is gone.
- **The slavers' second walk** ([log](logs/2026-12-27-sl-leftovers.md)): give the leader CHA 20 in memory, give in, and in the pen walk to 280,296, then
  216,280 and 216,296: the gate's guard speaks, and "I must speak to your leader!" starts it.
- **The outpost's false patriarch**: he stands in the hall by day only, and only on coming in from another map with
  `Hall called` set there (`gameflags.py n229=4096`; the numbers are in the layouts' `flags`). After "Ask him, lady." he changes only once the walk pointer is back.
- **The old slave pens as a real escape leaves them**: a party that got out by the grate has facts 20 and 503 set, and saves made
  in the pens don't. Without them Kurzak still calls the party to the arena. `gameflags.py 20=1 503=1` beside 138 and 264.
  [Draj](logs/2026-12-23-draj-side-by-side.md)
- **Laussa (SL area 10) wanders fast**: `pointer.py look`, `whereis.py Laussa`, `teleport.py` beside her, her figure,
  then the lips (the first lips click gave her stats line: Continue, and a pixel off). Her word 65 picks her talk:
  faking 3 or 5 (her visits to Ssovan) in area 10 opens those menus, but their way out loops back for ever there
  (local 32 is set only outside area 10): restart after. `startat.py` into area 10 can meet scorpions.
  [Laussa and the last battle](logs/2026-12-22-isles-laussa-last-battle.md)
- In Wake, test duplicate actors. A move with a negative template ID
  moved both warriors in one command. Use variable 40 from the distance
  check for one individual and 40 after CREATE for the newly made one.
  Check the sheet ID at +0E as well as the record number when changing XP.
  When creating a group, read the party's coordinates again with 09h
  before each relative placement. Consecutive CREATEs can change the
  origin. Verify the object positions and count survivors after combat,
  even if the speech for each one played.
  [The six hires](logs/2026-12-18-round-2.md#two-warriors-of-each-kind)

### Talks on a new map
- **Open anybody's talk** with the lips, the Look box's first button ([Act 2's house](logs/2026-12-21-isles-act-2-house.md)). The
  third button is Use. The box stands beside the clicked figure, so read its buttons from a shot. A creature with no talk opens INFO
  from the first button. `dice.txt` logs every spoken line, the answers offered and the one picked.
- **A `whereis.py` click that opens nothing** near the map's edge or under the log: stand elsewhere (20 left or right and 40 up) and
  try again. Creatures in straw (the pens' young) answer the eye only on a few points: try a grid of them.
- **The eye on a person turns them grey**, in both games. A ring round the eye means that a click there does nothing: move a few
  pixels until the figure is grey, then click. [A save in a test](logs/2026-12-30-test-from-here-reload.md)
- **Who is on the screen when a talk opens** (2026-12-26, [log](logs/2026-12-26-chimali.md)): a talk opened by `sight` or a walked-on
  trigger leaves the view where the walk left it, often with the leader near the edge walked toward, and the box hides the top 57
  lines. A talk the player clicks on brings the view to the speaker. For a scene with people to be seen, let somebody call with `say`,
  and leave the talk to the click. Play it by walking in, not from a jump to the middle.
- **Set a talk's flags before the jump** (`gameflags.py nN=V`, then `startat.py`): a `sight` trigger talks on arrival, and the people of a
  map are rolled as the party comes in.
- **A whole talk, in every state it can be in** ([the talks](logs/2026-12-25-talks-recompiled.md)): list the flags its entries ask about.
  For each set of them jump to a far area, set and clear the flags, give the items, set the hour, and jump back beside the person. Who is
  there depends on the hour and the story: read the actor's `group` and `if` first. Then compare each line in `dice.txt` with the layout.
  Run no more than three games on four cores: with four the looks came too late, and people seemed to be missing.
- **Playing a whole talk against its layout** ([the eleven talks](logs/2026-12-24-eleven-talks.md)): `logs/files/2026-12-24-eleven-talks-play.py`
  takes scenes (who, flags, items, square) and checks each line and menu of the dice log. Between two scenes with the same
  person leave the map (area 1, 45 59) and come back; a visit's rolls want their flags clear first ([why](#getting-the-party-there-startatpy)). A test for a
  class reads the sheet's flags word: `sheetedit.py 0 "flags|=2"` makes the leader a cleric too, and `sheetscore.py 0 wis=20` passes any wisdom check.
  A race is the sheet's byte 18h (`sheetbyte.py 0 0x18 3` an elf; the figure stays), and a thief's skill needs `thief.py 0 18`: the flag alone
  rolls against 0. [Draj's race and class](logs/2026-12-26-draj-race-class.md), whose player takes "race Elf" and "class Thief" among a scene's flags.
  An unmasking (`reveal`) opened with the eye waits until `pointer.py walk 60 150`; click its boxes through one at a time, for the
  tool's fast clicks run past them ([the fan book talks](logs/2026-12-30-fan-book-talks.md)).

### The ground, walls, doors and things

- **The leader alone sets off a walk trigger** whose byte +0Ah is 0, and any member can lead: the word at the load segment + 3781h
  (the sequel's 3C13h), +369h. In `ravager-fayina` member 2 leads. Keys 1 to 4 choose one ([first
  step](logs/2026-12-23-test-from-here-first-step.md)).
- **A trigger fires at every square the leader steps on inside its box**, and not when a move sets the party down there, so a line for
  an arrival goes before the move. To test a question on a map answer No, take one more step inside the box, then walk out and come
  back ([questions asked twice](logs/2026-12-30-questions-once.md)). A trigger also fires in a fight, so words for after a fight need
  `dead` and a rectangle behind the party.
- **A walk trigger that never fires**: the game runs one box a step, the first of its own list that holds the square, whether or not
  its `if` is met, and the list isn't in the layout's order (`test_ambushes.py` sorts as the game does). Never lay one box over
  another.
- **The party stops a row or two short of a map's edge**, so an exit strip on the last row is never reached. To walk to a map's foot
  use `click.py 160 175` (`walkto.py` aims too high there; where it stalls, drag the view with `scroll.py` and click the map point
  less the camera). Answer a yes/no box with the `y` or `n` key ([Draj](logs/2026-12-22-draj-way-in.md)).
- **A new map's doors, walked** (logs/2026-12-29-editor-doors.md): a save made on a map keeps the triggers it had, so a door
  added there isn't in it. Jump to another map and back (`startat.py`) before you walk to the door. Jump to the square four
  below the door and press Up four times with the window's keys. In the sequel read the place with `startat.py`'s `attach`
  (`state.py` is Shattered Lands'), and for a save look at the picture after each click: a click on a row under the pointer
  moves the save to that row's number.
- **A shut gate in the old pens** opens with the look pointer on its foot, from beside it. "NO LINE OF SIGHT" at somebody in a cell means
  that the gate is shut ([log](logs/2026-12-26-draj-white-jaguar.md)).
- **A door or gate borrowed for another map** (logs/2026-12-22-draj-maps.md) can stand open in the game though the editor's
  picture shows it shut: the arena's bone gate (2059) did. Look at it in play, or bar the way with a plain fence piece.
- **Furniture carried to a map with another palette** (logs/2026-12-22-draj-maps.md): its shadows use the old map's
  own colours (80-104 in area 11), which can be bright red in the new one. The editor shows it too, but small. List
  every borrowed piece with such colours under the layout's `recolour`, not only the ones that look wrong.
- **Trying many containers** (2026-12-23, logs/2026-12-23-new-area-finds.md): `startat.py AREA COL ROW` to a square beside
  each, `pointer.py look 60 150`, then a held click (0.15 s) on the piece's drawn pixels, not its box. Never `teleport.py` across the map
  between two: the next window stops the game with "Failed to open window". A click on a party member opens USE instead, so
  stand below or beside the piece. One click takes a thing. **Escape** closes the contents, and with nothing open it
  opens the game menu. An eye that stays red from every side means the square under the piece's top left corner is wall.
- **A small switch** (the tunnel's lamps) may open its Look box only from the bottom of its picture: try points down it with the eye.
- **Scenery a script switches** (`toggle`) needs an animation script, or its picture never changes, and is drawn from the script
  step's offset: compare a door's place in play with the editor's
  ([toggle](../obsidian-edition/DEVELOPMENT-AREAS.md#writing-lines-replies-and-actions)).
- **Use on the map**: an orange ring round the look pointer's eye means that the thing has no use. In Wake that is also
  what a thing of the mod's own with a number from 12000 on shows (2026-12-22). `ravclick.py`, not `click.py`, in Wake.
- **Walls on a new map**: hold each arrow key against every side of a room, the south above all. A picture
  doesn't show whether a wall stops anyone. On 2026-12-22 the party walked out through a south wall that looked right.
  A click a square or so from the party's own feet shows the no-entry ring on open floor too.
  [Walls and scatter](logs/2026-12-22-walls-and-scatter.md)
- **Look at a map on its first visit** (2026-12-26, logs/2026-12-26-varied-idle-movements.md): an object with a height of its own is drawn that
  much higher then, and not on a later visit. For a before and an after, load the save anew for both.
- **The camera set in memory** (`camera.py`, `teleport.py`) is drawn only after the pointer has moved a few times: `click.py 60
  150 none` two or three times, read the camera again, then work out the click. Parts left as they were are drawn anew by
  opening and closing the inventory (`xdotool key i`, then Escape).
- **Right after a move into an area, the sequel's shade may be the wrong colour** (pale purple specks beside walls)
  until the view scrolls: walk two squares before a screenshot of a map. Open a copied door with the look pointer like
  any other. [Copied pieces](logs/2026-12-22-copied-pieces.md)
- **A new pale figure needs a look at night too** ([log](logs/2026-12-26-draj-white-jaguar.md)): colours 216, 217, 30, 31, 46 and 52
  turn bright blue in the night's light. `nighttint.night_table` gives each colour's night twin without a play.
- **Filming figures that move while they stand** ([log](logs/2026-12-26-creature-idle-movements.md)): the pointer well inside the window (at its
  edge the map scrolls), and longer than one round: a script's wait over 99 stands ten times as long. Count the changes of drawing, not the
  script's steps, since a step can keep the same drawing ([a review in the wide view](logs/2026-12-30-idle-figure-review.md)).
- **A frame that shows only now and then**: grab the window 100 times or more and count the grabs with few colours
  (a normal map has hundreds). One bad picture among good ones is a fault to count, not a bad grab. Compare with the
  feature off.
- **Wake's saves hold the walk map of every area visited**: to see a mend of one, load a save that hasn't been there
  ([log](logs/2026-12-29-small-leftovers.md)).
- **A trip through a map that moves the party on** ([the skimmer](logs/2026-12-23-skimmer-trips.md)): start the film before the
  jump, since the ride lasts about nine seconds, and read the four members' squares while it runs. A jump by `startat.py` leaves
  the leader facing another way than a trip from the pilot's talk, and the others' places follow the way the leader faces: play both.
  What moves at the edge of a wide view is seen only in Dark Sun Recompiled.
**An item behind somebody**: hold Alt (`xdotool keydown --window W alt`), put the eye on its name and click; the name acts as the thing itself. The names
move with the pointer, so read the place again just before the click (`labels.place`). [Log](logs/2026-12-27-names-to-click.md).

### The editor and a map under test

- **A map with its flags and hour set**: the area editor's **Test from here** (or `dsloader play --area-test PLAN`,
  areatest.py) sets a layout's flags by name and rolls its encounters, which `startat.py` doesn't. On Linux it
  needs a stand-in `DOSBOX/DOSBox.exe` that runs `dosbox "$@"`. [Test from here](logs/2026-12-22-test-from-here.md)
  With that game's pid in `$PLAYTEST_WORK/dsun.pid`, `click.py` and `pointer.py` work on it. [First map](logs/2026-12-25-first-map.md)
- **Test from here in Wake on Linux**: the stand-in `DOSBox.exe` must also swap `game.ins` for a one-track `data.cue` (as
  `ravstart.sh` writes it) in the configs it is given. Shift skips the intro ([drawn doors](logs/2026-12-23-drawn-doors.md)).
- **The clock in a Test from here game goes forward only**: a clock set back looks like a loaded save, and the test
  sets its own hour again. Use `gameclock.py +10` (`ravclock.py +10` in the sequel), the next 10:00. If the save already
  stands on the map tested, that map's own script doesn't run at the start: leave and come back
  (`startat.py`, `--rav` in the sequel). [Hours and shifts](logs/2026-12-22-hours-and-shifts.md)
- **The editor's own windows by script**: [the whole map](logs/2026-12-26-whole-map.md)'s four scripts click them with `xdotool` and
  write down every message box; its sweep tries every box of every Scripts page. If you kill DOSBox to end a **Test from here**, press OK
  in the Loader's "DOSBox closed" box, or the next test is refused as "already started".
- **A map left out**: the end of `obsidian-edition/play.log` says "Started without the new areas" and why. A whole chapter goes when
  one of its maps broke the build, as `requires` takes the rest out with it. `areas.LEFT_OUT` after `launch.prepare_patched_game`
  names the one, and so does `test_start_files.py`. The plain game files don't show it, since the Loader's patches fill the scripts
  first ([Draj](logs/2026-12-22-draj-pens-villa-pyramid.md)).
- **A map that crashes on entry** is found fastest by halving its people: write variants with fewer actors (and their object rows) and
  `startat.py` into each. Copy a variant into `areas/sl/` by its absolute path ([the village](logs/2026-12-21-isles-act-2-village.md)).
- **A staged map** (`grey-isles/areas/sl/`): copy it, and every file its `requires` names, into `areas/sl/` before `loadsave.sh`. Take
  them out again (`git checkout` the live ones, delete the rest) before the tests and the commit: three staging tests fail while they
  are there.
- **A changed layout needs a fresh visit** ([Draj](logs/2026-12-23-draj-opens.md)): a save made on the map names triggers that are gone
  ("BAD GPL EXIT" at every click) until the party leaves and comes back. A save made on a map the Loader leaves out stops the game as
  it loads.
- **Testing a save under a changed layout** (2026-12-23, [log](logs/2026-12-23-audit-fixes-played.md)): save on the map, put new pieces
  first in the layout, remake `areas/sl-numbers.json` (`python -m dsloader.areanumbers`), start again, load. A person needs a piece
  in `objects` too.
- **A new doorway in a layout**: start from a save in another area and enter through the neighbour first. A loaded save brings back the
  current area's triggers from `SAVE` 37 (SL) or 38 (Ravager), so it misses a doorway added since. Save inside, load again and walk back
  through the door. A rectangle's 13-byte record holds the GPLI number on disk and the routine's offset in memory: check both.
- **A doorway drawn in the editor but not seen in SL**: run `python3 drawlist.py all` and check the visible window and drops in y. The
  game's scan stops at the first row below the view, so append placements to the layout and keep the draw list sorted by y.
- **Borrowed art** ([log](logs/2026-12-17-area-imports.md)): walk off the imported patch to see the whole of the ground. Use a tile number other
  than 0 in Ravager, and check new BMP numbers against RESOURCE as well as the object file, with SL's combat picture among them.
- On a temporary map with `fill`, set `"open": true` for a walk or a fight. Otherwise the whole grid blocks sight and feet.
  The [Dragon test](logs/2027-01-02-zdragon.md) used `{"art":"ssi/dragon"}` and `figfilm.py check DIR Dragon=dragon`.
  For the [redraw](logs/2027-01-02-dragon-redraw.md), use `{"art":"obsidian/dragon"}` and `Dragon=green-dragon`.
  In a copy of Wake area 50, place the figure at (26, 69) and arrive at (22, 70) for a clear view on open ground.
- **Borrowed speakers** ([log](logs/2026-12-17-area-import-scripts.md)): look at the camera again after you change the pointer to the eye.

### Fights on a new map

- **Allies in a test fight** ([Acts 2 to 4 shipped](logs/2026-12-22-isles-ship-acts-2-4.md)): `fightout.sh`
  sets every creature outside the party to 1 HP, allies too; `KEEP_HP=1 HEAL=1` keeps an ally's strength
  while the party is healed each pass. An ally's death pays no XP in the game (one by a Psionic Blast once did).
- **To attack someone friendly**: `pointer.py attack X Y`, then `click.py` on the figure's chest ([Arant's
  guards](logs/2026-12-22-arant-night-guards.md)). Stand beside them with none of the party between: from four squares off every click
  gives the red sign, and a party member in the way is struck instead. A person's trunk is 14 pixels above the foot, a giant's 25 to 30.
- **A scripted fight that doesn't start** (`fight_on 0` with the foes standing there): the game starts one only if somebody of the party's side
  sees a foe within 24 squares, and a spell cloud blocks sight. Read `state.py` twice first, since a fight can be a second late. A bowl or a lever under a cloud
  answers NO LINE OF SIGHT: put the clock on 3 hours.
  One Dust Cloud (about 6 squares each way) hides an ambush; a second one can't be cast from inside it. [Isles](logs/2026-12-24-playthrough-isles.md)
- **A fight can be over in a second** at high levels: read `dice.txt` before you call it no fight, or raise the foes' hit points in memory for the test.
- **Does a death count for its quest?** ([the fire weapons](logs/2026-12-24-fire-weapon-deaths.md)): one foe alone at 1 hit point
  (`foeset.py N hp=1`; in the sequel one made by `startat.py --run`, 40 squares from the others), a missile with a big plus, and
  `gameflags.py` for the number its script sets. Click a level-up window away before reading it: the script waits behind it.
- **How hard is it? Several parties side by side** ([Draj](logs/2026-12-23-draj-side-by-side.md)): a checkout, a work folder, a
  display and a copy of DOSBox under its own name for each party (`PLAYTEST_WORK`, `DISPLAY`), and from then on every tool
  goes to the game whose variables are set. Three ran at once without trouble. Give each party its real levels and gear
  first (`levelup.sh`, `sheetedit.py`, `itemedit.py`), quick save it, and load that before each run. For a fight: hit points
  full (`healparty.py`), arrows (`setarrows.py`: an archer without any stopped Computer Control until 2026-12-23), `autoplay.py`, then the
  dice log's "Fight over" line. An item that goes into an empty slot needs 270Fh in its word at +8, or the game reads another item.
  For a small party drop members at VIEW CHARACTER and pass over their slots (their records stay, `gd.in_party`); a fight with
  spells is `castfight.py`'s ([its recipe](PLAYTESTING-SPELLS.md#a-whole-fight-with-spells)).
- **Is a fight harder than before?** One play says little: the same fight cost the same party 30% once and 48% the next time. Copy one quick save
  into two games, one with the old layouts and one with the new, and play it three times in each.
  [The count](logs/2026-12-23-draj-kalkin.md)
- **The last battle without the story** (SL area 10): `gameflags.py 270=1 n49=1` (2 for the commander), then
  `startat.py` to another area and back to 0x0A. `hp.py 1` lowers allies too.
  [Stock scenes](logs/2026-12-22-stock-scenes.md)
  To keep allies alive through it: `hp.py 1`, `foeset.py N hp=200` for each ally, then `KEEP_HP=1 HEAL=1
  fightout.sh` (a Psionic Blast can still kill one, and only that kill of an ally has been seen to pay the party XP).
- **An ambush the party can run from**: play the flight too, and come back by day and by night.
  - Whoever lives stays where the fight left them, in daylight too, until something takes them away. An `every` encounter with a chance of 0
    does.
  - An ally isn't one any more on the next visit: `spawn` them again.
  - `killed` hears only a blow. Acid, poison or a cloud kills without it (`gone` sees those), so end a fight with a party that carries acid.
  - A caster with a foe next to him stabs. Set him eight squares off with a clear view, and look for his spells in the log.
  - A friend's `gear` is only drawn. In a fight they hit with their sheet's `dice 1` and `sides 1`.
- **A creature in memory (`whereis.py`) that the screen doesn't show**: look for its picture's number in `cachelist.py all`. A length
  that isn't its own means a wall has the number ([encounters](logs/2026-12-25-isles-encounters.md)). So look at a picture of every new
  creature, not only at the dice log.

### On Dark Sun Recompiled

- **The wide window**: the open map can show more than the game's 320 across, so `walkto.py` and `click.py` land beside their target.
  Make the window 1930 x 1113 (`xdotool windowsize`; in a container `SDL_RENDER_DRIVER=software`) and grab 1920x1080 at (5, 28). A
  click with `xdotool` is the picture's place plus 5 across and 28 down, held 0.13 s, and one map unit is 3 pixels. Park the pointer
  at 900, 8 before the shot ([hemp fields](logs/2026-12-26-hemp-fields.md)).
- **The pointer stands still and no click lands, as if the game had stopped**: the display's pointer has run into a corner, outside the
  window. `click.py` brings it back; by hand, `xdotool mousemove 160 120`.
- **After Recompiled is built again, read its symbols again** (`nm build/cmake/dsun`): a tool that finds the wide view by an old build's
  addresses clicks far off the window, and the party looks stuck.
- **In a fight** there `foepos.py`'s places are the picture's (X - 480) / 3 and (Y - 240) / 3. With the panel's Detail and + pressed a
  roll's whole line shows ([log](logs/2026-12-27-night-natural-attacks.md)). The windows' buttons, and how to see each change in a
  film: [log](logs/2026-12-28-mixed-party-window.md). A crossed-out eye on somebody means a wall between: walk to their room first.
- **For a night picture of *Wake*** attach the Loader's log (`python3 -m dsloader dicelog --pid`), not `ravdice.py`, which only reads
  and leaves the map in daylight.
- **Is a picture on Recompiled's screen the one it should be?** Grab the root window at 1920x1080 and compare the middle of each dot: a face's dots
  are 4.72 pixels wide there, an inventory painting's 3.86, and the grab is off by 1 at most.
- **Recompiled's Journal stops the game while it is up** (logs/2026-12-27-keys-windows-words.md): the game's window grabs black and keys
  wait. Grab the root window and close it with DONE first. It needs the dice log under `python3.12` (Tk).
- **"Stack overflow!" on Recompiled** (logs/2026-12-27-keys-windows-words.md): read the first "no function" line in `dsun.log`: an
  entry or a list of cases its finder missed. Press every key a changed window takes on Recompiled too, not in DOSBox alone.
- **`DS_PAD_PLAY` counts from the window's opening**: `start_recomp.sh` takes half a minute or so before that. Wait for its `[pad]` lines in `dsun.log`.
- **On Dark Sun Recompiled, "the game exited (code 1)" right after "DSCLOG2 loaded"**: the `dsun` is a copy made before
  `build_mod.sh` built the sequel. Use the newest `build/cmake/dsun`. [Fire weapon](logs/2026-12-24-fire-weapon-deaths.md)
- **DOSBox and Dark Sun Recompiled side by side**: both starts write `dos/GPLDATA.GFF` of their checkout, so the later one takes the
  earlier one's jump scripts away ("no GPL 4005", "NOT MOVED"). Start one from a git worktree of its own.

### When the game stops or a picture is wrong

- **Is it a freeze?** Read DSCLOG's `main_ticks` twice (`nasm -l` gives its place): if it stands still while the BIOS clock
  goes on, the game's main loop has stopped. `dsloader/freeze.py`'s `ticks` says where it is instead, and the chain of
  saved BPs up from there whose call it was. [Draj](logs/2026-12-23-draj-side-by-side.md)
- **The game stands still at PLEASE WAIT**: `gdb -p PID -batch -ex "thread apply all bt 40"` on Recompiled (every frame `ds1o_fn_XXXXX`
  is a routine of the game's), three times over: the innermost frame that stays is the loop. Its C, with the game's
  instructions as comments, is in `build/ds1o/gen/`; the same bytes are in DSUN.EXE (logs/2026-12-26-leave-in-stride.md). Try a jump's freeze by a real
  exit too before calling it the tool's: that one was the game's, and met by the jump because the leader's step has the others walking.
- **A freeze report whose newest functions are all `fn_02257`** (or the sequel's twin) is the walk through the game's memory blocks with a block's header
  written over: walk them in `memory.bin` from the word at load segment:0FE7h (size and previous block, 2 words each) to the first that makes no
  sense. What lies there says who wrote it.
- **"Memory is running low: 0 KB spare" can mean the game has stopped** (2026-12-25, logs/2026-12-25-empty-view-window.md): the watch reads a dead game's
  memory. Look at the screen and at `obsidian-edition/dos/GAMEMSG.BIN` (its time, and the game's last words) before looking for a leak. Marks that
  never change again are the same sign.
- **A black window with the game's numbers still readable**: `ps -o stat -p PID`. `T` means that DOSBox is stopped.
  `kill -CONT` starts it, but the picture stayed black (once, 2026-12-22, cause not found): start again.
- **Keep the tests away from the game**: some rewrite the Loader's copies in `obsidian-edition/dos/`, which the game reads from, and
  the suite's windows cover the game, which then grabs black and loses its clicks. Give the suite an Xvfb of its own (`Xvfb :60 &`,
  `DISPLAY=:60`), and don't run it while the game is up ([leftover items](logs/2026-12-23-leftover-items.md)).
- **A stopped game**: `session.py stop` says nothing when it finds nothing to stop. Look that the pid is gone before you start the other game.
- **The combat log bright pink for half a second on arriving in an area of the sequel** is the kit's own: a dice log started
  by hand (`python3 -m dsloader dicelog --pid`) takes its folder from `settings.json`'s `game_dir`, and without the sequel's folder
  there it can't read the area's colours ahead. Put the sequel's folder in it first (2026-12-28).
- **What the last game leaves behind** (2026-12-27, [log](logs/2026-12-27-restart-leader.md)): a fresh start of the program hides it. Try a change to creation
  or a new game after RESTART too, from a party in a state of its own: another leader (keys 1 to 4), gathered or spread (the menu's Gather;
  6 in the sequel), in a fight. The way: Escape, Saves (240, 48), RESTART (145, 117), CREATE CHARACTERS (170, 97), a right-click on a slot (64, 52),
  ADD (110, 68), a name, ADD (66, 163), RETURN (266, 172), START GAME (170, 80). Gather leaves the menu open: Escape closes it.
  And make another member than the first the leader on VIEW CHARACTER (the small mark left of the portrait) before START GAME: a mend that only
  ever saw the first one lead left the arena empty. Try a party with the first place empty too ([log](logs/2026-12-27-empty-first-place.md)). In the sequel's creation board `ravclick_recomp.py` can leave the X pointer below the picture and
  click nothing: use plain window coordinates (`xdotool mousemove`, then the button held 0.2 s).
- **Compare with the original**: a save from the mod loads in the stock game, so put a copy in a stock folder and start that
  in DOSBox on another display ([log](logs/2026-12-28-sl-second-half.md)).
- **A step that waits for a window must look before it presses a key**: Escape, Space and Enter also close a talk with one reply left, the
  Look box and the defeat window.
- **A talk left open swallows every click after it**, and a quick load does nothing while one is open, without a word: check a flag
  after it. A click to turn a page lands on the map when no page is up, and on a person it can start a fight
  ([another order](logs/2026-12-23-draj-story-order.md)).

### Levels, packs and saves for a test

- **A level up's windows at once, both games** (2026-12-27, [log](logs/2026-12-27-level-up-windows.md)): load `selling-junk-celgor` and run
  `kalprobe.py 217ffe03e8`, or `ravager-roost` and `ravprobe.py 217ffe03e8`: the pens' defiler's Talk, or a press on Reyhan, then gives each
  member 1,000 XP. First write the classes, levels and XP a little short of the next level (`ravlevel.py set` in the sequel): a preserver brings the
  spells, a psionicist the powers, a gladiator at 6th or 9th the weapon specs. The Loader takes a raise in the XP for an award and adds the
  prime requisite's 10%, so stay well short.
- **An inventory painting of another class**: `sheetbyte.py` on the classes. The race and sex stay as loaded, and a Ranger brings the species
  enemy window at the next step (the same log).
- **A pack with no room, or room for one**: fill it by script, then `dropcell.py MEMBER CELL` frees cells one at a time.
  [Another order](logs/2026-12-23-draj-story-order.md)
- **A quick save as a test's starting point**: `qsave.py load`, then the QUICK row, puts the party back in 20 seconds. A roll
  against a score can be forced in memory for a test's other half: the leader's CHA set to 1, say, never saved.
  [Draj](logs/2026-12-23-draj-opens.md)

### Trials of the Isles' maps and the editor's

Each goes with its play log, which has the whole run. The Isles' flags are named in the layouts.

- **Act 2's rooms and stalls**. They are checks by eye, on pictures.
  1. For the outpost follow the [glyph instructions](../obsidian-edition/areas/sl/README.md#opening-the-glyph-door-on-24), from outside 24.
     Approach the slave hold at (81,69). From (88,60) go east to (96,60) and walk south down the steps to (96,65). Check both closed doors.
  2. In a disposable copy open the glyph picture and clear (96,66). Walk into the pens at (96,70) and back on 24. The hold should still be shut.
     Test its opening separately.
  3. Visit the barracks at (35,53), the captain's room at (41,61), the kitchen at (49,61), the receiving desk at (77,72), the strongroom at
     (69,46) and the sickroom at (102,46).
  4. On 36 check the foot of the stair from (30,39) and (22,39). Walk south through the market and look back at the two ends of the harbour
     cliffs from (51,70) and (70,70). The light silt at the shore should block the party. Use the pier at (63,75) to reach both skimmers, and
     check the open wade lane at (104,57).
  5. On 36 compare the stalls at (42,42), (59,42), (63,44), (71,40) and (88,44) at 11:00 and 23:00.
  6. On 16 follow the houses from (40,60) through (59,65) to (75,66). Look north from (64,45) to check the clear approach to the seat.
- **[Act 1 route](logs/2026-12-20-isles-crossing.md)**. Use
  [a disposable install](../obsidian-edition/DEVELOPMENT-AREAS.md#the-grey-isles)
  and a save from outside area 20. Start west of the ridge at (95,40).
  Walk east to (126,40), through 19 to (126,56), then northeast on 1
  to the arch at (103,21). Follow the bends on 22 to the Old Watcher
  at (91,64). Look at his torso and choose the lips. Read the sign
  at (109,32). Backtrack to (14,96), then west across 1 and 19 to
  20. Walk back across the cut to (95,40). Drag the view past the
  leader if the party reaches the edge of the screen. With saves off
  and PT_NO_EDIT=1, use `clockset.py 54000` and check the panel and the
  maps' `Night` flag. Check both directions into the night fight
  in fresh copies. Restore the time before stopping. Remove the maps
  and load a pre-test save to check 20 and Laussa again.
- **[Act 1 guardian and return hunts](logs/2026-12-20-isles-return.md)**.
  Enter 22 from a pre-campaign save with +2 or better weapons.
  Set PT_NO_EDIT=1 KEEP_HP=1. Approach (63,59) from (61,59).
  Check the flag `Stone stirred` and one 63 HP Earth Elemental.
  Defeat it. At (93,62) Look at the Watcher at (91,64), choose the
  lips and ask about going back. Walk west through the quiet bend.
  Exit via (14,96). `Hunt ready` should set and `Hunt roll` clear.
  Return via (103,21) on the Cliff. Check `Hunt roll` is set. On a miss,
  leave and try again. On a hit, leave the hunters alive for one
  round trip. Check for the same pair. From (32,39) walk to (36,43),
  pan south and approach (38,45). Check two Wall-Walkers at 27 HP
  each. After combat, walk south past the broken column to (36,55)
  before heading west. Exit and repeat until another pair appears.
  For the shore, stand at (64,46) in 1 and compare clock 14400
  with 54000. Step off and back for the four floaters. Restore
  the clock before stopping.
- **[Tunnel figure motion](logs/2026-12-20-isles-stride.md)**.
  On the return hunt above, frame the fork at camera (424,680).
  Record before stepping east twice and south twice from (36,43).
  Compare the feet against the paving during the approach. Check the
  rear legs stay planted when the claws reach, then check the return
  to stance. Inspect the Watcher over the grey paving before talking.
- **[Wash and locker route](logs/2026-12-20-isles-rewards.md)**.
  Use a fresh save. In 19 check `On watch` for the entry attempt (set once
  rolled, hit or miss). The soldiers have no flag of their own: each visit rolls
  again, even after a win. A miss lasts until exit. Return
  from 1 at (1,56) for a fresh attempt. Approach (71,76) from
  the east on a hit. Fight with PT_NO_EDIT=1 and KEEP_HP=1,
  leave, return and check (65,76) for duplicates. For the loot
  stand at (37,71) and use the crate at (34,70). Rest at (38,72).
  In 1 stand at (56,50). Use the wreck at (53,54) and the locker
  at (56,53) for Arrowbane. With new items enabled, check for
  Windlash +1 at the camp and the circlet in the locker.
  Pan the crate clear of the calendar strip. Clicking the date opens a separate window
  and pauses DOSBox. Close the calendar with Escape. Try once
  without the key and again with Cilla selected for Open Locks.
  In 22 cross (25,65), look at the Watcher from (93,62) and
  choose the lips. Ask about the carved boat and the last load.
- **[Message strips](logs/2026-12-20-isles-messages.md)** fire on each
  square in SL. For one message per crossing, guard it with a flag,
  set the flag before showing the text and clear it on every walkable
  way out, including diagonal steps around the ends. At night in 22
  cross (14,87), dismiss the lamp text and walk left to (12,87).
  Expect one log line. Step north to (12,86) and back to read it again.
  Test both columns of the sign at (109,32) and (110,32). In 19 walk
  along column 13 from row 42 to 40, then east one step and back.
- **[Area capacity](logs/2026-12-18-area-limits.md)**. Count the eight-byte draw
  rows at far DS:6690 (Wake 67B7) using DS:1F72 (Wake 264E), including
  the four party indices. For a density test also count distinct live
  indices at +6. A negative word can be an offscreen object awaiting
  resolution. Wake flag 20h shares a record across repeated placements.
  Check the ordinary free head at DS:4D74 (Wake 56F1). A value of 9999
  and an unresolved row in view together identify exhaustion.
  When checking triggers, include MAS 99 before counting a region's
  registrations. It takes 16 records in SL and 33 in Wake. MAS 99 runs
  only at START GAME: a trigger added there never fires in a loaded save,
  so try one from a new game, or register it in each area's own script. Check the
  free head at load+3781:032D or load+3C13:032D for FFFFh.
  Check picture slots again after walking. Wake resolved 270 live
  indices before caching any of their banks. For a store-size reading
  match the handle ID to its directory entry before reading +4.
  The cache end can exceed the size even when the figures look right.
- **[Act 1 art gallery](logs/2026-12-21-isles-art.md)**. A filled SL test map needs
  an explicit walkable grid between the arrival and the talkers. Blocked
  ground can show every picture while Look reports NO LINE OF SIGHT.
  Check the camera and panel after each portrait before clicking the next.
  Only press L if the log is visible. Opening it over the seated survivor
  hides the Talk button near the bottom of the screen.
- **[Grey Isles art](logs/2026-12-18-grey-isles-assets.md)**. Walk both ends of a wide
  gallery before comparing live pictures with ETAB. On entry the list included all rows,
  but the offscreen pictures only resolved as the party approached. To check a carving
  against the night tint alone, leave lights out and check the night switch is on and the
  world light switch off.
- **[Unused SSI art](logs/2026-12-18-unused-ssi-art.md)**. Use the flag
  doors with the two camps in the log. In SL use Look at 192,85 and the
  lips at 219,115. In Wake click 192,87 and right-click twice there,
  then click 176,104 and 206,135. Check portraits 34 and 9. Choose 1,
  return to Walk and guard with G. Give the giant enough HP to survive
  the party's first reactions. For night, disable both save switches
  before starting, set 23 with gameclock or ravclock after entry and
  press L to see the cold stones as well as the fire. Restore the clock
  and quit without saving.
- **Testing [area scripts](logs/2026-12-17-area-scripts.md)**. Start from a save made before the
  first visit. Use the eye on the quest giver, then the first Look button. Choose 1. Save and
  reload before touching the orange rectangle. Check word 147 in SAVE 30 for desert.json
  or 151 in SAVE 31 for tyr.json. For the live value use the pointer at the money segment
  plus 347h. Open the chest with the third Look button, close it and return to Walk.
  Approach the rectangle a step at a time to keep from going through the nearby door.
  Sight (1Bh) can give hunt orders (08h) at a chosen range. Check which creatures actually
  turn hostile. In Recompiled use the executable built with the matching helper images.
- **[Packed flags and the watch quest](logs/2026-12-18-area-quests.md)**.
  Use either the [flag layouts](areas/flags/) or the `-watch.json` examples
  in [stories](areas/stories/), one layout per destination. Enter as above.
  1. In the flag layouts, talk to the druid or thief. Light the beacon,
     then speak again and put it out. The old word stays at 1. The next
     word changes from 8001h to 8000h. Save, close the gate and check
     that the gate replies vanish. Reload. Check the dark beacon and
     open gate. Step north until the message appears.
  2. In the watch layouts, accept and hand in one gythka. Take one from
     the rack if necessary. The script can take an equipped weapon, so
     use a test party. Leave the talk and save. Return, hand in another
     and reload. Read three little-endian words from SAVE 30 at 294 in
     SL or SAVE 31 at 302 in Ravager. Expect 1, 1, 0 again.
  3. Check the changed greeting. Hand in two more blades. Try the gate
     and choose Fight. Click the raider with the attack pointer. After
     victory the words should be 8001h, 3, 1. Walk through columns 60–62
     at row 58 in SL or 75–77 at row 84 in Ravager. Check the message.
     The door just north also lets you return for another pass.
  4. For a split conversation make 128 lines, each with a link to line
     1, the next line, line 128 and an end. Use numeric locals for a
     single chunk. For multiple chunks, check that both automatic talk
     counters appear in the layout. Calls across chunks have fresh locals.
     Put sixteen set actions on line 128. Take the last link and the first
     link twice. End, save and reload. The shared flag word should be FFFFh.
  5. For stacked tests on a trigger, compare the first party member's race
     and class, add `if chance 100` and `if check STR 1 +20`, and show a
     message. Use one rectangle with four conditions. Putting several
     triggers on the same rectangle can hide all but the last one.
- **[Grey Isles creatures and script actions](logs/2026-12-17-area-creatures.md)**.
  In a private setup use [these two layouts](areas/isles/) in place of the earlier
  examples. Keep only one layout per destination. Enter from 2 or 50 using the
  same doors as the area tests. All 16 figures stand around the entrance.
  1. Look at Dirssa two squares east of the arrival point. Click the lips and
     continue past any description. Check his face. Choose **Pay me first**.
     Check ceramics (+25), XP (400 before class splits and bonuses) and one
     extra Gythka. Choose **Take back the blade**. Check the party item count
     is back where it started. Talk again. The payment reply should be gone
     because **unless paid** hides it.
  2. Save inside after the payment. Load that save separately for each remaining
     answer. **Lead us home** goes to 2 or 50, **Leave us** removes Dirssa,
     **Fight me** starts a fight with him. Click the words, since the flag
     changes the reply numbers. In Ravager use Tab, disk, Save or Load.
  3. Choose **Show your true face**. Right-click on bare ground to return to
     Walk. Watch the change and the attack. A stuck eye pointer pauses orders.
     Decode the talk and follow 6Fh. Its script must differ from the talk.
  4. Choose **Call the herd**. Guard with G on party turns. Watch the giant
     and kank advance. Read SL's `slotcount.py` and Ravager's `ravdress`
     cache before and during combat. Start outside again if scripts change.
- **New creature sheets and services.** Use the [Isles trials](logs/2026-12-18-isles-stats.md) for the layout
  and route. Test at most twelve distinct NPC sheets together with a
  four-person party. Look at each before combat. Different HP maxima on
  otherwise identical donors expose sheet collisions. Leave Look before
  waiting for an actor to walk. G guards the current fighter. After F9
  and Return, wait for the map and read the camera again. A talk or a
  load can shift it by one to three squares. L hides the log over a
  merchant. Test S twice, then drag the quest item onto Sell as well.
  A refusal prints I COULDN'T SELL THAT in the log. After a healer
  answer wait for THE PARTY RESTS to finish before reading HP and effects.
  The fee is deducted before the healing animation.
- **[SL scenery tests](logs/2026-12-19-walls.md).** Use negative stock
  object numbers as the editor does. Slot 32 loads RGN20.GFF. Compare
  Check area with the WALL banks at 3200–3230 in the built GPLDATA.GFF.
- **Round 7 test maps.** Use [these placements](../reports/round-7/follow-up/) on SL 1 and Wake
  53. The first camera is 808,704. Look at the guard (112,90), click the
  mouth and take the device. The guard walks west. Recheck the camera
  after a talk. Use the key on 1000,760 or pull the lever at 920,760.
  Walk north through column 63. The hinge can stay blocked. Get everyone
  past the door before using it again from the far side.

  The healer at 968,760 offers a paid service or scripted rest. Check
  both HP and the active effects before and after. SL needs a capable
  party caster for disease. To force an encounter, set the chance to
  100 and choose a peaceful group within sight. Look at the fire ring
  for the safe alternative. At 904,856 pick the member with the spare
  weapon, S, Take It, then S again and try ordinary Sell on the device.
  See the [play log](logs/2026-12-18-area-round7-followup.md) for prices
  and the exact test parties.
- **Testing a double gate.** Use the [paired gate layouts and saved starts](logs/2026-12-18-paired-gates.md).
  Keep scenery clear of both leaves. Verify the six GMAP bytes at
  47 × 128 + 61 while the party stands south of the gate. A script can
  run with no change to passability. Close the gate after trying the
  key, then test the lever and walk through. Record party positions
  as well as the grid. An occupied cell can read 96.

## Talking

For a map of ours, see also [talks on a new map](#talks-on-a-new-map).

### Opening a talk

- **With the eye**: `pointer.py look 60 150`, a slow press on the person's figure, then the first button of the Look box, the lips. The
  body is some 12 to 24 pixels above the person's map position. The view is crossed out (a ring, or red) where a click does nothing.
- **The lips move with the box**, which is as wide as its longest line, so read their place from a shot. With the box in the middle of the
  screen they are at 177 for a short name and 188 for a long one with a weapon, at height 133: `click.py 183 132` hits both.
- **A click a pixel off the lips** prints the creature's whole stats line with PRESS CONTINUE. Click Continue (30,157), then the lips
  again, a pixel lower or to the left.
- **The Look box closes** with Escape, Space or Enter, a right-click, or its fourth button, the plain rectangle at its bottom right. A
  monster with more to tell than the box's one sentence then shows the whole description in the dialogue window (Continue, 24,157).
- **A red eye on somebody** can be NO LINE OF SIGHT, as the dice log says: the arena's tied-up prisoner seen across the bone fence from
  the gate side. Walk round first. After a teleport the eye is crossed out on everything until the party has walked a step.
- **Someone who walks** (the Trustee): wait where the rounds pass, and when he is on the screen and near, put the eye up. It stops the
  game, and him. The walk arrow can answer NO PATH FROM HERE even from beside a person: Talk in the Look box works.
  [Where somebody on rounds is going](logs/2026-12-31-trustee-rounds.md) is 19 bytes an object at (load + 3972h):8A6h: the goal's square x
  and y, then the order (15 a walk). The way is 28 bytes an object at :366h, the direction at +11h (FFh none).
- **Someone lying down** (Toma, the matriarch's son): look about 7 below the place in the layout, from beside them. A jump onto the square
  puts a member in front, and the USE screen opens.
- **Somebody who speaks on sight** does so at once after a teleport beside them, once a visit, and the next `click.py` shuts the line
  unseen: take the picture before the click.
- **Clicks meant for a talk that never opened** land on the party and bring up the USE screen. Escape closes it; put the eye up and look
  again. A talk still open swallows the next look: end it first.
- **Who it is**: the dice log can name a first line's speaker after an older portrait ("[Matriarch]" over Dirssa's first line), and Pehtucl
  is "Templar" in the stock pens. The picture shows the right face.

### Choosing a reply

- **Click the line, or press its number.** 1 to 5 choose the lines on show (`xdotool key --window $W 2` chose Kurzak's second line). 6 to 9
  choose the replies under MORE, by the numbers that the dice log gives them. With one reply to choose, Escape, Space and Enter choose it
  too. Once the list is scrolled, 1 to 5 still count the lines on the screen, not the dice log's numbers.
- **The list**: five replies show at once. A click on the down arrow (311, 187) moves five rows, or to the last five, and the last visible
  line is at about y 189. **A menu shows ten replies at most**: the eleventh on can't be reached, though the dice log lists them
  ([log](logs/2026-12-22-kurzak-weapons.md)). DS:1F0Bh says how far the list is scrolled (the sequel: 044Ch); a new talk opens at 0.
- **Work a talk by its words**: `talkpick.py "Tell us about the isles." @isles "Goodbye."` picks each reply by its text on whatever page it
  stands, takes the pictures with the pointer off the words, and prints what the talk log says.
- In a script that loops on a menu, pass `xdotool key` only a digit, never text taken from the dice log: letters are the game's keys.
- **In the recompiled program's wide view** `talkpick.py` misses the replies. Click them in a 1920x1080 grab: the first is at height 842 and
  each next one 40 lower, and the lips are where the box stands ([log](logs/2027-01-01-mirlon-directions-check.md)).
- **A picture of the replies**: a pointer left on one turns it red, so run `click.py 10 104 none` before `shot.sh`. Remove the old picture
  first, because a capture that fails leaves it there.

### What a talk gives

- **A gift goes to the character who talks**, and a full pack refuses it ("You can't carry any more!"). Press 1 to 4 on the map to make
  another member the leader and talk again, or free a cell in memory (`dropcell.py`, whose list also shows what a talk gave or took). A
  scenery Use that gives an item is refused the same way, and its flag stays clear: make room and use it again.
- **A layout's item, for a talk that wants it**, is object 4600 plus its number in `areas/sl-numbers.json` ("bloom" is 73, so `giveobj.py 0
  4673`). The numbers changed on 2026-12-26: a save or a log from before has others.
- **A level gained in a talk** opens the spell or psionic pick windows over it: pick an icon, EXIT (and EXIT on "You have more"), then the
  talk goes on. One gained in a fight opens the same windows and stops `fightout.sh` until they are closed. Read a member's XP only after
  every pick is made. The party's bonuses and class shares count in a script's award too.
- **For a level-up in a test** write the XP and the spells before the dice log starts, which takes a raise it sees for an award. Don't
  click the map to focus the window, or the party walks off ([log](logs/2026-12-28-no-blank-spell-pages.md)).
- **A person of a map of ours can be killed** with the attack pointer: click the figure, run `fightout.sh`, and the `killed` actions run
  ([Hadra](logs/2026-12-23-hadra-talk-shape.md)).

### Scripts and probes

- **A talk that calls another script (`14h`) forgets its locals**: the game clears them as it loads the other script, and again coming back.
  A menu line shown by a yes/no local is gone after the call, so after adding a reply check that the other lines are still offered
  ([stock scenes](logs/2026-12-22-stock-scenes.md)).
- **Enter a nested talk through the outer script, and leave by its last goodbye.** A probe straight to Tristram's inner menu skipped the
  caller that handles her return ([log](logs/2026-12-18-cut-content.md)).
- **For a reply that ends with `15h`**, use a local `13h` call inside the target script. Called from another script it can skip its return
  or leave the dialogue open ([log](logs/2026-12-18-round-2.md)).
- **A part of a script run from a talk, with no walk there** ([log](logs/2026-11-30-read-languages-writing.md)): `kalprobe.py HEX` (the
  pens' defiler, from `selling-junk-celgor`) and `ravprobe.py HEX` (the sequel, Reyhan) put script commands in the talk. A `14h` with the
  place and the script (`gpl.encode_op((0x14, [('n', PLACE), ('n', SCRIPT)]))`) runs a region's USE or look part as the one who talks, the
  leader. A region's USE parts are MAS N's `6Dh` commands (place, script, object). SL reads the talk afresh each time; **the sequel keeps a
  talk once run**, so a second `ravprobe.py` needs the save loaded again. Load afresh too for each jump to another script.
- **A probe needs a portrait and a line before its menu** (`54`, `4F`), or the menu's picture stays up after a pick and the game looks
  stopped ([long talk menus](logs/2026-12-24-long-talk-menus.md)).
- **Say in the log what a probe stood in for**: the entry, and the conditions set by hand, beside any picture of it.

### Picking pockets

- **A try**: U, the thief's portrait on the USE screen, the purse under the spell counts (157,145, a slow press: the screen closes), then the
  purse pointer on the person. `pocket.sh X Y NAME` does it all, X,Y being the portrait's place: Cilla's is 108,108 in `pens-after-arena`
  and 115,112 in `pens-after-scar`. Press the person's body, not the legs, and not at y about 157, where the release lands on the result
  window's Continue.
- **The result** is a narration box with Continue (30,157, or the key 1). A failure that the thief neither slips away from nor talks away
  starts a fight: close the window, then click once more if a layout's `caught` or `attacked` line shows.
- **Somebody out of the line of sight can't be picked**, and a torch or a lantern is lifted by day only.
- **One pick is allowed for each person**, kept by the first member's name: `foeset.py 0 name=X` gives another (put the name back).
- **A pick that must succeed or fail**: run `pickdice.py` in place of the dice log, with its rolls in `$WORK/pick.txt`: `100 1 20 0` slips
  away, `100 100 20 0` is caught and not believed, `100 100 1 0` is talked away ([slipping away](logs/2026-12-27-slip-away.md)). For a fight
  after it, look for the other side's names in the log's "Round 1" line.
- **The pick pointer stops the map.** Over a person it is a purse in a box (ICON 6011, the sequel's 19123), and over nobody a red ring. A
  check for anything drawn over it wants the pointer moved off and a grab ([log](logs/2026-12-01-pick-pointer-trace.md)).
- **Kurzak's pocket, from `pens-after-scar`** ([log](logs/2026-11-07-release-check.md)): walk to (1816,408), (1704,408), (1592,440), then
  `viewto.py 1592 470`. He stands just south of the party, his figure at 190,118. Moving the clock forward fires his call: for night in
  the pens set an earlier hour of the same day (`gameclock.py 5` from the save's 08:57), then 9 for day.
- **The Trustee's pocket** is a reply in his talk, "(PICK THE TRUSTEE'S POCKETS)". It is offered only when the one talking is a thief within
  4 squares of him as the talk opens, and the key isn't stolen (flag 55), so a talk opened from across a room doesn't have it. The pick is
  the game's roll: make Cilla the leader (key 4); to make her fail, write -100 over her race's pick pockets byte
  ([log](logs/2026-12-23-draj-kalkin.md)). "You find a key!", then Goodbye hands it over with 250 XP. Its icon is a faint grey key on a grey
  cell: hover the cell for "SLAVEPEN KEY".
- **To catch the Trustee fast**: `pointer.py look` (he stops), `whereis.py Trustee`, `teleport.py X+20 Y X-160 Y-110`, then his figure at
  (160, 98) and the lips at (182, 130). The party isn't drawn until it walks, but the talk reads the written place. Scroll down three times:
  the pick is then line 4 and Goodbye 5 ([log](logs/2026-12-19-trustee-key-dinos.md)).

### People and things for a test

- **Kalzith's talk and shop**, and another speaker's talk put on him: [Kalzith](ROUTE.md#kalzith).
- **The arena's prisoner who dies and has the ring** ([log](logs/2026-12-27-journal-speakers.md)) is object 1202, no creature, so
  `whereis.py` can't find him: he is at map (347, 579), under the vulture. From `arena-celgor-user` run `arenawaves.sh` (seven waves), then
  move the leader to (300, 600) with `teleport.py` and walk a step. A look at him starts his talk at once, with no Look box. The body lies
  where the post's rope was, and a look at it finds the ring. The game's clock stands still through all of it.
- **The other prisoner there** has a Look box: his talk button is at the box's left + 12, his figure's y + 24. From `arena-celgor-user` a
  walk click there starts the first bout ([log](logs/2026-12-06-arena-prisoner-name.md)).
- **The gladiator exchange** ([log](logs/2026-12-18-script-slips.md)): put the temporary Kalzith dispatch into the copy with
  `PT_AFTER_PREPARE` before the load. The Look box's third button opens a money box, and a press on each stack takes 100.
- **A monster with a longer description**: `foeset.py N race=9` makes a foe's sheet undead, two more sentences (memory only, never save
  after).
- **A Journal page of your own making**, in either game: with the dice log stopped write lines of `journal.jsonl` with ids from 1 up, then
  `gameflags.py n198=ID n199=0` (the last line's id), and start the dice log again. Never save. With `pagedice.py` running, `echo "head ID" >
  $WORK/page`, then `echo journal` opens it.

## The creation screen

### Opening it


- **The main menu**: it comes about 30 s after the two title clicks (a CREATE CHARACTERS click
  before it does nothing: shoot, then click). If `click.py` reads the pointer stuck at (160,100) and
  clicks do nothing, the mouse isn't captured yet: `xdotool windowfocus W`, then `xdotool mousemove
  --window W 160 30 click 1`, and it follows.
- **To the creation screen** ([log](logs/2026-11-08-creation-least.md)): the main menu's CREATE CHARACTERS (165,92) opens VIEW CHARACTER.
  Its bottom icons (view, inventory, cast, effects) are at x 52, 76, 100, 122, y 171, and RETURN TO GAME (266,172) goes back to the menu.
  Right-click an empty slot (64,52) for NEW, ADD and CANCEL. NEW (110,57) opens the creation screen with a human man.
- **Nothing is chosen at first**: no class, discipline, sphere or kit, in both games. Click a class (fighter 250,29), VIEW PSIONICS and a
  discipline, and for a priest a sphere, or DONE does nothing. NO KIT is unmarked until clicked. `kitbegin.sh`, `kitsweep.py` and
  `ravkitsweep.py` make those picks. EXIT (278,160) leaves without keeping the character.
- The screen's memory (its sheet, the least and the most, the stand-in sheet): [the creation screen in
  memory](RESEARCH-MEMORY.md#creation-and-levels).
- **EDIT then a portrait click** must not quit either game ([the fault and its steps](HISTORY.md#from-the-guide-the-creation-screen));
  `start.sh`'s dice log gives SL the kits.
- **Wake of the Ravager's creation screen** (rules, kits, STORE, first picks): [its recipes](RESEARCH-RAVAGER.md#its-creation-screen).
- **A party made on the creation screen into a fight**: Escape on VIEW CHARACTER goes back to the
  main menu (the made characters stay), and **S** there is START GAME; then topartyfight.sh's steps
  from the message boxes on (typed, not cut from it: its first clicks are for the title, and
  (160,120) on the main menu is near EXIT TO DOS). Four fresh 2nd-level characters lose the arena's
  first wave to Tab + Return: check a USE screen at the gate, and take a shot from `tofight.sh`
  instead (logs/2026-11-16-spellarcher-fine-bow.md).

### The portrait, the painting and the figure

- **The race**: the big portrait (40,60) steps through the portraits, and with them the race and
  sex: read the sheet's +18h after each click (two clicks a race: 1 human, 2 dwarf, 3 elf, 4
  half-elf ... 7 mul). The race text and the small figure at the top don't change it (the figure
  rolls a new character).
- **The full-length picture** (top left) is the inventory's painting for the classes picked, or the game's with no class picked
  ([log](logs/2026-11-27-creation-inventory-pictures.md)). A portrait click leaves the class empty. DSCLOG's CREATION_PORTRAIT gives the
  game the key as it draws, and FIG_DRAWS draws it again after a class click. Crop a shot at `110x120+0+0`. Wake of the Ravager: [its
  pictures](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures).
- **Portrait clicks go round 14 figures**, in both games: human man 0, woman 1, dwarf 2-3, elf 4-5, half-elf 6-7, half-giant 8-9, halfling
  10-11, mul 12, thri-kreen 13. That is (target - current) mod 14 clicks. The thri-kreen with no class shows its one painting.
- **Every figure and build by script, either game** ([log](logs/2026-12-13-hair-repaint-options.md)): `python3 paintshots.py sl OUT --menu
  4:0,3,1-6 11:8` from Shattered Lands' main menu, `python3 paintshots.py rav OUT 4:0,3,1-6 11:8` on the sequel's open screen. It saves a
  320x200 picture of each figure and build (0: no class picked) and reads the sheet back, with exit 1 if a build did not take.
  `paintshots.py diff A.png B.png` counts the painting's differing pixels: the rest of the screen differs between any two runs.
- **The figure at the top** wears the class's outfit (logs/2026-11-27-creation-figure-outfits.md); Wake of the Ravager's: [its pictures](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures). To see the figure, crop a shot at `60x45+130+12` and scale it 400%; it changes at each class, race or
  portrait click. Read the game's blob of the screen's figures with `creationfigure.Figures(gd)`
  ([RESEARCH-MEMORY.md](RESEARCH-MEMORY.md#creation-and-levels)).

### Class, sphere, discipline and kit

- **The classes**: click a name (x 250; cleric 13, druid 21, fighter 29, gladiator 37, preserver
  45, psionicist 53, ranger 61, thief 69); a human's class must be clicked off before another is
  chosen.
- **A priest's sphere and a psionic discipline**: the **CLERICAL SPHERE** list is in the lower
  window (AIR 240,105, EARTH 113, FIRE 121, WATER 129; AIR is marked first); **VIEW PSIONICS**
  (240,138, in the KITS button's place on the kit page) shows the disciplines (P-KINESIS 250,106,
  P-METAB 114, TELEPATHY 122), VIEW SPHERES back. In both, while one is marked the others are greyed
  and take no click: click the marked one off first.
- **A kit** (logs/2026-11-15-kit-rebalance-checks.md): KITS (232,138) opens the kit page, where NO
  KIT (240,106) is marked and must be clicked off before a kit takes a click; the class's three kits
  are at y 114, 122, 130 (fighter: Myrmidon, Sentinel, Ravager; gladiator: Champion, Twin-blade,
  Brute; ranger: Stalker, Justifier, Seeker; thief: Swashbuckler, Assassin, Shinobi; preserver:
  Scholar, Battle Mage, Arcanist; cleric: Elementalist, Healer, Crusader, the Healer offered with
  WATER marked; druid: Warden, Lifebinder, Shapeshifter); a multiclass race's own kit is the only row (a
  mul druid/fighter: WILD FURY; a dwarf fighter/thief: G-FIGHTER, WAYFINDER). `sheetinfo.py` lists
  each member's classes, kits and weapon specs by name; `known.py M` its spells; `canuse.py M
  TYPE...` the kit rules for item types; `carried.py NAME` what it holds.

### Scores, age and name

- **STORE and RECALL in Shattered Lands** (logs/2026-11-29-dicelog-recall.md): STORE (115,190), RECALL (176,190),
  the die (152,96), in game pixels (kitdrive's `click`). After a RECALL the dice log gives the recalled roll's lines
  again (`RECALL puts back the stored roll, as it was rolled:`), about half a second after the screen settles; a
  score's click gives none.
- **AGE and the dice log** (logs/2026-11-19-older-loader-bugs.md): the screen's AGE (155,97 rolls
  the die, AGE under THAC0: crop a shot at `80x10+150+176` and scale it 300% to read it) is the age
  the character keeps (DSCLOG's roll, put in its sheet at DONE). The dice log gives no age while the
  screen is up, and at DONE `NAME is N (a human: 15 + 1d8 = k, as the creation screen rolled)`. The stand-in is a party slot (`gd.creating()` True;
  the first character's in member 0, the second's in member 1) that starts with the creation
  sheet's last age bytes. `sheetinfo.py`, or `aging.age_of(gd.sheet(M))` through live.py, reads
  the age kept.
- **A name**: click the name (40,128), press **Delete** 16 times (BackSpace does nothing; typing
  goes in front of the old name), type it, Return.

### The windows after DONE

- **DONE for a new fighter** (logs/2026-11-29-one-pick-window.md; the order in both games:
  a preserver's CHOOSE A SPELL, then PICK A PSIONIC POWER, then the weapon window): PICK A PSIONIC POWER
  first, its icons in a row at y 62 from x 123, the row closing up after each pick, so click 123,62 again
  for each of the picks (four for a 3rd-level human fighter); then PICK A WEAPON SPECIALTY (four rows of
  six icons, the Ravager kinds among them); a click on an icon (the gythka at 210,66) takes it
  ("SPECIALIZE IN GYTHKA" below, the dice log's gear lines); after the last, VIEW CHARACTER with the new
  member. Each window goes once closed, the creation screen put back under the next (SCR_KEEP: a shot
  between windows shows the creation screen whole, no rollers or frame of the last one left).
- **CHOOSE A SPELL at creation** (a preserver, after DONE): the icons are 6 a row, filled row by row
  (the Loader's `dsloader/spellgrid.py`), 19 apart from (113,71), rows 20 apart: the Nth spell from 0
  at x 113 + 19 x (N mod 6), y 71 + 20 x (N div 6). They are in spell-number order (Armor, Burning
  Hands, Charm Person, Chill Touch, Color Spray...; Shield and Shocking Grasp the 10th and 11th:
  Shocking Grasp alone first at (189,91)), and the list closes up after each pick. Pick one at a
  time and read `known.py M` after each: the number of picks goes by INT (a half-elf
  fighter/preserver 2/2: four at INT 16-17, two at INT 15), and a click past the last pick lands in
  the psionic powers' window. LEVEL 1 turns LEVEL 2 for a 3rd-level preserver's 2nd-level picks.
- **Psionic powers at creation** (logs/2026-11-11-psionic-picks.md): before the weapon window PICK A
  PSIONIC POWER opens: icons from (123,62), 17 apart, five to a row (the list closes up after each
  pick: clicking (123,62) again takes the next); the discipline button (117,140); the count beside
  it; EXIT (202,140), then EXIT at YOU HAVE MORE (140,91). The last pick closes it. Each member's
  known powers: `python3 powers.py`. **P-METAB's 14 powers** are powers 6-19 in order (Animal
  Affinity first): Cell Adjustment the 8th, second row third (157,79).
- **The species enemy window** ([log](logs/2026-12-28-species-enemies.md)) is a ranger's, between the psionic powers and the weapon window.
  It comes at ranger level 2 after DUAL too, and on the map about a second after a load for a ranger with no choice, once a load. Its
  pictures stand four to a row, 40 pixels apart and 34 down, from the window's corner at (72, 26).
  - The choice is bits 22-26 of the dword at +4 of the sheet. An empty place in the party reads the first member's sheet.
  - For a level by an award in `ravager-roost`, talk to Reyhan (in teal, at (150, 128) on the picture). A dead member gets none of it.
  - On the wide creation board at 1920x1080: ranger (1060, 386), EARTH (1000, 598), KITS (940, 694), VIEW PSIONICS (960, 694), the first
    discipline (1000, 597), DONE (1110, 870).
  - There too: the psionicist (1060, 354), the kits from NO KIT (1030, 566) every 32 down, PSIONICS (1440, 988) and WEAPONS (1745, 988) under the panel
    ([log](logs/2027-01-01-mind-warrior-one-pick.md)). A second click on a marked kit unmarks it.
- **The weapon window** comes last, and at a level up too. It is PICK A WEAPON SPECIALTY, OF EXPERTISE for a ranger, Battle Mage, Crusader
  or Mind Warrior, and OF CHOICE for a Swashbuckler. The first tile is centred at (75,32). Count only the choices on offer, in weapon order,
  six to a row, 34 pixels apart both ways; the rest close up after each pick. A Battle Dancer has the long sword and the bow at (75,32) and
  (109,32). The last pick closes the window, and the dice log gives the starting weapon.
  - To compare its pictures: a male elf fighter with an Air cleric, NO KIT and P-Kinesis has eight choices. Hover (178,33) for BOW with the
    crossed swords in view ([log](logs/2026-12-13-weapon-art.md)).
  - To test several picks in [Wake of the Ravager](logs/2026-12-13-ravager-weapon-art.md): a human gladiator with NO KIT. Click (75,32) and
    leave the pointer there: LONG SWORD changes to CLUB and the count falls from three to two. Check with `ravspecs.py 0`.

### The roster and the Loader's gear

- **DROP, ADD and the roster**: on VIEW CHARACTER a right-click on a slot opens its menu just right
  of it, at the slot + (46,5) and + (46,14) (the second slot's, 120,52: NEW/EDIT 165,57, ADD/DROP
  165,66; the fourth's, 120,110: 166,117 and 166,125); DROP asks YES (the first row); the last
  member can't be dropped ("LAST ONE: CAN'T DROP", OKAY). ADD (112,66 from the first slot) lists
  the roster (rows y 45 + 11n, x under 130, scroll with the arrows at 104,163 and 123,163; the game's five first, Garn,
  Aticus, Seneca, Deestan, Shandra, then the made ones, not always newest last: read the shot), a
  name (its card beside the list), then ADD (70,165); EXIT (155,163); DELETE (250,163) asks first.
  The same places in the sequel, its creation menu's VIEW CHARACTER 160,92 (logs/2026-12-25-add-list-card.md). A dropped character's record stays in memory
  (`sheetinfo.py` still lists it).
- **The Loader's gear and the roster** ([log](logs/2026-11-16-roster-gear.md)): the roster keeps the character as the game wrote it at DONE.
  DSCLOG holds that write (GEAR_HOLD) for the Loader's starting gear, so that a character ADDed in a later session has it. To check it, start
  `timeout 115 python3 gearpoll.py > $WORK/gearpoll.log &` just before DONE: the dice log's "starts with ..." lines must come before
  `charsave_written=True`. To see the roster's copy start again (start.sh, title, CREATE CHARACTERS), ADD the character, then list the items
  with `gd.party_items()` (live.py).
- **A check with a rule off**: only the switches the Options tab keeps can be set off in `obsidian-edition/settings.json` before `start.sh`
  (`game.RULE_SETTINGS`: `helm_ac`, `best_hit_die`, `half_giant_hands`, `kits`, `new_spells`, `travel_time`). Take the key out again after.
  The rest are always on (`game.ALWAYS_ON`): the Loader drops their keys as it reads the file, and clearing a bit in memory changes nothing.
  To see the game without them use an older build ([why](HISTORY.md#from-the-guide-the-creation-screen)).

### DUAL

- **The DUAL window** (dual-classing, logs/2026-11-09-group-4.md): the inventory screen (I), a
  right-click on a portrait (Cermak 20,104 in pens-fire-count4) opens EDIT NAME / DROP / DUAL
  (CANCEL in DUAL's place when it isn't offered; the menu opens at different heights: shoot it
  first, DUAL at 90,145 or 90,97); the classes greyed or white (zoom a shot: `convert -crop
  120x110+150+30 -scale 300%`); EXIT 213,145. Its scores, a kit's menu and the rule switched off in
  memory: [DUAL in memory](RESEARCH-MEMORY.md#creation-and-levels).
- **The DUAL sphere menu** (logs/2026-11-15-kit-rebalance-checks.md part 9): after CLERIC, DRUID or
  RANGER on the DUAL window, a menu whose title row is "SPHERE: AIR" (no click there), EARTH
  (140,92), FIRE (140,104), WATER (140,116), and a close button (210,116). **The game makes the
  close the air class and changes the member** (a real change: only on a test save or in memory);
  for a class the member's kit bars (a Brute's air cleric) DSCLOG makes it no change.

## Inventory, looting, selling and shops

### The screen and its places

- **Wake of the Ravager's inventory**: [its recipes](RESEARCH-RAVAGER-RECORDS.md#its-inventory-items-and-shops); its outfits: [its pictures](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures).
- **The places** (a name shows in the bar at the bottom as you hover): ammunition (66,26), missile (66,48), arm (66,70), right hand
  (66,92), chest (173,70), left hand (173,92), legs (173,128) and feet (174,147). The backpack fills down its first column first, from
  (195,26), 18 apart, then from (213,26).
- **To move an item** click it, then click a place. To give it to another member click the item, that member's portrait (22,160 for the
  fourth), then the place. Armour can't be put on in a fight ("CANNOT USE THIS ITEM"), and a wrong place says "ILLEGAL PLACEMENT" and keeps
  it on the pointer. An item on the pointer isn't in a shot, and a click on DROP (213,134) drops it.
- The screen can draw the backpack one change behind: close the inventory and open it again before you believe that a cell is empty.
- **Which hand holds what** without opening the screen (logs/2026-11-29-gerakis-gythka-hand.md):
  `itemlists.py` prints each member's lists as (item, slot, type); slot 3 is the right hand (the weapon hand,
  where the inventory's DAM line shows the 1.5x of a gladiator's attacks), 10 the left, 2 the missile. In the
  sequel `ravitems.py N` (the new game's Gerakis is combatant 3). For a docs picture use `shot.sh` (the
  game's own 320x200): a 320x240 window grab squeezed back to 200 rows garbles the panel's text.
- **View Character**: the inventory's first bottom icon (168,187); on it the icons are at y 171
  (view, inventory, cast, effects at x 52, 76, 100, 122), in play as on the creation screen, and
  the Effects page's MORE: CLICK HERE is a click on the panel (220,135) (the inventory's own Effects
  icon is 243,187; the portraits there at 65/112, 55/110). It shows each member's EXP and the
  next level's need with its class letter ("EXP: 4487 (5000 Pr)"; the space after the colon is the
  Loader's `label_end`, 2026-11-29: SSI's copy dropped it): a quick check of the XP tables
  (AD&D's, always). For inventory or DUAL pictures
  use `pens-after-arena`: in `fountain-user` the ambush starts on loading.
- **The leader**: the inventory screen's small face button left of each portrait (the first of the
  two; the lit one is the leader's): Cilla's at (7, 152), the others' 44 higher each (from the
  manual's "Leader" button).
- **The party column's small figures** (logs/2026-11-27-small-party-figures.md): each is frame 0 of the member's walking picture in the Loader's SEGOBJEX (DSCLOG's `SMALL_FIGURE`; the member's picture in the header's `SMALL_PICS`, +1893), so with the Loader attached it is their map figure, outfit and gear; with it detached (0 there) the game's stock figure from start-up. To see a class change, close the inventory and open it again (Escape, I) after the Loader's pass (about 2 s).
- **An item held on the pointer** stays there through a save and a load, and the Look box's Talk does nothing with one held:
  I, a pack cell, Escape first. [Map numbers to 98](logs/2026-12-23-map-numbers-to-98.md)
- **Any words in the inventory's message bar**: write them over the quiver slot's name in memory
  ([how](logs/2026-12-30-dark-rest-and-long-messages.md#learned)), to see how a long message fits.

### AC and gear

- **AC in the inventory**: the AC line is the game's own, worked out afresh from what is worn, but
  drawn one change behind: switch to another member's portrait and back (20,62 then 20,20) before
  reading it. It follows a gladiator level raised in memory (`sheetedit.py`); the THAC0 line
  doesn't. Gerakis's armour: chest (173,70), arm (66,70), legs (173,128).
  **A ring of protection hides a magic armour's plus**: with a Ring of Protection worn, magic armour
  turns the ring's AC off (the mod's AD&D rule), so a +1 piece shows only its own AC better than the
  plain one (Inixhide looked like 1 AC, 2026-12-06): take rings off before measuring armour. A quick
  check without the story: `itemplus.py ITEM 1` on a worn piece, the ring from `ring.give_ring(gd)`
  worn on the left hand (backpack 195,27 then 65,110) (logs/2026-12-06-inixhide-ring-ac.md).
- **The Chitinward, thri-kreen only armour, for a test** (logs/2026-11-30-chitinward.md): in Shattered Lands
  `setitem.py ITEM rec=HEX` with `worldgear.CHITINWARD`'s records (`python3 -c "from dsloader import worldgear;
  print([i.hex() for i in worldgear.CHITINWARD])"`) on held items of K'ratchek's and another member's (the sequel's: [its recipe](RESEARCH-RAVAGER-RECORDS.md#its-inventory-items-and-shops)). An item made armour in memory but held in a hand or the missile slot is moved
  to the worn list when the inventory opens, so its AC counts at once: read the AC line before and after a piece
  is put on, not against the AC before the edit.
  Or give a member another's whole worn list: swap the two creature records' words at +8 (both games;
  logs/2026-12-22-chitinward-lower-plus.md).
- **A half-giant Brute and great weapons for a test** ([log](logs/2026-12-30-brute-two-greatweapons.md)): `pens-after-arena`, `kitset.py 0 10 9 3`,
  `giveobj.py 0 2659 229` (a metal and a bone great axe). Give items with the inventory shut: it loses one given while open. In Wake Gerakis is
  sheet 3 of `ravager-after-ambush`, the kit byte at +3Dh. The sword pointer on Legcrusher starts a fight beside the party.
- **Wake of the Ravager's weapon icons** (`sequelicons.py`) are put in the Loader's copy only when
  it finds the sequel (`$WORK/rav`, from `setup_ravager.sh`); without it the game shows the
  Loader's own drawings. Check which a play has before judging an icon
  (logs/2026-11-25-sequel-weapon-icons.md).
- **The inventory writes nothing it shouldn't** (logs/2026-12-05-lantern-site-clash.md): `nullguard.py` before and after
  I (`nullguard.py rav.pid` in the sequel) shows the game's null-pointer guard, DS:0000-0005, whole (`00 00 00 00 42
  6f`). A write there ends the game with "Null pointer assignment" as it quits (on Recompiled it can lose the stack and
  close at once, code 65), and the dice log says "The game restarted; attaching again." the moment it happens (it
  checks the copyright there). A Loader patch's change can be left out of a test start with a scratch filter on
  `gamepatch.PATCHES` (by name) to find which one does it: halving the light patches took four starts.

### Item boxes, scrolls and items with a use

- **To open an item's box** right-click the item (`click.py X Y right`; an `xdotool click --window` never reaches the game). A lower cell opens
  it lower. A left-click on the box closes it. Escape closes the whole inventory, and right-clicks after that change the map's pointer.
- **An item box's layout** (logs/2026-11-29-item-box-dice.md): text at x 13 of the box's window, rows from 28
  (a picture of 16 or less) or the picture's height + 12, 7 apart; the font 6 pixels a character. The fourth row
  (y 49) shares INFO's row, and only ten characters fit before the button (x 73). To look at a particular item's
  box: `giveobj.py MEMBER RDFF[:PLUS]` (Shattered Lands, the Loader's SEGOBJEX copy's item record into the pack)
  or `ravsetitem.py ITEM OBJ[:PLUS]` (the sequel: an item made another object's, from OBJEX2.GFF); a tall picture
  for a test is the item's +0Ch written in memory (never saved).
- **The item box's INFO** ([log](logs/2026-11-18-spell-arrows-info.md)) is its one button, at the bottom right (a pack's first cell: about
  291,57, or 289,54 with a price line; the right hand's: 160,115). It switches the box to the "USEABLE BY:" list, the party members that the
  game's can-use routine and DSCLOG's `PROBE_CAN_USE` allow, or NO ONE. A second click, or one outside the button, shuts the box. A click just
  after the box opens can be lost: point, wait a second, then click.
- **The box's rows of what an item does** need `widedice.py` attached on a wide screen, in Wake too: `ravdice.py` alone leaves the game's lines.
- **SPLIT** (205,147): press it with nothing on the pointer, then click a stack. A stack comes onto the pointer.
- **A Spellarcher made in memory, for spell arrows**: on the sheet the race half-elf (+18h 4), the classes fighter and preserver (+21h 9, 11),
  the kit byte 1, and the class mask (+12h) with the fighter's bit (20h). The game tests that mask before the kit rules, and a preserver's
  alone (80h) bars arrows. A stack of spell arrows in another member's pack goes to the Spellarcher as the inventory shuts
  (`return_strays`).
- **Reading a scroll**: right-click it in the backpack to open its box, which shows the price, "Scroll" and the spell's icon. The icon is at
  288,20 for the row at 26; 289,33 for 44; 289,47 for 62; and 290,65 for 80. Point at it (`click.py X Y none`), wait, and press slowly
  (`xdotool mousedown 1`, 0.15 s, `mouseup 1`): a quick click is lost about half the time, and so is one with a screenshot taken between the
  two. The result is on the line under the paper doll and in the dice log ("X reads the scroll of Y: ..."). In Wake a book of the mod's
  (the tome, the manual) works only with `ravdice.py` running, in a fight, on its reader's turn.
- **Using an item that has a use** (a Seedpod, a scroll): its box has an icon at the top right; a click on it uses
  the item ([the seed's question](logs/2026-12-27-seed-question.md)).
  In Shattered Lands the icon is the item's word at +02h, what it does the byte at +0Fh: read both
  ([the guava](logs/2026-12-30-guava-icon.md)).

### Items on the map, chests and piles

- **Items changed in memory** (an item turned into another, a held item rewritten, an item's icon,
  a figure's glow and outfit): `itemedit.py`, `setitem.py`, `sprites.worn` and the item records'
  fields, in [items in memory](RESEARCH-MEMORY.md#items-in-memory). An RDFF item staged in a live slot
  keeps the slot's own next and contents links (an empty contents link is 9999; 0 points to list 0); in
  the sequel, check the name on the inventory screen before picking the member's item.
- **Testing a gift** (a script's "give"): use a save with room in the packs. `selling-junk-celgor`'s are full, so the
  talk ends in "You can't carry any more!" and nobody has it. `pens-after-arena` has room.
- **To take an item from the ground**, click it with the eye from a square next to it: from further the eye shows the red "no" ring.
  `underpointer.py X Y` lists what a click there would find, the first line the one it gets. The pointer then holds the item (DS:11B8h is 3),
  and I with a click on a pack cell keeps it. The party's figures cover small things, so walk aside before the click.
- **Never change the pointer's mode in memory with an item on it**: `pointer.py walk` from 3 lost the bone crank, which was then on no map and in
  no pack.
- **To use an item on a thing** (a key item on a wheel or a door, [log](logs/2026-11-29-recompiled-sewers.md)): DROP it (213,134) at the
  leader's feet beside the thing, take it from the ground again, then click the thing's box. A wrong use gives no message at all, and one too
  far away says "X cannot reach the ...". An item carried from the pack to the map (the inventory's button 300,188) did nothing on the wheel,
  and Use in the thing's Look box runs its plain script. The script that answers is in the region's MAS script: op 112 (item, object, address,
  GPL script), which `dsloader.gpl` decodes.
- **A chest that can be lifted**: in its Look box the middle sign takes the chest onto the pointer, the right one opens
  it. [Items in the editor](logs/2026-12-23-items-in-the-editor.md)
- **Square triggers** (MAS op 106: column, row, width, height, address, script): a talk that starts
  when the leader steps on a square (the Tari guard's gate, 936,984) wants the leader **on** it:
  `route.py` may stop a square short, `walkto.py X Y` lands on it.
- **A lock barred until a level** ([log](logs/2026-11-11-lock-retry.md)): [Pehtucl's chest](ROUTE.md#pehtucls-chest) with a 1st-level thief
  (`thief.py 0 1`) fails easily. A second use reads "failed this lock at this thief level", and `thief.py 0 2` lets it roll again.
  `chestuse.sh [y|n]` puts the eye up, presses the chest at (163,70) and its Look box's USE, answers a non-thief's "Bash it open?" with the key
  you name, clicks the messages away and puts the walk arrow back. Without an answer it leaves the question and the eye up. If the eye is red
  over the chest, run `pointer.py walk`, then `look` again.
- **Searching junk, hay and wardrobes** ([log](logs/2026-12-31-shared-searches.md)): with the eye, press the pile, then the Look
  box's green button, then `y`. `gameflags.py n21 n22 n23` reads the counts of the last junk pile,
  haystack and wardrobe searched (6 ends one). `n47` is the temple's holes: 7 once one has been hit.
- **The pens' weapon rack** (logs/2026-11-11-semyon-rack.md): `rackcheck.py` shows it (object
  2599), what's in it and where any Thornwall is. In a new game answer Kurzak's greeting first: until then
  it finds no thing of the rack (logs/2026-11-25-ravager-magic-metal.md). A rack the party emptied has contents 9999 (no
  list). To open it, `startat.py 0x29 52 36`, `walkto.py 792 568` and the eye on (100,40)
  ([log](logs/2027-01-01-gerakis-double-spear.md)). Where it is: [the slave pens](ROUTE.md#the-way-west-the-stalker-pen-and-the-grate).

### Looting

- **Looting a body** ([log](logs/2026-11-11-looting.md)): a slow press with the eye on the body's picture, beside the party, opens a window of
  cells. The eye is plain, not red, when it is over the body. Where several lie together a picture isn't drawn at its map position: move the
  pointer over the picture. `dsword.py 5E6` reads the open body's map thing (9999 when shut).
- **In the window** a click on an item puts it on the pointer, and a click on a member's figure gives it to that member. **T** takes everything
  and **Shift+T** (`xdotool key shift+t`) all but plain weapons. **T shuts the window itself**, so press no Escape after it. `xdotool key
  --window W Caps_Lock` sets Caps Lock (0:0417h 40h) for a test.
- **Bodies under the party's figures can't be clicked**: a look click there opens the member's Effects screen. Walk the party aside first.
  `bodyitems.py` lists what each dead body on the map holds (name, type, plus, power, value).
- **Bulk loot to full packs** (logs/2026-11-20-open-prs-checks.md): from `fountain-user` after
  `fightout.sh`, the five guard bodies by the fountain (`bodyitems.py`'s screen places, a slow press
  with the eye at the place +2 in y) fill all four packs (12 cells each, `pickpocket.BACKPACK`):
  the third body ends with `No room in the backpacks for: ...`, the rest `The party's backpacks are
  full: nothing taken.` `carried.py NAME` shows each pack. A guard's purse-like thing (type 60,
  name number 9999) is named `item 9999` in the loot lines.

### Shops

- **Shop and pocket tools**: `openshop.sh` (the pens' defiler's shop from `selling-junk-celgor`, finding him
  from memory), `pocket.sh X Y NAME` ([picking pockets](#picking-pockets)), `carried.py NAME` (what someone
  carries, with name numbers).
- **Selling with S** (logs/2026-11-11-selling.md): Kalzith's shop (his look box's first button Talk
  at 163,86; 1, then 1 "Show us what you have"); S on the shop shows the sell box with the total for the
  plain gear of the member on show (the game's 3931h:25Bh; a portrait click changes it): TAKE IT
  at 120,92 (game pixels), LEAVE IT at 145,104, in both games (logs/2026-12-06-shop-s-sell-offer.md).
  A shop in Wake in under two minutes, and packs for it: logs/2026-12-30-s-keeps-named-gear.md. Kalzith moves: zoom a shot to find him.
  The game's SELL: an item on the pointer, SELL 265,63, TAKE IT 140,91. Backpack cells on the shop
  screen run down two columns (193,26 and 211,26, 18 apart).
- [Checking a merchant price](logs/2026-12-18-shop-merge.md) in both games.
  Capture the refusal within a tenth of a second after releasing Sell.
  Return the device to the backpack. Record the balance before clicking
  the first bottle at (253,88). A single click can complete the purchase.
- **The buyback with and without the Loader** ([log](logs/2026-11-18-audit-fixes-1.md)): an item on the pointer is thing 523
  (`ring.Items(gd).things + 523 * 3`, the table at DS:179Eh). A magic item sold with the Loader goes to Kalzith's pack (DSCLOG's queue at the
  header's +308/+310, its items at +1868, 0FFFFh once the Loader has seen to it). Bought back, it comes onto the pointer. For the sale without
  the Loader stop the dice log by its pid, wait over 5 seconds (DSCLOG's LOADER_FRESH), sell, and start it again.
- **Money for a test**: `gd.add_money(N)` through live.py (never saved).
- **Kalzith's gear afresh in a save in which he was stocked** ([log](logs/2026-11-29-leather-bracers.md)): clear his STOCKED flag in memory
  (`gd.set_flag(763, False)`, never saved), and the dice log stocks him again within seconds, new gear and all (scrolls twice).
- **The leader's CHA in a shop** (logs/2026-11-19-free-dsclog-room.md): the prices are drawn as
  the shop opens, so a leader changed on the shop screen (its face buttons, as the inventory's)
  doesn't change them: make the leader on the inventory screen (I, the face button, Escape) before
  `openshop.sh`. In `selling-junk-user` Gerakis (CHA 14) leads, prices as the game's; Cermak (CHA
  18, 7,108) 5% off. **Escape on Kalzith's shop goes back into his talk and says Farewell**; his
  talk after that differs and `openshop.sh` then fails (the eye left up): load the save again.
- **What a click in a shop buys** (logs/2026-12-30-shop-shelf-order.md): compare the price paid with the thing on the pointer (the item of thing 523),
  not only the shelf's picture. An open shop knows its goods by their place in the trader's lists, so nothing may put an item before others there,
  or move them, until it closes. The goods' slot bytes are the shelf's numbers 1, 2, 3 then, not places on the body. In Wake the prices are the
  mod's only with `ravdice.py` running, and `ravclick.py`'s y is the picture's row on the 240-line screen times 5/6.
- **The log's line for a purchase** (logs/2026-12-30-log-purchases.md): the shop's flag is up in a talk too, so to know that the shop's
  screen is up use `sell.shop_in_front`. The log has the clicks through both shops in the small window and how to turn them into the wide one's.
- **What a trader says after the shop** (logs/2026-12-30-words-after-a-shop.md): look at the talk's box once the shop closes, in DOSBox and on
  Recompiled's wide view. The shop wipes the box, so a script silent after it leaves it empty. The log has the ways to Kel sold out, Wake's
  road traders and the jann's leader from any save.
- **A stack in a shop, both games** (logs/2026-12-02-shop-stack-price.md): a stack is an item whose type
  stacks (SL's type +0Fh bit 2, arrows type 62; the sequel's +0Bh bit 2, type 6 one of them), its count at
  +2. To sell one, a party item made one in memory (count and price written; `setitem.py ITEM 62` in SL);
  to buy one, one of Kalzith's items made one before `openshop.sh` (the list is drawn as the shop opens).
  SL's list: the third row's left item at 254,136; the sequel's MORE at 272,164.

## Fights

The fight recipes have a page of their own: [fights for a test](PLAYTESTING-FIGHTS.md) ([Foes in a test fight](PLAYTESTING-FIGHTS.md#foes-in-a-test-fight), [An archer's shots](PLAYTESTING-FIGHTS.md#an-archers-shots), [The chance to hit against the swing](PLAYTESTING-FIGHTS.md#the-chance-to-hit-against-the-swing), [The chance to hit under the pointer](PLAYTESTING-FIGHTS.md#the-chance-to-hit-under-the-pointer)).

## Casting spells for a test

The spell and rest recipes have a page of their own: [casting spells for a test](PLAYTESTING-SPELLS.md) ([Rests for a test](PLAYTESTING-SPELLS.md#rests-for-a-test)).

## Memory edits for a test

The game's records and how to write them for a test are in [the research recipes' memory
edits](RESEARCH-MEMORY.md#memory-edits-for-a-test), by subject. Never save after any of them (rule 8). A new item goes
through the game's free list (as `giveobj.py` does), never into a record that only looks free: the game hands that one out
again ([log](logs/2026-12-25-ravager-shots-and-slips.md)). The tools, and where each is described:

| Subject | Tools |
|---|---|
| [The party and the map's people](RESEARCH-MEMORY.md#the-party-and-the-maps-people) | `itemlists.py`, `party.py`, `sheetedit.py`, `thief.py`, `award.py`, `kitset.py`, `scrolltest.py`, `npcgear.py`, `thingsfree.py`, `arenatrip.sh` |
| [Items](RESEARCH-MEMORY.md#items-in-memory) | `itemedit.py`, `setitem.py`, `specset.py`, `setarrows.py`, `ammodump.py`, `sprites.worn`, `ring.unlink` |
| [Fights and foes](RESEARCH-MEMORY.md#fights-and-foes-in-memory) | `foeset.py`, `addeffect.py`, `effects.py`, `kinds.py`, `restfixmem.py`, `setmem.py`, `turnwatch.py` |
| [Walking square by square and F10](RESEARCH-MEMORY.md#walking-square-by-square-and-f10) | `movestate.py`, `squarewalk.py`, `squaresweep.py`, `squarecost.py`, `f10watch.py`, `addeffect.py` |
| [Spells and powers](RESEARCH-MEMORY.md#spells-and-powers-in-memory) | `spellsetup.py`, `turnsetup.py`, `powers.py`, `setmem.py power=` |
| [Creation and levels](RESEARCH-MEMORY.md#creation-and-levels) | `creationscores.py`, `sheetscore.py`, `sheetinfo.py`, `gearpoll.py`, `foeset.py C int=` |

### The clock and festivals

- `clockset.py SECONDS [--sequel --pid PID]` moves the clock ([log](logs/2026-12-16-festivals.md)). Day D at 00:00 is `(D - START_DAY) *
  86400 - 28800`, with START_DAY 105 in SL and 230 in the sequel: 1 Dessalia and 1 Assalia are both 1353600. Add a year's 375 days for the
  next year. The opening at 08:00 is 0.
- **Across a festival's midnight**: write a time a minute before, wait two seconds, then write a minute after. The dice log gives the
  festival's line. Use `sewers-worshipper`, where the arena's call can't interrupt: in the pens a jump into the call's time brings Kurzak.
  Go with him at once (`toarena.sh`, Y), because after a few minutes the guards attack ("Help! Somebody sound the alarm!").
- `festivalday.py sl|rav KIND` goes on to the next day of one festival (2 is Dessalia, [log](logs/2026-12-23-faces-sounds-festivals.md)).
- **The sequel's script numbers** (the festival's is 165) are set only while a dice log runs. `ravdice.py SECONDS` sets the festival's. For
  greetings, or anything else that scripts test, attach `python3 -m dsloader dicelog --pid RAVPID` from `obsidian-edition/`. Start with
  `RAV_LOADER=1` on `ravload.sh`, or the game is the stock one.

### Stories set by hand

- **A quest's Journal entries, open and finished, in a minute** ([log](logs/2026-12-26-draj-three-stories.md)): with the Loader's window on the
  game, `gameflags.py nN=V` sets a state and the Quests page follows within 5 seconds. Set every flag that play would have set: `nN` is the
  whole word, and a quest left open may only be missing one. Stop the kit's dice log first, or the Journal tab says that the flags have
  not been read.
- **The arena's crowd money** ([log](logs/2026-12-27-arena-coins.md)) has one count (script 2 at 0x192) and two messages. "The crowd throws
  money down to you." comes after a win over a single wave. "The crowd is awed..." comes with flag 13 set (`gameflags.py 13=1`, a second wave
  was sent), and throws two purses more. Test both. The end of a won bout runs from any arena save with no fight: `startat.py 0x2A 30 12 --run
  140b69000231`.
- **Code put at the end of a script of the game's** needs a jump past the filler, and a `61h` run with no switch open ends the script ("BAD
  GPL EXIT").
- **Teaquetzl** ([log](logs/2026-12-16-festivals.md)): from `selling-junk-celgor`, `startat.py 0x0B 62 37` puts the party before the council
  hall. Flags 135=1 and 650=1 make Chahl's talk his "Welcome back" (630=0 lets it come again), and walking up to him starts it. The hut's
  large chests are at squares (107, 59) and (114, 59), and rewards lie on the floor in front.
- **Draj's assault on Teaquetzl** ([log](logs/2026-12-26-teaquetzl-assault.md)): `startat.py 0x0B 53 96`, pay for water, one step in, hit the
  guard, "Now die!", then step back over row 94 (the gate). Number 107 is its stage, and 105, 106 and 108 count its dead.
- **Before you say that a script can't be reached**, look through the map's master script (MAS) for boxes that run it: one runs at every
  crossing, not only on arrival.
- **Foes killed in memory (`killfoes.py`) still stand for the scripts** that ask whether any are left, and `fightout.sh` without `KEEP_HP=1`
  gives them a hit point again. A story's waves need real kills; `gameflags.py nN=V` moves their counts on.

### A leak check

`memtour.py` ([log](logs/2026-12-22-memory-pass.md)) takes the party round a list of areas several times with `startat.py` and prints the
game's spare memory by area and round, in either game and program. Its header names the sequel's areas to leave out.

## Pictures for the docs

The rules for any docs picture are below. Each picture's own set-up (the Effects pictures, Kalzith's
shop and body, the weapon window, the look box, Elvenkind, the inventory panel, the Loader's window
and its Options tab, the load window, the Characters cards, the viewer, the combat log's pictures and
GIFs, the steady pace GIF, the pictures retaken for the outfits) is in [the docs' pictures, one by
one](RESEARCH-PICTURES.md#the-docs-pictures-one-by-one). Research done with pictures but not for a
docs picture (outfit and portrait checks, dust, the map at night and the lights, an icon's shimmer,
the Loader's window in the container, video for a trailer) is in
[RESEARCH-PICTURES.md](RESEARCH-PICTURES.md#research-with-pictures-not-for-the-docs).

- **The size**: a docs picture is `shot.sh`'s 320x200 capture (or a crop of it) scaled 200%, so a whole
  screen is 640x400; a 320x240 window grab squeezed back to 200 rows garbles the text. A window grab is
  for what `shot.sh` can't take (Alt held: 640x480, the window's shape) and for some GIFs' frames.
- **Which pictures a change of the figures dates.** The party's outfits are in the map figures, the small figure and the full-length picture
  of the creation screen, the inventory's painting, and the small figures in the left column of the inventory, the Effects and the USE
  screens. A change of an outfit's colours dates every map picture with the party in it, and a change of the paintings every creation and
  inventory picture and every picture of the Loader's Characters tab ([the last
  retake](logs/2026-12-08-docs-pictures-retake.md)). Check that a map picture's figures are the party: the Trustee, Dinos and Scar's
  gladiators are the game's.
- **Ending a member's turn while capturing**: E with no END menu up opens the Effects screen, so check for the menu
  before E (its grey (125,125,150) covers over 2,100 pixels of an `import -window` grab, about 1,390 without), and take
  that grab with `import -window`, not `shot.sh`, while a Ctrl+F5 loop runs (shot.sh moves the loop's captures).
  `toturn.sh` and `passto.sh` stall on a turn that stays up after Tab + Return (nothing in reach).
- **Wake of the Ravager's screen in its own pixels and colours**: [its recipe](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures).
- **A Loader window attaches to any running DOSBox**, whatever its display (2026-12-15): stop the kit's game (by
  pid) before a picture of the Loader alone, or it says "Connected to the game" and runs a second Loader against it.
- **The Loader's window under Xvfb** ([log](logs/2026-11-27-loader-pictures.md)):
  - A click on a tab or a button reaches Tk only after `xdotool windowfocus --sync $W`. `xdotool type --window` types nothing: focus, then a plain
    `type`. In a Tk entry (Name speaker's box) Ctrl+A goes to the line's start, and Ctrl+/ selects all.
  - A Tk message box grabs black with `import -window`, so crop it from `import -window root`. A tab click leaves a focus ring on the pane's last
    button: click in the text before the grab.
  - The tabs are Characters, Dice log, Journal and Options. All fields and Memory tools show only with Options' **For developers** ticked
    (`developer_tabs` in settings.json). With the window at 0,0 and the divider where it opens they are at y 116: Dice log x 760, Journal 843,
    Options 925.
  - The window's dice lines never hold "Step forward" (the Journal has it): wait for "Fight over" when the window writes `dice.txt`.
  - A script that sources `env.sh` from outside `playtest/` sets `PT` first.
- A spell's description box and the doc panels of spells: [casting
  spells](#casting-spells-for-a-test).
- **The game's mouse after the Loader's window took the focus** (logs/2026-12-08-log-colours-retake.md): DOSBox
  lets the mouse go, and `click.py`/`boxclick.sh` then move only the X pointer (it runs to the screen's edge; the
  game's pointer stays put, `pointer (160, 100)`). One real click on DOSBox's window (`xdotool mousemove X Y click 1`
  inside it) takes the mouse back. The window started without a wrapper ([`dicelog-readable.png`'s](RESEARCH-PICTURES.md#the-docs-pictures-one-by-one)) writes no `dice.txt`: loop
  `msgbox.sh && boxclick.sh` and look at the window instead of waiting for "Step forward".
- **Another figure for a member** needs the sheet's race and class set with it (Shattered Lands +18h and +21h, Wake +12h and
  +1Bh), or no class outfit shows; two builds of the drawing code are compared on one running game
  ([log](logs/2026-12-23-armor-yellow-flecks.md)).
- **The party wears its class outfits only with the dice log attached** (2026-11-27,
  logs/2026-11-27-outfit-screenshots.md): the Loader dresses the figures live, so a game started
  without it shows the copy's older looks. Every picture of the party
  comes from a game the kit started (start.sh, loadsave.sh, picstart.sh) or the window attached.
