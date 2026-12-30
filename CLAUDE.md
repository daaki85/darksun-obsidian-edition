# Notes for Claude

- **Before any in-game test** (anything run in DOSBox: seeing a fix work, a screenshot, a play
  check), read the [startup procedure](playtest/PLAYTESTING.md#startup-procedure) of
  `playtest/PLAYTESTING.md` in full and follow it, then the guide's recipes for the job in hand.
  Its tools are in `playtest/`. **After every play**, add everything learned to the guide and commit
  and push: [after a play](playtest/PLAYTESTING.md#3-after-a-play). Keep the summary below in step
  with the guide.
- **The game's bugs left alone**: before a change near one of the addresses in [DEVELOPMENT-INTERNALS.md's
  list](obsidian-edition/DEVELOPMENT-INTERNALS.md#the-games-bugs-left-alone), or one that could reach one of
  them, fix that bug first (the user's ask, 2026-11-29).
- **Code audits**: when the user asks for a code audit / code quality review, use the project skill
  `/thermo-nuclear-code-quality-review` (`.claude/skills/thermo-nuclear-code-quality-review/SKILL.md`)
  and follow it in full.
- **Documentation rules**: follow the [five rules for the manual](obsidian-edition/DEVELOPMENT.md#documentation-rules).
- **Documentation reviews**: when the user asks for a documentation / docs review or audit, use the
  project skill `/documentation-review` (`.claude/skills/documentation-review/SKILL.md`) and follow
  it in full.
- **Before every push or merge that touches the Loader** (`dsloader/`, the patches, DSCLOG/DSCLOG2), run the
  start-up tests on the real game files: `DSUN_SL=/tmp/playtest/inst DSUN_WOTR=/tmp/playtest/rav python3 -m
  pytest obsidian-edition/tests/test_start_files.py` (both games' copies made with no problem: 2026-11-26, a Ravager change stopped every SL
  start). The tests workflow's `game-files` job runs them too, with the whole suite and both games' files (its
  `INSTALL_FILES_TOKEN` secret is set since 2026-11-29; a pull request from a fork gets no secret, and the job then
  skips, passing): run them here first all the same.
- **Game text**: every new or changed line a player reads in either game (talk, replies, narration,
  item notes, messages), Grey Isles or not, follows
  [the writing style guide](obsidian-edition/grey-isles/WRITING-STYLE.md) and its checklist (the
  user's rule, 2026-12-20). Before a line goes in, read the guide in full, not from memory, and run
  each line through every checklist item, including what the speaker knows and would say (13) and
  reading it aloud (14), a game rule stated as speech (15), phrases that repeat (16), a last sentence that says
  nothing (17), a line said after its moment has passed (18), an answer that doesn't fit every reply to it (19),
  what the player will think it means (20), a line anyone could say (21) and a word the games and the manual don't use for that
  thing (22). Then say in the reply and the pull request which checks ran (the user's
  ask, 2026-12-21, after lines went in unchecked).
- **Grey Isles plan**: before any Grey Isles work, read the plan in the private repository
  `daaki85/darksun-installation-files` (`grey-isles/PLAN.md` and each act's design), and update it there by a pull
  request when the plan changes (the user's ask, 2026-12-20). Never copy it into this public repository.
- `playtest/` is outside `obsidian-edition/`, so it never ships in a release zip (the zip is that
  folder alone). Keep it that way.

## Playing the game for a test: the essentials

This is what must survive a compacted chat; `playtest/PLAYTESTING.md` has the rest and wins where
they differ. In the order of [the guide's checklist](playtest/PLAYTESTING.md#2-the-checklist):

1. **The environment**: run the tools from `playtest/`, `export DISPLAY=:55` and `export
   PLAYTEST_WORK=/tmp/playtest` (the guide's `$WORK`; the default, which the shared DOSBox lock
   assumes). The game is `$PLAYTEST_WORK/inst`, from `setup_game.sh`. **DOSBox dies when the
   session sits idle**, and a worker restart takes Xvfb too: after any pause, check `pgrep -x
   dosbox` and `pgrep -x Xvfb`, restart what is gone (a lost Xvfb by hand: `setsid nohup Xvfb :55
   -screen 0 1024x768x24 &`) and reload.
2. **`sh start.sh`** starts Xvfb, DOSBox with the Loader's patched game and the dice log
   (`$PLAYTEST_WORK/dice.txt`); it does not assemble the helpers: run nasm after an `.asm` change.
3. **`sh loadsave.sh NAME`** (it runs start.sh itself) loads a save from `playtest/saves/`
   (`pens-after-arena` the usual start, `fountain-user` for a fight, spell or rule test;
   `saves/README.md` lists them).
4. **The window must be 320x240** (`xdotool getwindowgeometry`): the tools that read a raw grab at
   the game's coordinates (figcheck.py, walkprobe.py and the like) read the wrong pixels at 960x720
   (pixmatch.py's checks sample down, so they would pass).
5. **Check the build under test is in place** (`buildcheck.py`, `dec.py`).
6. **Start the watchdog** (`guard_start.sh` and a Monitor on `guard.log`).
7. **Keep a test log the user can read**, and send it as it fills.

And always:

- **Never fetch the game, Wake of the Ravager or the walkthrough from a public link, and never put a
  link to them in this public repository** (that is piracy, the user's word): they come from the
  user's **private** repository `daaki85/darksun-installation-files`, checked out beside this one
  (attach it with `add_repo` if a session lacks it), and nothing from it is committed here (the
  guide's rule 10).
- **Never cut steps out of a bigger script with sed** (its header may restart the game): use the
  small tools.
- **A game in DOSBox-X** (the Options tab's default engine) is always a game of its own: `PT_DISPLAY`
  and `PLAYTEST_WORK` set, `start_dosboxx.sh /path/to/dosbox-x` (or `dbxadopt.sh` for one the
  Loader started); the tools find it by `$PLAYTEST_WORK/dsun.pid` and read its memory file.
  Give each game its own work folder and display. Startup records its emulator and logger there.
- **A second DOSBox must run under another name** (a copy of the program, as `picpattern.sh`'s
  `dbpat`): some older tools still pick the newest process named dosbox.
- **Escape with nothing open opens the game menu** (F3 and its Exit bring EXIT: SAVE GAME?), and
  **never save after a memory edit** made for a test: the game autosaves after a fight and an area
  change, so set `"autosave": false` and `"quick_save": false` first, or fight with `PT_NO_EDIT=1`.
- **The look pointer pauses the game**: while the eye is up nothing happens (no call, no alarm,
  nobody moving), so a wait with it up waits for nothing. Put the walk arrow back (`pointer.py
  walk 60 150`) as soon as a look is done. Give pointer.py a floor point: its default is inside the
  docked combat log panel, where right-clicks change nothing.
- **Story fights go through `fightout.sh`**; never `killfoes.py` in a fight a script waits on (the
  scripts miss the kills).
- Everything else (reading the game, controls, walking and doors, talk, fights, spells, inventory
  and shops, pictures for the docs) is in the guide's [recipes](playtest/PLAYTESTING.md#recipes) (fights and spells on their own pages,
  [PLAYTESTING-FIGHTS.md](playtest/PLAYTESTING-FIGHTS.md) and [PLAYTESTING-SPELLS.md](playtest/PLAYTESTING-SPELLS.md))
  (Wake of the Ravager's side of them in [RESEARCH-RAVAGER.md](playtest/RESEARCH-RAVAGER.md#the-guides-recipes-in-the-sequel));
  the route through the story (new game, arena, slave pens, Kurzak's call, back to the arena) is in
  [ROUTE.md](playtest/ROUTE.md), the research recipes (memory edits for a test, sounds, the picture
  store, frame rate, the picture and the music device, the game's scripts, DOSBox-X in full, the recompiled program as the target, Wake of the Ravager)
  in [RESEARCH.md](playtest/RESEARCH.md) (an index of their pages), and every tool in [TOOLS.md](playtest/TOOLS.md).

**Git.** The repository is `daaki85/darksun-obsidian-edition`. Work on a `claude/<task>` branch
(Branch names, below) made from `origin/obsidian-edition`; other sessions push to
`obsidian-edition` too, so fetch and rebase onto `origin/obsidian-edition` before every push. The
work goes in by a pull request into `obsidian-edition`, which goes to `main` at a release. GitHub
deletes `obsidian-edition` when its pull request into `main` merges: then make it again from
`origin/main` and put any unmerged commits on top.

**Branch names.** A cloud session is handed a random branch name (`claude/eloquent-bohr-g8rr37`,
`ccr-7f9f358f-nn0os3`). Don't use it: this rule is the user's standing permission to push to a
branch named after the task instead. Before the first commit or push, make `claude/<task>` (never
push the random name: a session can make branches but not delete them, so it would be left behind
for the user to delete by hand), where `<task>` is two to five lowercase words joined by hyphens
saying what the work is (`claude/class-outfits`, `claude/opends-report`, `claude/gear-mark-roster`);
check `git ls-remote origin` that it is free, else add `-2`. Commit and push there, and say the name in the first reply. If the user names a
branch, or the work continues an existing branch, use that one.
The **Branch cleanup** workflow (`.github/workflows/branch-cleanup.yml`, daily and after every push to
`obsidian-edition`/`main`) deletes a branch once its pull request is merged, two days after one is
closed unmerged, or three days after its tip is already in a base; it never touches a branch with an
open pull request or one in its `KEEP_BRANCHES`. A branch with no pull request and commits of its
own stays. Open a pull request for task work and keep review logs on its branch. For review
pictures, use the shared `pr-assets` branch under [Pull request images](AGENTS.md#pull-request-images).
This branch is exempt from the task branch naming and pull request rules. Don't push to a branch
after its pull request is merged: start a new one.

**Shell.** Never `pkill -f` or `pgrep -f | kill` a pattern your own command line contains: it
kills your shell. Kill by pid, in a command of its own. Long runs go in the background with a
Monitor, and every step gets a `timeout`. Share DOSBox between agents with
`flock /tmp/playtest/dosbox.lock`; start Xvfb before taking the lock (what `start.sh` starts inside it
keeps it), and end a session by killing its DOSBox and dice log by pid. Stop only what you
started: never kill a process you can't prove is yours (an agent once killed the shared display
to free the lock, 2026-11-17); if something else holds the lock, tell the user and wait. A session's own
`flock` waits on its own background lock holder: with the holder running, don't take the lock again
in a step.

**Water.** Whenever a play reaches a new area, note in the test log and in [ROUTE.md's water
section](playtest/ROUTE.md#water-for-resting-an-idea-for-later) where water, jugs or waterskins
are (the user's idea of resting costing water one day).
