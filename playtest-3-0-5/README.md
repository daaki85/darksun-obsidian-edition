# Playtest of Obsidian Edition 3.0.5 and Dark Sun Recompiled 0.3.5 alpha, before their release

What Codex needs beside the repositories, 30 December 2026. The prompt says what to play and how to report.

| Folder | What it holds |
|---|---|
| `wide/` | tools that drive both games in Recompiled's wide view, 1920x1080. Use these, not the ones of 3.0.4: the map no longer follows the party |
| `saves/` | saves to go on from |
| `known/` | what is known already. Read `00-already-known.md` first |
| `reports/` | your logs, pictures and saves |

## Set up (Linux)

**Which build.** Fixes still go in, so take the newest one when you begin. This replaces any commits named in an older prompt. Beside each other:

- `darksun-recompiled` (cloned with `--recursive`) at the tip of `claude/release-0-3-5`,
- `darksun-obsidian-edition` at the commit that `packaging/obsidian-edition.txt` in that Recompiled checkout names. The two always fit together,
- the private `darksun-installation-files`. The games come only from there.

```sh
git -C darksun-recompiled fetch origin claude/release-0-3-5 && git -C darksun-recompiled checkout --detach FETCH_HEAD
git -C darksun-recompiled submodule update --init --recursive
git -C darksun-obsidian-edition fetch origin claude/release-3-0-5
git -C darksun-obsidian-edition checkout --detach $(sed -n 's/^commit=//p' darksun-recompiled/packaging/obsidian-edition.txt)
```

Write both commits in every report and issue. Stay on them for a whole part. Before the next part look again, and take the newer build if there is
one. If a branch is gone, stop and say so.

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

If your folders of 3.0.4 are still there, check out the two commits as above, delete `darksun-recompiled/build/ds*` and `build/ct`, and run
`tools/build_all.sh` again. Do the same each
time you take a newer build. Keep a copy of the 3.0.4 build: the checks that start on 3.0.4 need it.

## Mended late: look at these in part 2

Nobody but us has seen these mended, and we saw each only in the one place where it was wrong. Your own saves of 3.0.4 stand where you found them.

- **Enter on a foe chosen with Tab** (1946): the character should always act, also while the computer is busy. Try both games.
- **A character told to attack** should walk to the nearest open square beside the foe. Try foes behind walls, in doorways and in a crowd.
- **M, U and I** should always close the screen they opened.
- **Mirlon's gem** (1951): ask for it back with the speaker's pack full, then with every pack full. It must never be lost.
- **Algernon** (1947, 1948): no second offer of his wand and gem, and Swiftbite spelled as the item is.
- **A mastyrial** (1949): the log says that it regenerates 3 HP.
- **Mind Bar**, in both games: it stops Domination and Mass Domination three times in four.
- **The log in a melee** (1954, 1955, 1956): no "can't reach" between two hits that land, no "takes none" for a hit that did damage, and the
  summary counts every point, also under Prayer.
- **A lost fight's summary**, in both games. It was missing, or said "Fight over", when members were Out Cold at the end: the game stands them up
  with 1 HP before the defeat card. Now it should say "Fight lost, with the whole party down" every time. Lose a fight twice: close the card at
  once, then wait five seconds. Look for this one once the CHANGELOG.md of the mod you take names it.
- **The kills in a summary**, in both games: only foes count now. Butler and your elemental at House Gazit no longer do, and they are not named
  in the XP line. Fight beside a summoned creature that dies, and count. We saw it with elementals, not with Butler. Also once the CHANGELOG.md names it.
- **500 to 503** in Recompiled's repository: these may be mended in the build you take. Its `CHANGELOG.md` says so if they are. Repeat your
  steps for each one it lists.

## Seen in 3.0.4 without an issue: try these again in part 2

You wrote these down but did not open an issue. If you see one twice in 3.0.5, open one.

- **A talk after you pick a reply.** For a moment the next lines showed early (Chahl, Algernon), or both boxes were gone (Hadra). Film it in both games.
- **El's temple**: "Intruders!" came up three times, 125,000 experience came before Tantris died, and Jestris's death was put down to a
  "Paralyzing attack". Play it without lowering anyone's hit points.
- **A new party's first exhibition fight in the arena** took two characters to level 4 though they never struck a blow.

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
| `sl/fields-north-gate-open.SAV` | the Fields of Draj, all four alive, two of them hurt. Rest first |
| `sl/cliff-lamp.SAV` | your `Lamp.SAV` of 3.0.4: the Cliff, at the start of the road to the Grey Isles. **Go on from here in part 3** |
| `sl/draj-market.SAV` | the City of Draj, by day in the market, levels 8 to 11 |
| `sl/grey-isles-outpost.SAV` | the Grey Isles, in the Tsalaxa outpost. Weapons were raised to +2 for a test, so it says nothing about how hard a fight is |
| `sl/wyrms-belly.SAV` | late in the second half, in the Wyrm's Belly, from a play with test jumps. Only for part 2: `startat.py 0x27 17 33` goes to Dagolar's door |
| `wake/tyr-romila/` | your save at Romila's, with the pyramid as the next task |
| `wake/pyramid-lever/` | your `Lever.SAV` of 3.0.4, in the pyramid, before the patrols. **Go on from here in part 4** |
| `wake/pyramid-raised/` | your `Raised.SAV`, the furthest one: past the patrols, the party badly hurt. Use it if you would sooner find a place to rest first |
| `wake/tyr-pyramid-ready/` | another party in Tyr, ready for the pyramid |
| `wake/gazit-psurlons-beaten/` | Acar's psurlons are dead and his thanks wait. Made on 3.0.2 |
| `wake/gazit-tapestry-given/` | only for the betrayal fight, below |
| `wake/elder-brain/` | the Underdark, beside the Elder Brain. Its party was helped along: only for the log check |

**To load one**, copy it into the game's folder before the start. Shattered Lands: name it `SAVQ10.SAV`, click the picture once for the intro and once
for the title, then `sl.py "qload 1"`. Wake: copy the whole folder's files under the names they have. Then

- `SAVQ..` saves: `wake.py c 946 590 w 2 c 1424 873 w 1.5 c 800 272 w .5 c 1424 275 w 8 state` (LOAD SAVED GAME, QUICK, first row, LOAD).
- `SAVE01.SAV`: the same with `c 1424 473` (PAGE 1) in place of `c 1424 873`.

More are in the mod's `playtest/saves/`, described in its `README.md`. For part 2: `pens-thornwall-rack` (Thornwall waits on the rack) and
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
takes a party to other areas for part 2 (its first lines say how). It switches quick saves off; `go.sh` switches them on again.

Tried on 30 December on an earlier build of 3.0.5 (`eabeeeac7` with `2ec4ec3`): the setup, both start commands, loads of every save here but `tyr-romila` and
`gazit-psurlons-beaten`, long walks in both games, and the steps above up to Garzak's words.
