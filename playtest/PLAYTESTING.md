# Playing the game for a test: read this before every in-game test

This is Claude's own guide to driving Dark Sun: Shattered Lands in a headless DOSBox, so that an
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

The guide and its tools live in the repository, in `playtest/`, so that they outlive the container's
scratch folder; being outside `obsidian-edition/`, they never ship in a release zip. How things were
found, the incidents behind the rules and the approaches given up are in [HISTORY.md](HISTORY.md), by
topic and with dates; a recipe links to its part where the story helps.

The tools are in this folder, each listed with what it does in [TOOLS.md](TOOLS.md) (made from
their own headers by `tools_index.py`). Each finds its own paths (`env.sh`, `paths.py`): the
repository, a work folder for screenshots and logs (`PLAYTEST_WORK`, default `/tmp/playtest`) and
the extracted game (`DS_GAME`, default `$PLAYTEST_WORK/inst`). Nothing in the work folder is kept.
In this guide `$WORK` is that work folder: `env.sh` sets `WORK` from `PLAYTEST_WORK` for the
tools, but a shell you type in doesn't have it, so type `$PLAYTEST_WORK` there.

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
   milestone** ([saving](#loading-and-saving)) and add the save to `playtest/saves/` with a line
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
7. **Escape with nothing open brings the game menu** (since 2026-12-25; before, and in a game without the mod,
   EXIT: SAVE GAME?). A click after that can open one of its screens: Escape again closes it ([keys](#controls)).
   **A script never presses a bare Escape**: `closescreen.py` (`closescreen.py rav` for the sequel) presses it only while
   a screen, window or menu is up, so it can follow any key that may have opened one. fightout.sh stood still in the menu
   until it did (2026-12-25).
8. **Never save after a memory edit made for a test** (levels, HP, Move, spells taught, items or
   classes written): restore anything raised in memory before saving or stopping. **The game now
   saves by itself** (an autosave 4 seconds after an area change or a fight's end, F5 a quick
   save): before a test that edits memory switch both off, or fight with `PT_NO_EDIT=1` ([quick
   saves and autosaves](#loading-and-saving)).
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
11. **A DOSBox shared with another agent**: run every play step under `flock
    /tmp/playtest/dosbox.lock`, held for the whole session by a background `flock ... -c 'while [ -e
    HELDFILE ]; do sleep 2; done'` (each Bash call is a new shell, so `exec 9>` doesn't last);
    removing HELDFILE releases it. **Everything `start.sh` (or `ravstart.sh`) starts inside the lock
    inherits it** (Xvfb, DOSBox, the dice log: [an Xvfb once held it for an hour](HISTORY.md#the-shell);
    `lslocks` and `ls -l /proc/PID/fd` show who): start Xvfb before taking the lock, and end a session
    by killing its DOSBox and dice log by pid. Stop only what you started: never kill a process you
    can't prove is yours (the start scripts record their emulator and logger in the work folder and
    check them before stopping either). Use a different work folder and display for [a second
    game](#loading-and-saving). **After a pause every flock holder is gone
    with DOSBox**, and their marker files stay (`*.held`, `*.locked` in the work folder): check
    `pgrep -a flock`, not the files. Wait for a busy lock with one `flock -w 1500`, never a polling
    loop. **With that holder running, don't take the lock again in a step** (`flock
    /tmp/playtest/dosbox.lock -c ...`): it is another open of the file, so it waits for the holder,
    this session's own, until its `timeout`; the holder already keeps other agents out, so the steps
    run without it. **A dice log is not under the lock**: another agent's dice log can attach to your
    DOSBox and write its own rules into the helper ([it happened](HISTORY.md#the-shell)): check the
    helper's rules word (header +170) is the one your run set before trusting a rule's run.

## 2. The checklist

Run these in order, from `playtest/`, at the start of every test and again after any pause.

1. **The environment.** `export PLAYTEST_WORK=/tmp/playtest DISPLAY=:55` (the kit's tools set
   `DISPLAY` themselves; a loose `xdotool` command without it says "Can't open display"). Check
   `command -v dosbox` and `$PLAYTEST_WORK/inst/DSUN.EXE`; if either is missing, set the container
   up first ([setting up a container](#setting-up-a-container)). **DOSBox dies when the session
   sits idle**, and a worker restart of the session takes Xvfb with it: after any pause (waiting on
   the user), `pgrep -x dosbox` and `pgrep -x Xvfb` before the next step. A Xvfb gone isn't
   restarted by start.sh run in the background (every xdotool call: "Can't open display"): `setsid
   nohup Xvfb :55 -screen 0 1024x768x24 &` by hand. Don't leave a test half-done across a pause
   expecting it to be there. **A wedged Xvfb**: after a DOSBox killed by hand stays `<defunct>`, `xdotool search` can hang and ravstart.sh says "no DOSBox window" (2026-12-17). Two things, each on its own: a `<defunct>` DOSBox has already exited, and no signal removes it (`kill -9` leaves it listed): its parent has to reap it (`wait` in the shell that started it as a background job), so don't wait for it to go; and for the display that doesn't answer, kill only the Xvfb you started, start Xvfb again and rerun (Codex's #1021).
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
5. **Check the build under test is in place** (after every restart: memory edits are lost on any
   restart). The game runs `obsidian-edition/dos/` (GPLDATA.GFF, DSUN.EXE's patched copy...).
   - For a DSCLOG change, **`python3 buildcheck.py`**: it compares 40 bytes of a set of routines in
     memory with `dos/DSCLOG.EXE` (name others to compare them), checks every hooked vector in
     segment 0 points at its handler (two probes on one vector once made every attack's AC 255: [the
     story](HISTORY.md#two-probes-on-one-vector-target-ac-255)), checks the tail's segment and data
     (from `kit_names` to `scr_to`: the two XMS move blocks after it change once a pick window has
     been kept, so they aren't compared), and checks the game's item types and names in memory are
     the chunks of the Loader's copy of GPLDATA (`itemtables.py`, memory pass 7) with DSCLOG's notes
     of them (`types_first` 115). Compare code, not the whole image: the variables in it differ once
     the game runs (the dust renderer is `puff_draw_far`, in the tail: the short `puff_draw` stub is
     followed by live dust state). A lone DIFFERS with the EXE the same as nasm's build: [see
     HISTORY](HISTORY.md#builds-and-tests). With the Isles' and Draj's maps installed it ends "NOT THE BUILD" on a
     good build: it doesn't count the maps' own item types and names. To do it by hand, take the offsets from [the helper's
     segment](../obsidian-edition/DEVELOPMENT-INTERNALS.md#dsclogs-segment) and [the far
     block](../obsidian-edition/DEVELOPMENT-INTERNALS.md#the-far-block): a tool reading the far
     block's data at the helper's segment reads stale bytes. `ghostchk.py` shows the see-through
     block is there.
   - For a DSCLOG2 change (Wake of the Ravager), **`python3 ravtail.py`** with the sequel running:
     the helper's tail where its header says (+1834 the segment + TAIL_PARAS), its tables as built,
     and what the Loader has written in its buffers (the USE screen's lines, the item names, the
     labels) ([DSCLOG2's segment, tail and
     install](../obsidian-edition/DEVELOPMENT-INTERNALS.md#dsclog2s-segment-tail-and-install)). The
     sequel's DOSBox runs `dos/DSCLOG2.EXE` as it was when DOSBox started: after a rebuild, restart
     it (`ps -o lstart= -p $(cat $WORK/rav.pid)` against the EXE's time). A helper variable's offset
     for a look in memory: `ravtail.symbols()`, its `image` section, at the INT F5h vector's
     segment.
   - For a script change, decode the built copy (`GPLDATA=../obsidian-edition/dos/GPLDATA.GFF
     python3 dec.py SCRIPT LO HI`) and check the change is there before trusting anything seen in
     play. `dec.py` stops with "unknown term" when LO falls inside a command: start it at a command
     (or decode the whole script with `dsloader.gpl.load_scripts` and `decode`). Every script in
     the built copy should decode ([not always so](HISTORY.md#scripts-that-didnt-decode)).
   - Comparing two builds, the slow failing tests and running changed Loader code: [builds, the
     Loader and the tests](#builds-the-loader-and-the-tests).
6. **Start the watchdog: `sh guard_start.sh`**, then a Monitor on `$WORK/guard.log` (grep
   `STUCK|GONE`, with `tail -n0 -F` so old lines don't fire) for the whole test. Stop it (`kill
   $(cat $WORK/guard.pid)`) before going idle. The log keeps earlier runs' lines: read the times
   before believing one. A level-up screen shows as STUCK ([level-ups](#controls)).
7. **Start the test log** in the work folder ([rule 1](#1-the-rules)): what is under test, the
   build, the save, and from here each step and what was seen.

## 3. After a play

**After every play, add everything learned to this guide** (the user's standing instruction):
not only stalls, but every control, screen, message, map position, route step, timing, script
detail and tool change found while playing, each where it belongs (a recipe stated as current
practice; the incident behind it, with its date, in [HISTORY.md](HISTORY.md)), then commit and
push. Do it at each stop, not only at the end: a pause can lose the container.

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

- **While a map is read (DS:0BC9h is 4, some 6 s; Wake of the Ravager's DS:0DABh) the party's records hold an older copy**: a tool
  that reads sheets waits for 1. Before trusting an experience loss in the log, read the sheets.
  [Playthrough](logs/2026-12-24-playthrough-isles.md)
- **Loading**: the title (two clicks), then the main menu: START GAME, CREATE CHARACTERS, LOAD
  SAVED GAME (170, 109), EXIT TO DOS; the LOAD screen lists the slots (click one at 100, 46), then
  LOAD (253, 46). `loadsave.sh` does it. Loading by hand in a DOSBox of your own, check a shot that
  the pointer is on LOAD SAVED GAME before clicking (the 320x240 window stretches the game's 200
  rows), then wait for the slot list and check the pointer on the first slot and on LOAD; in the
  sequel L opens the load list from the title menu ([named-save
  restore](logs/2026-12-01-named-save-restore.md), [elf outfits](logs/2026-11-22-elf-outfits.md)).
- **Saving**: F3, or Exit in the game menu (Escape), brings EXIT: SAVE GAME? (SAVE / QUIT / CANCEL); **S**
  opens the SAVE screen: click a slot (the first at 120, 46), type a name (`xdotool type`), click
  SAVE (253, 46). "GAME SAVED", and then **the game quits to DOS** (it's the exit menu): restart
  with loadsave.sh. The slot is `SAVE01.SAV` in the game folder (50 to 160 KB, by how far the game is), with
  `CHARSAVE.GFF` and `DARKSAVE.GFF` written at the same time; keep all three (`saves/README.md`).
  QUIT on the EXIT menu ends DOSBox. The original games kept "quit after the save" when that SAVE screen was left
  unsaved, so a program that ends by itself (code 0, no error) seconds after a load may only be a build from before
  3.0.0 ([exit mark](logs/2026-12-25-exit-save-mark.md): the mark is DS:54FEh, the sequel's DS:627Ch).
- **F1 opens the SAVE window and the game goes on after it** (the game's own key, on the map with
  nothing else up, not while a message box is; [the other F-keys](#controls)). No quit to DOS, so it is the way to save in the middle of a test: F1, a row (the first at
  120, 46), the name, SAVE (253, 46), then a click for GAME SAVED. A key pressed with a message box
  up is lost: `dismiss.sh` first, and look at a shot before clicking in the window (a click with
  no window up walks the party).
- **The window's page buttons** are at x 253: PAGE 1 at y 76-87, QUICK at 165 (drawn 18 under
  their y in `savepages.PAGES`); rows are 11 apart from y 46 (row 5 at 90, row 7 at 112). The window opens on the
  page last shown, and on the row last picked; F9's own page and row are put back by the helper on the map's next pass
  ([F9, then F1](logs/2026-12-26-f9-then-f1.md)).
  In a game just started that is the page's first row, so a save in slot 2 alone opens with LOAD greyed until its row is chosen
  (a click at y 57, or Down): with a new helper, load from slot 2 once too, not only from slot 1 (2026-12-26).
- **A line in the log is not the change**: read the value back from the game's memory some seconds after the line. While a map
  is read in the game puts the party's sheets back, and a birthday's new age was told, then lost (2026-12-24).
- **Quick saves and autosaves** (`dsloader/quicksave.py`; the dice log does them, so `start.sh`'s
  game has them): F5 on the map saves to `SAVQ01-05.SAV`, F9 opens the LOAD window on the QUICK
  page (Return loads the newest; `quick-saves.json` beside the saves has their order, whatever their dates say), and an autosave goes to `SAVQ06-10.SAV` 4 seconds after an area
  change or a fight's end (a fight's end within 60 seconds of the last autosave saves nothing: `AUTO_GAP`). **They are saves of the game as it stands: none after a memory edit**
  (rule 8), so before a test that edits memory switch them off (`"quick_save": false, "autosave":
  false` in `obsidian-edition/settings.json` after `start.sh` has written it, then restart the dice
  log), and fight with `PT_NO_EDIT=1 sh fightout.sh` (no foe's HP changed) when the autosave after
  the fight is what is under test. `loadsave.sh` copies only `SAVE01.SAV`: the folder's `SAVQ*`
  files stay from the last play (delete them, and `quick-saves.json`, for a test that counts them). DOSBox lists a folder once: a save copied in
  while the game runs isn't in the LOAD window until DOSBox is started again (2026-12-26).
  F9's window opens about half a second after the key in SL, the combat log first taken off; look at it with the log shown
  (`panel.sh show`), as DS:0BC9h stays 1 under it. End a test with the window shut (Escape): a dice log started with it still up
  puts the log and the map's tiles over it (2026-12-25).
  Try F9 with the party walking too, a far walk: that is when the map was drawn over the window (2026-12-27).
  With `quick_save` off, F9's window opens on the ordinary saves and Return loads `SAVE01`: copy the wanted save there.
  A game saved on the skimmer lands by itself some 8 seconds after it is loaded (2026-12-24).
  A confirmed autosave updates PREF 100 in `CHARSAVE.GFF` but does not write `DARKSAVE.GFF`: for a save to
  keep in `saves/`, use F1 (2026-12-08; `qsave.py 1` then said "no answer (1) in 20 s" in a new
  game's pens).
  - F5, F9 and the autosaves need the game's folder in the Loader's lock file. `start.sh`, `ravstart.sh` and
    `start_dosboxx.sh` put it there (`notegame.py`); for a DOSBox started another way: `notegame.py PIDFILE FOLDER`, and
    with `recompiled` after it for Dark Sun Recompiled (`start_recomp.sh` and `ravload_recomp.sh` do).
  - F5 and F9 within one pass of the dice log (0.25 s): the F9 is dropped, so wait a second between them.
  - `qsave.py SLOT [NAME]` asks DSCLOG for a save as the Loader does and times it; `qsave.py load`
    opens the LOAD window; `qsave.py state` prints the keys, the counts, `SAVE_REQ`, the main
    loop's count, DS:0BC9h (1 on the map, 2 with a window, a talk or a screen up) and the game's
    memory; `qsave.py keys FFFF FFFF` gives the two keys back to the game (`3F00 4300` to DSCLOG).
  - `loadquick.sh [ROW]` starts the game and loads a row of the QUICK page from the main menu,
    with the folder's `CHARSAVE.GFF` and `DARKSAVE.GFF` as they are.
  - `savediff.py A.SAV B.SAV [-v]` compares two saves chunk by chunk and prints each one's name
    and journal id (`SAVE` 30, words 198-199).
  - **Two saves of the same moment**: the look pointer up (`pointer.py look`: the clock stands
    still), `qsave.py 1 NAME`, then F1 and a window save: they differ in `STXT 1` and six words of
    `SAVE 1` only (the map objects' picture slots, which a window's opening lets go of).
  - **A second game's kit made again after every change** (logs/2026-11-18-squares-in-reach.md):
    a small script that copies the tree's `playtest/` afresh, sets `PT_DISPLAY`, puts the copy's own `start.sh` back and links `obsidian-edition`; and one that
    starts only its dice log again with a setting changed (by its pid file), to compare a switch
    on and off in one game.
  - **A second game beside the shared one** (when the shared DOSBox is busy): a copy of the kit
    and of `inst` in a scratch folder with the tree's `obsidian-edition` linked beside it, its
    display in `PT_DISPLAY` (`:56`; `env.sh` and `paths.py` read it), and a `start.sh` that starts its own Xvfb, DOSBox copied
    under another name (`dbq`, with `SDL_VIDEO_X11_WMCLASS=dosbox` so xdotool finds its window),
    writes its pid to `$WORK/dsun.pid` (live.py reads it) and starts the dice log as `python3 -u -m
    dsloader dicelog --pid PID`, stopping only
    its own by their pid files. Run a tool there through a wrapper that sets `PLAYTEST_WORK` and
    `DISPLAY` and changes to the copy's `playtest/` (logs/2026-11-18-integration.md: `:60`,
    `dbint`). `pgrep -a dosbox` also lists another agent's `dosbox-x`; `pgrep -x` tells them apart. Wake of the Ravager: [its recipe](RESEARCH-RAVAGER.md#its-loading-and-walking).
    `framerate.py` and the tools that look for a window of class `dosbox` on `:55` are the shared
    game's: set `PT_DISPLAY` for a copy (`pacerec.sh`, `picstart.sh`, `start_stock.sh`, `ravstart.sh` and
    `ravmsgtime.py` name `:55` themselves). **The copy's `inst` goes
    in its own work folder** (`$PLAYTEST_WORK/inst`, or set `DS_GAME`): `loadsave.sh` copies the
    save there and the copy's `start.sh` starts DOSBox from it. **A control run with the old
    Loader**: the kit's `obsidian-edition` a link to a detached `git worktree` of
    `origin/obsidian-edition` (its own patched files and `settings.json`), then the same steps;
    remove the worktree after (logs/2026-11-25-xp-held-at-cap.md: `:56`, `dbxp`).
  - **The arena with no memory edit** (the autosave on an area change) and **Scar's trip from a
    save**: [into the arena from the pens](ROUTE.md#into-the-arena-from-the-pens).
  - A save takes 0.34 s (the game stands still); a fight's save is refused (`qsave.py`: "refused: a
    fight"), and with a talk or a window up the request waits (the map's loop doesn't run).
- **The save name field keeps the slot's old name**: typing goes in front of it (KURZAK DOORPENS),
  and Backspace from the start does nothing: press End, then Backspace enough times, then type.
- **Click in the save window with `click.py`, type with plain `xdotool type`** (focus the window first:
  `xdotool windowfocus`). `xdotool mousemove --window W X Y click 1` there closed the window instead of picking
  a row, and keys typed once it had closed went to the map as the game's keys (an A, a U... opened USE). An
  empty row (the second at `click.py 120 57`) gives an empty name box; the sequel's at `ravclick.py 127 57`
  ([typed %](logs/2026-12-28-typed-percent.md)).
- **The SAVE screen's EXIT** is at (253, 66): it closes the screen without saving and the game
  goes on (no quit to DOS).
- **A save with other values in it, without saving after a memory edit**: change a copy of a
  save's file in the work folder and load that (never a file in `saves/`). The journal's test
  put an id in global numbers 198-199 that way: find `SAVE` chunk 30's 400 bytes in the file
  (`read_gff`, then `bytes.find`), `struct.pack_into` at word 198, copy it with the set's
  `CHARSAVE.GFF` and `DARKSAVE.GFF` into the game folder, then the steps of `loadsave.sh` from
  `start.sh` on. The load puts the file's numbers in memory (read back with
  `dsloader.journal.read_head(gd)`).
  Wake of the Ravager's party the same way: `SAVE` chunks 5 (creatures), 6 (sheets), 20 (known spells, 15 bytes a
  member) and 23 (spell slots, 34 a member, wizard's level L at +11+L); a Shinobi with spells and 600 hit points is
  [made so](logs/files/2026-12-28-mislead-save.py), and may save in play.
- **The game's global numbers** (far pointer DS:1356h) were in memory in 20 reads of 20 in the
  pens, out of a fight.
- **The journal** writes `obsidian-edition/Journal/journal.jsonl` while the dice log runs
  (`start.sh`'s too): delete it before a test that counts its entries. `follow.py 29` from
  `pens-after-arena` makes Kurzak's two speeches at his stop, two entries.
- A save made in DOSBox loads on the recompiled program and the other way round ([the recompiled
  program](RESEARCH-CODE.md#the-recompiled-program-as-the-target)).
- **The stock game** (no Loader, no dice log: the game as it shipped, or with OpenDS's darkfix betas):
  [the unchanged game](RESEARCH-CODE.md#the-unchanged-game).
- **Kraxis.** `sh loadsave.sh kraxis`, then `python3 click.py 24 104` with
  the camera at 0,512. Answer Yes. For the separate arena ending set
  `python3 gameflags.py n49=3` before the click with saving disabled.
  The party starts with flag 270 set and 272 clear. The first wave sets
  272 and the new commander sets 396. Use `sh loadsave.sh kraxis-old` for
  the commander saved without the sword. Check 272 is set and 396 clear.
  Wait until after the movie to read item labels. See the
  [play log](logs/2026-12-18-kraxis.md) for the shorter two-foe test.

**Quick saves in odd places** ([2026-12-27](logs/2026-12-27-quick-saves-and-old-map-names.md)):

- **A walk box runs its script at every square** the leader steps on inside it, not only on the way in. Test a question on a map with No, then one
  more step inside the box, then a walk out and back ([log](logs/2026-12-30-questions-once.md)).
- `startat.py` switches quick saves and autosaves off in `settings.json`: turn both on again before you press F5.
- Saves that are only in the cloud: [2026-12-27-cloud-only-saves.c](logs/files/2026-12-27-cloud-only-saves.c), built with
  `gcc -shared -fPIC -o cloudoff.so FILE -ldl`, in the Loader's `LD_PRELOAD`, with `CLOUD_OFF` naming a list of the files. For the
  sequel, fill the list after the start: it doesn't start with a save it can't read.
- A start as RecompLauncher makes it: `RECOMPLAUNCHER_DATA` names its data folder and `DS_LOADER_SAVES` the `saves` folder in it.
  Recompiled holds on to the output of the shell that started it, so send that to a file or a pipe after it waits for ever.
- The sequel has no `cloud_saves`: put a save's `DARKRUN.GFF`, `CHARSAVE.GFF` and `DARKSAVE.GFF` in the game's folder itself.
- A map of a player's own for a test: [2026-12-27-own-map.py](logs/files/2026-12-27-own-map.py). The sequel's area names hold 15
  letters at most. Put its trigger on open floor on every side of the landing square: the leader stops at the first pedestal.

## Reading the game

- `python3 state.py [FLAG...]`: fight on, whose turn (0-3 the party), region, the leader's map
  position, the camera, and any game flags (`state.py 11 505`).
- **A game flag reads as 0 whenever the flags have no place in memory** (`gd.flag`: their pointer,
  DS:1352h, is null at times, such as in the arena outside a script's run). Check `gd.flags_ready()`
  before believing a 0; `state.py` prints `flags ?` when they can't be read ([an arena "flag 11
  never set" was only this](HISTORY.md#flags-that-read-0)).
- **Which code reads or writes a value**: `python3 dbxdebug.py start /path/to/dosbox-x` runs the stock game in a
  heavy-debug DOSBox-X (its own game, display :57; no Loader, no dice log), and `python3 dbxdebug.py cmd BPM SEG:OFF`,
  `cmd RUN`, then `cmd EV CS IP` stop it at the change and say where. Also `BPINT`, `BP`, `MEMDUMP`; `stop` ends it.
  The build and its traps: [RESEARCH-CODE.md](RESEARCH-CODE.md#a-game-in-dosbox-x) ("DOSBox-X's debugger driven by
  a script"); the first use: logs/2026-12-09-moolite-claims.md.
- `$WORK/dice.txt`: the dice log: every roll, every line of dialogue and narration
  (`[Narration] ...`, `[The Announcer] ...`), menus with their choices, and "Message: NO PATH FROM
  HERE". Read its tail after each action; it is the most reliable record of what happened. It
  doesn't repeat a `Message:` line the same as the last one.
- `sh shot.sh OUT.png`, then Read the picture: the game's own 320x200 capture. Look at the screen
  before any key that could do harm (Escape) and whenever a step didn't do what it should.
- **Two picture sizes**: `shot.sh` saves the game's own capture, 320x200; a window grab
  (`import -window`, which msgbox.sh, panel.sh and levelup.sh use for speed) is 320x**240**, the
  height stretched: a pixel at y in a capture is at y x 1.2 in a grab. Take a pixel's coordinates
  from the same kind of picture the check uses ([panel.sh read the wrong row this
  way](HISTORY.md#the-window-size-and-pixel-checks)).
- **Grab the window, not the screen**: `import -window $(xdotool search --class dosbox | tail -1)`. A crop of
  the root window misses: after `ravload.sh` the sequel's 640x480 window doesn't sit at the screen's corner
  ([2026-11-28](logs/2026-11-28-outfit-colours.md)).
- **One walking or fighting picture of an outfit, held still**: `outfitpose.py OBJECT=FIGURE:OUTFIT:POSE`, in both
  games, with `PT_CODE` for the build before a change. The party's close ranks hide some members (in the
  sequel object 300): put the figure to look at on 305 or 308. Two games on one display cover each other's grabs ([2026-12-22](logs/2026-12-22-outfit-pixels.md)).
- **A dressed figure checked with `outfitlive.py`** matches the Loader's copy only with the portrait palette set
  (`spritegear.set_palette`, which the tool now does): without it the steady-colour remap is skipped on the
  tool's side and every dressed figure reads "as built [False, False]"
  ([2026-11-28](logs/2026-11-28-outfit-colours.md)).
  Half-elves now use 306 and 307 for the class lookup. In a crowded Tyr fight, check both
  banks in OBJEX2.GFF against `Sources.pictures` for the gear in `RavDresser.wanted()`.
  The ordinary javelin uses the close attack. In SL move the pointer off the combat log
  before pressing L to hide it ([party weapons](logs/2026-12-20-party-weapons.md)). In the sequel,
  `ravinvfig.py FIG C1 C2 C3 [RACE]` changes the member named `$WHO`'s figure and classes live and the dresser redraws them within its pass.
- **Pixel checks** go through `pixmatch.py` (colours within 3, a row either way, for the
  recompiled program); it uses PIL, or ImageMagick where PIL is broken ("cannot import name
  '_imaging'").
- `live.py` (exec'd by the Python tools) gives `g` (memory), `ds`, `gd` (dsloader's GameData);
  `CAMERA` (DS:1178h) and `POINTER` (DS:A133h). A script outside `playtest/` that execs it needs
  `sys.path.insert(0, PLAYTEST)` and `__file__` set to live.py's path first. `symread.py NAME...`
  reads DSCLOG's variables in the running game by name; it prints each as its first four bytes in
  memory order, not a number (`game_mask 7f008102` is the word 007Fh, `a20_lost 000083c4` is 0). **`rec.py [FIRST LAST]`**: creatures'
  combat records in hex, to find a field. More of the game's memory: [memory edits for a
  test](#memory-edits-for-a-test).
- **The parts of an AC**: run the dice log with `--all` (kill its process by pid, then `python3 -u
  -m dsloader dicelog --all >> $WORK/dice.txt` from obsidian-edition): each AC the game works out
  gets a line "AC of X against Y: 8 (base 10, armour -1, DEX -1, other +0)".
- **A read-only dice log** (`rolog.py`): to try changed dice-log code on a DOSBox whose Loader isn't
  this session's (stopping another's Loader was refused), run `rolog.py` into a file of your own:
  describe() and hp_changes() from this checkout, no writes to the game. Its pending rolls ("Dice:
  ...") and the Loader's come seconds after the lines around them: read the order with care.
  `--d20` shows each 1d20's caller code and frame (an overlay's INT 3Fh stub, `cd3f...`, in place
  of the code after the call is common in the spells' overlay).
- **Every HP change with its time** (logs/2026-11-10-held-damage.md): a poller of each combatant's
  HP (creature +0) every 10 ms, printing each change with the seconds since its start, run in the
  background just before Tab + Return, shows falls the dice log's lines merge or order differently
  (a poison landing after the next swing's line). The script is in that log; `live.py`'s
  `gd.combatant_creature`, `gd.creature`, `gd.creature_name`.
- **A blow from outside a fight is struck before the fight begins** (`orderwatch.py`: fight_on and
  the dice log every 10 ms).

## Builds, the Loader and the tests

- **Running changed Loader code in a running game: restart only the dice log.** Kill its pid; then
  `python3 -u -m dsloader dicelog >> $PLAYTEST_WORK/dice.txt` from obsidian-edition, setsid nohup
  (or `python3 -u -m dsloader dicelog --pid ... >> $PLAYTEST_WORK/dice.txt`, naming the game's
  process).
- **Check a dice log is really gone with `pgrep`** (logs/2026-11-25-ravager-blast-log.md): one
  started by `setsid nohup` inside a backgrounded bash keeps running after the job shows Done, and
  a second one then writes into the same file (every line twice, and both write the game's memory).
  Before starting one, `pgrep -af "dsloader dicelog"` and kill the old pid.
- **Wake of the Ravager** (two dice logs or builds, the Loader's GOG start): [its recipes](RESEARCH-RAVAGER.md#its-builds-and-tests).
- **A queued series of runs** (logs/2026-11-25-ravager-kits.md): never edit a shell script while it
  runs (`sh` reads it as it goes, and an edit breaks the run in progress): write a new file. In a run
  script, keep the arguments in variables before any `set --` in a loop, which replaces them. A run on
  a merged build can use a second worktree (`git worktree add DIR HEAD --detach`): the tools use the
  Loader beside them (`env.sh`'s REPO).
- **A scratch copy of the mod for a Loader change**: `git archive HEAD | tar -x -C DIR`, the game
  copied to its own `PLAYTEST_WORK`, and the tools run from `DIR/playtest` (start.sh takes the
  Loader from the kit's parent folder); restart the dice log as above, from `DIR/obsidian-edition`.
- **Comparing two builds in play** (logs/2026-11-19-free-dsclog-room.md): the game's dice differ
  from run to run even from the same save (`fountain-user`'s ambush went differently each load), so
  compare the dice log's lines by their form (the THAC0 and damage parts), not roll by roll; or
  emulate both builds with the unit tests (the session's harness ran the new tests on the old
  `DSCLOG.EXE` with every always-on bit forced set).
- **Comparing two builds' memory**: `git show HEAD:obsidian-edition/dos/DSCLOG.EXE > SCRATCH` (the
  old build), copy it into `obsidian-edition/dos/` for one `loadsave.sh`, run `memaudit.py`, then
  put the new one back and `cmp` it with a fresh build; not while the unit tests run (they read
  `dos/DSCLOG.EXE`).
- **The shadow cache in use** (logs/2026-11-28-memory-pass-play.md): `scwatch.py SECONDS` reads DSCLOG's
  SHADOW CACHE every second (slots filled, the next, the rounds); the fountain ambush fills all 80 slots,
  a big fight's test of it.
- **A start asks for the other game** (logs/2026-12-26-both-games.md): the mod needs both games, so a Loader window or
  `dsloader play` with only one in reach stops at a question and waits. Put the two folders side by side, or `wotr_dir` and
  `game_dir` in `settings.json`. A run with `--headless`, `start.sh` and the tests that call `launch.launch` are not asked. To try the
  question itself use scratch copies in folders apart from each other. In Recompiled's own message boxes move the pointer
  first, then hold the button about 0.2 s (`xdotool mousedown 1; sleep 0.2; xdotool mouseup 1`): a plain click is missed.
- **Checking map skin** ([pens and Tyr](logs/2026-12-21-skin.md)). Compare
  `pens-after-arena` at camera (1512, 240) and `ravager-roost` on the rug.
  Check the image after loading. A busy machine can still show the slot
  menu when ravload.sh takes its grab. Repeat the load with the display
  free of other window tests. Keep live play separate from tests that
  check the install's files stay unchanged. Check the highest reserved area
  item slot in `areas/sl-numbers.json` (the player's own maps' are in `sl-area-numbers.json`). Slots 0 and 1 take the SL copy to
  402 NAME records. Check the live bytes too.
  For a staged comparison use picture slots already visible in the save
  and label the substitutions. The Roost party overlaps on the rug,
  with the half-giant slot visible above the others.
- **Comparing two builds' screens** (logs/2026-11-28-memory-pass-play.md): the old helper from
  `git show origin/obsidian-edition:obsidian-edition/dos/DSCLOG.EXE` (or `DSCLOG2.EXE`) copied into `dos/` for one
  load, the same clicks, `compare -metric AE` on each pair of grabs. In Shattered Lands' inventory the bag icon's
  dot (196,189) cycles its colour by itself, so a pair differs there in four pixels and nowhere else. Put the new EXE back and `cmp` it with a fresh build after.
- **Memory at the hungry moments** (logs/2026-11-19-final-audit-memory.md): `memaudit.py` run with
  the map open, in `fountain-user`'s ambush (ten combatants), with a USE screen up, 0.4 s into a
  spell's picture (Ester's Curse, below), with Kalzith's shop up (`openshop.sh`) and after it. Read the
  free piece, not the heap's own free (the game's heap reads 0 KB free with the map open: the map has
  it). The 2.19.0 figures: [HISTORY.md](HISTORY.md#builds-and-tests).
- **Another session editing the helper**: before a DOSBox run with the repository's Loader,
  assemble `dos/dsclog.asm` to a scratch file and `cmp` it with `dos/DSCLOG.EXE`: the same, and the
  tree's build is fine to run.
- **The whole suite with nothing skipped** (2026-11-19, logs/2026-11-19-merge-2.19-update.md):
  `/usr/local/bin/python3` has unicorn and capstone but no tkinter, `/usr/bin/python3.12` tkinter
  but not them: `python3.12 -m pip install --break-system-packages unicorn capstone` once, then (with `apt-get install python3-pil.imagetk`, for the area editor's windows, and numpy)
  `DISPLAY=:55 python3.12 -W error -m unittest discover -s tests` with the game's files below runs
  all of it, nothing skipped.
- **The unit tests with the games' files** run more: `DSUN_SL=$G DSUN_EXE=$G/DSUN.EXE DSUN_GPLDATA=$G/GPLDATA.GFF
  DSUN_OBJECTS=$G/SEGOBJEX.GFF DSUN_RESOURCE=$G/RESOURCE.GFF DSUN_WOTR=$PLAYTEST_WORK/rav`
  (`G=$PLAYTEST_WORK/inst`). With them set, only the tests that need tkinter (or a display) are skipped ([the
  list](../obsidian-edition/DEVELOPMENT.md#tests)). `/usr/bin/python3.12` has tkinter.
  The two are not alike: python3.12 lacks pytest, so give it one (`python3.12 -m pip install --target DIR pytest pillow`, then
  `PYTHONPATH=DIR:tests DISPLAY=:55 python3.12 -m pytest ...`), or the window tests fail with "No module named 'tkinter'"
  under the other. Leave the checkout alone while the whole suite runs, and kill the test game first: tests that start
  the Loader see a file changed or DARKRUN.GFF left there and fail (2026-12-27).
- **A failing tests/test_dsclog.py is slow** (each failing emulation runs to its count): 323 tests
  took 7 s passing and over 20 minutes failing, so a test run that drags means failures, not a
  slow machine.
- **A clean install and the release zip** (logs/2026-11-10-pre-merge-checks.md): the zip as the
  Release workflow makes it (`git archive --format=zip ... HEAD:obsidian-edition`), unpacked as
  `obsidian-edition/` beside a copy of the kit (`git archive HEAD playtest | tar -x`), with a game
  of its own (`innoextract` into its `PLAYTEST_WORK/inst`): `start.sh` and `topartyfight.sh` from
  that kit run the zip's Loader.
- **A DSCLOG routine tried on the live state**: snapshot `g.read(0, 0x110000)` into Unicorn, CS the
  helper's segment (the header, found by its signature `dicelog.HDR_SIG`, less its offset in the
  image), DS the game's, a HLT for the return.
- **The Loader's own window with the game** (logs/2026-11-18-modernisation-features.md): stop the
  dice log (one Loader follows a game), then `DISPLAY=:77 /usr/bin/python3.12 -m dsloader view`
  from obsidian-edition on **a second Xvfb** (`Xvfb :77 -screen 0 1280x1024x24`): the Loader reads
  the game through DOSBox's process, so its window needs neither DOSBox's display nor its mouse
  (no Ctrl+F10), and it connects by itself ("Connected to the game (process N)"). `import -window
  root` on that display for a picture; `xdotool mousemove X Y click 1` for its tabs (Journal at
  843,116 since 2026-12-16; the Show box at 880,192, its Quests row 99 below). `PT_NO_LOADER=1 sh start.sh`
  starts the game with no text dice log, so the window is the only Loader. The window tests' display can be
  the same one. **A switch changed in play, as a player changes it**
  (logs/2026-12-14-new-spells-mid-game.md): `view --pid $(cat $WORK/dsun.pid)` (the sequel: `rav.pid`) attaches
  to that DOSBox, after `python3 session.py stop $WORK/dice.pid` for start.sh's text dice log. Read the tabs'
  places from a shot (they moved when the Spells and Dialogue tabs went, 2026-12-16); with `"options_open":
  ["new_content"]` in `settings.json` only the Options tab's New content section is open, and its New spells
  box is at 633,452 (the sequel's window: 633,454). A click there saves `settings.json` and gives the running
  game the rule by the window's own code, which a word written into the helper does not test; read it back
  with `helpervars.py --sl rules` (the sequel: `helpervars.py rules`). The window copies the loaded save into
  the Loader's `Named saves` (ignored by git). Stop the window by its pid when done: it needs a second or two
  to go. A DOSBox killed under a window that attached by itself shows
  "Disconnected (Read at ... failed: [Errno 5] Input/output error). Waiting for the game..." (the
  Reconnect path says "process N has ended"); either way no party table error. **`start.sh` starts an Xvfb when `:55` doesn't answer** (since 2026-12-26; before, a socket left in
  `/tmp/.X11-unix` counted as a display). A `/tmp/.X55-lock` left behind can keep the new one from starting:
  remove it when no Xvfb has that number ([log](logs/2026-12-22-act-2-map-relief.md)).
  Look at the Characters tab once: an error there shows as
  a line in the dice log's pane ("Loader error in the party table") and only with a game attached.
  For [card comparisons](../reports/loader-borders/README.md), use the same running party for both
  captures. Open one Viewer at a time, capture at 1320×780, then set the window to 2640×1560,
  let Tk finish laying out the panes and call `Viewer.zoom(2.0)` once from the default scale.
  The green light follows the connection even while the status line reports a named save.
  The [slim banner](logs/2026-12-16-loader-ember.md) holds the status at the right. At 1080×640 check Record bytes and all six tab names.
  Check the silver name frames at both text sizes. At 1920×1080 check all four [party summaries](logs/2026-12-16-loader-character.md), then narrow the pane with a sheet open. The scores should move below the portrait and the sheet should stay open.
  For full sheets invoke the desired cards’ Show details buttons after the party connects.
  In a Viewer test select a tab by its text after attachment, then capture both sizes.
  Check the captions on Play and Refresh too. A custom ttk border drawn last can cover the text.
- **The Loader window's Help**: in this container `gio` takes the URL and finds no browser, so
  nothing opens; the status line names the guide either way.
- The kit drives the recompiled program as well (`PT_TARGET=recomp`, `start_recomp.sh`): [the
  recompiled program](RESEARCH-CODE.md#the-recompiled-program-as-the-target).
- **A pause the game shows after the Loader moves items** (T, S's TAKE IT; logs/2026-12-07-loot-sell-pause.md):
  `selltime.py` times the Loader's answers on a shop's screen, `holdprof.py PID SECONDS` (in place of start.sh's dice
  log) times each hold of the item gate with its reads by where they came from, `stallwatch.py` watches the recompiled
  program's status record for a stall, `simloot.py THING` loots a body without clicking. In a player's video, the
  sound's level (ffmpeg, 50 ms steps) shows a hold the picture can't: it cuts to nothing.

## A game in DOSBox-X

The Options tab's DOSBox-X engine, the Loader's default, is always **a game of its own beside the
shared one**: its own display and work folder (`PT_DISPLAY` and `PLAYTEST_WORK` set), never `:55` or
`/tmp/playtest`. `start_dosboxx.sh /path/to/dosbox-x` starts it (or `dbxadopt.sh` for one the Loader
started); the tools find it by `$PLAYTEST_WORK/dsun.pid`. `start.sh`, `loadsave.sh` and the scripts
that call them are the shared game's. The whole recipe (building DOSBox-X, the tools that work, saves,
sound, upper memory, ending it): [a game in DOSBox-X](RESEARCH-CODE.md#a-game-in-dosbox-x).

## Controls

- **Clicks**: `python3 click.py X Y [left|right|none]` in game pixels (320x200). DOSBox captures
  the mouse, so the tool moves it relatively until the game's own pointer reads X,Y. Plain
  `xdotool mousedown/up` clicks where the pointer already is (fine for dismissing a message).
  **A slow press** (point with `click.py X Y none`, wait, `xdotool mousedown 1`, 0.15 s, `mouseup
  1`) where a quick click gets lost (a scroll's spell icon, a body, the USE screen's buttons).
  **In a fight in the recompiled program's wide view** `click.py` can miss: the view scrolls while it moves
  the pointer, and the map's menu button then looks dead. Press at a place in the window instead
  (`xdotool mousemove --window $N X Y`, then the slow press). In a 970x573 window the map's button is at
  145,95, USE's shield at 676,476 and the game menu's middle column at X 420 (Journal Y 174, Calendar 221,
  Log 269, Area map 316, World map 363, Keys 411), in both games. Escape opens and closes the menu there
  as on the map.
- **The pointer**: a right-click on the map cycles it: the plain arrow (Walk, and use/talk on a
  thing), the sword (attack), the **eye (look: opens doors)**, back to the arrow.
  **`pointer.py walk|look|attack`** reads the mode from memory (DS:11B8h: 1 the arrow, 4 the sword,
  2 the eye) and right-clicks on bare floor until it is the one wanted (right-clicks guessed from
  shots [left the sword up](HISTORY.md#the-pointer)). **Right-click only on empty floor**: on a
  party member it opens the USE screen (Escape closes it). **Give pointer.py a floor point** (`pointer.py
  look 60 150`): its default, 250,185, is inside the docked combat log panel since the log is shown by default,
  and right-clicks there change nothing, so it prints the old mode (2026-12-21). Over bare floor the sword and the eye
  show red with a bar (nothing to act on), over a wall a red "no" sign; over a door the eye is
  plain. Only walkable ground takes a walking click (the user): a click on a wall does nothing, and
  a walk tool clicking in eye mode looks at the floor and nothing moves. The look pointer pauses
  the game ([rule 9](#1-the-rules)).
- **The overhead map**: `xdotool key --window $W m` opens it and `m` again shuts it, in both games; the
  game's own **O** does nothing on the map under the Loader, so a tool or a note pressing O for the map is out
  of date.
- **Alt, for "show what can be used"** (dsloader/usable.py): `xdotool keydown --window $W Alt_L`
  holds it (the BIOS flag 0:0417h reads 08h at once) and `keyup` lets go; `altflag.py` prints the
  flag and whether the marks are up, `altflag.py latency N` times them, `altflag.py watch SECONDS`
  follows the flag, fight_on, the rings' table and colours and the label slots. **`shot.sh` takes
  no picture while Alt is held** (Ctrl+F5 becomes Ctrl+Alt+F5, DOSBox's video capture, which
  writes nothing), and the flag written in memory doesn't hold (DOSBox's BIOS cleared it within
  half a second): hold the key and grab the window (`import -window`, scaled 200% for a doc picture: 640x480, the
  window's shape; `-sample '320x200!'` drops rows through the names' letters). **With
  Alt down, Tab and Return are Alt+Tab and Alt+Enter to the game** (and Alt+Enter is DOSBox's full
  screen): no fight tool works with the key or the flag left down, so let go before `fightout.sh`.
  DOSBox lets go of every key when its window loses the focus (`xdotool windowfocus` of another
  window cleared the flag at once).
  Wake of the Ravager: [its Alt](RESEARCH-RAVAGER.md#its-controls).
- **Message boxes** (a speech box with a portrait at the top, or the grey message window) take a
  click to go away, and while one is up Tab, Return, map clicks and drags do nothing. `msgbox.sh`
  tells whether one is up; **click ON the box** (`boxclick.sh`: 160, 20): a click wherever the
  pointer was [leaves the box up](HISTORY.md#message-boxes-and-yesno-questions). `dismiss.sh`
  does this for several. **Once a fight is on, boxclick.sh clicks the map**: on a member's turn its
  clicks at 160,20 walk it.
  Wake of the Ravager: [its message boxes](RESEARCH-RAVAGER.md#its-controls).
- **YES/NO questions** ("Yell something back at the Announcer? (Answer Yes or No)") look like a
  message box, but a click doesn't answer them: press **N** (or Y). One is waiting only while the
  dice log's last line is `    2. No` (answered, `    > No` follows): a check for "2. No" in the
  last few lines takes an old, answered one for a new one. `dismiss.sh` stops at one.
- **The function keys on the map**: F1 the SAVE window, F2 LOAD, F3 quits (never press it), F4
  music ("MUSIC OFF" / "MUSIC ON" messages), F5 the mod's quick save and F9 its quick load (the
  game's own: F5 draws the view again, F9 breaks a camp; neither shows anything in the pens), F6,
  F7, F8, F10, F11 and F12 nothing seen. DOSBox's own are Ctrl+F-keys.
- **The game's own keys on the map** (read from its three key tables, logs/2026-11-18-modernisation-features.md;
  the table with what each does is HOW-THE-GAME-WORKS.md's "The game's keys"): the root's table at
  DSUN.EXE 1BC5Bh (26 keys: 1-6, P, N, Space, F5, F6, F9, F10, Home, End, the arrows, PgUp, PgDn,
  Alt+F1, Alt+F2, Alt+F4); the map overlay's (4272h, file 71C1Bh, 33 keys: Esc, 1-4, =, Tab, Q, W,
  T, A, S, G, H, Alt+X, Ctrl+C, M, ?, Space, F1-F6), where **A and F6 switch animations on and
  off** and S, T, M and ? do something only with DS:11B0h non-zero (never in play); and its
  letters' jump table (71BE3h, c to v: C, E, I, U, V the screens, O and P one routine). **Free
  letters: B, D, F, J, K, L, R, X, Z** (the mod has L and R). `gamekeys.py` prints the tables
  (and `gamekeys.py dis START` disassembles a handler); an overlay's routine is found from its
  stub (the stub segment's dword at +4, plus 52EB0h, plus the entry's offset).
- **R in a fight shows and hides the squares in reach**, hidden until R first shows them (a settings.json without `squares_shown` means hidden) (the Loader reads it from the BIOS keyboard
  buffer, 0040:001Ah-003Dh: `xdotool key r` works; the game does nothing with it): the dice log's
  line "Squares in reach: hidden (R shows them)", "Squares hidden" over the member, and
  `squares_shown` in settings.json, which **stays as the last test left it**: check it before a
  test that looks for the crosses.
- **Keys**: Escape opens the game menu with nothing open, in a fight too (Tab did until 2026-12-25 and does nothing
  on the map now); Tab picks the nearest enemy and Return attacks it (the mod's keys, in a fight); L shows or hides the combat log panel; **E opens the Effects screen** (not "end turn");
  Escape closes a screen or menu that is open (with nothing open: [rule 7](#1-the-rules)). I opens
  the inventory, U the USE screen.
- **The pointer in a scene** (logs/2026-11-18-audit-fixes-2.md): START GAME's first scene, the
  king's decree, shows DSCLOG's arrow; `xdotool mousemove_relative -- 25 8` moves it (click.py
  reads the game's pointer, which a scene doesn't move), shots 0.7 s apart show it following. The
  decree is a still picture and plays to its end whatever is clicked; the arena's speech after it
  takes a click.
- **Ending a turn by hand**: [Fights rule 8](#fights) (a click ON the figure opens its END menu, E
  there is END TURN; E with no menu up opens the Effects screen).
- **A new spell's pick is played for each class that learns it**: a spell written in a save skips CHOOSE A SPELL, so a page
  that never offers it goes unseen (Mislead, logs/2026-12-28-mislead.md).
- **Level-up screens block everything**: CHOOSE A SPELL (a preserver's new level, mid-fight) waits
  for a spell's icon to be clicked; the watchdog reports it as STUCK. `levelup.sh` finds it (its
  scroll's rollers) and clicks the first spell (113, 71: the grid of [CHOOSE A SPELL at
  creation](#the-creation-screen)); fightout.sh runs it each turn. PICK A PSIONIC POWER (a
  psionicist's level) isn't levelup.sh's: click a red power's icon (about 158, 62), then FINISHED
  (112, 139). Once that showed a page of all the powers instead (2026-12-04, K'ratchek's 3rd level in
  the arena): a click on one of its icons (125, 62) took it and closed the window.
- **A turn with nothing in reach stalls `toturn.sh`** (logs/2026-11-26-sl-saves-scout.md): its E for a
  turn that stays up opened Ester's Effects screen in the slave pens' ambush and the turns stopped there;
  close the screen (Escape, a screen being up) and end the turn by hand.
- **Merchants' Calendar.** On the map with the docked log showing a date, use
  `python3 click.py 154 126` (Ravager uses `ravclick.py`). The Loader gives the calendar
  focus before pausing DOSBox so the pointer can leave the game window. Grab the whole
  display for a picture. Left, Right, Home and Escape browse, return to today and close.
  A still watchdog picture is expected until the calendar closes. Hold the date press for
  0.3 seconds and release it. After Done, click the same date again without moving the
  mouse or clicking to recapture first. The second press must open the board too.
  Use sewers-worshipper for jumps across festival midnights so the arena call cannot
  interrupt. For day D use `(D - START_DAY[sequel]) * DAY - game.CLOCK_START` plus
  `YEAR` for the next year. With clockset.py write 60 seconds before, wait two seconds,
  then write 60 seconds after. For the opening at 08:00 use zero.
  In Recompiled at 960×540, click the date at (560,361) in either game. Check
  that the game clock and timer ticks stay fixed through Next and Today while
  the window clock advances. Done should return to the map and resume both.
- **The combat log panel covers the bottom right** (x 135+, y 120+): a click there lands on the
  panel, not the map, and a party member's figure under it can't be clicked (its END menu). Hide it
  before walking near it (the party's first step into the arena, for one, is right above it) with
  `sh panel.sh hide|show` (on the map only: with a window, a screen or a member's END menu up the
  Loader puts the panel away, and it reads "hidden" though L's choice is "shown"), which checks the panel's pixel before pressing L (L alone toggles, and
  can leave it the wrong way round). `panel.sh` reads a docked panel's frame pixel (140,150), so
  it reads "hidden" when the panel is expanded (its check is for the small panel): look at a shot,
  and press L yourself. Expanded, the panel covers the screen's right half from y 68 (docked from y
  120), and a figure under it can't be clicked: drag the view (`scroll.py -96 0`) first. In
  `fountain-user`'s ambush the whole party and the Templar stand under the docked panel, so with it
  open no figure shows at all: not a bug (2026-11-29, logs/2026-11-28-ravager-recompiled-parity.md). Out of a
  fight the panel shows as L last left it, and with no `combat_log_open` in the settings (a fresh work
  folder) it is shown from the start: `panel.sh hide` before a click near it. The combat log's doc pictures: [their
  set-up](RESEARCH-PICTURES.md#the-docs-pictures-one-by-one).
- **The panel and the screen's edge** (2026-12-01): to see the map scrolled with the panel up, `panel.sh show`,
  then `click.py 1 60 none` (or 318, or y 1) for 3 seconds and back to the middle: no pointer may stay drawn on
  the map ([the fault it checks](HISTORY.md#from-the-guide-controls)). Load
  `pens-after-arena` each time: its view starts where a left and a right scroll both have room. Wake of the Ravager: [its panel](RESEARCH-RAVAGER.md#its-controls). The Loader's wheel (Windows only) can be stood in for by writing 1 to
  DSCLOG's `panel_new` with the pointer on the map ([log](logs/2026-12-01-log-panel-edge-scroll.md)).
  Since 2026-12-20 the panel goes off at the first edge-scroll step and comes back when the pointer leaves the
  edge or the view stands still there (the map's end; `EDGE_HOLD`): a doubled or striped border while scrolling
  is the fault that fixed. To see it, record the window (`import -window` every 15 ms) while `click.py 319 120
  none`, the middle, `click.py 0 120 none` (Ravager: `ravclick.py`), and count the frames with border-grey
  columns just left of the panel's left edge (x 112-135 at 320x240, y 145-235): 0 in every frame now, up to
  12 columns in about 1 frame in 8 before, in DOSBox 0.74 and DOSBox-X alike
  ([log](logs/2026-12-20-log-panel-edge-hold.md)).
- **The panel's buttons** (measured 2026-11-17, logs/2026-11-17-ingame-doc-checks.md): the
  header's buttons are on the same x docked and expanded, at y 122-131 docked (centre 127) and
  70-79 expanded (centre 74): **L** 245-254 (hides the panel, as the key does), the level chip
  256-290 (centre 273: a click goes Least -> Short -> Detail -> Least), **-** 292-300 (296) and
  **+** 302-310 (306; the expanded panel has none). A press anywhere right of 292 in the header
  row resizes: left of 302 smaller, else bigger. The expanded panel's filter chips are at y 84-92
  (All 142-157, Party 160-193, Damage 196-237, Saves 240-274); a filter chosen stays (Party leaves
  out the foes' attacks). The panel remembers its size and level across loads (the settings'
  `combat_log_level`, `combat_log_size`; `combatlog.level_rect`, `key_rect`, `filter_rects` give
  the rectangles, x + 136 and y + the panel's top). The mouse wheel doesn't reach it under DOSBox;
  a click on the scrollbar's track above the handle (309,140) pages up.

## Walking, the view and doors

- **Walking**: `python3 walkto.py X Y` (map units). Screen = map - camera, 1 unit a pixel; the
  camera scrolls in steps and does NOT keep the leader centred, so work from the camera, never the
  screen centre. **The view can stop scrolling** with the leader at an edge, so nothing beyond it
  can be clicked; resting the pointer on the edge doesn't scroll it, and writing DS:1178h
  (`camera.py X Y`) changes the number but not the picture (it's a copy, not what's drawn): drag
  it ([in the arena](HISTORY.md#the-view-and-scrolling)). A click on a wall or off the walkable
  area does nothing but log "NO PATH FROM HERE"; walkto stops after two clicks that don't move the
  leader. walkto.py drags the view back to the leader when it falls behind.
- **Scrolling the view: drag with the middle mouse button** (`python3 scroll.py DX DY`; the user's
  advice). It moves the map like grabbing it: dragging down shows more of the north (60 pixels
  moved the camera 48 map units, in steps of 16). **Keep the pointer off the screen's edges while
  dragging**: at an edge the view scrolls by itself the other way ([runaway
  drags](HISTORY.md#the-view-and-scrolling)). scroll.py starts each drag on the side it moves away
  from and caps it (270 x 150 pixels). Then click the spot and the party walks there, finding its
  own way round walls. **After a drag, release every button** (scroll.py does): the game took no
  clicks at all until they were. **A message box blocks drags too**: drags made under one did
  nothing, and the view later jumped. Clear boxes first.
- **Scrolling in the enemies' turns** (2026-12-17, logs/2026-12-17-enemy-turn-view.md and
  logs/2026-12-17-free-look.md): the game alone never scrolls while a foe acts (its main loop doesn't run);
  the mod's free look (DSCLOG's `FREE_LOOK`, DSCLOG2's `FL_LOOK`) drags and edge-scrolls then, and holds the
  game's turn-start centring and walk-following until Space or a party turn. A test that needs the game's
  own view in a foe's turn moves no pointer to an edge and holds no wheel then. Foes' turns are short (half
  a second to two in `fountain-user`): a probe acts on the turn's change at once (`/tmp`-style loops at 30 ms),
  and `xdotool`'s drags take 50 ms a move. A long probe with G on every party turn loses the fight after
  about a minute and a half ("YOUR PARTY HAS BEEN DEFEATED"): reload between runs. Arrow keys do nothing in
  a fight.
- **In the enemies' turns the view follows the one acting** (`ghostturn.py`): a test that needs a
  still view through an enemy turn (a figure redrawn or not) can't rely on it; the move redraws the
  whole view by itself. **In a fight the view barely drags** in one place: two drags of 150 moved
  the camera from (1728, 768) to (1712, 832); the party's figures stayed on the screen. Drag out
  of a fight to put a figure off the view. On a party member's turn at the fountain and in the
  arena `viewto.py` did drag it, 100 to 200 map units, and the view moved by itself when a member
  walked out of it (logs/2026-11-18-squares-in-reach.md).
- **The walkability grid**: each region has one, 128 x 98 squares of 16 map units (GMAP in
  RGNxx.GFF): 0 floor, 192 walls, 64 things (furniture, a button on a wall), 1-31 and 64-95 wall
  edges and doorways. The game's live copy (far pointer at **DS:0556h**, `live_map()` in live.py)
  also has closed doors and gates (192, 193, 204, 205) and figures (96). `route.py TX TY` finds a
  path on the live grid and walks it in clicks near the leader, preferring squares with floor all
  round and two squares deep to the south: **walls are drawn with height, so a wall's face covers
  the floor squares north of it, and a click there is a click on the wall** (NO PATH FROM HERE).
  The camera at DS:1178h is the real view (screen = map - camera; checked by drawing the grid's
  walls over a screenshot); the view stays put while the party walks, so bring it back
  (`viewto.py`) when the party nears an edge. `route.py` says NO ROUTE when a closed door cuts the
  way: the region file's grid didn't show that.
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
- **Map pictures**: `python3 mapshot.py OUT.png [W H]` steps the view across the region and
  pastes the captures at their cameras: one map unit a pixel, so a point's pixel is its map
  position. Keep a region picture worth having in `playtest/maps/` (pictures of the game are fine
  here, like screenshots; the game's own files never are).
- **A whole map from the running game**: `python3 mapfast.py OUT.png` (or `OUT.png X Y W H` for a part), under a minute
  for a whole region, people, fires and light with it: it moves the camera and has the helper draw the view again, with
  no walking. Close every talk and the combat log panel first (`l`), or they are in the picture. For a before and after,
  run two games side by side, each from its own checkout with its own `PT_DISPLAY` and `PLAYTEST_WORK`, and start them
  one after the other: two started at once can fight over one display. [The map shadows](logs/2026-12-23-map-shadows.md)
- **Bars in the ground of a map of ours** (grey-blue or black, the lower half of a square): more than 240 ground
  pictures. `tilesheet.py` lists the page; which squares show them changes with the way walked. (Same log.)
- **Ground that brightens and dims all at once** (Shattered Lands): still ground with one of the moving colours, 224 to 239.
  `python3 groundfilm.py OUT [X Y]` films the view and says how many pixels change and whether they go up and down together. Look
  at 8 in the morning as well as at noon (`gameclock.py 8`): the light of the hour gives the ground other colours.
  [Still ground](logs/2026-12-23-still-ground.md)
- **Region maps with no game running**: `python3 regionmap.py [--rav] [--grid] [--walls] REGION OUT.png`
  draws a whole region from the game's files in seconds (`all OUTDIR` for every region: 32 in
  Shattered Lands, 20 in the sequel): the ground, the walls and every object the region file places,
  one map unit a pixel like mapshot.py's, `--grid` the squares every 8 with their numbers, `--walls`
  the region grid's walls, things and doorways tinted. It shows the region as its file places it,
  before the scripts: a story step's foes, a door a script opens or what was taken can differ, so check
  a live grid (`doors.py`, `route.py`) before trusting a way. Use it to plan hops and jumps
  (`ravjump.py`), to find water and chests, and to see an area before walking there. Ported from John
  Glassmyer's dsun_music (MIT), whose pictures it matched pixel for pixel on all 52 regions
  (2026-12-07); keep the ones worth having in `playtest/maps/`.
- **Is the ground drawn as the editor shows it?** `python3 viewmatch.py [--rav] AREA SHOT.png` finds where on the map a picture of
  the window was taken and paints every pixel that differs from the editor's picture magenta (logs/2026-12-23-ravager-wall-shade.md).
  People, their shadows and the pointer always do; a patch of ground should not. For Dark Sun Recompiled add `--recomp`, and for
  its wide view `--view 640x360` with its window at 970x573.
- **Opening a door (the user): the look pointer.** Cycle the pointer with right-clicks to the look
  cursor and click the door; then, with the walk arrow, click on the far side of the open door to
  move past it. The walk arrow on a door, or on the floor beyond a closed one, does nothing.
  **A look click on an open door closes it**: check a shot before clicking a door. `python3
  doors.py` lists the closed doors and gates on the edge of the area the party can reach (live
  grid 192+ where the file's grid has a doorway), with their map positions.
- **Using a thing on a map** (a switch, an altar, a glass): `viewto.py` to it first (a click near the screen's lower
  edge scrolls the view instead), `pointer.py look`, a click on the thing, then the box's third button. The box moves
  with the thing, so read the button's place from a shot (its y there times 200/240). The picture changes once the walk
  arrow is back. [The fear maze](logs/2026-12-22-fear-maze-layout.md)
- **`doorpath.py TC TR`**: the shortest way to a square through closed doors too, listing the doors
  it crosses and its turns; `BLOCK="C,R C,R"` rules out squares (a locked door).
- **Look needs line of sight**: "NO LINE OF SIGHT" from a party round a wall corner, and still
  from beside the pens' gold post at (1528, 456) (whatever part of it was clicked).
- **A look click must land on the thing's own pixels**: a click a pixel or two off a small thing (a
  wall wheel) gives the red "no" pointer, in DOSBox and on the program alike; try the middle of
  the picture or a few pixels around before calling it a difference (2026-11-29, the sewers'
  broken wheel). Some wheels give "no" wherever they are clicked (the temple gate's, in both).
- **Moving the party in memory** (for a check where the way is shut; to another area or square the scripts
  see, `startat.py`): `teleport.py X Y CX CY`
  writes each of map objects 0-3's x, y words at DS:669Dh + 32n (map units) and the camera at
  DS:1178h; then walk one step with `walkto.py`: the game redraws and makes the objects near the new
  place. Only for checks; the scripts see none of it.
- **Where the party's figures are**: `memberpos.py N` out of a fight gave the leader's place for
  every member: find the figure on a shot. In a fight it gives member N's figure on the screen, and
  can miss a figure in a crowd (about 12 pixels higher opened the END menu): check a shot first.
- **A member drawn into someone** (2026-11-29, logs/2026-11-29-party-formation-npc-feet.md): out of a fight the
  members walk to squares worked out from the leader's, and every square under a creature's feet counts as taken
  (DEVELOPMENT-SCREENS.md, "Members kept off a creature's feet"). `onfeet.py [--rav] SECONDS`
  reports any member resting on one; walk the leader round the creature (`walkto.py` in SL, the arrow keys in
  the sequel) and run it after each leg. A member walking back and forth between two squares (its feet
  changing every second while the leader stands) is a goal that keeps changing: watch the goals (SL
  3972h:08A6h, Ravager 4759h:08A3h in a load-relative image; DS less 4356h-3972h, or DGROUP_GAP-3F49h in
  Ravager), 13h bytes a creature, x, y and the mode (0Fh: walking to it). **A door's pieces are drawn like figures**
  and stand where squares meet: the marks skip things of kind 1 (objects) in the game's things table
  (`thingkinds.py [--rav]` lists the kinds;
  logs/2026-12-01-party-through-doors.md). To watch a door: sample the live grid at its squares while the party
  stands beside it; a 64 flickering on an open doorway is a mark. Wake of the Ravager's leader: [its recipe](RESEARCH-RAVAGER.md#its-loading-and-walking).
- **Timing a walk**: `walktime.py N X Y [DIR]` (about 0.07 s a step, see-through or not; for frames,
  crops of `import` grabs, 120,50 70x70, tiled with montage).

## Testing a map of ours

Maps the mod adds (the Grey Isles, Draj, the area editor's), and jumps to any map: getting there, the hour,
who stands there, the ground and the doors.

- **Clicking in the wide window** (2026-12-26, logs/2026-12-26-hemp-fields.md): on Recompiled the open map can show more than the
  game's 320 across, so `walkto.py` and `click.py` land beside their target. Make the window 1930 x 1113 (`xdotool windowsize`), grab
  1920x1080 at (5, 28), and click at the grab's own coordinates plus (5, 28) with `xdotool`: one map unit is 3 pixels.
- **A level up's windows at once, both games** (2026-12-27, [log](logs/2026-12-27-level-up-windows.md)): load `selling-junk-celgor` and run
  `kalprobe.py 217ffe03e8`, or `ravager-roost` and `ravprobe.py 217ffe03e8`: the pens' defiler's Talk, or a press on Reyhan, then gives each
  member 1,000 XP. First write the classes, levels and XP a little short of the next level (`ravlevel.py set` in the sequel): a preserver brings the
  spells, a psionicist the powers, a gladiator at 6th or 9th the weapon specs. The Loader takes a raise in the XP for an award and adds the
  prime requisite's 10%, so stay well short.
- **`DS_PAD_PLAY` counts from the window's opening**: `start_recomp.sh` takes half a minute or so before that. Wait for its `[pad]` lines in `dsun.log`.
- **A shut gate in the old pens** opens with the look pointer on its foot, from beside it. "NO LINE OF SIGHT" at somebody in a cell means
  that the gate is shut ([log](logs/2026-12-26-draj-white-jaguar.md)).
- **A new pale figure needs a look at night too** (the same log): colors 216, 217, 30, 31, 46 and 52 turn bright blue in the night's
  light. `nighttint.night_table` gives each color's night twin without a play.
- **Keys that close a window** (2026-12-27): Escape, Space and Enter close a talk with one reply left, the Look box and the defeat
  window; a step that waits for a window must look before it sends one.
- **Recompiled's Journal stops the game while it is up** (logs/2026-12-27-keys-windows-words.md): the game's window grabs black and keys
  wait. Grab the root window and close it with DONE first. It needs the dice log under `python3.12` (Tk).
- **"Stack overflow!" on Recompiled** (logs/2026-12-27-keys-windows-words.md): read the first "no function" line in `dsun.log`: an
  entry or a list of cases its finder missed. Press every key a changed window takes on Recompiled too, not in DOSBox alone.
- **Run any part of a script from anywhere**: `startat.py ... --run HEX`, HEX a call (14h: address, script): `140efb0026` is the sequel's gift of
  Dariya's fruit, `140ac50057` its safe in Mines 3 (logs/2026-12-27-log-lines-and-shop-key.md).
- **A talk run that way** starts at the script's first line after its checks. Begun inside a part that is called and returns, the game stays
  busy after a reply and shows nothing more ([the Skull Elder](logs/2026-12-29-full-disk-and-clouds.md)).
- **See any talk page in the talk box** (both games, [log](logs/2026-12-30-talk-letters.md)): `stagetalk.py` makes the words of a game's own
  script, with a face and replies, into the hex for `startat.py --run`. The party need not find the person.
- **A talk face on the screen without its person** ([log](logs/2026-12-30-richer-paintings.md)): `--run` of the script that sets it (command 54h),
  begun at that command. Escape closes the inventory; **I** opens and closes it. A `54h` followed by `4Fh` shows the face with a
  line; one that asks for a reply stays up, so end the run with it ([log](logs/2026-12-30-all-paintings.md)).
- **An inventory painting of another class**: `sheetbyte.py` on the classes. The race and sex stay as loaded, and a Ranger brings the species
  enemy window at the next step (the same log).
- **Is a picture on Recompiled's screen the one it should be?** Grab the root window at 1920x1080 and compare the middle of each dot: a face's dots
  are 4.72 pixels wide there, an inventory painting's 3.86, and the grab is off by 1 at most.
- **Wake's saves hold the walk map of every area visited**: to see a mend of one, load a save that hasn't been there
  ([log](logs/2026-12-29-small-leftovers.md)).
- **`--run` leaves its triggers round the leader**, and they fire again at the next step into one, even in a fight. Reload before calling
  a box that comes back a fault ([log](logs/2026-12-29-sl-evening-play.md)).
- **A scene with a follower**: they walk only while the party walks. Go a few squares, wait three seconds, and check where they
  stand before the scene starts (the same log).
- **Compare with the original**: a save from the mod loads in the stock game, so put a copy in a stock folder and start that
  in DOSBox on another display ([log](logs/2026-12-28-sl-second-half.md)).
- **Start the party anywhere: `startat.py`** (logs/2026-12-21-start-here.md): after any load, `python3
  startat.py tunnel` (a layout's name: its first arrival square), `startat.py far-sands 29 35`, `startat.py 0x0B 62 37`
  (a region number and a square), `--rav` for the sequel; `--list` names the layouts, `--shot FILE` takes a picture on
  arrival. It works in DOSBox and the recompiled program, both games, with no talk and no click: it puts a one-square
  walk trigger in memory on each square round the leader, runs the script from it with one arrow key step, and waits
  until the party is there (ARRIVED, or the nearest open square). The jump scripts are the tool's own, GPL 4000-4063,
  added to the Loader's GPLDATA/GPLDAT2 copy at start by every start script (`--prepare`): the game reads that index
  only when it starts. The game keeps a script it has run, so each jump takes the next number (64, in turn). It sets
  autosave and quick save off first. Only for tests: nothing of it is in the player's game.
  Between SL's wilderness maps add `--clear`: the jump skips the map's own exit, which clears the wandering foes, and
  while they are there the next arrival rolls none (logs/2026-12-22-hunters-after-dark.md). Their rolls show with
  `dicelog --all` (by the low byte: a roll of 0-999 reads "0-231"). `gameclock.py 23` first makes it night.
  **A creature in memory (`whereis.py`) that the screen doesn't show**: look for its picture's number in `cachelist.py all`.
  A length that isn't its own means a wall has the number (logs/2026-12-25-isles-encounters.md). So look at a picture of
  every new creature, not only at the dice log.
  **To attack someone friendly**, `pointer.py attack X Y` and then `click.py` on the figure's chest starts the fight
  (logs/2026-12-22-arant-night-guards.md). Walk up and stand beside them with none of the party between: from four squares off
  every click gives the red sign, and a party member in the way is struck instead. A giant's trunk is 25 to 30 pixels above the
  foot, a person's 14 (logs/2026-12-24-playthrough-isles.md). An arrival near a guard opens his talk, and a jump then "did not step".
  Never run it with a talk open: the jump waits and fires when the talk ends.
- **Fresh people on a map**: a save keeps the people of every map it has been to, with the sheets and gear of that day. Jump (`startat.py`) to an area the save
  hasn't been to, as `arena-celgor-user`'s pens (`startat.py 0x29 104 25`), or put today's sheets in memory with `npcnow.py` (logs/2026-12-31-npc-kits.md).
- **A new map's doors, walked** (logs/2026-12-29-editor-doors.md): a save made on a map keeps the triggers it had, so a door
  added there isn't in it. Jump to another map and back (`startat.py`) before you walk to the door. Jump to the square four
  below the door and press Up four times with the window's keys. In the sequel read the place with `startat.py`'s `attach`
  (`state.py` is Shattered Lands'), and for a save look at the picture after each click: a click on a row under the pointer
  moves the save to that row's number.
- **Walk after someone who leads the way** (the slavers' guard, 2026-12-27, [log](logs/2026-12-27-sl-playtest-faults.md)): start the
  follower before closing his box, and let it read his place and click his feet every 0.6 s. A tool started after the box closes is
  3 seconds late, and he is gone.
- **The slavers' second walk** ([log](logs/2026-12-27-sl-leftovers.md)): give the leader CHA 20 in memory, give in, and in the pen walk to 280,296, then
  216,280 and 216,296: the gate's guard speaks, and "I must speak to your leader!" starts it.
- **A stopped game**: `session.py stop` says nothing when it finds nothing to stop. Look that the pid is gone before you start the other game.
- **Who is on the screen when a talk opens** (2026-12-26, [log](logs/2026-12-26-chimali.md)): a talk opened by `sight` or a walked-on
  trigger leaves the view where the walk left it, often with the leader near the edge walked toward, and the box hides the top 57
  lines. A talk the player clicks on brings the view to the speaker. For a scene with people to be seen, let somebody call with `say`,
  and leave the talk to the click. Play it by walking in, not from a jump to the middle.
- **A story's people come at an arrival only** (`encounter`), so try the wait as well: be on the map before the hour comes, then move the clock.
- **A `whereis.py` click that opens nothing** near the map's edge or under the log: stand elsewhere (20 left or right and 40 up) and try again.
- **The game stands still at PLEASE WAIT**: `gdb -p PID -batch -ex "thread apply all bt 40"` on Recompiled (every frame `ds1o_fn_XXXXX`
  is a routine of the game's), three times over: the innermost frame that stays is the loop. Its C, with the game's
  instructions as comments, is in `build/ds1o/gen/`; the same bytes are in DSUN.EXE (logs/2026-12-26-leave-in-stride.md). Try a jump's freeze by a real
  exit too before calling it the tool's: that one was the game's, and met by the jump because the leader's step has the others walking.
- **What the last game leaves behind** (2026-12-27, [log](logs/2026-12-27-restart-leader.md)): a fresh start of the program hides it. Try a change to creation
  or a new game after RESTART too, from a party in a state of its own: another leader (keys 1 to 4), gathered or spread (the menu's Gather;
  6 in the sequel), in a fight. The way: Escape, Saves (240, 48), RESTART (145, 117), CREATE CHARACTERS (170, 97), a right-click on a slot (64, 52),
  ADD (110, 68), a name, ADD (66, 163), RETURN (266, 172), START GAME (170, 80). Gather leaves the menu open: Escape closes it.
  And make another member than the first the leader on VIEW CHARACTER (the small mark left of the portrait) before START GAME: a mend that only
  ever saw the first one lead left the arena empty. Try a party with the first place empty too ([log](logs/2026-12-27-empty-first-place.md)). In the sequel's creation board `ravclick_recomp.py` can leave the X pointer below the picture and
  click nothing: use plain window coordinates (`xdotool mousemove`, then the button held 0.2 s).
- **A freeze report whose newest functions are all `fn_02257`** (or the sequel's twin) is the walk through the game's memory blocks with a block's header
  written over: walk them in `memory.bin` from the word at load segment:0FE7h (size and previous block, 2 words each) to the first that makes no
  sense. What lies there says who wrote it.
- **A Grey Isles map for a test** (logs/2026-12-20-isles-act-1-items.md): the Isles' twelve layouts and Draj's nine are in
  `obsidian-edition/areas/sl/`; `startat.py tunnel` (or `cliff`, `far-sands`, or another's file name) puts the party there.
  The old way, kept for probes: from `selling-junk-celgor` run `kalprobe.py` with a
  5Eh move (`5e7ffe`, then region, column and row each as `00` and one byte, then `8f00`: the Cliff by Toma
  `5e7ffe0001002f00398f00`; 16h is the tunnel, 1 the Cliff; a byte short stops the game at the Talk, so kalprobe.py and ravprobe.py refuse it: probecheck.py, #1234), the pens'
  defiler's Talk, and Space at the region's picture. A search gives to the leader. With the leader's backpack full
  (12) it says so and stays unused (since PR 1210): make a member with room leader (I, the face button at 7,152,
  Escape). The pens' defiler's Talk: `openshop.sh`'s first steps (its lines 1-16). A talk's give says "You can't
  carry any more!" with a full pack (since the Act 1 people PR; logs/2026-12-21-isles-people.md). **At night**:
  set `clockset.py` to 22:00 after the defiler's Talk opens and before Space (the dice log sets the layout's Night
  word within seconds); set before the Talk, Celgor's night place breaks the jump. **Walking on an Isles map**:
  `walkto.py` stalls (the view doesn't follow): drag it with `scroll.py`, then click the map point less the camera.
- **Trying many containers** (2026-12-23, logs/2026-12-23-new-area-finds.md): `startat.py AREA COL ROW` to a square beside
  each, `pointer.py look 60 150`, then a held click (0.15 s) on the piece's drawn pixels, not its box. Never `teleport.py` across the map
  between two: the next window stops the game with "Failed to open window". A click on a party member opens USE instead, so
  stand below or beside the piece. One click takes a thing. **Escape** closes the contents, and with nothing open it
  opens the game menu. An eye that stays red from every side means the square under the piece's top left corner is wall.
- **Never rewrite the whole GPLDATA.GFF while the game runs** (2026-12-21): a file opened for writing is emptied
  first, and the game reads scripts from it at any time: "BAD GPL EXIT" or "Memory is running low: 0 KB" and a
  crash follow, even with an unchanged script. Write a script's bytes in place (`startat.py`'s `write_jump`).
- **"Memory is running low: 0 KB spare" can mean the game has stopped** (2026-12-25, logs/2026-12-25-empty-view-window.md): the watch reads a dead game's
  memory. Look at the screen and at `obsidian-edition/dos/GAMEMSG.BIN` (its time, and the game's last words) before looking for a leak. Marks that
  never change again are the same sign.
- **A jump with kalprobe.py, step by step** (2026-12-21): after `loadsave.sh`, wait a few seconds, then `xdotool
  windowfocus W` and `xdotool mousemove --window W 160 30 click 1`, and check `click.py 60 150 none` reads (60, 149):
  a pointer stuck at its old place means the mouse isn't captured and every click lands there as a walk. Celgor
  wanders in his pen: `kincheck.py 1000` gives his square (98, 55 at load), `viewto.py 1576 900` brings him to about
  (182, 78) on screen; then the eye on him and Talk (166, 86 in his Look box). The script edit is read at the Talk.
  The Look box moves with the camera: read its buttons from a shot (Talk was at 181,143 with Celgor at 160,112;
  a press at the box's old place opens nothing, and one on the party opens USE). Talk works from next to him.
- **Furniture carried to a map with another palette** (logs/2026-12-22-draj-maps.md): its shadows use the old map's
  own colours (80-104 in area 11), which can be bright red in the new one. The editor shows it too, but small. List
  every borrowed piece with such colours under the layout's `recolour`, not only the ones that look wrong.
- **A door or gate borrowed for another map** (logs/2026-12-22-draj-maps.md) can stand open in the game though the editor's
  picture shows it shut: the arena's bone gate (2059) did. Look at it in play, or bar the way with a plain fence piece.
- **Allies in a test fight** ([Acts 2 to 4 shipped](logs/2026-12-22-isles-ship-acts-2-4.md)): `fightout.sh`
  sets every creature outside the party to 1 HP, allies too; `KEEP_HP=1 HEAL=1` keeps an ally's strength
  while the party is healed each pass. An ally's death pays no XP in the game (one by a Psionic Blast once did).
- **Staged Grey Isles maps for a play** (logs/2026-12-21-isles-act-2-crossing.md; all four acts ship in `areas/sl/`
  since 2026-12-22 and Draj's layouts since 2026-12-23 (eight, since the arena's), so this is for a map staged later): copy the staged layouts from
  `grey-isles/areas/sl/` into `areas/sl/` before `loadsave.sh` (the Loader builds what is there), and take them out
  again (`git checkout` the live ones, delete the rest) before the tests and the commit: three staging tests fail
  while they are there. Copy all of them: a map whose `requires` names one left behind is left out too, and
  `startat.py` into it stops the game with an error (2026-12-22): `areas.LEFT_OUT` after a `prepare` says why. A
  **walk trigger never fires on the square a party arrives on**: words for an arrival go
  before the move. **A walk trigger does fire in a fight**, when a member steps on it in combat (the Isles' dying
  raider spoke in round one, 2026-12-21): words for after a fight need `dead` and a rectangle behind the party.
  In a `killed` handler `gone` doesn't hold yet for the victim's own group at the last blow; `dead` does (2026-12-23).
  `startat.py` moves the party within an area too, so it can stand beside a talker (`startat.py 0x18 41 63`);
  after `teleport.py` alone the look pointer is crossed out on everything till such a jump (2026-12-23). In Wake
  of the Ravager `startat.py --rav 0x22 45 32` from the Roost ends the game (2026-12-22).
  **Scenery a script switches** (`toggle`, 22h 5) needs an animation script (SCMD slot 34) or its
  picture never changes; `islesart.TOGGLES` gives the Isles' own one. The game draws such an
  object from the script step's offset, not the OJFF's (2026-12-22): compare a door's place in play with the editor's. **A `switch` on such scenery played
  that script itself at every Use** (the lever it is built from does so), so the glyph door flipped shut again at
  each look (logs/2026-12-21-isles-act-2-pens.md): the builder now plays it once more at the start of the switch's
  script, and only a `toggle` changes the picture. **`startat.py`'s walk triggers stay** on the squares round the
  leader in an area it leaves within the same area: walking over one later runs the newest jump again (the party
  landed back in the hall from the pens). Jump again rather than walk back across an old start. So do `--run`'s: a
  script that places somebody places him again, friendly, at each step on one (logs/2026-12-25-judges-court.md): run it far from the test, then jump there. **Creatures in
  straw** (the pens' young): the eye opens their Look box only on a few points; try a grid of points and compare
  each shot with one taken before (the box changes thousands of pixels). A creature with no talk opens INFO from the
  first button. A small switch (the tunnel's lamps) may open
  its Look box only from the bottom of its picture box: try points down its box with the eye. Use is the third
  button. Give `pointer.py` a floor point (`pointer.py look 60 150`).
  **Talk to anyone, stock or ours, with the lips, the Look box's FIRST button** (logs/2026-12-21-isles-act-2-house.md);
  the box sits beside the clicked figure, so read its buttons from a shot. `dice.txt` logs every spoken line,
  the answers offered and the one picked: read it to check words. A layout's Night word set by hand is reset by
  the dice log within seconds: move the clock instead (`clockset.py`; with no number it prints the clock).
- **Playing a whole talk against its layout** ([the eleven talks](logs/2026-12-24-eleven-talks.md)): `logs/files/2026-12-24-eleven-talks-play.py`
  takes scenes (who, flags, items, square) and checks each line and menu of the dice log. Between two scenes with the same
  person leave the map (area 1, 45 59) and come back; a visit's rolls want their numbers at 0 first (the village `n184=0`). A test for a
  class reads the sheet's flags word: `sheetedit.py 0 "flags|=2"` makes the leader a cleric too, and `sheetscore.py 0 wis=20` passes any wisdom check.
  A race is the sheet's byte 18h (`sheetbyte.py 0 0x18 3` an elf; the figure stays), and a thief's skill needs `thief.py 0 18`: the flag alone
  rolls against 0. [Draj's race and class](logs/2026-12-26-draj-race-class.md), whose player takes "race Elf" and "class Thief" among a scene's flags.
  An unmasking (`reveal`) opened with the eye waits until `pointer.py walk 60 150`; click its boxes through one at a time, for the
  tool's fast clicks run past them ([the fan book talks](logs/2026-12-30-fan-book-talks.md)).
- **A map with its flags and hour set**: the area editor's **Test from here** (or `dsloader play --area-test PLAN`,
  areatest.py) sets a layout's flags by name and rolls its encounters, which `startat.py` doesn't. On Linux it
  needs a stand-in `DOSBOX/DOSBox.exe` that runs `dosbox "$@"`. [Test from here](logs/2026-12-22-test-from-here.md)
  With that game's pid in `$PLAYTEST_WORK/dsun.pid`, `click.py` and `pointer.py` work on it. [First map](logs/2026-12-25-first-map.md)
- **The editor's own windows by script**: [the whole map](logs/2026-12-26-whole-map.md)'s four scripts click them with `xdotool` and
  write down every message box; its sweep tries every box of every Scripts page. If you kill DOSBox to end a **Test from here**, press OK
  in the Loader's "DOSBox closed" box, or the next test is refused as "already started".
- **Right after a move into an area, the sequel's shade may be the wrong colour** (pale purple specks beside walls)
  until the view scrolls: walk two squares before a screenshot of a map. Open a copied door with the look pointer like
  any other. [Copied pieces](logs/2026-12-22-copied-pieces.md)
- **The combat log bright pink for half a second on arriving in an area of the sequel** is the kit's own: a dice log started
  by hand (`python3 -m dsloader dicelog --pid`) takes its folder from `settings.json`'s `game_dir`, and without the sequel's folder
  there it can't read the area's colours ahead. Put the sequel's folder in it first (2026-12-28).
- **Use on the map**: an orange ring round the look pointer's eye means that the thing has no use. In Wake that is also
  what a thing of the mod's own with a number from 12000 on shows (2026-12-22). `ravclick.py`, not `click.py`, in Wake.
- **Don't jump by way of Draj's sewers (40)**: the Drajian messenger can come there with his slaads. The pens (41 99 57) are
  quiet. [Craftsmen](logs/2026-12-24-craftsmen-talk.md)
- **The camera set in memory** (`camera.py`, `teleport.py`) is drawn only after the pointer has moved a few times: `click.py 60
  150 none` two or three times, read the camera again, then work out the click. Parts left as they were are drawn anew by
  opening and closing the inventory (`xdotool key i`, then Escape).
- **The eye on a person turns them grey**, in both games. A ring round the eye means that a click there does nothing: move a few
  pixels until the figure is grey, then click. [A save in a test](logs/2026-12-30-test-from-here-reload.md)
- **Test from here in Wake on Linux**: the stand-in `DOSBox.exe` must also swap `game.ins` for a one-track `data.cue`
  (as `ravstart.sh` writes it) in the configs it is given. Shift skips the intro.
  [Drawn doors](logs/2026-12-23-drawn-doors.md)
- **A window of 960x720** shows the game's 320x200 at 3 across and 3.6 down: divide a picture's x and y by those for
  `ravclick.py`. [A merchant who talks](logs/2026-12-25-merchant-talks-wake.md)
- **Only the leader sets off a walk trigger** whose byte +0Ah is 0, and the leader can be any member: the word at the load
  segment + 3781h (the sequel's 3C13h), +369h. Member 0's place is not the leader's in `ravager-fayina` (member 2 leads).
  Keys 1 to 4 choose one. [First step](logs/2026-12-23-test-from-here-first-step.md)
- **Don't run the tests while the game is up**: some rewrite the Loader's copies in `obsidian-edition/dos/`, which the game reads
  from. A jump that ends in "The game stopped with an error" can also be a layout left out for a fault: run
  `test_start_files.py`. [Leftover items](logs/2026-12-23-leftover-items.md)
- **A script that takes a magic item**: TAKE (5Ch) reads the item's +2 as a count, and a power put on by wielding stays after
  the item is taken from the hand. Check `effects.py` and the items after it. [Leftover items](logs/2026-12-23-leftover-items.md)
- **Test from here and nothing moves the party?** Read the end of `obsidian-edition/play.log`: "Started without the new
  areas" gives the reason the map was left out. [Drawn cliffs](logs/2026-12-22-drawn-cliffs.md)
- **Walls on a new map**: hold each arrow key against every side of a room, the south above all. A picture
  doesn't show whether a wall stops anyone. On 2026-12-22 the party walked out through a south wall that looked right.
  A click a square or so from the party's own feet shows the no-entry ring on open floor too.
  [Walls and scatter](logs/2026-12-22-walls-and-scatter.md)
- **Never run the test suite on the game's display**: its Loader and editor windows cover the game, which then grabs black and
  loses its clicks (2026-12-24). Give the suite an Xvfb of its own (`Xvfb :60 &`, `DISPLAY=:60`).
- **A black window with the game's numbers still readable**: `ps -o stat -p PID`. `T` means that DOSBox is stopped.
  `kill -CONT` starts it, but the picture stayed black (once, 2026-12-22, cause not found): start again.
- **Someone a script places, for a test** ([the lanterns](logs/2026-12-22-continual-lanterns.md)): `startat.py --run HEX`
  runs a script's commands where the party stands (25h: object, count, column, row, 6, 0). It says ARRIVED at once; the
  person comes a step or two later. Read the creatures before you grab.
  Several creatures at once: [put.py](logs/files/2026-12-26-own-idle-put.py) `AREA OBJECT,COLUMN,ROW ...`.
- **Filming figures that move while they stand** ([log](logs/2026-12-26-creature-idle-movements.md)): the pointer well inside the window (at its
  edge the map scrolls), and longer than one round: a script's wait over 99 stands ten times as long.
- **Does a death count for its quest?** ([the fire weapons](logs/2026-12-24-fire-weapon-deaths.md)): one foe alone at 1 hit point
  (`foeset.py N hp=1`; in the sequel one made by `startat.py --run`, 40 squares from the others), a missile with a big plus, and
  `gameflags.py` for the number its script sets. Click a level-up window away before reading it: the script waits behind it.
- **A frame that shows only now and then**: grab the window 100 times or more and count the grabs with few colours
  (a normal map has hundreds). One bad picture among good ones is a fault to count, not a bad grab. Compare with the
  feature off.
- **The outpost's false patriarch**: he stands in the hall by day only, and only on coming in from another map with
  `gameflags.py n229=4096` set there (word 229, bit 12, "Hall called"; the flags' numbers are in the layout's `flags`). After "Ask him, lady." he changes only once the walk pointer is back.
- **The clock in a Test from here game goes forward only**: a clock set back looks like a loaded save, and the test
  sets its own hour again. Use `gameclock.py +10` (`ravclock.py +10` in the sequel), the next 10:00. If the save already
  stands on the map tested, that map's own script doesn't run at the start: leave and come back
  (`startat.py`, `--rav` in the sequel). [Hours and shifts](logs/2026-12-22-hours-and-shifts.md)
- **Draj's maps need Wake linked**: without a `rav` folder beside `inst` the Loader leaves them out, and a jump there
  stops the game with an error (`ln -s /tmp/playtest/rav $PLAYTEST_WORK/rav` in a game folder of its own). On arrival in
  House Tsalaxa a guard speaks at once: choose "Goodbye." before the next step. [The map shadows](logs/2026-12-23-map-shadows.md)
- **The last battle without the story** (SL area 10): `gameflags.py 270=1 n49=1` (2 for the commander), then
  `startat.py` to another area and back to 0x0A. `hp.py 1` lowers allies too.
  [Stock scenes](logs/2026-12-22-stock-scenes.md)
  To keep allies alive through it: `hp.py 1`, `foeset.py N hp=200` for each ally, then `KEEP_HP=1 HEAL=1
  fightout.sh` (a Psionic Blast can still kill one, and only that kill of an ally has been seen to pay the party XP).
- **Laussa (SL area 10) wanders fast**: `pointer.py look`, `whereis.py Laussa`, `teleport.py` beside her, her figure,
  then the lips (the first lips click gave her stats line: Continue, and a pixel off). Her word 65 picks her talk:
  faking 3 or 5 (her visits to Ssovan) in area 10 opens those menus, but their way out loops back for ever there
  (local 32 is set only outside area 10): restart after. `startat.py` into area 10 can meet scorpions.
  [Laussa and the last battle](logs/2026-12-22-isles-laussa-last-battle.md)
- **Do the people here move?** Put the walk arrow up and run `whereis.py` every 3 seconds, five times: a
  figure whose place never changes stands still. Most do in stock towns too
  ([the counts](logs/2026-12-22-isles-content-check.md)).
- **Who comes at night, and goes at dawn, with the party on the map** (a map's `dusk` lanes): `startat.py` at
  one hour (`gameclock.py 12` first), `gameclock.py 20` (nobody changes yet), then `route.py` over a lane and
  `whereis.py` against a list taken before; `gameflags.py` shows the lanes' flag (the village's n184 bit 4, the
  market's n219 bit 10). A gate on a story flag can be met for the test with `gameflags.py nN=V` (never save
  after). [The village and the market](logs/2026-12-24-night-folk-arrive.md).
- **Load the save again before a walk**, if `startat.py` jumped more than once inside the area: each jump leaves its
  triggers where it started, and walking over one makes that jump again. [Druid's isle](logs/2026-12-22-druids-isle-layout.md)
- **Look at the picture after every arrival**, by day and by night: the game runs on behind a black screen, and what is read from
  memory looks right. [Elven evenings](logs/2026-12-22-elven-evenings.md)
- **A jump or a `gameclock.py` sent before the save has loaded is lost**: wait until `gameflags.py n138` prints a number.
  [Draj's people killed](logs/2026-12-24-draj-deaths.md)
- **A jump to the area the party is already in** can say ARRIVED at the old square the first time: jump again.
  [The fire weapons](logs/2026-12-24-fire-weapon-deaths.md)
- **Answer a talk that is up before `startat.py`**: a save can load into somebody's greeting, and the jump then waits for a
  step the leader can't take ([the changed lines](logs/2026-12-23-writing-review-lines.md)). A menu cut to nothing on a
  full map can mean the one person who has the answers found no room: count them with `whereis.py`.
- **A `startat.py` jump skips the map's exit**, which is what clears an `every` group's visit flag, so the group
  never rolls again: `gameflags.py nWORD=0` before the jump back (logs/2026-12-22-isles-content-additions.md).
  Count people with `whereis.py`: one name twice as often as its layout has it is a doubled group. The same leftover keeps the
  hour's people, and one who was killed elsewhere, standing there: zero the word on another map first (n162 the merchants' isle,
  n165 the house, n170 Draj's market, n180 the Druid's isle; read it first, the story's bits share it).
- **A trigger fires on walking into it**, not when a move sets the party down inside it, so a line for an arrival goes
  before the move. The party stops a row or two short of a map's edge: an exit strip on the last row is never
  reached. To walk to a map's foot use `click.py 160 175` (`walkto.py` aims too high there), and answer a yes/no box
  with the `y` or `n` key. [Draj](logs/2026-12-22-draj-way-in.md)
- **All of a chapter's maps gone at once** ("Started without the new areas" in play.log): one of them broke the build, and `requires`
  takes the rest out with it. `areas.LEFT_OUT` after `launch.prepare_patched_game` names it: the plain game files don't
  show it, since the Loader's own patches fill the scripts first. [Draj](logs/2026-12-22-draj-pens-villa-pyramid.md)
- **An ambush whose line shows but nobody comes, or one person of a crowd missing**: count the kinds of people on the map
  at that hour. The game has 12 character sheets besides the party's, one for each kind (`tests/test_draj_people.py` counts
  them for Draj). [Draj](logs/2026-12-23-draj-endings.md)
- **Somebody with another creature's level or hit points**: creatures whose sheets have the same own word (+10h) share one sheet, and
  the first made gives it its numbers. A creature the mod changes needs a word of its own (`dsloader/ownsheet.py`). The show in
  the arena can be had either way by holding the Defiler or the Rampager at 1 hit point. [Celgor](logs/2026-12-27-celgor-own-sheet.md)
- **Names in the talk log on a new map** come from its layout in `areas/sl/` (Draj's and the Isles' live there): leave a staged
  map's copies there until the play is over, or the log names whoever has the face in the stock game. [Draj](logs/2026-12-23-draj-endings.md)
- **How hard is it? Several parties side by side** ([Draj](logs/2026-12-23-draj-side-by-side.md)): a checkout, a work folder, a
  display and a copy of DOSBox under its own name for each party (`PLAYTEST_WORK`, `DISPLAY`), and from then on every tool
  goes to the game whose variables are set. Three ran at once without trouble. Give each party its real levels and gear
  first (`levelup.sh`, `sheetedit.py`, `itemedit.py`), quick save it, and load that before each run. For a fight: hit points
  full (`healparty.py`), arrows (`setarrows.py`: an archer without any stopped Computer Control until 2026-12-23), `autoplay.py`, then the
  dice log's "Fight over" line. An item that goes into an empty slot needs 270Fh in its word at +8, or the game reads another item.
  For a small party drop members at VIEW CHARACTER and pass over their slots (their records stay, `gd.in_party`); a fight with
  spells is `castfight.py`'s ([its recipe](PLAYTESTING-SPELLS.md#a-whole-fight-with-spells)).
- **The old slave pens as a real escape leaves them**: a party that got out by the grate has facts 20 and 503 set, and saves made
  in the pens don't. Without them Kurzak still calls the party to the arena. `gameflags.py 20=1 503=1` beside 138 and 264.
  [Draj](logs/2026-12-23-draj-side-by-side.md)
- **Is it a freeze?** Read DSCLOG's `main_ticks` twice (`nasm -l` gives its place): if it stands still while the BIOS clock
  goes on, the game's main loop has stopped. `dsloader/freeze.py`'s `ticks` says where it is instead, and the chain of
  saved BPs up from there whose call it was. [Draj](logs/2026-12-23-draj-side-by-side.md)
- **"NOT MOVED" with nothing on the screen**: two loads ran at once and the second lost the jump script. Load once
  more, alone, and wait for `loadsave.sh` to end before setting a flag.
- **A map with a changed layout needs a fresh visit** ([Draj](logs/2026-12-23-draj-opens.md)): a save made on one of the chapter's
  maps with an older build names triggers that are gone ("BAD GPL EXIT" at every click), till the party leaves and comes back.
- **A trip through a map that moves the party on** ([the skimmer](logs/2026-12-23-skimmer-trips.md)): start the film before the
  jump, since the ride lasts about nine seconds, and read the four members' squares while it runs. A jump by `startat.py` leaves
  the leader facing another way than a trip from the pilot's talk, and the others' places follow the way the leader faces: play both.
  What moves at the edge of a wide view is seen only in Dark Sun Recompiled.
- **DOSBox and Dark Sun Recompiled side by side**: both starts write `dos/GPLDATA.GFF` of their checkout, so the later one takes the
  earlier one's jump scripts away ("no GPL 4005", "NOT MOVED"). Start one from a git worktree of its own.
- **A jump to a square where someone speaks at once** leaves the talk open, and the next `startat.py` then says "did not step".
  Land a few squares off: in Teaquetzl (62, 20), not (62, 37). A look click on a member of the party opens the USE screen:
  its close button is at (262, 173). Rows under the combat log's panel take no click: L hides it, and a map's last rows need
  clicks as low as y 196. [Draj](logs/2026-12-23-draj-opens.md)
- **A scripted fight that doesn't start** (`fight_on 0` with the foes standing there): the game starts one only if somebody of the party's side
  sees a foe within 24 squares, and a spell cloud blocks sight. Read `state.py` twice first, since a fight can be a second late. A bowl or a lever under a cloud
  answers NO LINE OF SIGHT: put the clock on 3 hours.
  One Dust Cloud (about 6 squares each way) hides an ambush; a second one can't be cast from inside it. [Isles](logs/2026-12-24-playthrough-isles.md)
- **A walk trigger that never fires**: the game runs one box a step, the first of its own list that holds the square, whether or not its `if` is met, and the
  list isn't in the layout's order (`test_ambushes.py` sorts as the game does). Never lay one box over another.
- **A fight can be over in a second** at high levels: read `dice.txt` before you call it no fight, or raise the foes' hit points in memory for the test.
- **A quick load does nothing while a talk is open**, without a word: check a flag after it. The eye doesn't open a heap or body the party stands on.
- **A quick save as a test's starting point**: `qsave.py load`, then the QUICK row, puts the party back in 20 seconds. A roll
  against a score can be forced in memory for a test's other half: the leader's CHA set to 1, say, never saved.
  [Draj](logs/2026-12-23-draj-opens.md)
- **On Dark Sun Recompiled, "the game exited (code 1)" right after "DSCLOG2 loaded"**: the `dsun` is a copy made before
  `build_mod.sh` built the sequel. Use the newest `build/cmake/dsun`. [Fire weapon](logs/2026-12-24-fire-weapon-deaths.md)
- **A save made on a chapter's own map keeps the people of the build that made it.** `whereis.py` prints object numbers: one name twice,
  one of them with a number that `areas/sl-numbers.json` doesn't have, is a leftover, and its old sight trigger prints "BAD GPL EXIT" at
  every step nearby. Take it off the map by script (5Eh, `startat.py --run`), leave and come back.
  [The count](logs/2026-12-23-draj-kalkin.md)
- **A jump says "did not step" while the eye is up**: a look leaves it up, and it holds the game. Put the walk arrow back first
  (`pointer.py walk 60 150`). A click to turn a page lands on the map when no page is up, and on a person it can start a fight.
  [Another order](logs/2026-12-23-draj-story-order.md)
- **A pack with no room, or room for one**: fill it by script, then `dropcell.py MEMBER CELL` frees cells one at a time.
  [Another order](logs/2026-12-23-draj-story-order.md)
- **Does somebody carry what he is drawn with?** Read the figure, the pack, the sheet and the talk side by side from the built files
  (`arealimits.preview` gives the made objects), not from the layout: a person without `gear` keeps the borrowed body's own pack, class mark,
  spells and armour class. In a fight the game works the armour class out again from what is worn, so a number written on the body shows only in
  the Look box. [The count](logs/2026-12-23-draj-kalkin.md)
- **Is a fight harder than before?** One play says little: the same fight cost the same party 30% once and 48% the next time. Copy one quick save
  into two games, one with the old layouts and one with the new, and play it three times in each.
  [The count](logs/2026-12-23-draj-kalkin.md)
- **Is the narration box up on the first visit to a map?** Click it away before looking for anybody: the people are made after it.
  [The count](logs/2026-12-23-draj-kalkin.md)
- **Look at a map on its first visit** (2026-12-26, logs/2026-12-26-varied-idle-movements.md): an object with a height of its own is drawn that
  much higher then, and not on a later visit. For a before and an after, load the save anew for both.
- **An encounter rolls only on entering the map**: a `startat.py` jump inside the same area does not
  run the map's opening script again, so a group that rolled no on the way in stays away, and a
  visit word stays set. Clear the roll's word with `gameflags.py`, then jump to another map and
  back. The walk pointer must be up for a jump: with the eye up the leader "did not step".
- In Wake, test duplicate actors. A move with a negative template ID
  moved both warriors in one command. Use variable 40 from the distance
  check for one individual and 40 after CREATE for the newly made one.
  Check the sheet ID at +0E as well as the record number when changing XP.
  When creating a group, read the party's coordinates again with 09h
  before each relative placement. Consecutive CREATEs can change the
  origin. Verify the object positions and count survivors after combat,
  even if the speech for each one played.
  [The six hires](logs/2026-12-18-round-2.md#two-warriors-of-each-kind)

- **Testing an [area layout](../obsidian-edition/DEVELOPMENT-AREAS.md)**. Start from a save in a different area
  and enter the neighbour first. Loading a save restores the current area's triggers from SAVE 37 (SL)
  or 38 (Ravager), so it misses a newly added doorway. A rectangle's 13-byte record holds the GPLI number
  on disk, the routine offset in memory. Check both. Save inside, reload and walk back through the door.
  When testing [borrowed art](logs/2026-12-17-area-imports.md), walk off the imported
  patch to see the whole surface. Use a nonzero tile number in Ravager and check new
  BMP numbers against RESOURCE as well as the object file, including SL's combat picture.
  For the [borrowed speakers](logs/2026-12-17-area-import-scripts.md), recheck the
  camera after cycling to Look. In either game use the first button for conversation
  and the third on the chest for its contents.
  The [first two maps](logs/2026-12-17-area-editor.md) used (61, 60) in SL and (76, 86) in Ravager,
  then Up to the rectangle three rows north. The sequel's transition picture takes Space.

For a doorway drawn in the editor but invisible in SL, run
`python3 drawlist.py all` and check the visible window and drops in y.
The scan stops at the first row below the view. Append placements to
the layout and keep the game's draw list sorted by y. To walk the
[staged Isles route](logs/2026-12-21-isles-landing.md), use the
temporary paired rectangles in the log in a disposable copy only.
The wade lane stays on row 57 both ways. For the revised landing,
stand at (104,57) on 36 and (19,57) on 16 to compare the banks.
From (63,61) in the hall, walk south to (63,65) and check for
(63,32) on 36. Return across (63,30). Walk north to the bell.
Take the gallery east from (71,51) and turn south at (88,54).
Exit at (88,76) and re-enter from (88,41) on 36. Expect to arrive
on the warehouse floor at (88,73).

**Act 2 room and stall checks**

For the outpost, follow the [glyph instructions](../obsidian-edition/areas/sl/README.md#opening-the-glyph-door-on-24).
Start outside 24. Approach the slave hold at (81,69). From (88,60)
go east to (96,60) and walk south down the steps to (96,65).
Check both closed doors. In a disposable copy open the glyph picture
and clear (96,66). Walk into the pens at (96,70) and back on 24.
The hold should still be shut. Test its opening separately.
Visit the barracks at (35,53), captain's room at (41,61), kitchen
at (49,61), receiving desk at (77,72), strongroom at (69,46) and
sickroom at (102,46).

Check the foot of the stair on 36 from (30,39) and (22,39).
Walk south through the market and look back at the two ends of
the harbour cliffs from (51,70) and (70,70). The light silt at
the shore should block the party. Use the pier at (63,75) to
reach both skimmers. Check the open wade lane at (104,57).

On 36 compare (42,42), (59,42), (63,44), (71,40) and (88,44) at
11:00 and 23:00. In the second copy use the matching `-stall-shut`
references. These are manual picture checks. On 16 follow the houses
from (40,60) through (59,65) to (75,66). Look north from (64,45)
to check the clear approach to the seat.

- **Testing a save under a changed layout** (2026-12-23, [log](logs/2026-12-23-audit-fixes-played.md)): save on the map, put new pieces
  first in the layout, remake `areas/sl-numbers.json` (`python -m dsloader.areanumbers`), start again, load. A person needs a piece
  in `objects` too. A save made on a map the Loader leaves out stops the game as it loads.
- **[Act 1 route](logs/2026-12-20-isles-crossing.md)**. Use
  [a disposable install](../obsidian-edition/DEVELOPMENT-AREAS.md#the-grey-isles)
  and a save from outside area 20. Start west of the ridge at (95,40).
  Walk east to (126,40), through 19 to (126,56), then northeast on 1
  to the arch at (103,21). Follow the bends on 22 to the Old Watcher
  at (91,64). Look at his torso and choose the lips. Read the sign
  at (109,32). Backtrack to (14,96), then west across 1 and 19 to
  20. Walk back across the cut to (95,40). Drag the view past the
  leader if the party reaches the edge of the screen. With saves off
  and PT_NO_EDIT=1, use `clockset.py 54000` and check the panel and
  script words 147–149. Check both directions into the night fight
  in fresh copies. Restore the time before stopping. Remove the maps
  and load a pre-test save to check 20 and Laussa again.
- **[Act 1 guardian and return hunts](logs/2026-12-20-isles-return.md)**.
  Enter 22 from a pre-campaign save with +2 or better weapons.
  Set PT_NO_EDIT=1 KEEP_HP=1. Approach (63,59) from (61,59).
  Check bit 3 of word 152 and one 63 HP Earth Elemental.
  Defeat it. At (93,62) Look at the Watcher at (91,64), choose the
  lips and ask about going back. Walk west through the quiet bend.
  Exit via (14,96). Bit 5 of 152 should set and word 154 clear.
  Return via (103,21) on the Cliff. Check 154 is 1. On a miss,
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
  Use a fresh save. In 19 check word 153 for the entry attempt (1 once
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
- For stationary dialogue tests on a throwaway build, use `gpl.put_jumps`
  from the wandering 6Fh registration to the following instruction.
  Keep the 6Eh talk registration. See the test log for the two addresses.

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

**An ambush the party can run from.** Play the flight too, and come back by day and by night:

- Whoever lives stays where the fight left them, in daylight too, until something takes them away. An `every` encounter with a chance of 0 does.
- A side ally isn't one any more on the next visit: `spawn` them again.
- `killed` hears only a blow. Acid, poison or a cloud kills without it (`gone` sees those), so end a fight with a party that carries acid.
- A caster with a foe next to him stabs. Set him eight squares off with a clear view, and look for his spells in the log.
- A friend's `gear` is only drawn. In a fight they hit with their sheet's `dice 1` and `sides 1`.

**An item behind somebody**: hold Alt (`xdotool keydown --window W alt`), put the eye on its name and click; the name acts as the thing itself. The names
move with the pointer, so read the place again just before the click (`labels.place`). [Log](logs/2026-12-27-names-to-click.md).

**A talk left open swallows every click after it.** Answer Goodbye before the next jump or Look.

**A wide picture on Recompiled in a container**: `SDL_RENDER_DRIVER=software` and a window of 1930x1113 give a picture of 1920x1080. A click is the picture's place
plus 5 across and 28 down, held 0.13 s. Park the pointer at 900, 8 before the shot.
The windows' buttons, and how to see each change in a film: [log](logs/2026-12-28-mixed-party-window.md). Escape on the bare map opens the
game menu, and a crossed-out eye on somebody means a wall between: walk to their room first.
In a fight the figures' `foepos.py` places are the picture's (X - 480) / 3 and (Y - 240) / 3, and with the panel's Detail and + pressed
a roll's whole line shows ([log](logs/2026-12-27-night-natural-attacks.md)). For a night picture of *Wake* attach the Loader's own log
(`python3 -m dsloader dicelog --pid`), not `ravdice.py`, which only reads and leaves the map in daylight.

## Talking

- **No jump with a talk, a message or a menu open**: it fires when that ends. After a load, walk a few squares first. Clicks while
  a map loads can leave the pointer in a corner, and the view scrolls away. [Playthrough](logs/2026-12-24-playthrough-draj.md)
- **A walk trigger runs on the step after the one onto it**: walk on, don't teleport off it. A jump within one map keeps the old
  triggers' records; leave the map and come back. `teleport.py` marks the walk grid ("NO PATH FROM HERE").
- **Draj by jump**: `startat.py` keeps the market's visit bits, so the day's people stand there at night and the knives don't
  come. Leave and come in by a real exit, or set the bits (the makers' `jump.sh`).
- **A talk that calls another script (14h) forgets its locals**: the game clears them all as it loads a
  different script, and again coming back. A menu line shown by a yes/no local is gone after the call. Test an
  added reply by checking the other lines are still offered after it.
  [Stock scenes](logs/2026-12-22-stock-scenes.md)
- **Work a talk by its words**: `talkpick.py "Tell us about the isles." @isles "Goodbye."` picks each reply by its text on
  whatever page it stands, takes the pictures with the pointer off the words, and prints what the talk log says. Five replies
  show at once, and one click on MORE goes to the last five, not a row on. [Six talks](logs/2026-12-24-six-talks-second-play.md)
- **An item of a layout, for a talk that wants it**: object 4600 plus its number in `areas/sl-numbers.json` ("bloom": 73 is 4673; the numbers
  changed on 2026-12-26, so a save or log from before has others), so `giveobj.py 0 4673`. Free a cell first (`dropcell.py`); its list shows what a talk gave or took.
- **A picture of the replies**: a pointer left on one turns it red. `click.py 10 104 none` before `shot.sh`.
- **The eye crossed out on somebody**: point at the body, about 24 above the thing's map position (Semyon in his pen,
  [seen](logs/2026-12-30-semyon-thornwall-reward.md)).
- **Clicks meant for a talk that never opened** land on the party and bring up the USE screen: Escape closes it.
  [The portraits](logs/2026-12-23-portraits-draj-isles.md)
- **A probe talk needs a portrait and a line before its menu** (`54`, `4F`), or the menu's picture stays up after a pick and the
  game looks stopped. [Long talk menus](logs/2026-12-24-long-talk-menus.md)
- **Someone lying down** (Toma, the matriarch's son): look about 7 below his `at`, not above it, from beside him. A jump onto him
  puts a member in front, and the USE screen opens.
- **A second try at a pocket**: one pick is allowed for each person, kept by the first member's name. `foeset.py 0 name=X` gives
  another (put the name back).
- **Isles talk with flags set by hand**: set the flags (`gameflags.py nN=V`) before `startat.py`, since a sight trigger
  talks on arrival and night visits (Kivssan: Night and Met the Druid) roll as the party comes in. The look box's first
  icon shows the stats line first: Continue (20,157), then the talk. [Award lines](logs/2026-12-23-isles-award-lines.md)
- **`click.py` counts in the 320x200 picture**, as `shot.sh` draws it: click a button just where the shot has it, not times 1.2 for the 320x240
  window. Remove an old picture before `shot.sh`: a capture that fails leaves it there. [Seen](logs/2026-12-27-draj-isles-faults.md)
- **A Look box click a pixel off the lips** prints the creature's whole stats line with PRESS CONTINUE
  instead of opening its talk. Click Continue (30,157) and click the lips again, a pixel lower or to the
  left. The dice log can name the speaker of a first line after an older portrait ("[Matriarch]" over
  Dirssa's first line); the picture shows the right face. A staged layout whose map crashes on entry
  ("The game stopped with an error") is found fastest by halving its people: write variants with fewer
  actors (and their object rows) and `startat.py` into each. Copy a variant into `areas/sl/` by its
  absolute path: a helper that changes folder first copies nothing, and the last build stays.
  [The village](logs/2026-12-21-isles-act-2-village.md)
- **A teleport beside someone who speaks on sight opens their line at once**, and the next `click.py` shuts it unseen:
  take the picture before the click. A person speaks on sight once a visit. If the look pointer opens the USE screen,
  Escape, `pointer.py walk 60 150`, and look again. [Draj](logs/2026-12-22-draj-market.md)
- **The Look box is as wide as its longest line**, so its lips move: 177 for a short name, 188 for a long one with a weapon,
  at height 133. `click.py 183 132` hits both. A talk still open swallows the next look: end it first.
  [Draj](logs/2026-12-22-draj-pens-villa-pyramid.md)
- **On Dark Sun Recompiled the pointer stood still and no click landed, as if the game had stopped**: the display's own pointer had run
  into a corner, outside the game's window. `click.py` brings it back onto the window now; by hand, `xdotool mousemove 160 120`.
  Its start scripts want `DSUN` exported. [Draj](logs/2026-12-23-draj-opens.md), [the talks](logs/2026-12-25-talks-recompiled.md)
- **After Recompiled is built again, read its symbols again** (`nm build/cmake/dsun`): a tool that finds the wide view by an old build's addresses
  clicks far off the window, and the party looks stuck. [Wake's long fights](logs/2026-12-28-wake-long-fights.md)
- **Wake's long fights, for a party's new spells** ([log](logs/2026-12-28-wake-long-fights.md)): the flayers' kitchen in the Underdark (area 0x3A, about
  (58, 88)) with the foes at 110 HP in a copy of a save lasts 20 rounds, and the silt giants (0x41, about (40, 40)) are open sky for a night fight. In Wake
  Raise Dead is a druid's or a Healer's, not an earth cleric's. Saves of 11 to 20 December have shorter sheets: don't write a party into them.
- **A whole talk, in every state it can be in** ([the talks](logs/2026-12-25-talks-recompiled.md)): list the flags its entries ask about.
  For each set of them, jump to a far area, set and clear the flags, give the items, set the hour, and jump back beside the person.
  The jump away matters, because the people of a map are rolled on arrival. Then compare each line in `dice.txt` with the layout.
  Who is there depends on the hour and the story: read the actor's `group` and `if` first. In the pens (area 41) land on square
  (57, 45). Run no more than three games on four cores: with four, the looks came too late and people seemed to be missing.
- **Who is he in the talk log?** Pehtucl is "Templar" at (136, 1416) in the stock pens, and fact 218 (he is dead) is set only
  as the party leaves by the grate. [Draj](logs/2026-12-23-draj-opens.md)
- **A pick that must succeed or fail**: `pickdice.py` in place of the dice log, its rolls in $WORK/pick.txt (`100 1 20 0`: slips away;
  `100 100 20 0`: caught, not believed; `100 100 1 0`: talked away, [slipping away](logs/2026-12-27-slip-away.md)). The Trustee's pick
  is the game's own roll: make Cilla the leader (key 4), then write -100 over her race's pick pockets byte (the log). For a fight after it, look for
  the other side's names in the log's "Round 1" line, not only for the line itself.
  [The count](logs/2026-12-23-draj-kalkin.md)
- **`click.py` counts in the game's 200 rows, a 320x240 grab in 240**: divide a height read off the grab by 1.2, or a
  click on the lips lands under the Look box and only shuts it. [Toma's bed](logs/2026-12-22-toma-bed.md)
- **A level gained in a talk** opens the spell or psionic pick windows over it: pick an icon,
  EXIT (and EXIT on "You have more"), then the talk goes on. **A talk's gift goes to the character who
  talks**: with a full pack it is refused ("You can't carry any more!"); press 1-4 on the map to make
  another member the leader and talk again (or free a cell in memory: `dropcell.py`). A person of a map of ours can be
  killed with the attack pointer: click the figure, `fightout.sh`, and its `killed` actions run
  ([Hadra's talk](logs/2026-12-23-hadra-talk-shape.md)). A scenery Use that gives an item (the maze's binder) is refused the same way, and its
  word stays clear, so make room and use it again. **A level gained in a fight** opens the same pick
  windows and stops `fightout.sh` until they are closed ([Acts 3 and 4](logs/2026-12-22-isles-acts-3-4-new-maps.md)). [Night faces](logs/2026-12-21-isles-night-faces.md)
- For a nested talk, enter through the outer script and use the last goodbye. A probe
  straight to Tristram's inner menu skipped the caller that handles her return.
  On long menus the number keys pick the visible row after scrolling.
  [Tristram and the pens](logs/2026-12-18-cut-content.md)
- When testing a reply that ends with 15h, use a local 13h call inside
  the target script. Calling that reply directly from a different script
  can skip its return or leave the dialogue open. Record the entry and
  the simulated conditions alongside any pictures from a proxy talk.
  Check how far the last arrow actually scrolls. In Cragg's history
  menu the dice log listed twelve choices, including one twice. Only
  the first ten were accessible until I used up two entries.
  [The palace psurlon and Cragg](logs/2026-12-18-round-2.md)

- **Talk menus** (WHAT DO YOU SAY?): click the line, or press a number key: 1-5 choose the line at
  once, as the manual says (`xdotool key --window $W 2` chose Kurzak's second line, 5 his Goodbye).
  **A menu shows ten replies at most**; the eleventh on can't be reached ([log](logs/2026-12-22-kurzak-weapons.md), with
  where to click Kurzak from `pens-kurzak-door`; no line of sight: [from 1560, 472](logs/2026-12-24-kurzak-stone-pick.md#learned)). **6 does nothing**: Kurzak's Goodbye, his sixth line, takes the down arrow at 311,187 and then a
  click on it at 30,189. The game's talk key table, DSUN.EXE 7DDB0h: 1-5, Y, N, Up, PgUp, Down,
  PgDn (Wake's, 88D28h, the same). **Escape does nothing in a talk**, in either game and in our own boxes with Continue
  too (#1671): press 1. The Loader takes none of these keys ([an earlier note said they did
  nothing](HISTORY.md#message-boxes-and-yesno-questions)). The list scrolls: its down arrow is at
  (311, 187), and the last visible line is about y 189. Five replies show at once; a click on the arrow moves five rows, or to the last five. The dice log lists every choice with a
  number, which helps find the one wanted; but once the menu is scrolled (its down arrow, about 313,190) a
  number key counts the lines on screen, not the dice log's numbers (5 picked Goodbye, 2026-12-15).
- **Where somebody on rounds is going**: 19 bytes an object at (load + 3972h):8A6h: the goal's square x and y, then the order (15 a walk);
  the way is 28 bytes an object at :366h, the direction at +11h (FFh none). [The Trustee's](logs/2026-12-31-trustee-rounds.md).
- **Talking to someone who walks** (the Trustee): wait where his rounds pass (his thing from
  `gd.combatants()`, his place at DS:669Dh + 32n), and when he is on screen and near, `pointer.py
  look`: the eye pauses the game, so he stops. A slow press on his figure (about 12 pixels above
  his feet; a red eye means bare floor) opens the Look box; its first button (left, about 188,158
  when the box is low; 148,166 for the Warren Chief's, low in the middle) talks. Someone who doesn't
  walk to the party may answer the walk arrow with NO PATH FROM HERE even from beside them: Talk in
  the Look box works (logs/2026-11-29-recompiled-sewers.md). Escape doesn't close a creature's Look box: its fourth button (the
  plain rectangle at its bottom right, about 245,115 for a box at 171-263, 49-124) does, and the
  mod's whole description of a monster then comes in the dialogue window (Continue, 24,157). A YES/NO question first: Y or N.
  The window comes only when the description is more than the box's one sentence (a plain Guard has none; magic
  resistance goes in the first sentence): for a test, `foeset.py N race=9` makes a foe's sheet undead (two more
  sentences; memory only, never save after) (logs/2026-11-29-helper-memory-pass.md).
- **A red eye on someone** can be NO LINE OF SIGHT (the dice log says which), not bare floor: the arena's
  tied-up prisoner seen across the bone fence from the gate side. Walk round first; from `arena-celgor-user` a
  walk click there starts the first bout. His Look box's talk button: the box's left + 12, his figure's y + 24
  (logs/2026-12-06-arena-prisoner-name.md). Script tests that loop on menu lines: pass `xdotool key` a digit
  only, never text parsed from the dice log (letters are the game's keys: U opens USE).
- **The arena's other bound prisoner**, who dies and has the ring (object 1202, no creature, so `whereis.py` hasn't him):
  map (347, 579), under the vulture. From `arena-celgor-user`, `arenawaves.sh` first (seven waves), then the leader to
  (300, 600) with `teleport.py`. **After a teleport the eye is crossed out on everything until the party has walked a
  step.** A look at him starts his talk at once (no Look box); the body lies where the post's rope was, and a look at
  it finds the ring. The game's clock stood still through the talk, the search and the vulture's line, all at 938
  seconds (logs/2026-12-27-journal-speakers.md): lines can't be told apart by the clock.
- **A Journal of your own making, to see one page**: lines of `journal.jsonl` with ids from 1 up, then
  `gameflags.py n198=ID n199=0` (the last line's id) with the dice log stopped, the dice log again, and never a save.
  In either game: `echo "head ID" > $WORK/page` with `pagedice.py`, then `echo journal`.
- **The Trustee's pocket** (his talk's "(PICK THE TRUSTEE'S POCKETS)"): offered only if the one
  talking is a thief, within 4 squares of him as the talk opens, and the key isn't stolen (flag 55;
  script 146 at 884h-8ABh): a talk opened from the Look box across a room has no such line. "You
  find a key!", then Goodbye hands it over (GIVE at 0ABh, to the one talking; at his feet if that
  fails) with 250 XP. The key's icon (picture 2161, 12 x 5) is a faint grey key on the grey cell,
  near invisible at the game's size: hover the cell for "SLAVEPEN KEY" (logs/2026-11-08-trustee-key.md).
  The game's own talk gave the key only on Goodbye: "How can I get to Dinos?" and Yes in the same talk
  left it with him (fixed, `pensasks.key_kept`: the key and XP before he sets off). To catch him fast
  for a test: `pointer.py look` (he stops), `whereis.py Trustee`, `teleport.py X+20 Y X-160 Y-110`,
  then his figure at (160, 98) and the Look box's talk button at (182, 130); the party isn't drawn
  until it walks, but the talk's 4-square test reads the written place and offers the pick. His menu
  scrolls: Down three times, and the pick line is 4, Goodbye 5 (logs/2026-12-19-trustee-key-dinos.md).
- **Picking a pocket:** U, the thief's portrait (Cilla 108,108), the purse under the spell counts
  (157,145, a slow press: the USE screen closes), then the talk pointer on the person. The result
  is a narration box with a Continue line (click it, 30,157). From `pens-after-scar`
  (logs/2026-11-07-release-check.md): walkto (1816,408), (1704,408), (1592,440), `viewto.py 1592
  470`, and Kurzak stands just south of the party (thing 47 at 1592,504; his figure at 190,118).
  Every failure not slipped away from (2026-12-27) or talked away (fast-talking, 2026-12-25) starts a fight (since 2026-12-23): press 1 for the window's Continue, then click once more if a layout's
  `caught` or `attacked` line shows. The Trustee's own pick is in his talk; his line waits for a click, then the fight begins.
  A person out of the line of sight can't be picked. **A script's 35h behind an open talk menu never starts its fight**:
  show the last words and wait for a click first (`_Script.page`). `pocket.sh X Y NAME`: one pocket
  try by the thief at USE-screen portrait X,Y on NAME; its result window wants the key 1. Press the
  person's body, not the legs (a red ring: nothing there), and not at y about 157: the release then
  lands on the result window's Continue and answers it unseen. The pick pointer stops the map, so a
  check for anything drawn over it wants the pointer moved off and a grab (`pp_armed` reads 2 until
  the pointer's first drawing, then 1: logs/2026-12-01-pick-pointer-trace.md). While a pick is ready the pointer over someone is a purse in a box (ICON 6011, the sequel's 19123); the red ring over nobody ([log](logs/2026-12-01-purse-pointer.md)).
  `pens-after-scar`'s party has Cilla's USE portrait bottom right, game 115,112 (`pocket.sh 115 112 Kurzak`);
  108,108 there picks nobody. `gameclock.py` moving the clock forward fires Kurzak's call (time passing): for
  night in the pens set an earlier hour of the same day (`gameclock.py 5` from the save's 08:57), then 9 for day
  (logs/2026-12-16-pickpocket-lights.md). A torch or lantern is lifted by day only.
- **A talk menu's paging** (logs/2026-11-29-enhanced-bug-fixes.md): DS:1F0Bh is how far the menu is paged
  down (the sequel's 044Ch; its menu's first line 6321h). Kurzak's talk paged down once reads 1; with the
  Loader's `menu_page` a new talk opens at 0 (the game alone kept the old page).
- Kalzith's talk and shop, and another speaker's talk put on him for a test: [Kalzith](ROUTE.md#kalzith).
- [Probing the gladiator exchange](logs/2026-12-18-script-slips.md). Put the temporary Kalzith
  dispatch into the copy with `PT_AFTER_PREPARE` before the load. Start a fresh load for each jump.
  In the pens the mouth on Kalzith's Look box was at (165,86) or (182,117) depending on the camera.
  Use the third button to open a money box. A press on each stack collects 100. Read XP only after
  completing each level-up choice. The party's bonuses and class shares apply to scripted awards.
  For a test's level up, write the XP and spells before the dice log starts (it takes a raise it sees for an award), and don't
  click the map to focus the window: the party walks off. Read the pages: [the log](logs/2026-12-28-no-blank-spell-pages.md).
- **A script's part run from a talk, with no walk there** (2026-11-30, logs/2026-11-30-read-languages-writing.md):
  `kalprobe.py HEX` (SL, the pens' defiler's talk from `selling-junk-celgor`) and `ravprobe.py HEX` (the sequel, Reyhan's)
  put script commands in the talk; a call, `14h` with the place and the script (`gpl.encode_op((0x14, [('n',
  PLACE), ('n', SCRIPT)]))`), runs a region's USE or look part as the one talking (the leader: the sequel's
  number keys 1-4 pick it). SL reads the talk afresh each time; **the sequel keeps a talk once run**, so a
  second `ravprobe.py` needs a reload. A region's USE parts: MAS N's 6Dh commands (place, script, object).

## The creation screen

- **The main menu**: it comes about 30 s after the two title clicks (a CREATE CHARACTERS click
  before it does nothing: shoot, then click). If `click.py` reads the pointer stuck at (160,100) and
  clicks do nothing, the mouse isn't captured yet: `xdotool windowfocus W`, then `xdotool mousemove
  --window W 160 30 click 1`, and it follows.
- **The creation screen** (logs/2026-11-08-creation-least.md): the main menu's CREATE CHARACTERS
  (165,92) opens VIEW CHARACTER (its bottom icons: view character, inventory, cast, effects at x 52,
  76, 100, 122, y 171; RETURN TO GAME 266,172 goes back to the menu); right-click an empty slot
  (64,52) for NEW / ADD / CANCEL, and NEW (110,57) opens the creation screen with a human man and **nothing chosen** (no class, discipline,
  sphere or kit marked, both games: logs/2026-12-06-creation-nothing-selected.md): click a class
  (fighter 250,29), VIEW PSIONICS and a discipline, and for a priest a sphere, or DONE does nothing. NO KIT is
  unmarked until clicked; `kitbegin.sh` and `kitsweep.py`/`ravkitsweep.py` make those picks.
  A score's **small square** (x 6; STR y 140, DEX 146, CON 154, INT 161, WIS 167, CHA 174) takes
  the clicks, not the number: right-click lowers by 1, left-click raises, kept between the least
  and the most, going round past either (with the as-rolled rule a round trip upward is cut to
  what's spare). `leasts.sh` reads each score's least (`creationscores.py`). EXIT (278,160) leaves
  without keeping the character. The screen's memory (its sheet, the least and most, the stand-in
  sheet): [the creation screen in memory](RESEARCH-MEMORY.md#creation-and-levels).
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
- **The race**: the big portrait (40,60) steps through the portraits, and with them the race and
  sex: read the sheet's +18h after each click (two clicks a race: 1 human, 2 dwarf, 3 elf, 4
  half-elf ... 7 mul). The race text and the small figure at the top don't change it (the figure
  rolls a new character).
- **The full-length picture** (top left) is the inventory's painting for the classes picked
  (logs/2026-11-27-creation-inventory-pictures.md): DSCLOG's CREATION_PORTRAIT gives the game the
  inventory's key when it draws it (a race or portrait click, the screen opening), and FIG_DRAWS draws it
  again after a class click; with no class picked it is the game's own. Wake of the Ravager: [its pictures](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures). Crop a shot at `110x120+0+0`. A portrait click leaves the class empty in both games.
  The thri-kreen's no-class key is its one painting, not the stock standing figure, in both games
  (logs/2026-11-29-thri-kreen-portrait.md): from NEW's human man, 13 portrait clicks reach the female
  thri-kreen (the last figure), with no class picked.
  The clicks go round all 14 figures and wrap (human man 0, woman 1, dwarf 2-3, elf 4-5, half-elf 6-7,
  half-giant 8-9, halfling 10-11, mul 12, thri-kreen 13): (target - current) mod 14 clicks, in both games
  (logs/2026-12-12-nonhuman-painting-repairs.md, the sequel reached with `ravcreation.sh 0`).
  **By script, either game** (logs/2026-12-13-hair-repaint-options.md): `python3 paintshots.py sl OUT --menu 4:0,3,1-6 11:8` from
  Shattered Lands' main menu, `python3 paintshots.py rav OUT 4:0,3,1-6 11:8` on the sequel's open screen: a 320x200
  picture of each figure and build (0: no class picked), the sheet's race and classes read back, exit 1 if
  a build did not take. To compare two states of the art, `paintshots.py diff A.png B.png` counts the
  painting's differing pixels and gives their box: the rest of the screen differs between any two runs
  (the rolled scores, the name).
- **The figure at the top** wears the class's outfit (logs/2026-11-27-creation-figure-outfits.md); Wake of the Ravager's: [its pictures](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures). To see the figure, crop a shot at `60x45+130+12` and scale it 400%; it changes at each class, race or
  portrait click. Read the game's blob of the screen's figures with `creationfigure.Figures(gd)`
  ([RESEARCH-MEMORY.md](RESEARCH-MEMORY.md#creation-and-levels)).
- **Wake of the Ravager's creation screen** (rules, kits, STORE, first picks): [its recipes](RESEARCH-RAVAGER.md#its-creation-screen).
- **EDIT then a portrait click** must not quit either game ([the fault and its steps](HISTORY.md#from-the-guide-the-creation-screen));
  `start.sh`'s dice log gives SL the kits.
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
- **DONE for a new fighter** (logs/2026-11-29-one-pick-window.md; the order in both games:
  a preserver's CHOOSE A SPELL, then PICK A PSIONIC POWER, then the weapon window): PICK A PSIONIC POWER
  first, its icons in a row at y 62 from x 123, the row closing up after each pick, so click 123,62 again
  for each of the picks (four for a 3rd-level human fighter); then PICK A WEAPON SPECIALTY (four rows of
  six icons, the Ravager kinds among them); a click on an icon (the gythka at 210,66) takes it
  ("SPECIALIZE IN GYTHKA" below, the dice log's gear lines); after the last, VIEW CHARACTER with the new
  member. Each window goes once closed, the creation screen put back under the next (SCR_KEEP: a shot
  between windows shows the creation screen whole, no rollers or frame of the last one left).
- **A name**: click the name (40,128), press **Delete** 16 times (BackSpace does nothing; typing
  goes in front of the old name), type it, Return.
- **CHOOSE A SPELL at creation** (a preserver, after DONE): the icons are 6 a row, filled row by row
  (the Loader's `dsloader/spellgrid.py`), 19 apart from (113,71), rows 20 apart: the Nth spell from 0
  at x 113 + 19 x (N mod 6), y 71 + 20 x (N div 6). They are in spell-number order (Armor, Burning
  Hands, Charm Person, Chill Touch, Color Spray...; Shield and Shocking Grasp the 10th and 11th:
  Shocking Grasp alone first at (189,91)), and the list closes up after each pick. Pick one at a
  time and read `known.py M` after each: the number of picks goes by INT (a half-elf
  fighter/preserver 2/2: four at INT 16-17, two at INT 15), and a click past the last pick lands in
  the psionic powers' window. LEVEL 1 turns LEVEL 2 for a 3rd-level preserver's 2nd-level picks.
- **The weapon window** (after CHOOSE A SPELL and the psionic powers, at DONE; PICK A WEAPON SPECIALTY, OF EXPERTISE for
  a ranger, Battle Mage, Crusader or Mind Warrior, OF CHOICE for a Swashbuckler, its slots WEAPON OF
  CHOICE under the pointer, at a level up too). The first tile is centred at (75,32).
  Count only available choices in weapon order, six per row, 34 pixels apart both ways.
  After each pick the remaining tiles close up like CHOOSE A SPELL. A Battle Dancer has
  long sword and bow at (75,32) and (109,32), a Spellarcher just bow at (75,32).
  The last pick closes the window. The dice log gives the starting weapon.
  For the [art comparison](logs/2026-12-13-weapon-art.md), a male elf fighter with Air cleric, NO KIT and P-Kinesis had eight choices. Hover (178,33) to show BOW while leaving the crossed swords visible.
  In [Wake of the Ravager](logs/2026-12-13-ravager-weapon-art.md), use a human gladiator with NO KIT to test multiple picks. Click (75,32) once and leave the pointer there. LONG SWORD changes to CLUB and the pick count falls from three to two. Check with ravspecs.py 0.
- **The species enemy window** (logs/2026-12-28-species-enemies.md): a ranger's, between the psionic powers and the weapon window, at
  ranger level 2 after DUAL, and on the map about a second after a load for a ranger with no choice, once a load. Its pictures stand 40
  pixels apart and 34 down from the window's corner at (72, 26), four to a row. The choice is bits 22-26 of the dword at +4 of the sheet,
  and an empty place in the party reads the first member's sheet. For a level by an award in `ravager-roost`, talk to Reyhan (in teal, at
  (150, 128) on the picture); a dead member gets none of it. On the wide creation board at 1920x1080: ranger (1060, 386), EARTH (1000, 598), KITS (940, 694),
  VIEW PSIONICS (960, 694), the first discipline (1000, 597), DONE (1110, 870). DONE needs a sphere and a discipline.
- **Psionic powers at creation** (logs/2026-11-11-psionic-picks.md): before the weapon window PICK A
  PSIONIC POWER opens: icons from (123,62), 17 apart, five to a row (the list closes up after each
  pick: clicking (123,62) again takes the next); the discipline button (117,140); the count beside
  it; EXIT (202,140), then EXIT at YOU HAVE MORE (140,91). The last pick closes it. Each member's
  known powers: `python3 powers.py`. **P-METAB's 14 powers** are powers 6-19 in order (Animal
  Affinity first): Cell Adjustment the 8th, second row third (157,79).
- **DROP, ADD and the roster**: on VIEW CHARACTER a right-click on a slot opens its menu just right
  of it, at the slot + (46,5) and + (46,14) (the second slot's, 120,52: NEW/EDIT 165,57, ADD/DROP
  165,66; the fourth's, 120,110: 166,117 and 166,125); DROP asks YES (the first row); the last
  member can't be dropped ("LAST ONE: CAN'T DROP", OKAY). ADD (112,66 from the first slot) lists
  the roster (rows y 45 + 11n, x under 130, scroll with the arrows at 104,163 and 123,163; the game's five first, Garn,
  Aticus, Seneca, Deestan, Shandra, then the made ones, not always newest last: read the shot), a
  name (its card beside the list), then ADD (70,165); EXIT (155,163); DELETE (250,163) asks first.
  The same places in the sequel, its creation menu's VIEW CHARACTER 160,92 (logs/2026-12-25-add-list-card.md). A dropped character's record stays in memory
  (`sheetinfo.py` still lists it).
- **The Loader's gear and the roster** (logs/2026-11-15-kit-rebalance-checks.md part 7,
  logs/2026-11-16-roster-gear.md): the roster keeps the character as the game wrote it at DONE, and
  DSCLOG holds that write (GEAR_HOLD) for the Loader's creation gear, so a character ADDed in a later
  session has it. To check: start `timeout 115 python3
  gearpoll.py > $WORK/gearpoll.log &` just before DONE; the dice log's "starts with ..." lines must
  come before `charsave_written=True` (the roster write, after the psionic powers). To see the
  roster's copy: restart (start.sh, title, CREATE CHARACTERS), ADD it, then list its items with
  `gd.party_items()` (live.py). A check with a rule off: only the switches the Options tab keeps
  (`game.RULE_SETTINGS`: `helm_ac`, `best_hit_die`, `half_giant_hands`, `kits`, `new_spells`, `travel_time`) can be
  set off in `obsidian-edition/settings.json` before `start.sh`, which keeps the other keys; take
  it out again after. **The rest are always on** (`game.ALWAYS_ON`: weapon
  specialization, `held_hit`, `spell_to_hit`, shadows ...): the Loader drops their keys as it reads
  the file, and DSCLOG doesn't read their bits: clearing one in `rules`/`rules_hi` (`setmem.py
  ruleshi=-N`) changes nothing. To see the game's own way, run origin's build from before
  2026-11-19 ([comparing two builds](#builds-the-loader-and-the-tests); [why that
  date](HISTORY.md#from-the-guide-the-creation-screen)).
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
- **A party made on the creation screen into a fight**: Escape on VIEW CHARACTER goes back to the
  main menu (the made characters stay), and **S** there is START GAME; then topartyfight.sh's steps
  from the message boxes on (typed, not cut from it: its first clicks are for the title, and
  (160,120) on the main menu is near EXIT TO DOS). Four fresh 2nd-level characters lose the arena's
  first wave to Tab + Return: check a USE screen at the gate, and take a shot from `tofight.sh`
  instead (logs/2026-11-16-spellarcher-fine-bow.md).

## Inventory, looting, selling and shops

- **Any words in the inventory's message bar**: write them over the quiver slot's name in memory
  ([how](logs/2026-12-30-dark-rest-and-long-messages.md#learned)), to see how a long message fits.

- **Wake of the Ravager's inventory**: [its recipes](RESEARCH-RAVAGER-RECORDS.md#its-inventory-items-and-shops); its outfits: [its pictures](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures).
- **The party column's small figures** (logs/2026-11-27-small-party-figures.md): each is frame 0 of the member's walking picture in the Loader's SEGOBJEX (DSCLOG's `SMALL_FIGURE`; the member's picture in the header's `SMALL_PICS`, +1893), so with the Loader attached it is their map figure, outfit and gear; with it detached (0 there) the game's stock figure from start-up. To see a class change, close the inventory and open it again (Escape, I) after the Loader's pass (about 2 s).
- **The inventory writes nothing it shouldn't** (logs/2026-12-05-lantern-site-clash.md): `nullguard.py` before and after
  I (`nullguard.py rav.pid` in the sequel) shows the game's null-pointer guard, DS:0000-0005, whole (`00 00 00 00 42
  6f`). A write there ends the game with "Null pointer assignment" as it quits (on Recompiled it can lose the stack and
  close at once, code 65), and the dice log says "The game restarted; attaching again." the moment it happens (it
  checks the copyright there). A Loader patch's change can be left out of a test start with a scratch filter on
  `gamepatch.PATCHES` (by name) to find which one does it: halving the light patches took four starts.
- **An item held on the pointer** stays there through a save and a load, and the Look box's Talk does nothing with one held:
  I, a pack cell, Escape first. [Map numbers to 98](logs/2026-12-23-map-numbers-to-98.md)
- **Testing a gift** (a script's "give"): use a save with room in the packs. `selling-junk-celgor`'s are full, so the
  talk ends in "You can't carry any more!" and nobody has it. `pens-after-arena` has room.
- **A chest that can be lifted**: in its Look box the middle sign takes the chest onto the pointer, the right one opens
  it. [Items in the editor](logs/2026-12-23-items-in-the-editor.md)
- **Using an item that has a use** (a Seedpod, a scroll): its box (a right-click, below) has an icon at the top right; a click on it uses
  the item ([the seed's question](logs/2026-12-27-seed-question.md)).
  In Shattered Lands the icon is the item's word at +02h, what it does the byte at +0Fh: read both
  ([the guava](logs/2026-12-30-guava-icon.md)).
- **An item's box on the inventory screen**: a right-click on the item opens it (lower for a lower
  backpack cell), a left-click on the box closes it. Escape closes the whole inventory, and
  right-clicks after that cycle the map's pointer (`pointer.py walk` puts the arrow back). Click
  with `click.py X Y right` at game pixels (the backpack's first column x 195, y 27, 45, 63, 81
  opened the four boxes; 250,33 closes one): an `xdotool click --window` never reaches the game,
  whose pointer DOSBox holds (logs/2026-11-25-obsidian-lotulis-bone-great-sword.md).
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
- **Which hand holds what** without opening the screen (logs/2026-11-29-gerakis-gythka-hand.md):
  `itemlists.py` prints each member's lists as (item, slot, type); slot 3 is the right hand (the weapon hand,
  where the inventory's DAM line shows the 1.5x of a gladiator's attacks), 10 the left, 2 the missile. In the
  sequel `ravitems.py N` (the new game's Gerakis is combatant 3). For a docs picture use `shot.sh` (the
  game's own 320x200): a 320x240 window grab squeezed back to 200 rows garbles the panel's text.
- **The inventory screen's places** (from hovering: the name shows in the bar at the bottom; the
  ones used): ammo (66,26), missile (66,48), arm (66,70), right hand (66,92); chest (173,70), left
  hand (173,92), legs (173,128); **the feet** (174,147) (logs/2026-11-09-silent-labels.md; a
  right-click there opens the boots' box); the backpack fills down its first column first:
  (195,26), (195,44), (195,62), (195,80)... (rows 18 apart; 48 and 70 are between cells), then
  (213,26)... Click an item to pick it up, click a place to put it; armour can't be put on in a
  fight ("CANNOT USE THIS ITEM"); a wrong place says "ILLEGAL PLACEMENT" and keeps it on the
  pointer. An item left on the pointer isn't in a shot (it was dropped by the next click on DROP,
  213,134). **To give an item to another member**: click it, click the other's portrait (22,160 for
  the fourth), click the place. The screen can draw the backpack one change behind: close the
  inventory and open it again (Escape, I) before believing a cell is empty.
- **Wake of the Ravager's weapon icons** (`sequelicons.py`) are put in the Loader's copy only when
  it finds the sequel (`$WORK/rav`, from `setup_ravager.sh`); without it the game shows the
  Loader's own drawings. Check which a play has before judging an icon
  (logs/2026-11-25-sequel-weapon-icons.md).
- **AC in the inventory**: the AC line is the game's own, worked out afresh from what is worn, but
  drawn one change behind: switch to another member's portrait and back (20,62 then 20,20) before
  reading it. It follows a gladiator level raised in memory (`sheetedit.py`); the THAC0 line
  doesn't. Gerakis's armour: chest (173,70), arm (66,70), legs (173,128).
  **A ring of protection hides a magic armour's plus**: with a Ring of Protection worn, magic armour
  turns the ring's AC off (the mod's AD&D rule), so a +1 piece shows only its own AC better than the
  plain one (Inixhide looked like 1 AC, 2026-12-06): take rings off before measuring armour. A quick
  check without the story: `itemplus.py ITEM 1` on a worn piece, the ring from `ring.give_ring(gd)`
  worn on the left hand (backpack 195,27 then 65,110) (logs/2026-12-06-inixhide-ring-ac.md).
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
- **Reading a scroll**: right-click it in the backpack to open its item box, which shows the price,
  "Scroll" and the spell's icon. The box opens beside the item's row (row 26: icon at 288,20; row
  44: 289,33; rows 62 and 70: 289,47; row 80: 290,65), so take a shot and read where the icon is.
  Then point at the icon (`click.py X Y none`), wait, and press slowly (`xdotool mousedown 1`, 0.15
  s, `mouseup 1`): click.py's quick click there was lost about half the time. The result is on the
  line under the paper doll and in the dice log ("X reads the scroll of Y: ..."). The dice log
  doesn't repeat a `Message:` line the same as the last one, so look for the "reads the scroll"
  line.
  Take no screenshot between pointing at the box's icon and pressing: the click is lost (2026-12-22). In Wake a book of the
  mod's (the tome, the manual) has a name and works only with `ravdice.py` running, in a fight, on its reader's turn.
- **An item box's layout** (logs/2026-11-29-item-box-dice.md): text at x 13 of the box's window, rows from 28
  (a picture of 16 or less) or the picture's height + 12, 7 apart; the font 6 pixels a character. The fourth row
  (y 49) shares INFO's row, and only ten characters fit before the button (x 73). To look at a particular item's
  box: `giveobj.py MEMBER RDFF[:PLUS]` (Shattered Lands, the Loader's SEGOBJEX copy's item record into the pack)
  or `ravsetitem.py ITEM OBJ[:PLUS]` (the sequel: an item made another object's, from OBJEX2.GFF); a tall picture
  for a test is the item's +0Ch written in memory (never saved).
- **The item box's INFO** (logs/2026-11-18-spell-arrows-info.md): its one button, at the box's
  bottom right (a pack's first cell: about 291,57, or 289,54 for a box with a price line; the right
  hand's: 160,115; zoom the box to find it), toggles the box to the game's "USEABLE BY:" list (the
  party members the can-use routine, DSCLOG's `PROBE_CAN_USE` with it, allows; else NO ONE); a
  second click, or one outside the button, shuts the box. A click just after the box opens can be
  lost: point (`click.py X Y none`), wait a second, then click. **A Spellarcher for a test in
  memory**: the sheet's race half-elf (+18h 4), classes fighter and preserver (+21h 9, 11), the kit
  byte 1, **and the class mask (+12h) with the fighter's bit (20h)**: the game tests that mask
  before DSCLOG's kit checks, and a preserver's alone (80h) bars arrows. A spell arrows' stack put in
  a non-Spellarcher's pack goes to the Spellarcher as the inventory shuts (`return_strays`); with
  no Spellarcher, or no room in its pack, ones it has readied go back in its own pack. **SPLIT** (205,147): press it with
  nothing on the pointer, then click a stack: a stack comes onto the pointer
  (logs/2026-11-18-spell-arrows-info.md).
- **Items changed in memory** (an item turned into another, a held item rewritten, an item's icon,
  a figure's glow and outfit): `itemedit.py`, `setitem.py`, `sprites.worn` and the item records'
  fields, in [items in memory](RESEARCH-MEMORY.md#items-in-memory). An RDFF item staged in a live slot
  keeps the slot's own next and contents links (an empty contents link is 9999; 0 points to list 0); in
  the sequel, check the name on the inventory screen before picking the member's item.
- **An item lying on the map, and using one on a thing** (logs/2026-11-29-recompiled-sewers.md,
  the bone crank): a look click on the item puts it on the pointer (DS:11B8h 3; it leaves the map),
  and I with a click on a pack cell keeps it. **Never change the pointer's mode in memory with an
  item on it** (`pointer.py walk` from 3 lost the crank: on no map, in no pack). To use it on a
  thing (a key item on a wheel or a door): DROP it (213,134) at the leader's feet beside the thing,
  look-click it again (3), then click the thing's box (in mode 3 the finder tests boxes only, no
  pixels). A wrong use gives no message at all; one too far says "X cannot reach the ...". The item
  taken from the pack and carried back to the map (the inventory's button 300,188) did nothing on
  the wheel, and the thing's own look box Use runs its plain script. The script that answers a use
  is in the region's MAS script: op 112 (item, object, address, GPL script); `dsloader.gpl` decodes
  it. The party's figures cover small things: walk aside before a click; **`underpointer.py X Y`**
  lists what a click there would find, the first line the one it gets.
- **Square triggers** (MAS op 106: column, row, width, height, address, script): a talk that starts
  when the leader steps on a square (the Tari guard's gate, 936,984) wants the leader **on** it:
  `route.py` may stop a square short, `walkto.py X Y` lands on it.
- **Looting a body** (the user): the **look pointer** on the body's picture; the plain eye (not the
  red one) shows when it is over it. A body's map position isn't where its picture is drawn when
  others lie on it: move the pointer over the picture, beside the party (a body far off opened
  nothing). A slow press opens its window (logs/2026-11-11-looting.md); `dsword.py 5E6` reads its
  map thing (9999 shut). A window of cells opens: a click on an item puts it on the pointer (the
  cells light yellow), a click on a party member's figure gives it to that member. **T** /
  **Shift+T** (`xdotool key shift+t`) with it open take everything / all but plain weapons; Escape
  shuts it. **Bodies under the party's figures can't be clicked** (a look click there opens the
  member's Effects screen): walk the party aside first. `bodyitems.py` lists what each dead body
  on the map holds (name, type, plus, power, value). `xdotool key --window W Caps_Lock` sets the
  BIOS's Caps Lock flag (0:0417h 40h) for a test (logs/2026-11-11-caps-lock-loot.md). **T shuts the
  window itself**: no Escape after it (with nothing open that opens the game menu) (logs/2026-11-18-audit-fixes-1.md).
- **Bulk loot to full packs** (logs/2026-11-20-open-prs-checks.md): from `fountain-user` after
  `fightout.sh`, the five guard bodies by the fountain (`bodyitems.py`'s screen places, a slow press
  with the eye at the place +2 in y) fill all four packs (12 cells each, `pickpocket.BACKPACK`):
  the third body ends with `No room in the backpacks for: ...`, the rest `The party's backpacks are
  full: nothing taken.` `carried.py NAME` shows each pack. A guard's purse-like thing (type 60,
  name number 9999) is named `item 9999` in the loot lines.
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
- **The buyback with and without the Loader** (logs/2026-11-18-audit-fixes-1.md): an item on the
  pointer is DS:179Eh's thing 523 (`ring.Items(gd).things + 523 * 3`); a magic item sold with the
  Loader goes to Kalzith's pack (DSCLOG's queue at the header's +308/+310, its items at +1868,
  0FFFFh once the Loader has seen to it), bought back it comes onto the pointer (click a cell to put
  it down). **No Loader for a test**: kill the dice log's pid (`pgrep -f '^python3 -u -m
  dsloade[r] dicelog'`), wait over 5 s (DSCLOG's LOADER_FRESH), sell; start it again as start.sh
  does (`setsid nohup python3 -u -m dsloader dicelog >> $WORK/dice.txt` from `obsidian-edition/`).
  Money for a test: `gd.add_money(N)` through live.py (never saved). **Kalzith's gear afresh in a save he
  was stocked in** (logs/2026-11-29-leather-bracers.md): clear his STOCKED flag in memory (`gd.set_flag(763,
  False)`, never saved) and the dice log stocks him again within seconds, new gear and all (scrolls twice).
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
- **Shop and pocket tools**: `openshop.sh` (the pens' defiler's shop from `selling-junk-celgor`, finding him
  from memory), `pocket.sh X Y NAME` ([picking a pocket](#talking)), `carried.py NAME` (what someone
  carries, with name numbers).
- **A lock barred until a level** (logs/2026-11-11-lock-retry.md): Pehtucl's chest with a
  1st-level thief (`thief.py 0 1`) fails easily; a second use reads "failed this lock at this thief
  level", and `thief.py 0 2` lets it roll again. `chestuse.sh [y|n]` sets the eye with `pointer.py look`
  and presses the chest at (163,70), then its look box's USE; a non-thief's "Bash it open?" takes
  the right-clicks that put the walk arrow back, so give the answer (y or n): the script presses
  it, clicks the messages after it away and puts the arrow back (without one it leaves the
  question and the eye up, and prints that it did). If the eye shows red over the
  chest, `pointer.py walk` then `look` again. The chest itself: [Pehtucl's
  chest](ROUTE.md#pehtucls-chest).
- **Searching junk, hay and wardrobes** ([log](logs/2026-12-31-shared-searches.md)): with the eye, press the pile, then the Look
  box's green button, then `y`. `gameflags.py n21 n22 n23` reads the counts of the last junk pile,
  haystack and wardrobe searched (6 ends one). `n47` is the temple's holes: 7 once one has been hit.
- **The pens' weapon rack** (logs/2026-11-11-semyon-rack.md): `rackcheck.py` shows it (object
  2599), what's in it and where any Thornwall is. In a new game answer Kurzak's greeting first: until then
  it finds no thing of the rack (logs/2026-11-25-ravager-magic-metal.md). A rack the party emptied has contents 9999 (no
  list). Where it is: [the slave pens](ROUTE.md#the-way-west-the-stalker-pen-and-the-grate).
- **An item on the ground in Shattered Lands** is taken with the eye from a square next to it: from further
  the eye shows the red "no" ring. `underpointer.py X Y` finds the point its box answers to; then the pointer
  holds it (mode 3) and a slot in the inventory takes it.

## Fights

The fight recipes have a page of their own: [fights for a test](PLAYTESTING-FIGHTS.md) ([Foes in a test fight](PLAYTESTING-FIGHTS.md#foes-in-a-test-fight), [An archer's shots](PLAYTESTING-FIGHTS.md#an-archers-shots), [The chance to hit against the swing](PLAYTESTING-FIGHTS.md#the-chance-to-hit-against-the-swing), [The chance to hit under the pointer](PLAYTESTING-FIGHTS.md#the-chance-to-hit-under-the-pointer)).

## Casting spells for a test

The spell and rest recipes have a page of their own: [casting spells for a test](PLAYTESTING-SPELLS.md) ([Rests for a test](PLAYTESTING-SPELLS.md#rests-for-a-test)).

## Memory edits for a test

The game's records and how to write them for a test are in [the research recipes' memory
edits](RESEARCH-MEMORY.md#memory-edits-for-a-test), by subject. Never save after any of them (rule 8). A new item goes
through the game's free list (as `giveobj.py` does), never into a record that only looks free: the game hands that one out
again (logs/2026-12-25-ravager-shots-and-slips.md). The
tools, and where each is described:

| Subject | Tools |
|---|---|
| [The party and the map's people](RESEARCH-MEMORY.md#the-party-and-the-maps-people) | `itemlists.py`, `party.py`, `sheetedit.py`, `thief.py`, `award.py`, `kitset.py`, `scrolltest.py`, `npcgear.py`, `thingsfree.py`, `arenatrip.sh` |
| [Items](RESEARCH-MEMORY.md#items-in-memory) | `itemedit.py`, `setitem.py`, `specset.py`, `setarrows.py`, `ammodump.py`, `sprites.worn`, `ring.unlink` |
| [Fights and foes](RESEARCH-MEMORY.md#fights-and-foes-in-memory) | `foeset.py`, `addeffect.py`, `effects.py`, `kinds.py`, `restfixmem.py`, `setmem.py`, `turnwatch.py` |
| [Walking square by square and F10](RESEARCH-MEMORY.md#walking-square-by-square-and-f10) | `movestate.py`, `squarewalk.py`, `squaresweep.py`, `squarecost.py`, `f10watch.py`, `addeffect.py` |
| [Spells and powers](RESEARCH-MEMORY.md#spells-and-powers-in-memory) | `spellsetup.py`, `turnsetup.py`, `powers.py`, `setmem.py power=` |
| [Creation and levels](RESEARCH-MEMORY.md#creation-and-levels) | `creationscores.py`, `sheetscore.py`, `sheetinfo.py`, `gearpoll.py`, `foeset.py C int=` |

**The clock, festivals and the calendar** ([logs/2026-12-16-festivals.md](logs/2026-12-16-festivals.md)):
- People who come by day stay away when a `startat.py` jump's first visit was at night: the jump skips the area's own way out, which clears
  that roll. Set the clock (`clockset.py 10`, 8 in the morning) before the first jump.
- The wide item box's rows of what an item does need `widedice.py` attached, in *Wake* too: `ravdice.py` alone leaves the game's own lines.
- `clockset.py SECONDS [--sequel --pid PID]` moves the clock. Day D at 00:00 is `(D - START_DAY) * 86400 - 28800`
  (START_DAY 105 in SL, 230 in the sequel: 1 Dessalia and 1 Assalia are both 1353600). Write a time a minute before,
  then a minute after: the dice log gives the festival line.
- **A quest's Journal entries, open and finished, in a minute** ([log](logs/2026-12-26-draj-three-stories.md)): with the Loader's
  window on the game, `gameflags.py nN=V` sets a state and the Quests page follows within 5 seconds. Set every flag that play
  would have set: `nN` is the whole word, and a quest left open may only be missing one.
- **The mouth icon of a person's box moves** with where the person stands: find it in a grab before clicking, or a talk is
  never opened and the clicks after it open boxes of their own.
- **The Journal tab's quests** need the Loader window's own dice log: stop the kit's (`start.sh`'s), or it says the flags
  have not been read ([log](logs/2026-12-23-map-journal-quests.md)).
- `festivalday.py sl|rav KIND` goes on to the next day of one festival (2 is Dessalia). Scripts see it only while a dice
  log runs: in the sequel start `ravdice.py SECONDS` first
  ([log](logs/2026-12-23-faces-sounds-festivals.md)).
- In the pens a jump into the call's time brings Kurzak's arena call: go at once (`toarena.sh`, Y). A wait of a
  few minutes lets it run out, and the guards attack ("Help! Somebody sound the alarm!").
- **How fast a page opens** (2026-12-27, logs/2026-12-27-pages-own-pointer.md): start the program with `DS_CALENDAR=FILE` (the file
  holding `?`) and `pagedice.py PIDFILE FILE`; dsun.log then has `[page] up N ms after the click` for each click in the game menu. The first
  seconds after a load the Loader is still drawing ahead, so time an opening then too. A film shows whether the map came between.
- **Any page over the paused game, with no click: `pagedice.py`** (2026-12-25, logs/2026-12-25-world-map.md). In place of
  the kit's dice log (stop that one: only one may follow a game from this folder), run `/usr/bin/python3.12 -u
  pagedice.py $WORK/dsun.pid` with `DISPLAY` exported, then `echo map > $WORK/page` for the world map or `echo calendar`,
  `journal` or `keys` for the others. In DOSBox close one with Escape sent to the page's own window, not the game's. For Recompiled start the program with `DS_CALENDAR=FILE` (a full path ending in `/calendar`; FILE holds `?`) and give FILE
  as the second argument. Left, Right and Escape work by `xdotool key` once the game's window has the focus.
  An empty combat log panel (its frame and nothing in it) means the log was given no game folder, so it has no font:
  not a fault of the build (2026-12-26). `pagedice.py` names Wake's itself (`$RAV`); in a fresh worktree set `game_dir`
  in `obsidian-edition/settings.json` for Shattered Lands.
- **The Loader's own start on Recompiled, pages and all** (2026-12-27, [log](logs/2026-12-27-controller-keys-page.md)): `python3 -m dsloader play
  --recompiled PROGRAM` (`--ravager FOLDER` for the sequel) in a copy of `obsidian-edition`, with `game_dir`, `wotr_dir` and
  `"autosave": false` in its `settings.json`, needs no `pagedice.py`. PROGRAM's folder must hold `build/ds1o` and `build/ds2o` (links do). The first
  start of a copy takes a minute or two before the window comes; wait for `xdotool search --name Recompiled`.
- **The pages by key** (2026-12-31, [log](logs/2026-12-31-page-keys-and-wasd.md)): J, C, O and K on the map open and close them, with `pagedice.py`
  running. Its panel takes about 8 seconds to come; a key before that does nothing. Stop `pagedice.py` BEFORE a new Recompiled starts: a left-over one
  writes the mailbox file, and the program then takes it for an old one and opens no page. In a wide view `loadsave.sh`'s clicks miss:
  click LOAD SAVED GAME at (960, 588) and LOAD at (1424, 276) of 1920x1080. For a held key use `xdotool keydown` and `keyup`.
- **A pretend controller** there: `DS_PAD_PLAY="110:start 113:go=940,765 116:a"` in the environment. Its seconds count from the
  window's opening and run on through the title, so put the first step after the load (110 for Shattered Lands, 85 for Wake).
  It is plugged in at its first step: before that the game has no controller. To try one button in many places, give it the same press
  every 12 seconds, play on with xdotool, and grab the window at each `[pad] ... righttrigger=100` and `=0` line of the program's
  log ([log](logs/2026-12-27-controller-fps-button.md)). Shattered Lands' title takes a click in the middle of the window for EXIT TO DOS: click its corner.
- **A party that has been to many places** for the map: run `startat.py` from area to area; each arrival is remembered
  as a walked one is (`RGxx` in DARKRUN.GFF). Allow 15 to 20 seconds an area on Recompiled, and don't cut the list
  short with one long `timeout`.
- **The game menu's buttons** (2026-12-25, [log](logs/2026-12-25-game-menu.md)): Escape, then `click.py` (`ravclick.py`) at x 100, 165 or 240 for the
  three columns and y 48, 67, 86, 105, 124, 143 for the rows, 164 for Return. In a fight Tab chooses an enemy: click 20, 15 (USE
  opens), then the shield at 236, 171. A page's window hides from `import -window $W`: take `-window root`.
  Saves (240, 48) opens LOAD/SAVE GAME, with LOAD, SAVE and RESTART at x 145, y 92, 104 and 117; Options is 240, 67 and
  Area map 165, 105. One Escape closes such a window and the menu together. Quick save (F5) from the bare map: with the
  menu up F5 is the game's own key, in the sequel SOUND EFFECTS ON/OFF.
- **The calendar overlay needs Tk** in the dice log's Python. `/usr/local/bin/python3` (start.sh's) has none: restart
  the dice log under `/usr/bin/python3.12` (with `apt-get install python3-tk`) by `session.py stop/start` on
  `$WORK/dice.pid`. Before #977's fix, clicking DONE left DOSBox without the mouse: click the window to take it back.
- **The calendar from the date, played** (2026-12-19, logs/2026-12-19-calendar-click.md): restart the dice log with
  `DISPLAY` exported, or Tk fails and the log says "The calendar needs Tk" under python3.12 too. A click on the date in
  the expanded panel is game (160, 127) in both games (`click.py`, `ravclick.py`); a click on the header's `-` folds the
  panel to one line at y 191 (`+` at 312, 191). DONE on the full-screen Tk window is root (852, 636), NEXT (630, 636).
  **Recompiled's own calendar** needs the Loader's mailbox in the dice log's process: start_recomp.sh with
  `DS_CALENDAR=FILE` (FILE holding `?`; the program writes `WP`), then the dice log run in a script that sets
  `pagescreen._session` (an object whose `name` is FILE's folder) and `_pid` before `__main__.main(['dicelog', ...])`.
  FILE begins with `PAG1` while the calendar is up and reads `WP` again after Done. The window made 960x540, the date is window
  (560, 361); NEXT (588, 495), DONE (805, 495).
- **The arena's crowd money** has one count (script 2 at 0x192) and two messages: "The crowd throws money down to you."
  after a win over a single wave, and "The crowd is awed..." with flag 13 set (a second wave was sent; `gameflags.py 13=1`),
  which throws two purses more. Test both. The end of a won bout runs from any arena save, no fight needed:
  `startat.py 0x2A 30 12 --run 140b69000231` ([log](logs/2026-12-27-arena-coins.md)).
- **A 14h call clears the calling script's locals, and a 61h run with no switch open ends the script** ("BAD GPL EXIT"):
  count after a call, and end code put over the game's with a jump past the filler (the same log).
- **Teaquetzl for a test** (logs/2026-12-16-festivals.md): from `selling-junk-celgor`, `startat.py 0x0B 62 37`
  puts the party in region 0Bh before the council hall; flags 135=1
  and 650=1 make Chahl's talk his "Welcome back" (script 184; 630=0 lets it come again). Walking up to him
  starts it. The hut's large chests are at squares (107, 59) and (114, 59); rewards lie on the floor in front.
- **Draj's assault on Teaquetzl** ([log](logs/2026-12-26-teaquetzl-assault.md)): `startat.py 0x0B 53 96`, pay for water, one step in,
  hit the guard, "Now die!", then step back over row 94 (the gate). Number 107 is its stage, 105, 106 and 108 count its dead.
- **Before saying a script can't be reached**, look through the map's master script (MAS) for boxes that run it: one runs at every
  crossing, not only on arrival (the same log).
- **Foes killed in memory (`killfoes.py`) still stand for the scripts** that ask whether any are left, and `fightout.sh` without
  `KEEP_HP=1` gives them a hit point again. A story's waves need real kills; `gameflags.py nN=V` moves their counts on.
- **`qsave.py 1 NAME` wrote `SAVQ01.SAV`, not `SAVE01.SAV`** on Recompiled (2026-12-26): F1's window makes the save `loadsave.sh` takes.
- **A leak check: `memtour.py`** (logs/2026-12-22-memory-pass.md) takes the party round a list of areas several times
  with `startat.py` and prints the game's spare memory by area and round, in either game and program. Its header names
  the sequel's areas to leave out. **If a jump says NOT MOVED in the sequel**, walk the leader a few squares and jump again.
- **The sequel's script numbers** (the festival's 165) are set only while a dice log runs. `ravdice.py` sets the
  festival's (2026-12-23). For greetings or anything else scripts test, attach `python3 -m dsloader dicelog --pid RAVPID` (from
  `obsidian-edition/`); `RAV_LOADER=1` on `ravload.sh`, or the game is the stock one.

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
- **Which pictures the class outfits change** (logs/2026-11-27-docs-pictures-retake.md,
  logs/2026-11-28-docs-audit-pictures.md): the map figures, the creation screen's small figure and its
  full-length picture (#294), the inventory's full-length painting (#285), and the small party figures in
  the left column of the inventory, Effects and USE screens (#286). So a picture of any of those screens
  needs a retake when the outfits or the paintings change, and a change of the outfits' colours (#305,
  #326) dates every map picture with the party in it. Since: Cilla's own outfit (#503) dates every picture
  with her in it, the human paintings' repaint (#495) every creation and inventory picture of a human, and the
  Loader's Characters cards' paintings (#664) every picture of the Loader's window (all retaken 2026-12-08,
  logs/2026-12-08-docs-pictures-retake.md, with the clock from 08:00, #663). Check a map picture's figures are the party (the
  Trustee, Dinos, Scar's gladiators are the game's).
- **Ending a member's turn while capturing**: E with no END menu up opens the Effects screen, so check for the menu
  before E (its grey (125,125,150) covers over 2,100 pixels of an `import -window` grab, about 1,390 without), and take
  that grab with `import -window`, not `shot.sh`, while a Ctrl+F5 loop runs (shot.sh moves the loop's captures).
  `toturn.sh` and `passto.sh` stall on a turn that stays up after Tab + Return (nothing in reach).
- **Wake of the Ravager's screen in its own pixels and colours**: [its recipe](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures).
- **A Loader window attaches to any running DOSBox**, whatever its display (2026-12-15): stop the kit's game (by
  pid) before a picture of the Loader alone, or it says "Connected to the game" and runs a second Loader against it.
- **The Loader window under Xvfb** (logs/2026-11-27-loader-pictures.md): a click on a tab or button
  reaches Tk only after `xdotool windowfocus --sync $W`, and `xdotool type --window` types nothing
  (focus, then a plain `type`); a Tk message box grabs black with `import -window`, so crop from
  `import -window root`. A tab click leaves a focus ring on the pane's last button: click in the text
  before the grab. **The tabs since 2026-12-16**: Characters | Dice log, Journal, Options; All fields and
  Memory tools only with Options' **For developers** ticked (settings.json `developer_tabs`); no Dialogue
  (its talk is in the Journal, with portraits) and no Spells tab. With the window at 0,0 and the divider
  where it opens, the tabs are at y 116 (Dice log x 760, Journal 843, Options 925). The window's dice
  lines never hold "Step forward" (the Journal has it): wait for "Fight over" when the window, not the
  text dice log, writes `dice.txt`. In a Tk entry (Name speaker's box) Ctrl+A goes to the line's start:
  Ctrl+/ selects all (logs/2026-12-16-loader-tab-trim.md). A script that sources `env.sh` from outside
  `playtest/` sets `PT` first.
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
