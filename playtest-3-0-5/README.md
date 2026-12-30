# Playtest of Obsidian Edition 3.0.5 and Dark Sun Recompiled 0.3.5 alpha, before their release

What Codex needs beside the repositories, 30 December 2026. The prompt says what to play and how to report.

| Folder | What it holds |
|---|---|
| `wide/` | tools that drive both games in Recompiled's wide view, 1920x1080. Use these, not the ones of 3.0.4: the map no longer follows the party |
| `saves/` | saves to go on from |
| `known/` | what is known already. Read `00-already-known.md` first |
| `reports/` | your logs, pictures and saves |

## Set up (Linux)

Beside each other: `darksun-obsidian-edition` at commit `eabeeeac7`, `darksun-recompiled` at commit `2ec4ec3` (cloned with `--recursive`) and the
private `darksun-installation-files`. The games come only from that private repository.

```sh
apt-get install -y ffmpeg dosbox xvfb xdotool imagemagick innoextract nasm cmake ninja-build libsdl2-dev p7zip-full python3-tk
python3 -m pip install numpy pillow opencv-python-headless capstone unicorn   # for a Python that has tkinter
export MOD=$PWD/darksun-obsidian-edition DSUN=$PWD/darksun-recompiled/build/cmake/dsun
export PT_INSTALL_FILES=$PWD/darksun-installation-files PLAYTEST_WORK=/tmp/playtest
sh $MOD/playtest/setup_game.sh && sh $MOD/playtest/setup_ravager.sh     # into $PLAYTEST_WORK/inst and /rav
mkdir -p darksun-recompiled/game
cp -r $PLAYTEST_WORK/inst darksun-recompiled/game/ds1; cp -r $PLAYTEST_WORK/rav darksun-recompiled/game/ds2
(cd darksun-recompiled && tools/build_all.sh $MOD/obsidian-edition)     # both games, with and without the mod: about 10 minutes on 4 cores
cp -r $PLAYTEST_WORK/inst $PLAYTEST_WORK/slA; cp -r $PLAYTEST_WORK/rav $PLAYTEST_WORK/wakeA   # play in copies
```

If your folders of 3.0.4 are still there, fetch and check out the two commits, delete `darksun-recompiled/build/ds*` and `build/ct`, and run
`tools/build_all.sh` again. Keep a copy of the 3.0.4 build: two checks in part 1 start in it.

## Play in the wide view

```sh
sh wide/go.sh sl $PLAYTEST_WORK/slA          # or: wake $PLAYTEST_WORK/wakeA. PYTHON=... names a Python with tkinter
python3 wide/sl.py st "small a"              # state; a picture in $PLAYTEST_WORK/shots
python3 wide/wake.py state shot a            # the same in Wake
```

- `go.sh` starts the game as the Loader's own button does. Run one game at a time.
- **The map stays where you left it.** H brings it back to the leader. The walk commands press H when they need it. Press it yourself before you click by hand.
- **`sl.py`**, one command an argument: `st`, `shot NAME`, `small NAME`, `click X Y [3]`, `key K`, `walk COL ROW`, `who`, `go NAME`, `tk NAME`
  (walks to somebody and talks), `chat`, `things`, `try NAME`, `lootall`, `rest X Y`, `save ROW NAME`, `dice`. The talk and the dice are in `$PLAYTEST_WORK/dice.txt`.
- **`wake.py`**, words in a row: `state`, `shot NAME`, `full NAME`, `c X Y`, `r X Y`, `key K`, `goto COL ROW`, `foes`, `obj N`, `talk N`, `say 1,2`,
  `fight SECS` (Tab and Enter each turn), `new` (new log lines). The log is `$PLAYTEST_WORK/log.txt`.
- **`film.sh NAME SECONDS COMMAND`** films the screen while the command runs and lays out every frame that changed in `$PLAYTEST_WORK/shots/NAME.jpg`:
  `sh wide/film.sh spells 4 xdotool mousemove 960 506 click 1`. Some faults last one or two frames.
- `walk` says NO ROUTE when webs or people stand in the way. Click past them yourself.
- `tk` and `chat` pick replies by themselves. Where a choice matters, read the talk and press the number.
- These are our own scratch tools. When a click does nothing, look at a picture and click there yourself before you call it a fault.
- For DOSBox, follow `playtest/PLAYTESTING.md` in the mod's repository.

## The saves

| Save | Where it stands |
|---|---|
| `sl/fields-north-gate-open.SAV` | the Fields of Draj, all four alive, two of them hurt. Go on to the Nazca Lines and Teaquetzl. Rest first |
| `sl/draj-market.SAV` | the City of Draj, by day in the market, levels 8 to 11 |
| `sl/grey-isles-outpost.SAV` | the Grey Isles, in the Tsalaxa outpost. Weapons were raised to +2 for a test, so it says nothing about how hard a fight is |
| `sl/wyrms-belly.SAV` | late in the second half, in the Wyrm's Belly, from a play with test jumps. Only for part 1: `startat.py 0x27 17 33` goes to Dagolar's door |
| `wake/tyr-romila/` | your save at Romila's, with the pyramid as the next task |
| `wake/tyr-pyramid-ready/` | another party in Tyr, ready for the pyramid |
| `wake/gazit-psurlons-beaten/` | Acar's psurlons are dead and his thanks wait. Made on 3.0.2 |
| `wake/gazit-tapestry-given/` | only for the betrayal fight, below |
| `wake/elder-brain/` | the Underdark, beside the Elder Brain. Its party was helped along: only for the log check |

**To load one**, copy it into the game's folder before the start. Shattered Lands: name it `SAVQ10.SAV`, click the picture once for the intro and once
for the title, then `sl.py "qload 1"`. Wake: copy the whole folder's files under the names they have. Then

- `SAVQ..` saves: `wake.py c 946 590 w 2 c 1424 873 w 1.5 c 800 272 w .5 c 1424 275 w 8 state` (LOAD SAVED GAME, QUICK, first row, LOAD).
- `SAVE01.SAV`: the same with `c 1424 473` (PAGE 1) in place of `c 1424 873`.

More are in the mod's `playtest/saves/`, described in its `README.md`. For part 1: `pens-thornwall-rack` (Thornwall waits on the rack) and
`mirlon-stuck-user` (Mirlon on his way to Pehtucl, who is dead, and Semyon back in the pens). Rangers in older saves pick a species enemy as soon as the
save has loaded. That window is right.

## House Gazit's betrayal fight, set up for a test

Start with jumps prepared, load `wake/gazit-tapestry-given`, set the difficulty in the game's preferences, then:

```sh
JUMPS=1 sh wide/go.sh wake $PLAYTEST_WORK/wakeA                            # before the load
export PT_TARGET=recomp PT_DISPLAY=${DISPLAY:-:55}; cd $MOD/playtest
python3 startat.py --rav 0x32 31 15 --run 160001cd0317160001cd0318160001cd0319160001cd031a31   # the quest's step: the tapestry is given
python3 startat.py --rav 0x3c 21 30; python3 startat.py --rav 0x32 40 25    # out of Tyr and back in
```

Walk to 31,15: Garzak speaks and the fight begins. Two psurlons come with him on Balanced, three on Hard and four on Hideous. `startat.py` also
takes a party to other areas for part 1 (its first lines say how). It switches quick saves off; `go.sh` switches them on again.

Tried on 30 December on this build: the setup, both start commands, loads of `fields-north-gate-open`, every save here but `tyr-romila` and
`gazit-psurlons-beaten`, long walks in both games, and the steps above up to Garzak's words.
