# Playtest of Obsidian Edition 3.0.4 and Dark Sun Recompiled 0.3.4 alpha

Everything Codex needs beside the two repositories, 30 December 2026. The prompt says what to play and how to report.

| Folder | What it holds |
|---|---|
| `wide/` | tools that drive both games in Recompiled's wide view, 1920x1080 |
| `saves/` | two honest playthroughs to go on from |
| `known/` | our finds of 28 December, on 3.0.2. Most are mended in 3.0.4: its part of `CHANGELOG.md` says which. The pictures and saves they name are not here |
| `examples/` | four faults found on the evening of 29 December, as examples of what to look for. All four are being fixed: don't report them again |
| `reports/` | your logs, pictures and saves |

## Set up (Linux)

Beside each other: `darksun-obsidian-edition` at tag `v3.0.4`, `darksun-recompiled` at tag `v0.3.4-alpha` (cloned with
`--recursive`) and the private `darksun-installation-files`. The games come only from that private repository.

```sh
apt-get install -y ffmpeg dosbox xvfb xdotool imagemagick innoextract nasm cmake ninja-build libsdl2-dev p7zip-full python3-tk
python3 -m pip install numpy pillow opencv-python-headless capstone unicorn   # for a Python that has tkinter
export MOD=$PWD/darksun-obsidian-edition DSUN=$PWD/darksun-recompiled/build/cmake/dsun
export PT_INSTALL_FILES=$PWD/darksun-installation-files PLAYTEST_WORK=/tmp/playtest
sh $MOD/playtest/setup_game.sh && sh $MOD/playtest/setup_ravager.sh     # into $PLAYTEST_WORK/inst and /rav
mkdir -p darksun-recompiled/game
cp -r $PLAYTEST_WORK/inst darksun-recompiled/game/ds1; cp -r $PLAYTEST_WORK/rav darksun-recompiled/game/ds2
(cd darksun-recompiled && tools/build_all.sh $MOD/obsidian-edition)     # both games, with and without the mod
cp -r $PLAYTEST_WORK/inst $PLAYTEST_WORK/slA; cp -r $PLAYTEST_WORK/rav $PLAYTEST_WORK/wakeA   # play in copies
```

## Play in the wide view

```sh
sh wide/go.sh sl $PLAYTEST_WORK/slA          # or: wake $PLAYTEST_WORK/wakeA. PYTHON=... names a Python with tkinter
python3 wide/sl.py st "small a"              # state; a picture in $PLAYTEST_WORK/shots
python3 wide/wake.py state shot a            # the same in Wake
```

- `go.sh` starts the game as the Loader's own button does. Run one game at a time.
- **A save from `saves/`**: copy it into the game's folder as `SAVQ10.SAV` before the start, then load it from the
  LOAD window's QUICK page. Wake's needs `saves/wake/CHARSAVE.GFF` beside it. From the start, one click on the picture skips the
  intro and one more the title. Then, in Shattered Lands: `sl.py "qload 1"`. In Wake: `wake.py c 946 590 w 2 c 1424 873 w 1.5 c 800 272 w .5 c 1424 275 w 8 state`.
- Rangers in these saves pick a species enemy as soon as the save has loaded. That window is right.
- `nazca-lines-end-of-play` has three living members (Seneca, the healer, is dead). `fields-north-gate-open` is earlier, with all four.
  `tasarla-password` stands in Tyr's street with the Veiled Alliance's quests begun. `rested-in-alliance` is earlier.
- **`sl.py`**, one command an argument: `st`, `shot NAME`, `small NAME`, `click X Y [3]`, `key K`, `walk COL ROW`, `who`, `go NAME`, `tk NAME`
  (walks to somebody and talks), `chat`, `things`, `try NAME`, `lootall`, `rest X Y`, `save ROW NAME`, `dice`. The talk and the dice are in `$PLAYTEST_WORK/dice.txt`.
- **`wake.py`**, words in a row: `state`, `shot NAME`, `full NAME`, `c X Y`, `r X Y`, `key K`, `goto COL ROW`, `foes`, `obj N`, `talk N`, `say 1,2`,
  `fight SECS` (Tab and Enter each turn), `new` (new log lines). The log is `$PLAYTEST_WORK/log.txt`.
- **`film.sh NAME SECONDS COMMAND`** films the screen while the command runs and lays out every frame that changed in `$PLAYTEST_WORK/shots/NAME.jpg`:
  `sh wide/film.sh spells 4 xdotool mousemove 960 506 click 1`. Use it when a window opens or closes: some faults last one or two frames.
- `tk` and `chat` pick replies by themselves. Where a choice matters, read the talk and press the number.
- These are our own scratch tools. When a click does nothing, look at a picture and click there yourself before you call it a fault.
- For DOSBox, follow `playtest/PLAYTESTING.md` in the mod's repository.
- Tried on 30 December: this setup, both start commands, both loads and a walk in each game.

## The example pictures

| Picture | What is wrong |
|---|---|
| `1-hard-to-read-text.png` | the Spellarcher's "Costs": a player can't tell what the kit gives up |
| `2-leftover-pieces.png` | two frames as the WEAPONS window closes: pieces of the creation screen on top of the window, then a bright block in a dark screen |
| `3-notice-over-panels.png` | "Learning spell 4 of 4" lies over other panels and doesn't match the screen |
| `4-old-narrow-view.png` | the inventory opened from CREATE CHARACTERS at the main menu, in 4:3 with empty sides |
