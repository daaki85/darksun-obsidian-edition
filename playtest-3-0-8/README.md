# Playtest of Obsidian Edition 3.0.8 and Dark Sun Recompiled 0.3.8 alpha, before their release

What Codex needs beside the repositories, 31 December 2026. The prompt says what to play and how to report. The numbers may still change.

| Folder | What it holds |
|---|---|
| `wide/` | tools that drive both games in Recompiled's wide view, 1920x1080 |
| `known/` | what is known already. Read `00-already-known.md` first |
| `reports/` | your logs, pictures and saves |
| `../playtest-3-0-5/saves/`, `../playtest-3-0-5/reports/` | the saves of the last round, ours and yours. Take that folder too |

## Which build

**For the fifth round, the playtest of 3.0.9, use [`../playtest-3-0-9/README.md`](../playtest-3-0-9/README.md).**
**For the fourth round use [`round-4/README.md`](round-4/README.md), not the branches below.** The third round's build is in [`round-3/README.md`](round-3/README.md).

Take the newest one when you begin, beside each other:

- `darksun-recompiled` (cloned with `--recursive`) at the tip of `claude/release-0-3-8`,
- `darksun-obsidian-edition` at the commit that `packaging/obsidian-edition.txt` in that Recompiled checkout names. The two always fit together,
- the private `darksun-installation-files`. The games come only from there.

```sh
git -C darksun-recompiled fetch origin claude/release-0-3-8 && git -C darksun-recompiled checkout --detach FETCH_HEAD
git -C darksun-recompiled submodule update --init --recursive
git -C darksun-obsidian-edition fetch origin claude/release-3-0-8
git -C darksun-obsidian-edition checkout --detach $(sed -n 's/^commit=//p' darksun-recompiled/packaging/obsidian-edition.txt)
```

Write both commits in every report and issue. Stay on them for a whole part. Before the next part look again, and take the newer build if there is
one. If a branch is gone, stop and say so.

## Changed since the first build (1 January 2027)

These came in after the playtest began. Play them in builds of Recompiled 81ae0015 or newer.

- **Strong Draw** (rangers from level 9): a check of STR -8 for every arrow, no longer one check a fight. The combat log shows it under each
  shot. Results for bows from an older build show the old rule: play them again.
- **The Justifier** never learns Camouflage. Strong Draw is no longer harder for that kit.
- **Identify Weakness** is the new name of Weakness Identification. The skill is the same.
- **Shattered Lands' searches**: each junk pile and haystack has six finds, each wardrobe six searches, and each hole and grate of the sewer
  temple one find. Before, one count served them all.
- **Four items were double by mistake** in every build before Recompiled 4c52c535: Arant had Greenbright, the Troop Leader Linebreaker, Dagger the
  Boots of Speed and Pehtucl a Ring of Protection +1, and the Grey Isles and Draj have each of them too. Arant fights with his cahulaks or long
  sword again. That is also why the log showed no specialization for his short sword.
- **Dead companions** (your issue 2049) gain no hit points from a rest or hours of waiting, in both games, and the log leaves them out. One who has some from an
  older save goes back to 0 at the next hours that pass. In Recompiled 6034a07c or newer.
- **Wake's combat log** no longer puts a dead companion in a round's order in place of a living one (your part 2, round 8). Recompiled bb19a455 or newer.
- **The manual** has six menus and two new pages now, and many pages were shortened (Recompiled 6034a07c or newer).
- **The combat log**: the line about a last attack with a double spear or lotulis names the person who struck.

