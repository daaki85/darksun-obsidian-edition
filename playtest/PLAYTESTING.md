# Playing the game for a test: read this before every in-game test

This is Claude's own guide to driving Dark Sun: Shattered Lands in a headless DOSBox, so that an
in-game test (a fix seen working, a screenshot for the docs) doesn't stall. Every rule here comes
from a test that got stuck. It lives in the repository, in `playtest/`, outside `obsidian-edition/`
(so it never ships in a release zip), because the scratch folder and everything in it is lost when
the container is reclaimed: an earlier version of this guide and its tools were lost that way.

**How to use it.** Read [the startup procedure](#startup-procedure) in full before every in-game
test and follow it in order. Then read the [recipes](#recipes) for the job in hand, [the
route](ROUTE.md) (its own page) when the party has to get somewhere, and [the research
recipes](RESEARCH.md), split by subject (memory edits for a test, sounds, the picture store, frame
rate, the picture and the music device, the game's scripts, DOSBox-X, the recompiled program, Wake of
the Ravager) when a test needs memory written or the game
looked into. **Add to it after every play** ([after a play](#3-after-a-play)). How things were
found, the incidents behind the rules and the approaches given up are in [HISTORY.md](HISTORY.md),
by topic and with dates; a recipe links to its part where the story helps.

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
7. **Press Escape only with a menu or screen showing**: with nothing open it brings EXIT: SAVE
   GAME?, and a click after that can quit to DOS ([keys](#controls)).
8. **Never save after a memory edit made for a test** (levels, HP, Move, spells taught, items or
   classes written): restore anything raised in memory before saving or stopping. **The game now
   saves by itself** (an autosave 4 seconds after an area change or a fight's end, F5 a quick
   save): before a test that edits memory switch both off, or fight with `PT_NO_EDIT=1` ([quick
   saves and autosaves](#loading-and-saving)).
9. **The look pointer pauses the game** (the user's): while the eye is the pointer, the game's time
   doesn't run (no Kurzak's call, no alarm, nobody moving). Put the walk arrow back (`pointer.py
   walk`) as soon as a look or a rest is done; a wait with the eye up waits for nothing.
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
   expecting it to be there.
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
     HISTORY](HISTORY.md#builds-and-tests). To do it by hand, take the offsets from [the helper's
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

1. Packages: `dosbox Xvfb xdotool imagemagick innoextract poppler-utils nasm python3-tk`, and
   `pip install capstone unicorn` (check with `command -v`; the environment's setup script installs
   most of them, below).
2. The game: `sh setup_game.sh` extracts the GOG installer with innoextract into `$DS_GAME`, from
   the private repository's checkout ([rule 10](#1-the-rules)): the scripts run its `join.sh`,
   which puts both installers in `$WORK/dl` (the Ravager's in three parts there, GitHub taking files
   up to 100 MB) and checks them against its SHA256SUMS. Without the checkout, put the installer at
   `$WORK/dl/sl.exe` (or name it in `PT_SL_INSTALLER`); the script stops and says so when it has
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

## Loading and saving

- **Loading**: the title (two clicks), then the main menu: START GAME, CREATE CHARACTERS, LOAD
  SAVED GAME (170, 109), EXIT TO DOS; the LOAD screen lists the slots (click one at 100, 46), then
  LOAD (253, 46). `loadsave.sh` does it. Loading by hand in a DOSBox of your own, check a shot that
  the pointer is on LOAD SAVED GAME before clicking (the 320x240 window stretches the game's 200
  rows), then wait for the slot list and check the pointer on the first slot and on LOAD; in the
  sequel L opens the load list from the title menu ([named-save
  restore](logs/2026-12-01-named-save-restore.md), [elf outfits](logs/2026-11-22-elf-outfits.md)).
- **Saving**: Escape (nothing else open) brings EXIT: SAVE GAME? (SAVE / QUIT / CANCEL); **S**
  opens the SAVE screen: click a slot (the first at 120, 46), type a name (`xdotool type`), click
  SAVE (253, 46). "GAME SAVED", and then **the game quits to DOS** (it's the exit menu): restart
  with loadsave.sh. The slot is `SAVE01.SAV` in the game folder (85,680 bytes), with
  `CHARSAVE.GFF` and `DARKSAVE.GFF` written at the same time; keep all three (`saves/README.md`).
  QUIT on the EXIT menu ends DOSBox.
- **F1 opens the SAVE window and the game goes on after it** (the game's own key, on the map with
  nothing else up, not while a message box is; [the other F-keys](#controls)). No quit to DOS, so it is the way to save in the middle of a test: F1, a row (the first at
  120, 46), the name, SAVE (253, 46), then a click for GAME SAVED. A key pressed with a message box
  up is lost: `dismiss.sh` first, and look at a shot before clicking in the window (a click with
  no window up walks the party).
- **The window's page buttons** are at x 253: PAGE 1 at y 76-87, QUICK at 165 (drawn 18 under
  their y in `savepages.PAGES`); rows are 11 apart from y 46 (row 5 at 90, row 7 at 112). The window opens on the
  page last shown.
- **Quick saves and autosaves** (`dsloader/quicksave.py`; the dice log does them, so `start.sh`'s
  game has them): F5 on the map saves to `SAVQ01-05.SAV`, F9 opens the LOAD window on the QUICK
  page (Return loads the newest), and an autosave goes to `SAVQ06-10.SAV` 4 seconds after an area
  change or a fight's end. **They are saves of the game as it stands: none after a memory edit**
  (rule 8), so before a test that edits memory switch them off (`"quick_save": false, "autosave":
  false` in `obsidian-edition/settings.json` after `start.sh` has written it, then restart the dice
  log), and fight with `PT_NO_EDIT=1 sh fightout.sh` (no foe's HP changed) when the autosave after
  the fight is what is under test. `loadsave.sh` copies only `SAVE01.SAV`: the folder's `SAVQ*`
  files stay from the last play (delete them for a test that counts them).
  An autosave writes only its `SAVQ` file (no `CHARSAVE.GFF` or `DARKSAVE.GFF`): for a save to
  keep in `saves/`, use F1 (2026-12-08; `qsave.py 1` then said "no answer (1) in 20 s" in a new
  game's pens).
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
    a small script that copies the tree's `playtest/` afresh, changes the display in `env.sh` and
    `paths.py`, puts the copy's own `start.sh` back and links `obsidian-edition`; and one that
    starts only its dice log again with a setting changed (by its pid file), to compare a switch
    on and off in one game.
  - **A second game beside the shared one** (when the shared DOSBox is busy): a copy of the kit
    and of `inst` in a scratch folder with the tree's `obsidian-edition` linked beside it, `env.sh`
    and `paths.py` on display `:56`, and a `start.sh` that starts its own Xvfb, DOSBox copied
    under another name (`dbq`, with `SDL_VIDEO_X11_WMCLASS=dosbox` so xdotool finds its window),
    writes its pid to `$WORK/dsun.pid` (live.py reads it) and starts the dice log as `python3 -u -m
    dsloader dicelog --pid PID`, stopping only
    its own by their pid files. Run a tool there through a wrapper that sets `PLAYTEST_WORK` and
    `DISPLAY` and changes to the copy's `playtest/` (logs/2026-11-18-integration.md: `:60`,
    `dbint`). `pgrep -a dosbox` also lists another agent's `dosbox-x`; `pgrep -x` tells them apart. Wake of the Ravager: [its recipe](RESEARCH-RAVAGER.md#its-loading-and-walking).
    `framerate.py` and the tools that look for a window of class `dosbox` on `:55` are the shared
    game's: in a copy, change the display in `env.sh` and `paths.py` only. **The copy's `inst` goes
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
- **The SAVE screen's EXIT** is at (253, 66): it closes the screen without saving and the game
  goes on (no quit to DOS).
- **A save with other values in it, without saving after a memory edit**: change a copy of a
  save's file in the work folder and load that (never a file in `saves/`). The journal's test
  put an id in global numbers 198-199 that way: find `SAVE` chunk 30's 400 bytes in the file
  (`read_gff`, then `bytes.find`), `struct.pack_into` at word 198, copy it with the set's
  `CHARSAVE.GFF` and `DARKSAVE.GFF` into the game folder, then the steps of `loadsave.sh` from
  `start.sh` on. The load puts the file's numbers in memory (read back with
  `dsloader.journal.read_head(gd)`).
- **The game's global numbers** (far pointer DS:1356h) were in memory in 20 reads of 20 in the
  pens, out of a fight.
- **The journal** writes `obsidian-edition/Journal/journal.jsonl` while the dice log runs
  (`start.sh`'s too): delete it before a test that counts its entries. `follow.py 29` from
  `pens-after-arena` makes Kurzak's two speeches at his stop, two entries.
- A save made in DOSBox loads on the recompiled program and the other way round ([the recompiled
  program](RESEARCH-CODE.md#the-recompiled-program-as-the-target)).
- **The stock game** (no Loader, no dice log: the game as it shipped, or with OpenDS's darkfix betas):
  [the unchanged game](RESEARCH-CODE.md#the-unchanged-game).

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
- **A dressed figure checked with `outfitlive.py`** matches the Loader's copy only with the portrait palette set
  (`spritegear.set_palette`, which the tool now does): without it the steady-colour remap is skipped on the
  tool's side and every dressed figure reads "as built [False, False]"
  ([2026-11-28](logs/2026-11-28-outfit-colours.md)).
  For a half-elf (306, 307) it prints "role None" and False: its role lookup predates the half-elves; build
  with the role named to compare ([2026-12-12](logs/2026-12-12-hoods-and-caps.md)). In the sequel,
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
  but not them: `python3.12 -m pip install --break-system-packages unicorn capstone` once, then
  `DISPLAY=:55 python3.12 -W error -m unittest discover -s tests` with the game's files below runs
  all of it, nothing skipped.
- **The unit tests with the game's files** run more: `DSUN_GPLDATA=$G/GPLDATA.GFF
  DSUN_OBJECTS=$G/SEGOBJEX.GFF DSUN_RESOURCE=$G/RESOURCE.GFF` (`G=$PLAYTEST_WORK/inst`). With them
  set, only the tests that need tkinter (or a display) are skipped ([the
  list](../obsidian-edition/DEVELOPMENT.md#tests)). `/usr/bin/python3.12` has tkinter.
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
  828,132; the Show box at 775,200, its Quests row 99 below). The window tests' display can be
  the same one. **A switch changed in play, as a player changes it**
  (logs/2026-12-14-new-spells-mid-game.md): `view --pid $(cat $WORK/dsun.pid)` (the sequel: `rav.pid`) attaches
  to that DOSBox, after `python3 session.py stop $WORK/dice.pid` for start.sh's text dice log. On the
  1280x1024 display the tabs are Dice log 655,132, Spells 907,132 and Options 1117,132; with `"options_open":
  ["new_content"]` in `settings.json` only the Options tab's New content section is open, and its New spells
  box is at 633,452 (the sequel's window: 633,454). A click there saves `settings.json` and gives the running
  game the rule by the window's own code, which a word written into the helper does not test; read it back
  with `helpervars.py --sl rules` (the sequel: `helpervars.py rules`). The window copies the loaded save into
  the Loader's `Named saves` (ignored by git). Stop the window by its pid when done: it needs a second or two
  to go. A DOSBox killed under a window that attached by itself shows
  "Disconnected (Read at ... failed: [Errno 5] Input/output error). Waiting for the game..." (the
  Reconnect path says "process N has ended"); either way no party table error. **`start.sh` starts no Xvfb when any Xvfb is running** (`pgrep -x Xvfb`): with
  `:77` up, start `:55` by hand first. The same when a display's socket is left in `/tmp/.X11-unix` by an Xvfb
  that has gone (2026-12-14: env.sh takes the socket for a display that is up, and DOSBox then finds none):
  `pgrep -x Xvfb` first, and start the missing one by hand. Look at the Characters tab once: an error there shows as
  a line in the dice log's pane ("Loader error in the party table") and only with a game attached.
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
- **The pointer**: a right-click on the map cycles it: the plain arrow (Walk, and use/talk on a
  thing), the sword (attack), the **eye (look: opens doors)**, back to the arrow.
  **`pointer.py walk|look|attack`** reads the mode from memory (DS:11B8h: 1 the arrow, 4 the sword,
  2 the eye) and right-clicks on bare floor until it is the one wanted (right-clicks guessed from
  shots [left the sword up](HISTORY.md#the-pointer)). **Right-click only on empty floor**: on a
  party member it opens the USE screen (Escape closes it). Over bare floor the sword and the eye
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
- **Keys**: Tab picks the nearest enemy and Return attacks it (the mod's keys, in a
  fight); L shows or hides the combat log panel; **E opens the Effects screen** (not "end turn");
  Escape closes a screen or menu that is open (with nothing open: [rule 7](#1-the-rules)). I opens
  the inventory, U the USE screen.
- **The pointer in a scene** (logs/2026-11-18-audit-fixes-2.md): START GAME's first scene, the
  king's decree, shows DSCLOG's arrow; `xdotool mousemove_relative -- 25 8` moves it (click.py
  reads the game's pointer, which a scene doesn't move), shots 0.7 s apart show it following. The
  decree is a still picture and plays to its end whatever is clicked; the arena's speech after it
  takes a click.
- **Ending a turn by hand**: [Fights rule 8](#fights) (a click ON the figure opens its END menu, E
  there is END TURN; E with no menu up opens the Effects screen).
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
- **Opening a door (the user): the look pointer.** Cycle the pointer with right-clicks to the look
  cursor and click the door; then, with the walk arrow, click on the far side of the open door to
  move past it. The walk arrow on a door, or on the floor beyond a closed one, does nothing.
  **A look click on an open door closes it**: check a shot before clicking a door. `python3
  doors.py` lists the closed doors and gates on the edge of the area the party can reach (live
  grid 192+ where the file's grid has a doorway), with their map positions.
- **`doorpath.py TC TR`**: the shortest way to a square through closed doors too, listing the doors
  it crosses and its turns; `BLOCK="C,R C,R"` rules out squares (a locked door).
- **Look needs line of sight**: "NO LINE OF SIGHT" from a party round a wall corner, and still
  from beside the pens' gold post at (1528, 456) (whatever part of it was clicked).
- **A look click must land on the thing's own pixels**: a click a pixel or two off a small thing (a
  wall wheel) gives the red "no" pointer, in DOSBox and on the program alike; try the middle of
  the picture or a few pixels around before calling it a difference (2026-11-29, the sewers'
  broken wheel). Some wheels give "no" wherever they are clicked (the temple gate's, in both).
- **Moving the party in memory** (for a check where the way is shut): `teleport.py X Y CX CY`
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

## Talking

- **Talk menus** (WHAT DO YOU SAY?): click the line, or press a number key: 1-5 choose the line at
  once, as the manual says (`xdotool key --window $W 2` chose Kurzak's second line, 5 his Goodbye).
  **6 does nothing**: Kurzak's Goodbye, his sixth line, takes the down arrow at 311,187 and then a
  click on it at 30,189. The game's talk key table, DSUN.EXE 7DDB0h: 1-5, Y, N, Up, PgUp, Down,
  PgDn; the Loader takes none of them ([an earlier note said they did
  nothing](HISTORY.md#message-boxes-and-yesno-questions)). The list scrolls: its down arrow is at
  (311, 187), and the last visible line is about y 189. The dice log lists every choice with a
  number, which helps find the one wanted; but once the menu is scrolled (its down arrow, about 313,190) a
  number key counts the lines on screen, not the dice log's numbers (5 picked Goodbye, 2026-12-15).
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
- **The Trustee's pocket** (his talk's "(PICK THE TRUSTEE'S POCKETS)"): offered only if the one
  talking is a thief, within 4 squares of him as the talk opens, and the key isn't stolen (flag 55;
  script 146 at 884h-8ABh): a talk opened from the Look box across a room has no such line. "You
  find a key!", then Goodbye hands it over (GIVE at 0ABh, to the one talking; at his feet if that
  fails) with 250 XP. The key's icon (picture 2161, 12 x 5) is a faint grey key on the grey cell,
  near invisible at the game's size: hover the cell for "SLAVEPEN KEY" (logs/2026-11-08-trustee-key.md).
- **Picking a pocket:** U, the thief's portrait (Cilla 108,108), the purse under the spell counts
  (157,145, a slow press: the USE screen closes), then the talk pointer on the person. The result
  is a narration box with a Continue line (click it, 30,157). From `pens-after-scar`
  (logs/2026-11-07-release-check.md): walkto (1816,408), (1704,408), (1592,440), `viewto.py 1592
  470`, and Kurzak stands just south of the party (thing 47 at 1592,504; his figure at 190,118).
  A failure the thief slips away from can be tried again at once. `pocket.sh X Y NAME`: one pocket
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
- **A script's part run from a talk, with no walk there** (2026-11-30, logs/2026-11-30-read-languages-writing.md):
  `kalprobe.py HEX` (SL, Kalzith's talk from `selling-junk-user`) and `ravprobe.py HEX` (the sequel, Reyhan's)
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
  WATER marked; druid: Warden, Lifebinder, Wanderer); a multiclass race's own kit is the only row (a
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
  the roster (rows y 45 + 11n, scroll with the arrow at 219,146; the game's five first, Garn,
  Aticus, Seneca, Deestan, Shandra, then the made ones, not always newest last: read the shot), a
  name, then ADD (252,46); EXIT (252,66). A dropped character's record stays in memory
  (`sheetinfo.py` still lists it).
- **The Loader's gear and the roster** (logs/2026-11-15-kit-rebalance-checks.md part 7,
  logs/2026-11-16-roster-gear.md): the roster keeps the character as the game wrote it at DONE, and
  DSCLOG holds that write (GEAR_HOLD) for the Loader's creation gear, so a character ADDed in a later
  session has it. To check: start `timeout 115 python3
  gearpoll.py > $WORK/gearpoll.log &` just before DONE; the dice log's "starts with ..." lines must
  come before `charsave_written=True` (the roster write, after the psionic powers). To see the
  roster's copy: restart (start.sh, title, CREATE CHARACTERS), ADD it, then list its items with
  `gd.party_items()` (live.py). A check with a rule off: only the switches the Options tab keeps
  (`game.RULE_SETTINGS`: `helm_ac`, `best_hit_die`, `half_giant_hands`, `kits`, `new_spells`) can be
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

- **Wake of the Ravager's inventory**: [its recipes](RESEARCH-RAVAGER-RECORDS.md#its-inventory-items-and-shops); its outfits: [its pictures](RESEARCH-RAVAGER-SCREENS.md#its-grabs-outfits-and-creation-pictures).
- **The party column's small figures** (logs/2026-11-27-small-party-figures.md): each is frame 0 of the member's walking picture in the Loader's SEGOBJEX (DSCLOG's `SMALL_FIGURE`; the member's picture in the header's `SMALL_PICS`, +1893), so with the Loader attached it is their map figure, outfit and gear; with it detached (0 there) the game's stock figure from start-up. To see a class change, close the inventory and open it again (Escape, I) after the Loader's pass (about 2 s).
- **The inventory writes nothing it shouldn't** (logs/2026-12-05-lantern-site-clash.md): `nullguard.py` before and after
  I (`nullguard.py rav.pid` in the sequel) shows the game's null-pointer guard, DS:0000-0005, whole (`00 00 00 00 42
  6f`). A write there ends the game with "Null pointer assignment" as it quits (on Recompiled it can lose the stack and
  close at once, code 65), and the dice log says "The game restarted; attaching again." the moment it happens (it
  checks the copyright there). A Loader patch's change can be left out of a test start with a scratch filter on
  `gamepatch.PATCHES` (by name) to find which one does it: halving the light patches took four starts.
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
  window itself**: no Escape after it (with nothing open that brings EXIT: SAVE GAME?; CANCEL
  140,115) (logs/2026-11-18-audit-fixes-1.md).
- **Bulk loot to full packs** (logs/2026-11-20-open-prs-checks.md): from `fountain-user` after
  `fightout.sh`, the five guard bodies by the fountain (`bodyitems.py`'s screen places, a slow press
  with the eye at the place +2 in y) fill all four packs (12 cells each, `pickpocket.BACKPACK`):
  the third body ends with `No room in the backpacks for: ...`, the rest `The party's backpacks are
  full: nothing taken.` `carried.py NAME` shows each pack. A guard's purse-like thing (type 60,
  name number 9999) is named `item 9999` in the loot lines.
- **Selling with S** (logs/2026-11-11-selling.md): Kalzith's shop (his look box's first button Talk
  at 163,86; 1, then 1 "Show us what you have"); S on the shop shows the sell box with the total for the
  plain gear of the member on show (the game's 3931h:25Bh; a portrait click changes it): TAKE IT
  at 120,92 (game pixels), LEAVE IT at 145,104, in both games (logs/2026-12-06-shop-s-sell-offer.md). Kalzith moves: zoom a shot to find him.
  The game's SELL: an item on the pointer, SELL 265,63, TAKE IT 140,91. Backpack cells on the shop
  screen run down two columns (193,26 and 211,26, 18 apart).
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
- **A stack in a shop, both games** (logs/2026-12-02-shop-stack-price.md): a stack is an item whose type
  stacks (SL's type +0Fh bit 2, arrows type 62; the sequel's +0Bh bit 2, type 6 one of them), its count at
  +2. To sell one, a party item made one in memory (count and price written; `setitem.py ITEM 62` in SL);
  to buy one, one of Kalzith's items made one before `openshop.sh` (the list is drawn as the shop opens).
  SL's list: the third row's left item at 254,136; the sequel's MORE at 272,164.
- **Shop and pocket tools**: `openshop.sh` (Kalzith's shop from `selling-junk-user`, finding him
  from memory), `pocket.sh X Y NAME` ([picking a pocket](#talking)), `carried.py NAME` (what someone
  carries, with name numbers).
- **A lock barred until a level** (logs/2026-11-11-lock-retry.md): Pehtucl's chest with a
  1st-level thief (`thief.py 0 1`) fails easily; a second use reads "failed this lock at this thief
  level", and `thief.py 0 2` lets it roll again. `chestuse.sh [y|n]` sets the eye with `pointer.py look`
  and presses the chest at (163,70), then its look box's USE; a non-thief's "Bash it open?" takes
  the right-clicks that put the walk arrow back, so give the answer (y or n): the script presses
  it, clicks the messages after it away and puts the arrow back (without one it leaves the
  question and the eye up, and says so). If the eye shows red over the
  chest, `pointer.py walk` then `look` again. The chest itself: [Pehtucl's
  chest](ROUTE.md#pehtucls-chest).
- **The pens' weapon rack** (logs/2026-11-11-semyon-rack.md): `rackcheck.py` shows it (object
  2599), what's in it and where any Thornwall is. In a new game answer Kurzak's greeting first: until then
  it finds no thing of the rack (logs/2026-11-25-ravager-magic-metal.md). A rack the party emptied has contents 9999 (no
  list). Where it is: [the slave pens](ROUTE.md#the-way-west-the-stalker-pen-and-the-grate).

## Fights

1. **Story fights: `sh fightout.sh`.** It sets every foe to 1 HP (not the arena's prisoners) and
   finishes the fight with Tab + Return on each party turn, clicking messages away and pressing E
   (END TURN) for a member with no Move left, so the game's scripts see every kill. It refuses to
   run with no fight on: run outside one, hp.py and its keys did harm (a prisoner at 1 HP, the
   party stuck in place). **A Tab + Return loop of your own stalls on a member with no Move left**
   (Tab keeps choosing, nothing attacks): use fightout.sh, which presses E for it. When the alarm
   sends waves, `fight_on` is 0 only a moment between them and fightout.sh stops "DONE" there: run
   it again. Wake of the Ravager: [its fights](RESEARCH-RAVAGER.md#its-fights).
   **`fountain-user`'s ambush needs Pehtucl's speech clicked away first** (2026-11-26): loaded, the
   speech box is up with `fight_on` 0 and fightout.sh says NO FIGHT ON; `msgbox.sh` only reports the
   box. Five clicks on it (`click.py 160 30 left`, 3 s apart) start the fight (`fight_on 1`).
2. **Never `killfoes.py` in a fight a script waits on.** Kills made in memory bypass the scripts'
   reactions to them (in the arena, none of the Announcer's lines about the kills). It is only for
   fights no story depends on, and the fight still needs its turn ended. To kill one foe in memory
   by name where the story doesn't matter: `aging.kill` (never save).
3. **The arena sends waves.** After one fight ends, messages, then another fight: run
   `fightout.sh` again until the wave messages stop (a YES/NO question ends them).
4. **Whose turn**: `state.py`'s `turn` (0-3 the party); never guess from sleeps. Act only on party
   turns; enemies act alone.
5. **Movement**: a member with no Move left can't reach anyone; a click then opens its END menu or
   does nothing ("Move : 0"). **Move running out doesn't pass the turn**: the walk stops and END
   <NAME>'S MOVE opens and waits. For a test that needs reach, raise its Move in memory first ([the
   turn's movement word](RESEARCH-MEMORY.md#fights-and-foes-in-memory)), and restore it after; never save
   the game while it's raised. The END menu shows what is left ("Move : 12").
   **F10** (the game's own key, with no menu up: Escape closes the END menu first) takes the move
   back: the member stands where its turn began with its points. Walking a member square by square
   (`movestate.py`, `squarewalk.py`, `squaresweep.py`, `squarecost.py`) and F10 in depth (the Loader's
   mend, F10 after a spell or a pin, a real pin, doorways for a walk test): [walking square by square
   and F10](RESEARCH-MEMORY.md#walking-square-by-square-and-f10).
   - **An attack ends the member's turn, unless it kills** (turnwatch.py: +181h back at 0, +1ABh
     1, the flags as they were, the turn still its own; a second swing of the same command can
     end it all the same: Jenna's did, Ester's didn't). For "walked out, killed, F10": a foe on
     the last step's next square at 1 HP (`foeset.py C hp=1`, autosave off), Tab + Return, F10.
   - **A click on the square behind a figure is a click on the figure** (its END menu, or an
     attack on a foe that ends the turn): a walk test leaves out the two squares north of anyone.
   - **A walk can begin a second or two after the click**: wait for the member's place to change
     before waiting for it to stand still.
   - **The view** follows a member that walks out of it ([dragging it in a
     fight](#walking-the-view-and-doors)); the party's squares on the walk map are
     DS:0546h (x, y a member; 129, 99 for one with none, as the leader at the ambush's start,
     whose square others can then walk onto).
   - **G puts the member on Guard** with no menu up (both games; the END MOVE menu's GUARD the same): a
     loop pressing G on each party turn guards the whole party. In `fountain-user` Pehtucl walks up within
     two or three rounds, a quick case for a Guard or a walk-out test; the may-react bytes
     (`(load + 3931h) * 16 + 231h + creature`) hold the blows left, the top bit the Guard
     (logs/2026-12-09-guard-strikes.md).
6. **Spells**: USE (24,17), the level page (LEVEL at 196,171), the icon, then the target; check
   the dice log for the spell's line before going on. The detail: [Casting spells for a
   test](#casting-spells-for-a-test).
   **Being shot at** (a test of what arrows do to the party, as the thri-kreen's dodge,
   logs/2026-12-08-thri-kreen-missile-dodge.md): in `fountain-user` the Arena Guards shoot from afar; edit the
   party first (`foeset.py N ... hp=200`, autosave and quick saves off), click the speech away and pass every
   party turn with `passto.sh 99` (it never reaches turn 99, so it passes until PASS_LIMIT). Hide the combat
   log panel first (`panel.sh hide`), or passto's clicks land on it and the turn waits.
7. **Shots**: a bow is used only against a foe not beside the archer: Tab + Return walks it up and
   strikes (with its melee weapon, or bare-handed with none), even from afar. To shoot: on its
   turn `pointer.py attack`, then a click on the foe's figure 10 pixels above its feet (`foepos.py`
   lists each living foe's place on the screen), the archer not next to that foe (one beside a foe
   [shot another two squares off](HISTORY.md#an-archers-turn-and-the-quiver)). Enter is a left
   click on the enemy (with Move left the member walks up and fights hand to hand). A shot test
   needs a clear line, a target in range, and a readied missile weapon with ammunition in the
   missile slot. [An archer's shots and its turn](#an-archers-shots).
   **An attack on an object** (the fountain, a junk pile: an item thing, not a creature) in a fight ends the
   member's turn with no walk, no blow and no dice log line, in DOSBox and on the recompiled program; behind a
   wall it says NO PATH FROM HERE; on bare floor the attack click does nothing (logs/2026-12-12-attack-an-object.md).
8. **Playing the party's turns to a member's.** Which tool:

   | Tool | Does | Use it for | Watch out |
   |---|---|---|---|
   | `passuntil.sh N` | passes turns to member N's through each END menu (a click on the figure, the menu checked by its pixels, then E) | the safe default when the party should only wait | stops "member N off screen": drag the view first (`scroll.py`) |
   | `toturn.sh N` | Tab + Return for each member's turn, E when a turn stays up (no Move) | getting to N with the party fighting | E with no END menu opens the Effects screen (closing it leaves the view at the map's corner) |
   | `PARTY="A\|B\|C\|D" sh untilturn.sh NAME` | Tab + Return for the named members, messages clicked, foes waited out | the same, by name | keeps pressing Tab on a member with no Move left |
   | `passn.sh N` | passes N party turns by the END menu, dragging the view to each member | a party spread out | as passuntil.sh |
   | `fightout.sh` | finishes a story fight (foes at 1 HP, E for a member with no Move) | ending a fight the scripts watch | not for a fight whose foes must live (but `KEEP_HP=1`: their HP kept; `HEAL=1` heals the party each pass) |

   **A member held by a foe's Hold Person has no turn at all** (Lex in `fountain-user`, 2026-11-20:
   no "Lex's turn" for two rounds; not the END menu below): `passuntil.sh N` for that member passes
   turns until the party is defeated; check `effects.py` for 34 on it first, and paralyze the foes
   before passing turns. Rainbow Pattern (it can be aimed at bare floor) does the same: each
   creature in it saves at its turn's start, and a failure skips that turn at once (no save while
   walking in it).
   **The combat log panel covers the party's figures** when they stand low on the view: a click
   at `memberpos.py`'s place then lands on the panel and `passn.sh` presses E with no END menu (the
   Effects screen comes up; Escape closes it). `panel.sh hide` first (2026-11-20); `passuntil.sh` says
   "no menu for N (1248)" and GAVE-UP then, 2026-12-06).
   By hand: `memberpos.py N` gives a member's figure on the screen; a click there opens its END
   menu, and E in that menu ends the turn (E with no menu opens the Effects screen). A Stuck or
   Paralyzed member's turn opens with its END menu up: E ends it, Escape closes it to act. So does
   a member with no Move left at its turn's start (seen after memory edits that moved foes):
   `untilturn.sh` then presses Tab for ever; click the figure and E, or use `passuntil.sh`
   (logs/2026-11-23-ravager-weapons.md). Tab and Return sent with `xdotool key --window` can also stop reaching the game once the dice
   log's window has taken the focus (untilturn.sh stalls on a member with Move): a real click on the game
   first (`xdotool mousemove --window W 265 15 click 1`, the member's box) brings them back
   ([2026-12-12](logs/2026-12-12-hoods-and-caps.md)). A turn
   passed can come straight back (the round's last but one, then first in the next): check the round
   order in the dice log. `stepfight.sh` from the arena gate clicks south until the fight is on. The
   incidents behind these notes are in [HISTORY.md](HISTORY.md).
9. **"target AC" in the dice log** is the AC the game uses for an attack: check it against
   `gd.counted_ac` (`acs.py`) whenever the foes seem to hit too often. A test fight that
   goes badly: `healparty.py` puts the party's hit points back in memory (never save after).
10. **R, F10 and Alt in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).

### Foes in a test fight

- **The arena's opening show, either way** (logs/2026-12-14-celgor-replaces-kalzith.md): edits before Round 1 are
  lost (the bout makes its fighters afresh); a loop by name from "Watch and enjoy" on holds one fighter's HP (the
  Rampager at 1 for Celgor's win; the Defiler at 1, side 1 only, after the Loader's 45, for his death). A dead
  creature's object reads 0 at once: tell a fighter by its creature number after. The show's end (GPL 2, run several
  hundred times a second while the party stands) counts in number 139 and the outcome is number 138
  (`gameflags.py n138 n139`). A script's walk (3Ch) needs the creature near the party (one put back 18 squares
  off never moved, its 6Fh "arrived" ran at once) and its field 75 set to 8 first, as script 2 does Semyon's.
- **A thrown weapon's power in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).
- **The tools count AC with the Options' rules** (`live.py` reads `settings.json`: *Helms give AC 1* and the
  like, on by default; logs/2026-12-08-chitinward-spread.md).
- **One foe's AC or attacks out of several** (logs/2026-11-18-champions-gear.md): name the foes
  apart in memory (the creature record's name, `game.CREATURE_NAME`, 16 bytes: the champions are
  all "Champion"; `foeset.py C name=S` writes it, logs/2026-11-23-ravager-weapons.md: a tripped
  foe's lost turn seen that way), put the others at 1 HP and the one wanted at 200 (`foeset.py C hp=N`, by the
  combatant number `foeset.py` lists), then `KEEP_HP=1 HEAL=1 sh fightout.sh` (the foes' HP kept,
  the party healed each pass): the party's Tab + Return kill the rest and then strike the one, each
  line its "target AC". Never save after.
- **One foe's attacks on the party** (logs/2026-11-18-champion-chill-arrows.md): name the foes apart
  as above (a loop over creatures 6-11 writing `game.CREATURE_NAME` through `live.py`'s `g.write`),
  Paralyze every other foe (`foeset.py C eff=34`), the one wanted at 200 HP, then `passn.sh 1` and
  `healparty.py` a pass at a time until the dice log has its "NAME attacks" lines: the elf champion
  shot at Cermak on the third pass, 2 shots. In the champions' bout the elf is combatant 45
  (creature 10, a level 7 fighter). **The dice log's HP lines can lag a hit** when two hits land
  close together (a weapon's spell's damage put on the next arrow's line): add up the "hits for"
  and spell damage lines, not the "now N/M HP" ones.
- **Seeing foes attack, without killing them** (logs/2026-11-05-champions.md): not `fightout.sh` (it
  puts every foe at 1 HP); pass the party's turns instead (rule 8), stopping once the dice log has N
  more "attacks NAME" lines (`passmiss.sh` does it for a miss, then drags the view and takes a
  shot). Between waves click the messages and walk about in the arena (staying brings more fights).
  It can lose the whole party ("YOUR PARTY HAS BEEN DEFEATED"; a level-1 party loses to the
  champions): have a save to go back to.
- **The ambush defeats the party when turns are only passed** (from `fountain-user`: a Templar's
  Hold Person, the archers): paralyze every foe first (`foeset.py C eff=34` on each, 17 to 47
  there, more coming as the guards are sent), free one with `addeffect.py del C 34` to watch its
  turns. **Archers crossing out the caster's icons every turn** (hit before its turn): the same,
  Paralyzed on each foe that shoots; then the turns come clean. Paralyzed foes also fail every save
  (handy for a failed save on demand). With every foe held, Seneca's backstab: [below](#foes-in-a-test-fight).
- **A memory-edit hold lasts only until a real one reaches the foe** (logs/2026-11-20-paralyzed-ends-oddity.md): an effect put on a creature that has it already takes the
  old record's place, with the new spell's time. Rainbow Pattern's area (no save line: a held foe fails
  without a roll) or a Hold Person on a `foeset.py`-held foe gives it a timer, and it acts again when
  that runs out (the dice log: `..., in place of the one it had`, later `Paralyzed ends on`). Keep holds
  and areas off foes that must stay held, or run `foeset.py C eff=34` again after. **With the whole
  party Paralyzed and the foes held, the game plays the rounds through in a blink**
  (logs/2026-11-20-round-one-oddity.md): no jump, but one round after another, 60 s each on the
  clock, every turn skipped, a tenth of a second for six rounds, until a hold ends; the dice log
  says `Rounds 4-5 go by at once: no one in the fight can act`. A watcher sampling every 50 ms
  sees only the clock leap. **Getting the whole party held for real**: Lex's Rainbow Pattern
  (`spellsetup.py 0=9 2=9 50`, wizard level 4, the only icon 176,59) at the floor among the party
  (158,148), a second one the next round if he is still free, then `passn.sh 1` a pass at a time
  while a count of the party's 34 records (a few lines over `live.py`) is under 4: each member saves
  at its turn's start; each of three loads had all four held within four rounds (the pattern lasts
  2d3 rounds: once it is gone, load again).
  **Untimed holds on both sides (`addeffect.py N 34` on the party, `foeset.py C eff=34` on the
  foes) never end by themselves**: the blink then runs at about 190 rounds a second until a hold is
  taken off by hand, the dice log's ring overruns ("N rolls came too fast to record"), and the
  game's turn (`state.py`'s `turn`, `gd.whose_turn`) stays the same through it, so nothing waiting
  for the turn to change fires (logs/2026-11-20-open-prs-checks.md). For a short burst take one
  member's hold off within a second of passing the last free turn. The helper keeps the
  fight and round it is in: `symread.py initiative_fight initiative_round` (the first word of each).
- **Held foes are hit automatically, for normal damage** (the rule `held_hit`,
  logs/2026-11-10-held-damage.md: the dice log's `Paralyzed: hit automatically` under the attack).
  So a to-hit test needs a free target (the rule is always on, and DSCLOG has no off path for it:
  no memory edit turns it off). **A Paralyzed target gets no save line from Hold Person** (it fails every
  save; the game logs only "gives Paralyzed"): free it first (`addeffect.py del C 34`).
  **Hold or Charm Person on a thri-kreen or a monster** is spent with no save (the game takes races 1-7
  only): the dice log says `... is a thri-kreen, not a person -> unaffected`. For a test on a non-person,
  set a foe's sheet race (+18h) to 8 in memory (logs/2026-12-08-hold-person-thri-kreen.md).
  **Every other immunity** (Free Action, WIS/INT 19+, undead, a Minor Globe, a 5th-level fire cleric) is
  also spent with no save, and the dice log says why (dsloader/immunity.py, aimed one-target spells only:
  a cone's or an area's [BP+8] is no creature). To test one: `foeset.py C eff=21` (Free Action),
  `eff=26` (Englobed), `race=9`, `cls=3,0,0 lv=5,0,0`; WIS is the creature's +22h + 4
  (logs/2026-12-08-spell-immunity-lines.md). **Never delete an effect with a timer** (a real spell's
  Paralyzed: `addeffect.py del` leaves its timer in the event queue) and play on: the game hung at the next
  foe's turn. Delete only effects foeset/addeffect put on (handle 200+, no timer).
- Seneca is a **Poisoner**: each of her weapons' first melee hit in a fight also poisons (10, no save
  for a held target: the log's `is poisoned by the hit` line), landing about 0.5 s later, after her
  next swing's line; a weapon's later hits that fight don't. Her Hayneedle is in the left hand,
  Shadowseeker in the right (logs/2026-11-14-quiver-turn.md part 6). To check a weapon's own
  damage, free the target (`addeffect.py del C 34`) or use a member who isn't a Poisoner, and read
  the "hits X for N" line.
- **Seneca's backstab round on demand** (logs/2026-11-19-backstab-str-line.md): from
  `fountain-user` with every foe held, `passuntil.sh 3`, the Templar (41 HP) freed (`addeffect.py del 25 34`),
  Tab + Return: she backstabs only when the dice log has both `hides in shadows ... -> hidden` and
  `moves silently ... -> unheard` (about half the loads; `heard` or `seen` gives plain attacks), so
  loop the load until the dice log has `BACKSTAB`. Her round is the Hayneedle (left hand) first,
  then one or two Shadowseeker swings, **all in one call of the attack routine**: a later swing's
  frame shows what the first left behind.
- **An attack's frame** (the same log): a copy of `rolog.py` (in the scratch folder) printing
  `e.parent_local(-N)` under each dice-log line with ` attacks ` in it gives the attack routine's
  locals at the roll: [BP-20h] the THAC0 before [BP-8] (the weapon's and specialization's), [BP-1Ah]
  from behind, [BP-24h] the backstab, [BP-22h] the attack's number in the round. The way to tell a
  wrong THAC0 from a log that only names a part wrong.
- **An ordinary attack from behind on demand** (the same log; a memory edit, never save): the
  game's from behind is the target's facing byte (segment DS - 4356h + 37BDh, **+5Bh + creature**,
  the creature's number, not the combatant's; 255 none yet, set by the first attack on it) equal to
  the attacker's direction to it (DS:494Ch after the attack, also the attacker's creature +38h).
  Let the member attack the target once, read DS:494Ch, write that into the target's facing byte
  before the member's next turn (standing where it was), and its next round is from behind.
- **Hidden members** (logs/2026-11-05-fight-test.md): Cilla, thief level raised to 12 in memory,
  hides at 95. Hidden, Tab + Return walks the thief up and backstabs; it is drawn solid from the
  blow on. The see-through drawing: [see-through figures](RESEARCH-PICTURES.md#see-through-figures).
- Foes and effects written in memory (`foeset.py`, `addeffect.py`, `effects.py`, `kinds.py`, a
  foe's saves, level and class, Psionic Blast without a blaster, held targets on any roll):
  [fights and foes in memory](RESEARCH-MEMORY.md#fights-and-foes-in-memory).
- **A birthday in the dice log** (logs/2026-12-16-tyrian-birthdays.md): `tyrcalendar.birthday_clock(tyrcalendar.birthday(NAME,
  RACE))` is the clock of the first one; `clockset.py` to it less 300 s (a long jump, no birthday), 2 s, then to it
  plus 60 s (a steady look across it: the line). Either game (`--sequel` for Wake of the Ravager). A talk box or an
  open screen stops the clock, so write twice rather than wait. A memory edit: never save after.
- **A rule of the hour in a test fight** (logs/2026-12-06-day-night-rules.md): `gameclock.py HOUR` moves the
  game's clock (a memory edit, never saved) and prints the KIT_OUTDOORS byte the Loader writes a second later
  (10h night, 20h a map open to the sun, 40h dark, 80h starlight from 00:00 to 03:00): the slave pens at 23:00
  give 70h, at 01:00 F0h. The night's `-1 moonlight` / `-3 starlight` needs a race without infravision:
  `fountain-user`'s Ester is an elf, so make her race 1 in memory (sheet +18h) for the shot; the Templar carries
  a lantern, so he is lit: write his `WORLD_PROFILES` byte 0 for an unlit target (logs/2026-12-09-night-visibility.md).
  By starlight (KIT_OUTDOORS 80h) such a shot at an unlit target isn't made at all: the click does nothing while the
  pointer still shows its chance; write the byte 82h (lit) and it shoots. In the sequel `WORLD_PROFILES` is at the
  tail + 624h (SL's + A46h), and a map thing's number is not its creature's (the opening's Draxans: things 21-27,
  creatures 31-25); one `xdotool` click into the window first, or `ravclick.py` can't move the pointer.
  **A band's light** (`npclights.SL_BANDS`/`RAV_BANDS`: one in three of a kind's people): the Tyr ambush's three
  Draxans (object 204) give one torch; the warrens' six thugs (`warren-gate`, object 64) two. A bearer gets its
  profile byte only while on the draw list, so walk up to it before reading (logs/2026-12-09-night-visibility.md).
  **The opening show's Defiler** (`npclights.SL_SHOW`, logs/2026-12-13-opening-defiler-torch.md): creature 6,
  object 296, side 1, while the party's leader stands on side 4 (`rings.SIDE_NEUTRAL`) for the whole show; in the
  arena's own bouts the party is on side 1. If he dies, `bodyitems.py` straight after the show lists his body's
  Bone Dagger and Torch (thing 306), which the party loots after the waves.

- **Where a creature not of the party keeps its things**: as the party, worn things in its first item
  list (+08h, the one the AC routine counts), weapons in the second (+0Ah, the ones it fights with). A
  survey (each creature's three lists, each item's slot and type, against `pickpocket.list_for`) shows
  any out of place: Kalzith's robe, cloak and quarterstaff were, 2026-12-14. The game caps no AC (a Look
  box read -11).

### An archer's shots

- **A Computer Control archer in Wake of the Ravager**: [its recipe](RESEARCH-RAVAGER.md#its-fights).
- **An archer's shots and its turn** (logs/2026-11-14-quiver-turn.md): `shotinfo.py [MEMBER]` lists
  the foes on the screen with their places (click about 10 pixels above the feet in attack mode);
  `turnwatch.py MEMBER SECONDS`, started in the background just before the click, prints each
  change of whose turn it is and the member's turn bytes. **An attack command spends the turn
  unless it kills its target**: against one still standing the turn passes after the shots
  whatever is left; a kill with attacks left keeps it (walk, ready, strike again). For a kill on
  demand, `foeset.py C hp=1`. **Arrows set in memory must be set before the fight starts**
  ([arrows in memory](RESEARCH-MEMORY.md#items-in-memory)). With no arrows at all, a click on a far foe
  walks the member up and strikes with its melee weapon instead of shooting.
- **Readying arrows in a fight** (logs/2026-11-14-quiver-turn.md): on the member's turn, I, then
  the quiver (66,26) and a backpack cell (195,26) by clicks; another member's arrows: its portrait
  (20,63 the second), its quiver, the archer's portrait (20,104 the third), the archer's quiver
  (a same-kind stack merges). Escape, then `pointer.py attack` again: **closing the inventory leaves
  the pointer in walk mode** (DS:11B8h 1), and a click then walks. **A stack made in memory
  (`npcitems.add_to`) never shoots**: test readying with the game's own items. After a volley at a
  target still standing, a second shot at it that turn does nothing even with arrows readied (not
  yet understood).
- **An archer's test fight in one step**: `sh tofight.sh N` loads `fountain-user`, gives Ester N
  arrows (`setarrows.py MEMBER N`, before the ambush starts), starts the fight, holds every foe and
  passes to Ester's turn; the Templar is at screen (240,144). `ammodump.py` prints the archers' item
  records. **The floating arrow count** (the quiver's) shows for about a second in `shot.sh` grabs
  half a second apart (crop round the figure and montage them).
- **The large dice in the item box**: I on the fight's first turn opens the member whose turn it
  is; a portrait (20,104 the third) shows another; a right-click on the right hand (66,92) opens its
  item box (crop `-crop 110x80+70+60`, scaled 200%). The inventory's weapon block (Ester's bow and
  two long swords, its worst case) ends at y 162 and the panel's stone at about 176: no room for
  more lines. **No weapon name is wider than "+1 Shadowseeker"** (82 pixels, the panel's whole 82;
  "+3 Dag's Dagger" the same; measured in the game's font, `art.GameArt(GAME).font`).
- A weapon or a rule tried in a fight by a memory edit (a weapon put on a member, a named weapon, a
  shot with a weapon put in memory with `setitem.py`, melee reach, grand mastery, a rule by size):
  [items in memory](RESEARCH-MEMORY.md#items-in-memory) and [fights and foes in
  memory](RESEARCH-MEMORY.md#fights-and-foes-in-memory).

### The chance to hit against the swing

- **The chance to hit against the swing** (logs/2026-11-17-hit-chance.md): from `fountain-user`
  (nobody held, so the d20 counts), on a party turn `sh tabhit.sh` presses Tab, prints the dice
  log's `Chosen with Tab` line (the Loader's prediction), presses Return and prints the attack's
  lines (`needs N+`, THAC0 and the target's AC); `tabhit.sh 1 nohit` only chooses. `python3
  hitcheck.py [ATTACKER]` prints what a number is made of for every enemy (the squares between,
  the target's facing, the AC from the front and from behind, THAC0 by weapon); it is not the
  session's Loader, so it has no dance, Wild Fighting or AC gap (Ester read 1 off there while the
  Loader agreed with the game). The fountain's party: Lex 0 (short sword, bow), Jenna 1 (two long
  swords, bow; hides as a Stalker), Ester 2 (two bone long swords, bow; a Battle Dancer), Seneca 3
  (Shadowseeker +1, Hayneedle +1, sling; hides). The Templar there wears a Ring of Protection +1
  (AC 4, 5 from behind) and bone brigandine; the Guards are AC 10.
- **What the fountain's fight showed of the game's attack**: the weapons swing in the order of the
  creature's item list (the left hand's often first: Seneca's Hayneedle, Jenna's obsidian sword),
  and that first one is the backstab; `REAR_FRESH` (#116) judges each swing's "from behind" on
  its own; a target's facing (a byte a creature at +5Bh of the round's segment, FFh for none) is the
  way to its round's first attacker, 0 north and on clockwise.
- **A shot on a turn where Tab was pressed**: Tab scrolls the view to the chosen enemy by DSCLOG's
  pan, which `state.py`'s camera doesn't show, so a click worked out from the camera misses. Take
  a grab (`shot.sh`, the panel hidden with `panel.sh hide`: it covers the bottom right) and click
  the figure about 8 pixels above its ring, with `pointer.py attack X Y` first (X, Y bare floor).
  **Move the pointer with `xdotool mousemove`, never with a click on the floor**: with the walk
  arrow a click walks the member and spends its Move.

### The chance to hit under the pointer

- **The label against the swing** (logs/2026-11-18-hit-chance-hover.md): from `fountain-user` on a
  party turn, `sh hoverhit.sh C [attack]` puts the pointer on enemy combatant C's figure (the walk
  arrow, or the attack pointer), prints the label the Loader floats over it (`hoverlabel.py`,
  which reads the text back from DSCLOG's slot by its ink mask), clicks and prints the attack's
  lines. `hoverlabel.py X Y` or `foe C` only moves the pointer and reads; `watch SECONDS` prints
  the slots whenever they change (a label going, "Miss" taking its place, flicker), started in the
  background just before a click. `hovercost.py SECONDS` counts the map's loop passes and the
  frames shown, `hovercost.py loader` times the Loader's look.
- **Where to point**: `foepos.py`'s place (10 pixels above the feet) is the front figure's where
  two overlap (the game's finder takes the first picture with a pixel there, from the front): a
  back one's head is 22 to 25 pixels above its feet. Between a half-giant's legs there is nothing.
  The thing the game has under the pointer is DS:0BCBh (`hoverlabel.py` prints it).
- **Never bring the pointer to the screen's edge** (x 318 scrolled the view 480 units in one
  probe, and every place worked out from the camera was then wrong): drag the view back with
  `scroll.py`, the pointer in the middle first.
- **After restarting the dice log in a fight** its Loader has not seen the round's dance, Wild
  Fighting or the AC gaps: a Battle Dancer's number is 1 off until her next dance. Compare on
  another member, or wait a round.
- **A click that walks a member out of Move** opens END <NAME>'S MOVE (no label then: a menu is
  up); Escape closes it and a click on a foe next to the member still attacks.
- `panel.sh hide` can print "panel hidden" with the panel up and empty: look at a shot, and press L
  by hand (`xdotool key --window W l`).

## Casting spells for a test

**A spell's picture in one minute** (logs/2026-11-19-final-audit-memory.md): `fountain-user`,
`dismiss.sh` (the ambush starts, Lex's turn), then on Ester's turn U, her priest icon at (194,59)
(Curse: the aiming ring comes up) and a click on the Templar standing on the view's right
(`foepos.py`: screen 224-240,134; click 6 pixels above: 10 above said "no creature there" for
Magical Stone and Hold Person, 2026-11-19, while 6 above hit). Lex's first wizard icon (176,59) is
Shocking Grasp, a touch spell: "too far away" from there.

**An area spell over creatures** (logs/2026-11-29-trails-and-exp.md): the same start, a trail
spell (Stinking Cloud, Web, a Wall...) cast on the Templar. **The view moves to the next turn
about 0.7 s after the cast**, so grab within that (a later grab showed the next combatant and no
cloud). A control run of a Loader patch: set its replacement to its original bytes for the run,
restart, play the same steps, then put it back (`git diff` empty before the commit). Clouds and their
saves looked alike with and without `area_over_figures`; what it changes is the area's pieces on
the squares creatures stand on (lasting areas and walls), which one cast does not show.

From `fountain-user` clicked into Pehtucl's ambush (logs/2026-11-08-manual-spells.md):
`spellsetup.py 0=9 2=9 hp=200` teaches the spells, fills every slot and sets each of the member's
casting classes (any place) to level 9 (Lex, #0, is the preserver there, Ester, #2, the priest), and
prints the pages the LEVEL button will offer (`0 Wizard: LEVEL pages [1, 3]`); `hp.py 150` keeps the
foes up. Teach `spellsetup.py` the spell number, not the SPIN chunk (the spell + 1); spells it
teaches outside the caster's spheres it names ("cast at level 0"). Then:

- **The basics**: open the USE button (24,17), page to the spell (LEVEL at 196,171), click its icon,
  then the target. A plain click on the icon closes the screen and gives an aiming pointer with the
  spell's range drawn as a ring of beads; a click on a figure inside casts. Out of a fight (U, the
  caster's portrait, e.g. Cermak 66,108) the target is a portrait on the same screen: the icon
  (177,59 the first), then the target's portrait (Gerakis 66,62), and the dice log says it ("Cermak
  gives Enlarged to Gerakis"); no name floats, the screen covers the map. Check the dice log for
  the spell's line before going on. If none appears, look at the screen: usually a menu left open,
  the wrong spell page, or no Move or slots left. Try Tab + Return at the targeting step before
  clicking a figure. In a fight U opens the USE screen for the one whose turn it is.
- **The USE screen remembers the spell level page** each caster was last on: the LEVEL button is
  at **(196,171)** (not y 187) and steps 1, 2, ... 5, 1; shoot the page before clicking an icon.
  The arc at (266,171) is RETURN TO GAME. Icons are about 18 apart, five a row: x 176, 194, 212,
  230, 248; y 59, 77, 97; in spell-number order of the spells known at that level (`gd.spell_level`).
  Hover an icon for its name in the bar at the bottom (y 182-194).
  Wake of the Ravager's USE screen: [its recipe](RESEARCH-RAVAGER.md#its-spells).
- **The LEVEL button skips levels with nothing known** (or no class slot, or past the caster level's
  cap); the USE screen opens on the kind with slots (PSIONIC when a member has no wizard or priest
  slots), the kind button (CLERIC/MAGE) at 150,171: Lex at preserver 10 with only 3rd-level spells
  known went 1 to 3; at preserver 4 it stayed on 1 (no 3rd-level spells at that level: the least for
  Flame Arrow is 5). spellsetup.py prints the pages and warns when a human's second class counts 0
  ([the game's rule for the pages](RESEARCH-MEMORY.md#spells-and-powers-in-memory)). A stuck button means
  a caster level of 0 or 1: check what else was written to the sheet ([the one time it
  stuck](HISTORY.md#the-level-button-that-stuck)). **The first click after U opens the screen was
  lost twice**: shoot the page after each LEVEL click.
- **Aimed spells** close the screen and give the aiming pointer (a ring of beads, or a box for an
  area); a click on a foe's figure casts. Harmful aimed spells are refused on the party ("can't
  cast X there: not a creature that spell can be cast on"), and "no creature there" means the
  click missed the figure: click lower, on the body (zoom a shot). A cast that logs nothing but
  takes a slot was a click beside the figure: aim from a zoomed shot. **Touch spells** (record
  +0Ch 3 or 5: Free Action, Ironskin, Blood Flow, Cure Light Wounds, Remove Paralysis...) keep
  the screen up and wait for a **portrait** (66,62 / 112,62 / 66,108 / 112,108): their icon
  "does nothing" until one is clicked, and through a portrait even Blood Flow lands on the party.
  Self spells (Minor Spell Turning) cast at the icon's click.
- **A cast that leaves the aiming pointer up holds the turn** (logs/2026-12-15-dwarf-halfling-saves.md): after a
  cast, G on that member said "Ester GUARDS" again and again and the turn stayed; `pointer.py walk` first, then G.
  **A foe's race for a saving-throw test**: `foeset.py C race=2 con=17` (the sheet's race is shared by its kind);
  DSCLOG's `race_save_count` counts each racial bonus given. A touch spell's miss ("touch attack ... MISS")
  spends the slot: cast again next turn.
- **Touch spells: adjacent only** ("too far away" from two squares, diagonally too): click a floor
  square beside the target with the walk arrow on the caster's turn, then cast in the same turn (it
  worked with Move left) or the next. Moving a combatant in memory (DS:669Dh + 32n) moves neither
  its figure nor what a click finds.
- **Crossed-out icons**: a caster hit just before its turn ("YOU WERE HIT" in the bar) has every
  icon crossed for that turn; plain again the next round. Clicks on them do nothing, and RETURN TO
  GAME then a map click walks the caster instead. A caster hit before its turn can also fail to
  cast with its icons plain: try again the next round. Archers doing it turn after turn:
  [paralyze them](#foes-in-a-test-fight).
- **Cancelling an aim**: a right-click while aiming cancels, and passes the turn. **Escape
  while aiming** cancels the aim but opens EXIT GAME? (CANCEL 125,116), and that CANCEL leaves the
  aim up (the next map click casts at it). Escape on the USE screen is safer. Hold Person's pointer
  stays up for its next target after a cast.
- **A spell outside the caster's spheres is cast at level 0** (logs/2026-11-08-touch-level-and-hd.md):
  the USE screen lets it be cast, but its time and damage count only classes sharing a sphere with
  it ("caster level 0", taken as 1): set a class of that sphere in memory. In `pens-after-arena`
  Cilla is an earth druid (Ironskin, Free Action, Quicksand) and K'ratchek a fire druid (his priest
  levels move with the sky: K'ratchek counts as a Wasteland Seer). Out of a fight, U then Cilla
  (108,108), the CLERIC/MAGE button (150,171) switches the spell kind; an aimed summon there did
  nothing (red no-sign). In a fight a summon keeps no effect timer (effects.py shows none) and no
  "lasts" line. The detail: [spells and powers in memory](RESEARCH-MEMORY.md#spells-and-powers-in-memory).
- **Range**: Cloudkill at about 230 map units said "too far away"; at 80 it cast. Rainbow Pattern
  and Cloudkill are areas that stay: Rainbow Pattern (2d3 rounds) made Lex, Jenna and Seneca save
  each turn and paralysed some, so aim them away from the party; Cloudkill near the party: raise
  the party's levels in memory first (6 and up only take damage). Flaming Sphere cast at a foe two
  squares off struck the caster; farther off it took a slot and logged nothing.
- **Without `spellsetup.py`** (logs/2026-11-20-f10-after-spell.md): Ester's level-1 page is Bless
  (176,59), Curse (194), Cure Light Wounds (212), Cause Light Wounds (230), Entangle (248);
  Invisibility to Undead (176,79), Protection from Evil (194), Remove Fear (212), Cause Fear (230).
  **Entangle's aiming box is as wide as half the view** at the ambush's start and took the party in
  wherever it was put (2026-11-21): cancel with a right-click (the turn stays the caster's). Bless
  aimed at a member (Jenna, 170,140) blesses those near ("Ester gives Blessed to Jenna, Ester").
  Lex's: Shocking Grasp (176,59), Erdlu Claw (194), Reflected Image (212, a self spell: cast at the
  icon's click), Friends (230). Hover an icon and shoot to read its name; the first hover after U
  can show nothing.
- **Ester's pages in `fountain-user`** (after `spellsetup.py 2=9`; logs/2026-11-19-final-audit-fixes.md):
  level 1's second row, second icon (194,79) is Magical Stone; LEVEL (196,171) to level 2, whose
  second row's first icon (176,79) is Hold Person (a spell save on a free target).
- **Haste on the whole party** (logs/2026-11-20-open-prs-checks.md): `spellsetup.py 0=9 29`, on
  Lex's turn U, LEVEL to page 3, the icon (176,59), a click on a member: one cast hastes all four,
  each with the Loader's system shock roll and a year. Cast again the next turn, the dice log says `Lex gives Hasted to ..., in place of the ones they had`, with no ageing.
- **Several casts a slot**: Magical Stone gives three throws a casting (the stone pointer comes
  back; the turn ends after the third). With the manual's spells
  (logs/2026-11-09-turn-undead-meteors.md), Minute Meteors gives five casts a slot (the pointer
  comes back after each, as Magical Stone's), each with its attack line (`+2 Minute Meteors`), and
  Flame Arrow one cast for every five levels (2 at preserver 10, 3 at 15, 1 at 9), each 5d6 with no
  attack roll. Click the target once per cast, 4 s apart.
- **Color Spray** (preserver 1, its icon first on Lex's page in `fountain-user`) can catch a
  member beside the figure clicked. **Hold Undead** (preserver 3) aims with the spell's icon as
  the pointer, takes a second click for another target, and logs "lasts N rounds" for each
  landing even on an immune target (then nothing more: no save, no effect). For a level-1 test
  spell: Ester's Magical Stone, `spellsetup.py 2=9`, the priest page's second row, second icon. An
  Arena Guard off the right edge was in reach.
- **Saves in the dice log**: a "cannot save" is the save's -100 (a natural 20 is shown first and
  saves); a natural 1 is shown before it too. Since `save_signed` (always applied, in no switch) a
  "cannot save" fails ([it used to save](HISTORY.md#cannot-save-used-to-save)). Look at the effect
  or the HP, not only the save line.
- **A curse on a party member, and its cures** (logs/2026-12-06-bestow-curse-remove.md): Ester's
  priest level 3 page in `fountain-user` holds Remove Curse (176,97), Bestow Curse (194,97) and Remove
  Paralysis (212,97); Dispel Magic is (176,79) there, and Lex's (26) the first icon of his level 3.
  Bestow Curse is refused on the party: the target's creature +1Dh/+1Eh made 2/2 (a foe's) takes the
  click, as for a power (put back at once), and it reaches only a square beside the caster (diagonally
  too). With `bestow_curse_until_removed` (2026-12-06, logs/2026-12-06-bestow-curse-until-removed.md)
  the curse has no timer (effects.py: `secs None`); in the game's own it lasted 0 rounds, so to test
  that build give Cursed in memory: `addeffect.py M 12 104` (untimed; the Effects screen's portrait says
  Cursed, the member's attacks log `-1 Cursed`). Remove Curse (a touch: the portrait) ends it (`Cursed
  ends on X`); Dispel Magic rolls for the other effects and none for Cursed; a Bless puts Blessed on
  beside it. The game's own: Remove Curse left it, Dispel Magic and Bless ended it. A failed save on
  demand: Paralyzed in memory (`addeffect.py M 34`) before the cast; the side byte for the click:
  creature +1Dh/+1Eh (a member's 1/0) made 2/2, put back after. **Hide the combat log panel first**
  (`panel.sh hide`): Seneca and Ester stand under it in `fountain-user`, and the aiming click lands on
  the panel. **Pass turns with `passto.sh N`, not a Q/E loop**: in Shattered Lands Q is a thief's hide
  in shadows and E the Effects screen, so the loop stalled on Seneca's turn (Q, E is the sequel's).
- **Spells rolling to hit** (logs/2026-11-08-spell-to-hit.md): each missile
  or hostile touch spell has a line `X's SPELL at Y: [touch ]attack d20 = ...` after its damage
  roll; each of Magical Stone's three throws rolls. Hits on demand and a weapon's spell on a hit:
  [spells and powers in memory](RESEARCH-MEMORY.md#spells-and-powers-in-memory).
- **Turn Undead** (logs/2026-11-08-turn-undead.md): U (in a fight it opens the USE screen for the
  one whose turn it is; the click at 24,17 opened the inventory), the TURN UNDEAD button at
  (158,146) with a slow press (out of a fight the thief's purse is beside it, at 176), then the
  aiming box: a click on the undead's figure. Each use ends the turn; out of a fight it starts one.
  The turning's box takes every undead it reaches: four Arena Guards stood together off the right
  edge of `fountain-user`'s view; `scroll.py -150 0` in the fight brought them on, the aim then
  showed a ring of beads (the range), and a click inside it took all four. A turned undead walks
  off and doesn't attack. Kalzith's pen (`route.py 1592 584`, then `route.py 1560 880`) puts the
  party beside him for a turning, and the aiming box reaches him there (the guards west of
  Kurzak's stop are behind a wall: "no line of sight"). A cleric and undead made in memory
  (`turnsetup.py`): [Turn Undead in memory](RESEARCH-MEMORY.md#spells-and-powers-in-memory).
- **A power out of a fight** (logs/2026-11-15-kit-rebalance-checks.md): U, the user's portrait,
  the kind button (150,171) CLERIC/MAGE -> PSIONIC (the P-METAB powers then: Animal Affinity 176,59,
  Energy Containment 194, Life Draining 212, Cell Adjustment 230), the icon, the target's portrait.
  A failed power check costs 2 PSP and logs "psionic power check fails"; try again. In a fight U on
  the member's turn opens the PSIONIC page; icons in power order; Adrenalin Control and Cell
  Adjustment then take a portrait.
- **Spell arrows** (a Spellarcher): the USE screen on it shows, under its spells, a button for each
  touch spell it knows (Chill light blue, Shocking blue: 157,147 and 176,147 with those two; no
  Burning Hands button); a slow press makes one arrow ("makes one of the shocking arrows in the
  pack (1 of 24 now)") and **closes the screen** (an Escape after it opens EXIT: SAVE GAME?). With
  wooden arrows in the quiver the new stack goes to the pack: swap them in the inventory (quiver
  66,26, a backpack cell). **In the sequel** the same buttons and places ([spell arrows made in
  the sequel](RESEARCH-RAVAGER-RECORDS.md): the party to ADD again at every start, the way out to a fight, the quiver).
- **A spell's description box**: U, a member's portrait (Cermak 66,108; the four are at 66,45, 110,45,
  66,108 and 110,108), then right-click a spell's icon (five a row, 19 apart: x 176, 195, 214, 233, 252, y 59,
  the second row y 78; measured 2026-12-14, logs/2026-12-14-new-spells-mid-game.md) and left-click the box to
  close it; the pointer on an icon shows the spell's name in the bar at the bottom. In a fight the same on the
  USE screen (Fire Shield's and Cat's Grace's, logs/img/2026-11-09-group-3-*.png); a known bit or
  `spellsetup.py 0=10 44` first. **All six new wizard spells known**: `sheetbyte.py M 0x45 or0xF8` and
  `sheetbyte.py M 0x43 or0x80` (Friends' bit is the kit byte's); **a new 6th-level priest page**:
  `spellsetup.py M=12 200` for a cleric or druid, then LEVEL (197,171) five times. Friends, which works on
  its caster, was cast by the left-click on its icon alone ("FRIENDS" under the portrait at once; the SPELLS
  LEFT line caught up at the next click on the portrait). Seven
  lines fill the box: an eighth spills over its edge, so check a lengthened text in the game (the
  box's limits are in [new
  spells](../obsidian-edition/DEVELOPMENT-CONTENT.md#new-spells-wizard-and-6th-level-priest)). Doc
  panels like `new-spells.png` are 148x90 crops of `shot.sh`'s 320x200 picture at (85,52), scaled 200%
  (2026-12-08: the box is x 88-229, y 56-138 whichever icon opened it; the pointer moved off, the box stays).
- **A power aimed at a party member**: the game refuses a member as a power's target: "can't cast X
  there"; the member's creature +1Dh/+1Eh made 2/2 (a foe's) takes the click ([the defence modes'
  play](logs/2026-12-04-psionic-defence-modes.md)). Wake of the Ravager's side, and aiming a spell in
  its fights: [its spells](RESEARCH-RAVAGER.md#its-spells).

### Rests for a test

- `pens-fire-count4`, `ringrest.sh`; each rest test from a fresh load (two rests bring Kurzak's
  call, and his patience runs out). `setmem.py` sets HP (negative too, with status 3 for Out Cold),
  PSP, a power known (`power=1:13`, K'ratchek's Cell Adjustment) and DSCLOG's rules; K'ratchek (a
  druid there) knows Neutralize Poison and has a 4th-level slot. The rest's dice-log lines: `At
  rest: ... casts ...`, `X rests 8 hours: +3, +6 (CON 22) = +9, now 19/54 HP`; CON 20+
  regeneration's +12 for the 8 hours then follows as an HP line. Where the ring is and how the call
  comes: [resting in the pens](ROUTE.md#resting-and-kurzaks-call). An effect given in memory before
  a rest (`addeffect.py`, `restfixmem.py`): [fights and foes in
  memory](RESEARCH-MEMORY.md#fights-and-foes-in-memory).
- **Rest after rest**: `loadsave.sh rest-no-call-user`, then `resthere.sh 205 120` as often as wanted (no
  call from Kurzak there). `restvars.py` (`--rav` for the sequel) reads the rest pass's `rp_level` (each
  member's casting level) and `rp_best` afterwards. **A ranger for it**: `kitset.py M 13 LEVEL KITBYTE`
  (13-16 the ranger by sphere; the kit byte 0 plain, 1 Stalker, 2 Justifier, 3 Seeker), `sheetedit.py M
  flags=0x200`, and `knownbyte.py M 71 1` (the creation screen marks a ranger's sphere spells known, 01h, as a
  priest's; a member turned ranger in memory has none). One rest gives it its slots, the next has it cast
  ([the log](logs/2026-11-30-ranger-rest-cures.md); the sequel's side: [RESEARCH-RAVAGER.md](RESEARCH-RAVAGER.md)).

## Memory edits for a test

The game's records and how to write them for a test are in [the research recipes' memory
edits](RESEARCH-MEMORY.md#memory-edits-for-a-test), by subject. Never save after any of them (rule 8). The
tools, and where each is described:

| Subject | Tools |
|---|---|
| [The party and the map's people](RESEARCH-MEMORY.md#the-party-and-the-maps-people) | `itemlists.py`, `party.py`, `sheetedit.py`, `thief.py`, `award.py`, `kitset.py`, `scrolltest.py`, `npcgear.py`, `thingsfree.py`, `arenatrip.sh` |
| [Items](RESEARCH-MEMORY.md#items-in-memory) | `itemedit.py`, `setitem.py`, `specset.py`, `setarrows.py`, `ammodump.py`, `sprites.worn`, `ring.unlink` |
| [Fights and foes](RESEARCH-MEMORY.md#fights-and-foes-in-memory) | `foeset.py`, `addeffect.py`, `effects.py`, `kinds.py`, `restfixmem.py`, `setmem.py`, `turnwatch.py` |
| [Walking square by square and F10](RESEARCH-MEMORY.md#walking-square-by-square-and-f10) | `movestate.py`, `squarewalk.py`, `squaresweep.py`, `squarecost.py`, `f10watch.py`, `addeffect.py` |
| [Spells and powers](RESEARCH-MEMORY.md#spells-and-powers-in-memory) | `spellsetup.py`, `turnsetup.py`, `powers.py`, `setmem.py power=` |
| [Creation and levels](RESEARCH-MEMORY.md#creation-and-levels) | `creationscores.py`, `sheetscore.py`, `sheetinfo.py`, `gearpoll.py`, `foeset.py C int=` |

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
  `import -window root`. A tab click leaves a focus ring on the pane's last button (the Dialogue tab's
  Clear): click in the text before the grab. With the window at 0,0 the tabs are at y 132 (Memory
  tools x 1017, All fields 157, Dialogue 744). The window's dice lines never hold "Step forward" (the
  Dialogue tab has it): wait for "Fight over" when the window, not the text dice log, writes
  `dice.txt`. A script that sources `env.sh` from outside `playtest/` sets `PT` first.
- A spell's description box and the doc panels of spells: [casting
  spells](#casting-spells-for-a-test).
- **The game's mouse after the Loader's window took the focus** (logs/2026-12-08-log-colours-retake.md): DOSBox
  lets the mouse go, and `click.py`/`boxclick.sh` then move only the X pointer (it runs to the screen's edge; the
  game's pointer stays put, `pointer (160, 100)`). One real click on DOSBox's window (`xdotool mousemove X Y click 1`
  inside it) takes the mouse back. The window started without a wrapper ([`dicelog-readable.png`'s](RESEARCH-PICTURES.md#the-docs-pictures-one-by-one)) writes no `dice.txt`: loop
  `msgbox.sh && boxclick.sh` and look at the window instead of waiting for "Step forward".
- **The party wears its class outfits only with the dice log attached** (2026-11-27,
  logs/2026-11-27-outfit-screenshots.md): the Loader dresses the figures live, so a game started
  without it shows the copy's older looks. Every picture of the party
  comes from a game the kit started (start.sh, loadsave.sh, picstart.sh) or the window attached.