**If you see scrambled purple squares on the map again** (Scar's talk, part 1): I walked to that talk twice and the map was clean both times. Please play
with `DS_WIDE_STATS=1` set before `go.sh`, and on seeing the squares keep a copy of `$PLAYTEST_WORK/play.out` before the game closes. Say also how
you moved the view just before the talk (dragged, H, or the party walked off the picture).

## Changed for the second round (1 January 2027, from 09:30 UTC)

The prompt of the second round names both commits. Since fe9fbb406:

- **Raise Dead** is rolled once (your issue 2053). In Shattered Lands the Loader now needs to see the spell cast. Hit points already lost stay lost until that
  companion's next level, which works them out again. That was decided on purpose: a save doesn't say why a total is low.
- **Cures on the dead** (2054) give nothing, and the log says so. The spell is used up, as in the original game.
- **Heal** (2055) shows no dice. **Egrus** (2056) has one line of his own once Draj's army is beaten.
- **Flashes of daylight in night fights**, which you filmed in part 3, are gone.
- **With the Loader closed**, a fight could stop for good when the first member attacked an enemy out of reach. To try it: start the game with `go.sh`, get near the
  enemies, then `kill $(cat $PLAYTEST_WORK/play.pid)`. The game goes on. Click the enemies then, since Tab finds nobody without the Loader.
- **The map editor** shows names in place of numbers, lets you pick squares on the map, and has ready-made quests, ambushes, shopkeepers and chests.
- **Helpers**: DSCLOG.EXE and DSCLOG2.EXE changed, so Recompiled must be built afresh.

## Set up (Linux)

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

If your folders of 3.0.5 are still there, check out the two commits, delete `darksun-recompiled/build/ds*` and `build/ct`, and run
`tools/build_all.sh` again. Both games' programs changed since 3.0.7, so an old build doesn't fit.

## Play in the wide view

```sh
sh wide/go.sh sl $PLAYTEST_WORK/slA          # or: wake $PLAYTEST_WORK/wakeA. PYTHON=... names a Python with tkinter
python3 wide/sl.py st "small a"              # state; a picture in $PLAYTEST_WORK/shots
python3 wide/wake.py state shot a            # the same in Wake
```

The commands of `sl.py`, `wake.py` and `film.sh` are described in `../playtest-3-0-5/README.md`, "Play in the wide view". Run one game at a time.
Wait about 20 seconds after `go.sh`, until the title's four lines stand, before the first click.

**New keys in 3.0.8.** On the map W, A, S and D walk, and J, C, O and K open the Journal, the calendar, the world map and the Keys page. So A and C no
longer do what they did: F6 turns the animations off, and U alone opens Use.

**To load a save**, copy it into the game's folder before the start. Shattered Lands: name it `SAVQ10.SAV`, click once for the intro and once for the title,
then `sl.py "qload 1"`. Wake: copy the whole folder's files under the names they have, then
`wake.py c 946 590 w 2 c 1424 873 w 1.5 c 800 272 w .5 c 1424 275 w 8 state` for `SAVQ..` files, and the same with `c 1424 473` in place of
`c 1424 873` for `SAVE01.SAV`. The mod's `playtest/saves/` has more, described in its `README.md`.

## The fights nobody has played

| Fight | A way to it |
|---|---|
| **Wake's opening ambush** | Start Game with the ready-made party, then "Lead on!" up the street. Best with no help at all |
| **Scar and his henchmen**, in the arena | A new game is the true way: the arena's first fights, Kurzak, the pens, and Scar on a later trip. The short way: `arena-celgor-user`, then `startat.py 0x29 104 25` for fresh pens, `setcount.py 4`, and back to the arena by its gate ([ROUTE.md](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/playtest/ROUTE.md), "Scar's trip from a save") |
| **Merzol**, in the pens | Fresh pens as above, and attack him |
| **Arant**, the slave trader, with his guards | Area 4, by day with twelve guards and by night with two. A save that has not been there, then `startat.py 4` |
| **A psionicist's rest in Wake** | `ravager-roost` stands at the inn: a room, then its fire. At level 3 or more the Meditative Focus is rolled, at level 7 the extra PSP. A made character needs a Constitution and Wisdom that can work |

`startat.py`, `setcount.py` and `profset.py` are in the mod's `playtest/`. They need `JUMPS=1` before `go.sh` and `PT_TARGET=recomp`:

```sh
JUMPS=1 sh wide/go.sh sl $PLAYTEST_WORK/slA
export PT_TARGET=recomp PT_DISPLAY=${DISPLAY:-:55}; cd $MOD/playtest; python3 startat.py 0x29 104 25
```

A jump can't run while a window is open. Rangers in older saves pick a species enemy first. `startat.py` switches quick saves off, and `go.sh`
switches them on again. Never save after `profset.py` or `setcount.py`.
