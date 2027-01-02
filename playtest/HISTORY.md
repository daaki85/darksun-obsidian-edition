# The playtesting kit's history

How the rules and recipes in [PLAYTESTING.md](PLAYTESTING.md) were found: the incidents behind
them, the approaches given up, the measurements made, and when each thing was learned. The guide
states current practice; this file keeps the story, by topic and with dates, so nothing learned is
lost. [When things were learned](#when-things-were-learned), near the end, is the date index. The test logs themselves are in [logs/](logs/), one line each in [their
index](logs/README.md). Add to it when a play's incident or a superseded approach would clutter a
recipe: under its topic, with its date.

## The guide and the kit

- 2026-12-18. For the [Kraxis upgrade test](logs/2026-12-18-kraxis.md)
  F1 worked between the old commander's arrival and the first combat turn.
  Once initiative started, saving was unavailable.

- The first version of the guide and its tools lived in the scratch folder and were lost when the
  container was reclaimed; the guide was written again into the repository on 2026-11-01
  (logs/2026-11-01-sewer-grate.md: "Stopped here to write the playing guide"), with the tools, in
  `playtest/`, outside `obsidian-edition/`.
- None of the saves came with the game (2026-11-01): every one in `playtest/saves/` was made in a
  play. Replaying the arena took most of a day, hence the rule to save at every milestone.
- The user's standing instruction to add everything learned to the guide after every play dates
  from 2026-11-01.
- **Other sessions push to this branch too** (2026-11-01: a Dark Sun Recompiled session changed the
  kit while this one played), hence the fetch and rebase before every push.
- The shared DOSBox lock (`flock /tmp/playtest/dosbox.lock`) dates from 2026-11-08, with another
  agent on the same DOSBox.
- 2026-11-11: the guide was reorganised into a short startup procedure, task recipes and the route,
  with the incidents and dates moved here.
- 2026-11-16: a script editing logs/2026-11-15-kit-rebalance-checks.md cut the file at the first
  "Not played: the Arcanist" it found, meaning the summary's last line, but part 9 had a line
  starting the same way: part 10 and the summary table were lost in a commit and put back in the
  next from the version before it (the rule now in the guide's "After a play").
- 2026-11-17: the guide's startup procedure was made one numbered checklist in the order run, the
  memory offsets moved to RESEARCH.md, the dated notes here, and this file put strictly by topic.

## The shell

`pkill -f` with a pattern the command line itself contains killed the shell running it (exit 144),
twice on 2026-11-01, the second time with the rule already written: run the kill as its own
command, by pid, and nothing else in it.

**The lock nobody held** (2026-11-17): a session run as `flock LOCK sh script` started Xvfb through
`start.sh`; Xvfb kept the lock's file open after the script ended, and the next sessions waited on
it until `lslocks` named the pid. Xvfb is now started outside the lock. The same day an agent
killed the shared display to free the lock: hence the rule to stop only what you started.
- **2026-11-18**: DOSBox killed in place of the dice log. Their two pids had been written to two
  files and printed with one `cat *.pid`, which lists by file name (dice.pid before dosbox.pid),
  and were read in the order they had been written. The game and the fight in it were lost; the
  save was loaded again. Kill a pid only after `ps -o pid,args -p PID` has named it.
- **2026-11-21**: the shared lock held by Xvfb again. A Wake of the Ravager start (`ravstart.sh`) run
  under `flock /tmp/playtest/dosbox.lock` started Xvfb itself; Xvfb kept the lock's descriptor, so the
  next flock waited until it was killed (logs/2026-11-21-ravager-creation-hp.md). Start Xvfb first.
- **2026-11-19**: a step run as `flock /tmp/playtest/dosbox.lock -c ...` while this session's own
  background holder had the lock waited out its `timeout` (200 s lost): hence no second take of the lock
  in a step.
- **2026-11-24**: another agent's Loader test attached its dice log to a DOSBox it hadn't started and
  wrote its own rules into the sequel's helper, voiding that run ([the sequel's
  specialization](RESEARCH-RAVAGER.md#wake-of-the-ravager)): hence the check of the helper's rules word
  (header +170) before trusting a rule's run.

## The game's installer

On 2026-11-11 the user's Drive copies of the GOG installers had been shared by link, and those links
were in this public repository; that is piracy, so their downloads are now restricted and the links
are gone from the scripts. Since then `setup_game.sh` and `setup_ravager.sh` (and the environment's
setup script that runs them) find no installer unless one was put in place, and stop with a message.

The environment's setup script dates from 2026-11-06; it was checked that day, with the old
download: `loadsave.sh pens-after-scar` loaded (region 29h, leader 1816,440, window 320x240, dice
log attached). A worker restart of the session killed DOSBox as an idle pause does. The fresh
container by hand was worked out the same day.

The missing `DARKSAVE.GFF` of a bare `innoextract` was found on 2026-11-10, checking a clean install
and the release zip (logs/2026-11-10-pre-merge-checks.md); `setup_game.sh` has copied
`__support/save/*` into the game folder since.

## The window size and pixel checks

- 2026-11-02: with no `obsidian-edition/settings.json` the Loader's default window was 960x720
  (window_scale 3), every pixel check (msgbox.sh, levelup.sh, panel.sh) failed, message boxes and
  CHOOSE A SPELL went unseen and the loops stalled. start.sh has set `window_scale` 1 since, and
  pixmatch.py samples a bigger grab down to 320x240.
- 2026-11-01: "cannot import name '_imaging'" (a broken PIL) made every msgbox.sh call fail;
  pixmatch.py falls back on ImageMagick since.
- panel.sh read the wrong row for a day: the pixel was taken from a 320x200 capture while the check
  uses a 320x240 window grab.
- 2026-11-06: `panel.sh` was found to read "hidden" for the expanded panel (its check is for the
  small panel); 2026-11-08 (logs/2026-11-08-panel-fight.md): passto.sh's "END menu opened" test was
  passed by the panel's new lines, and it pressed E with no menu and opened the Effects screen.

## The watchdog

2026-11-07: GONE lines in `guard.log` from a watchdog started without a display, two hours before,
were taken for a new run's: the log keeps earlier runs' lines.

## Flags that read 0

2026-11-01: an arena "flag 11 never set" was only the flags having no place in memory (their
pointer, DS:1352h, null outside a script's run). 2026-11-05: the pointers at DS:1352h and 1356h were
found to stay null in the arena even while a script waits on a message, so a poller never found
them; hence the test builds with a branch forced.

## Scripts that didn't decode

2026-11-05: eleven scripts in the built copy didn't decode, and a later change gave up on one;
every script in the built copy should decode.

## Jumps to an area for a test

- Until 2026-12-21 a jump to another area went through a talk: a 5Eh move written into Kalzith's talk
  (`kalprobe.py`, GPL 218) or the sequel's (`ravprobe.py`, `ravjump.py`), then a click on the pens' defiler
  or Reyhan and Space at the region's picture. Every Grey Isles check started that way.
- 2026-12-21 ([log](logs/2026-12-21-start-here.md)): `startat.py` replaced it. Found on the way: a walk
  trigger fires only on a step into its box from outside (standing in it, or stepping inside it, does
  nothing; wrong: a step inside it runs it again, [2026-12-30](logs/2026-12-30-questions-once.md)), so the tool puts a 1x1 box on each square round the leader; a 3x3 box round him in the busy pens
  was set off by a passer-by. The game keeps a script it has run, so a second jump through the same number
  went back to the first place: 64 numbers in turn. The flaky "BAD GPL EXIT" (and once "Memory is running
  low: 0 KB" and a crash) at kalprobe jumps came from rewriting the whole GPLDATA.GFF while the game read it;
  writing the bytes in place ended it. The game reads the GFF's index only at start, so new script numbers
  are added by the start scripts.

## The pointer

- **A click that moved nothing while another window was up** (2026-11-16): with a tkinter window
  open on the same display for the Alt+Tab test, one `click.py` call left the game's pointer where
  it was; with that window gone the same call worked. Close any other window before clicking.
- The cycle (arrow, sword, eye, arrow) was checked on 2026-11-01; that only walkable ground takes a
  walking click is the user's (2026-11-01).
- 2026-11-07: right-clicks guessed from shots left the sword up, hence `pointer.py`, which reads the
  mode from memory. The same day the user pointed out that the look pointer pauses the game.
- 2026-11-06 (`restalarm.sh`): the pointer was the sword, no rest came ("rests: 0") and the click on
  the ring fell on Cilla (Gerakis attacked her out of a fight).
- The walk arrow on a door, or on the floor beyond a closed one, does nothing: that was the stall at
  Kurzak's last stop (95,28), before the look pointer opened it.

## The view and scrolling

- On 2026-11-28, stock and modded views of Tyr and the Pyramid exposed nine split joins outside the 943-placement furniture inventory. Matching the same world rectangle showed the foreground cloth had moved even where the camera or vendor differed between captures. [Placement audit](logs/2026-11-28-ravager-furniture-coverage-audit.md)

- 2026-11-01, in the arena: the view stayed put with the leader at the top edge (screen y 24, under
  the top bar), so nothing north of it could be clicked; resting the pointer on the edge didn't
  scroll it, and writing DS:1178h (`camera.py X Y`) changed the number but not the picture.
- The middle-button drag is the user's advice (2026-11-01). Runaway drags the same day: a long drag
  from the centre ran the pointer off the bottom and sent the view south, and a loop that sized each
  drag from the last ran it off to (0, 1368). scroll.py starts each drag on the side it moves away
  from and caps it since.
- 2026-11-07 (`ghostturn.py`): in the enemies' turns the view follows the one acting; in a fight the
  view barely drags.
- 2026-11-18 (logs/2026-11-18-champions-gear.md): in the arena, a click at screen (160, 260), meant
  for map (488, 420) with the camera at y 160, fell below the view: EXIT: SAVE GAME? came up over an
  empty red view (camera 344, 1360). CANCEL and viewto.py brought it back; ROUTE.md's way onto the
  platform now brings the view down first.

## Message boxes and YES/NO questions

- 2026-11-01: a click wherever the pointer was (low on the map, after a drag) left "Excellent!
  These gladiators wish to fight again!" up through a whole loop of clicks; hence `boxclick.sh`, a
  click ON the box.
- 2026-11-01: a check for "2. No" in the last few lines of the dice log took an old, answered
  question for a new one; hence the check of the last line only.
- Talk keys: an earlier note said the number keys did nothing in a talk menu: the key had gone to
  another window. 2026-11-08: `xdotool key --window $W 2` chose Kurzak's second line, 5 his Goodbye.
  2026-11-10: 6 does nothing (his Goodbye, sixth line, takes the down arrow).
- View Character: a 2026-11-08 note put it among the inventory's bottom icons at 52,171; on
  2026-11-10 it was found to be the inventory's first bottom icon (168,187), not 52,171 (52,171 is
  on the creation screen's VIEW CHARACTER).
- Once a fight is on, boxclick.sh's clicks at 160,20 land on the map: on a member's turn one walked
  Seneca 100 map units.

## The recompiled program

The kit has driven Dark Sun Recompiled since 2026-11-01.
- [2026-12-30](logs/2026-12-30-idle-figure-review.md). A standing figure could spend two consecutive script steps in the same pose.
  Counting drawing changes gave the mastyrial's pace. For the snake in Tyr the recording itself
  caught the first single flick for two frames. The log and capture clocks did not start together.
- The dice log attached at the program's start, or before a save was loaded, printed nothing
  afterwards (2026-11-01, twice); `loadsave.sh` restarts it after the load since.
- The middle-button drag did nothing on the program until its runtime passed the middle button
  through (fixed 2026-11-01: every button but the left had been the right one).
- 2026-11-06: the drag was found to scroll only with the Loader attached (it switches the helper's
  `scroll_on` on at attach).
- The doors at Kurzak's stop were tried on the program on 2026-11-01.
- 2026-12-08 (logs/2026-12-08-wide-pictures-retake.md): the wide view's docs pictures had all been 960x540 grabs,
  the program's 1920x1080 canvas halved and resampled; retaken at 1920x1080. The first temple frame had the pointer
  over the log's ROUND line and the fight was played again; the pointer moved to the window's bottom corner, then
  out of the window, scrolled Tyr's map away both times.

## Builds and tests

- 2026-12-21 ([party skin](logs/2026-12-21-skin.md)). With a window test
  running on the same display, the Roost load stayed at the slot menu.
  The helper check could pass there too. Check the room in the grab.
  A live save load during the disposable-install test changed the files
  being compared. Run them separately.

- 2026-11-08: a failing tests/test_dsclog.py ran over 20 minutes for 323 tests that took 7 s
  passing (each failing emulation runs to its count): a test run that drags means failures.
- 2026-11-19 (logs/2026-11-19-free-dsclog-room.md): the old and new builds compared in
  `fountain-user`'s ambush: the rolls weren't the same from one load to the next, so the lines were
  compared by form. A THAC0 line that looked wrong in the new build (a thief's attack after her
  backstab, her STR's +2 shown as -2) came out the same on the old build: not the change's. The
  emulated tests were the closer check: the new tests run on the old `DSCLOG.EXE` with every
  always-on rule's bit forced set all passed, but those that find a routine by bytes the change
  had moved.
- 2026-11-19: in Kalzith's shop a leader changed on the shop screen didn't change the prices (drawn
  as it opened), and Escape there chose his Farewell, after which `openshop.sh` failed.
- 2026-11-19 (logs/2026-11-19-final-audit-fixes.md): `gff.write_atomic` moved to `mkstemp` for a
  temporary name of its own, and the game's copies in `dos/` came out mode 0600 (mkstemp's), seen in
  `ls -l` during the play; they are set 0644 before being put in place now.
- 2026-11-19 (logs/2026-11-19-final-audit-memory.md), memory at the hungry moments: upper memory never
  moved (its free piece 26,256 bytes at E330h with that build, 144 bytes at CA00h; with 2.19.0's quick
  save and squares merged in, 25,712 bytes at E352h); the conventional memory's free piece was 99,008
  bytes with the map open, 134,848 with the USE screen, 124,608 with Kalzith's shop, 100,032 with the
  map open again after it. The whole suite with nothing skipped ran 2,185 tests at the 2.19.0 merge
  (logs/2026-11-19-merge-2.19-update.md).
- 2026-11-28 (logs/2026-11-28-memory-pass-play.md): the fountain ambush filled all 80 slots of DSCLOG's
  shadow cache in two minutes and went round once in five. `fountain-user`'s speech on loading went
  with eight clicks on its box (`click.py 160 30` 2.5 s apart).
- 2026-11-28: a test of the sequel ran on the old `DSCLOG2.EXE`: its DOSBox had started before the
  rebuild (hence the guide's `ps -o lstart=` check).
- 2026-11-29: an hour lost to a `dsclog.asm` change never assembled: `start.sh` doesn't run nasm, so
  the game ran the old `DSCLOG.EXE`; the fix "did nothing", a probe never counted, and `buildcheck.py`
  passed, comparing memory with that old EXE.
- 2026-12-06: `buildcheck.py` said DIFFERS for `label_put` (image +E0F6h) with `dos/DSCLOG.EXE` the
  same as nasm's build and every other routine the same; not looked into (nothing there drew labels).
- 2026-12-08 (logs/2026-12-08-chitinward-spread.md): `acs.py` had counted every helm 0; since then the
  tools count AC with the Options' rules (`live.py` reads `settings.json`).

## Two probes on one vector: target AC 255

2026-11-05: VEC_GHOST was given 62h, VEC_AC's, and every attack's AC went to the see-through probe:
the dice log's "target AC 255" on every attack on the party. The install's bytes turned up twice in
the image: two probes on one vector, not chance. VEC_GHOST is 80h now, test_gamepatch checks the
vectors are distinct, and `buildcheck.py` checks every hooked vector points at its handler.

## Two sites on one number: the inventory's null-pointer write

2026-12-05: the psionic defence (#588) took site 199 (`NS_IMAGE + 148`), the next free number in DSCLOG's
table, which the lantern square's clearing (#580) used as one past it. Every inventory opening then ran the
psionic defence: DS:0004 written, the squares never cleared, and on Recompiled the stack lost after a loot
(Daaki's crash, exit code 65). The dice log's "The game restarted" at the press of I was the first sign in
DOSBox. The lantern sites are 244-255 now, DSCLOG's build fails if the table reaches them, and `nullguard.py`
reads the guard ([the log](logs/2026-12-05-lantern-site-clash.md)).

## See-through figures at a turn's end

- 2026-11-05/06 (logs/2026-11-05-fight-test.md): the see-through figures seen from a real hide
  (Cilla, thief level raised to 12 in memory: hides at 95; on 2026-11-06 a d100 of 94 hid her) and
  a real Invisibility.
- 2026-11-06 (logs/2026-11-06-solid-frames-turn-end.md, `walkprobe.py`): Move running out doesn't
  pass the turn. After E, STEALTH went to 0 within one Loader pass, but the figure kept its
  see-through picture through the enemies' turns (about 1.4 s) and was drawn solid when a party
  member's turn began: the view is drawn again from the map's main loop, which doesn't run in the
  enemies' turns. The 2026-11-05 "two solid frames" weren't seen in 38 more hidden steps (beside
  Gerakis and K'ratchek too): closed as not reproducible after the vector fix.
- Then GHOST_UNION (logs/2026-11-06-solid-at-turn-end.md): the figure solid about 0.1 s after the
  hiding ends, if the next enemy steps or swings. `ghostclear.py` dates from 2026-11-07.

## Figures gone from the map: the picture store

- 2027-01-02. The [Obsidian dragon](logs/2027-01-02-dragon-redraw.md) used its own 26 poses without the import.
  Moving the Wake placement to (26, 69) on a copy of area 50 put it clear of the furniture.
- 2027-01-02. The [Dragon](logs/2027-01-02-zdragon.md) was visible in both games. Five empty rows above
  its recoil kept `figfilm.py` from recognising that pose. Trimming them and adjusting the foot point gave all 26.
- 2026-11-08, the ambush after a long run of clicks: the party, and at times the foes, weren't
  drawn though their places were right; I then Escape (the inventory opened and shut) drew them
  again, for a while. Clicks on a figure not drawn missed (passuntil.sh gave up).
- **Found 2026-11-09** (logs/2026-11-09-missing-figures.md): the game's picture store and its 300
  slots are given back only at an area load. Each time the Loader dressed a member anew (any
  change to what its figure wears: inventory moves, a weapon's +0Fh written in memory) it marked
  the old pictures FFFEh and the game took a new slot and about 7 KB of store for each. The pens
  take 200 slots and 275 KB on arrival, so after some 30-60 gear changes there a picture lay past
  the store's end: drawn while in memory, never read back once let go, and every failed read kept
  the memory it took, until no figure could be loaded (all gone; I then Escape frees that memory,
  so they came back for a while). A long test in one area with many gear changes ran into it.
- Fixed: the Loader leaves a figure undressed when the store has no room (`_room_for`), and reuses
  the game's slots (logs/2026-11-09-picture-store-fix.md), so the store hardly grows.
  `fillcache.py`, which waits for the slot count to grow, has stalled since (4 s a change).

## Slot reuse and the inventory's icons

Opening the inventory puts every picture out of memory, and its icons are loaded through the same
cache and let go once drawn, so at 300 slots they are free for reuse: a search that always began at
slot 0 had the icons take one slot in turn (3,590 reuses in a cycle). PIC_REUSE now searches round
from after the last slot it reused (2026-11-09, logs/2026-11-09-picture-slot-reuse.md).

## The colours the game cycles

icons.py long said the game cycles only water (11-15) and fire (224-255), so the Loader's icons
of a green or violet tint shone with the water's blue (`shining`). The cycler's table (DSUN.EXE
22F8h, set up at 1CECFh) has four runs, 1-5 green, 6-10 violet, 11-15 and 240-248, and all turn in
the inventory: Greenbright's green blade, 16 pixels, had 13 of them change over four shots 0.4 s
apart (2026-11-18, logs/2026-11-18-item-glows.md).

## Frame rate measurements

- 2026-12-31, [wide view and lanterns](logs/2026-12-31-night-light-playtest.md). Both helpers matched
  fresh assemblies. On Wake, `ravtail.py` marked two ranges DIFFERENT. On the first Tyr pass the changes
  between `ns_cmp_table` and `rav_slots` were the live night coordinates, light count, centres and stamp kind.
  Those between `rav_xp` and `tail_mid` were in `shape_rows`. Compare the changed bytes with the symbol
  map before concluding that the game has the wrong helper. On Shattered Lands the live data after
  `label_put` and the expanded item tables gave the known warnings.

Before 2026-11-08 `framerate.py` averaged the walking speed over the whole run (the waits at a
target included), so every setting read 64 to 66 map units a second; it counts only while walking
since.

Results, pens-after-arena, the whole party walking, 2026-11-08. The old steady pace (schedule of
70 frames a second), walking speed not measured right:

| Cycles, settings | Shown/s | Undrawn/s | DOSBox CPU |
|---|---|---|---|
| 20000, all on | 6.1 | 16.9 | 21% |
| 35000, all on | 8.3 | 11.9 | 30% |
| 50000, all on | 10.6 | 8.0 | 45% |
| 65000, all on | 16.6 | 1.3 | 48% |
| 80000, all on | 17.4 | 0.3 | 57% |
| 100000, all on | 17.7 | 0 | 69% |
| 20000, steady pace off, the rest on | 17.0 | 0 | 21% |

The new steady pace (steps lost against an allowance of 1.5 ticks a frame):

| Cycles, settings | Shown/s | Undrawn/s | Steps run / lost a second | Walking, map units/s |
|---|---|---|---|---|
| 20000, all on | 10.5 | 7.3 | 69 / 26 | 114 |
| 20000, all on, steady pace off | 16.6 | 0 | (not counted) | 80 |
| 35000, all on | 15.7 | 1.9 | 72 / 24 | 112 |
| 20000, the mod's drawing off | 16.4 | 1.2 | 74 / 22 | 121 |

The faster drawing (2026-11-08, DSCLOG's shadows, dust and see-through figures redone with the same
picture; `obsidian-edition/tests/test_dsclog_drawing.py` counts their instructions). Each line is
two runs, before and after in turn in one session, the old build being `DSCLOG.EXE` and source kept
aside (`DSCLOG_ASM=` that source for framerate.py's symbols):

| Cycles, settings | Shown/s before → after | Undrawn/s | Steps lost/s | Walking, map units/s |
|---|---|---|---|---|
| 20000, all on | 10.2 → 15.5 | 7.5 → 3.5 | 26 → 25 | 113 → 112 |
| 20000, all on, steady pace off | 16.8 → 18.9 | 0 → 0 | (not counted) | 80 → 103 |
| 35000, all on | 16.0 → 18.9 | 1.6 → 0.2 | 25 → 14 | 113 → 141 |

### The rings for "show what can be used" (2026-11-16)

logs/2026-11-17-show-usable.md. The first build marked every usable thing of the region (87 in
the pens) and cost a walking party a tenth of its frames with a single ring in view; marking only
the view's (and 16 pixels round it) and looking again when the view moves brought the rings'
share down to a few percent, the names costing about as much again. Three framerate runs in a
row gave 0 or odd numbers because each began where the last had ended (the view had followed
the party to a wall): every run now starts from the same spot.

## The arena's first bout that didn't start

2026-11-02: topartyfight.sh ended "NO FIGHT" at (488, 232), and 60-odd more clicks south and walks
between (488, 232) and (488, 264) (the bone wall stops the party at 264) over several game minutes
didn't start it; two later fresh games that day started at once. The bout is GPL 2's entry at 1
(case gnum 3 = 1, "Step forward" sets it), run by MAS 42's code-111 trigger on object 2059 at (498,
341), beyond the bone wall, and it waits on flag 5 (MAS 42 sets it on loading); the flags can't be
read in the arena. Why it sometimes doesn't is open.

## The arena: leaving

- Out of the arena: done on 2026-11-01, the fourth run (`leavearena.sh` does it since); clicking
  inside the wall's boundary is the user's advice that day. The 2026-11-01 run lost its time
  getting the view to the wall: hence "don't walk south or east first".
- 2026-11-10, twice: walkto.py couldn't take the bone wall's gap on the way to a bout (it stopped
  at (488, 216-264), NO PATH, and its view snapped back); hence the drag and the click on the gap.

## The pens: Kurzak's patience and the alarm fight

- The way to the grate was worked out from the scripts and the region file on 2026-11-01; the
  entryway into the pens and the alarm at the stalker pen's door are the user's (2026-11-01).
  `pens-after-arena`'s place was checked by loading it on 2026-11-07. The door at (113, 90) was
  locked on 2026-11-04, with the party straight from the arena and Kurzak followed.
- Resting at the fire ring is the user's (2026-11-05), as is the way into the arena from the pens.
- Twice the party walked to Kurzak's stop and on toward the gate (1816, 408) after his call, and he
  ran out of patience ("That's it! Time's run out!"), then the alarm and a fight with every guard.
- 2026-11-06: `toalarm.sh` stopped short at (1832, 856), outside the fire room (its last walkto said
  NO PATH FROM HERE with the door open). The user caught a look click on an open door (the gold
  pole) taken for an open: it had closed it. The pointer was the sword before `restalarm.sh` (see
  [the pointer](#the-pointer)). In a fresh container the same day `toalarm.sh` then `restalarm.sh`
  worked first time, with the eye set by two right-clicks on bare floor.
- 2026-11-10: the fire room's door shut in a new game; Alagorn's talk tried through Kalzith.
- 2026-11-11: the user's save with Kurzak's door open but its square shut on the walk map
  (the party barred, Legcrusher standing still); a door action added to the call shut the door
  instead, and was dropped; the Loader's `kurzakdoor.py` opens the square.
- route.py won't walk through a figure: with someone standing at (99, 31), in front of Kurzak's
  entryway (99, 33-34, open), it found no way south from his stop and gave up, though the live
  grid showed the doorway clear.

## Pehtucl's chest

2026-11-07 (logs/2026-11-07-pehtucls-chest.md, logs/2026-11-07-review-fixes.md): the chest's USE
command and the shut type; `pens-new-chest` was saved then. 2026-11-08: `saves/trap-user`, a game
from before 2.14.0, where the chest was the game's plain one.

2026-11-16: `chestuse.sh`'s two blind right-clicks and its press at (161,72) opened the USE screen;
`pointer.py look`, the press at (163,70) and the look box's third button worked, and the script
does that since. 2026-11-17 (logs/2026-11-17-ingame-doc-checks.md), its first run in the game
(`pens-new-chest`, `shut.py`, teleport and the two walks): the look box "Chest" and its USE brought
"The chest is locked. Gerakis doesn't know how to pick the lock. Bash it open?", but the question
took the right-clicks of the script's last `pointer.py walk`, so the eye stayed up (the game
paused, rule 9). The script now takes the answer (y or n), presses it, clicks the messages after it
away and then puts the arrow back: `chestuse.sh n` and `chestuse.sh y` ("Gerakis smashes at the
lock, making a lot of noise but little else.") both ended with the walk arrow.

## The camp giant

On 2026-12-18 the party in Wake killed the [camp giant](logs/2026-12-18-unused-ssi-art.md)
on his first approach. A higher HP and better AC in the layout let him
finish the attack while the party guarded.

## Fights and the turn tools

- **"The game jumps its clock to the next event" (2026-11-20).** The Paralyzed-ends play read the
  clock every 50 ms with the whole party held and saw 3326 then 3806: a jump to the next timed
  event, it seemed, with a `Round 1` of about 50 combatants, most `?`, in the dice log. Watched
  every 20 ms with the initiative rolls traced (logs/2026-11-20-round-one-oddity.md), the clock went
  up 60 at a time, a round each, all in 0.1 s: the game plays the rounds, skipping every turn, and
  the dice log, waiting 0.3 s after an initiative roll, put six rounds' rolls under one heading.

- **A hang in a lasting cloud (fixed).** Moved from the guide: a kill made by DSCLOG's own far
  call of 4E0:61h inside a lasting cloud's round left the screen still and the pointer stuck at
  DS:A133h while the game's clock (DS:11D6h) ran on: `compare -metric AE` of two shots 5 s apart
  gave 0, and clicks did nothing. A restart was the way out; DSCLOG no longer makes that call
  there.
- From `fountain-user` the ambush defeated the party twice when turns were only passed (a
  Templar's Hold Person, the archers): hence every foe paralyzed first.
- 2026-11-16: untilturn.sh stalled on a member with no Move whose END menu was at the screen's
  left (toturn.sh presses E instead). `toturn.sh`'s E with no END menu up opened the Effects
  screen once (Seneca's Tab chose a foe out of reach, so Return did nothing), and closing it left
  the view at the map's corner: Tab moved it to the foe, `scroll.py` brought it back, and
  `passuntil.sh` (a click on the figure for the END menu) passed the turns cleanly.
- 2026-11-19 (logs/2026-11-19-backstab-str-line.md): the same again, `toturn.sh 3` ran out its
  timeout on Ester's turn with Tab cycling foes out of reach, and its E opened the Effects screen;
  Escape closed it with the view at the map's corner (camera 1728,0: `passuntil.sh` stopped
  "member 2 off screen"). `viewto.py 1112 1512` (the leader) brought it back, then `passuntil.sh 3`
  went on. A reload from fountain-user six times over (the hide and the move both had to pass
  for a backstab) ran cleanly each time.

- 2026-11-18 (logs/2026-11-18-squares-in-reach.md), walking a member square by square for the
  squares in reach:
  - A first sweep read every walk a square late: a walk the Move ran out on stayed the member's,
    and once the "can walk" bit was put back in memory the game went on with it from where F10
    had put the member. The tools now forget it with the edit.
  - Waiting 1.2 s of stillness right after the click took the wait before a walk begins for its
    end: wait for the place to change first.
  - A sweep's click on the square north of the Templar was a click on him: the member walked up
    and attacked, and the turn passed to the next member in the middle of the sweep.
  - F10 after the Move was all spent gave the points back and no walk: read as a tool's failure
    until the flags showed bit 0 still off (the game's own slip).
- 2026-11-20 (logs/2026-11-20-f10-after-spell.md), 2.19.0's "not seen" F10 cases played: after a
  spell (Curse, Reflected Image, Magical Stone after the last step and with movement left) the
  flags read 0 and the mend stayed out, as meant. A pin put on by `addeffect.py` after the last step
  got the walk back (one step, then the game ended the turn): the game's pin only clears bit 0,
  which the last step had cleared already, so the mend couldn't tell; fixed the same day (the
  member's effects read at F10) and played again. Getting to
  Ester's next turn, `passuntil.sh 2` passed turns until the party was defeated: the Templar's Hold
  Person had paralysed her, and a held member gets no turn.
  - A helper pass written before the branch was reorganised was taken out again and put back on
    the integrated base (the signature `vc` to `vd`): the design kept in the log, with its lines,
    made that an hour's work.

## An archer's turn and the quiver

2026-11-14: the user reported an archer's turn ending as its quiver ran dry. The code addresses in
the docs were first read in a memory snapshot and gave zeros (they are DSUN.EXE file offsets; the
fight code is an overlay): read from the file they gave the cause (the shots cut to the arrows left,
that cut count then marking the round's attacks spent, +181h 63h). With the fix the first play still
lost the turn, which looked like a failed fix until `turnwatch.py` showed +181h at 1: the turn
passed because the target was still standing, the game's own rule for every attack. The test that
shows the bug is a kill with the last arrow (target at 1 HP); a baseline build without the two
patches confirmed it. A first rerun with the quiver already emptied in that fight walked Ester up to
strike with her sword: arrows written in a fight aren't seen, so the count is set before the fight
starts.

2026-11-15: a Spellarcher beside a Slig shot the Screamer Beetle two squares off: a bow is used
only against a foe not beside the archer.

2026-11-18 (logs/2026-11-18-champion-chill-arrows.md): the elf champion's Chill Arrows, plain
arrows in #107's check (DSCLOG cast a spell arrow's spell for a party Spellarcher only), cast
Chill Touch once PROBE_ARROW let anyone not in the party cast them: seen with every other
champion Paralyzed and the party's turns passed, the elf's two shots at Cermak, one save failed
(STR 19 -> 18), one saved. The HP lines put the first Chill Touch's 3 on the second arrow's hit.

## The chance to hit: three numbers that were off

2026-11-17 (logs/2026-11-17-hit-chance.md). The first predictions held against the fountain's
swings were off three times, each a thing the code read from DSUN.EXE alone couldn't show: the
Templar's Ring of Protection (DSCLOG has the game count a ring's plus), the order of the swings
(the item list's, so Seneca's left-hand Hayneedle was the backstab, not her Shadowseeker), and a
hidden thief's second weapon, 2 worse than a plain swing because the attack set's flags stay up
from the first weapon and DSCLOG's `STAB_FIRST` takes back a backstab the swing never had. All
three were put in the prediction and the game loaded again: every number then agreed. (The third
was a fault of the game's and DSCLOG's, fixed by #116's `REAR_FRESH` on 2026-11-19; when the 2.19.0
branch took that in, the prediction's second swing became a plain one, or from behind by the
facing.) The lock
was lost twice to a pause that killed DOSBox and every holder; and a click on bare floor, meant
only to move the pointer off the panel, walked Lex 4 Move.

## The chance to hit under the pointer: the label that came back

2026-11-18 (logs/2026-11-18-hit-chance-hover.md). The label showed over the right enemy at once,
but grabs taken half a second after the pointer had left still had it, though the Loader's slot
was empty and DSCLOG's state said not shown. Window grabs every 30 ms showed the erase for one
frame and the label back for good; the same happened to a "Miss" put from a script, with the
squares in reach on or off. A whole-view redraw cleared it, so the Loader asks for one whenever a
label goes or changes. Two more from the same play: the first probe put the pointer at x 318 and
the view scrolled away (the figures were then looked for where the old camera had them); and a
dice log killed while the label was up left it standing over the guard for the next one, which
knew nothing of it.

## The combat log panel's buttons

2026-11-11 to 2026-11-16: the guide had two sets of coordinates for the level chip (262 or 268;
"the chip at 292,74 docks the panel"). 2026-11-17 (logs/2026-11-17-ingame-doc-checks.md), measured
in zoomed shots and each clicked: both were right in part. The chip is 256-290 docked and
expanded, so 262 and 268 are both on it; 292 is the - button's left edge, which docks an expanded
panel. The guide now has the one set, as `combatlog.level_rect` draws it.

## The LEVEL button that stuck

2026-11-09, `fountain-user`, Lex after `spellsetup.py 0=10 33 28`, clicks at 186-205,171: the LEVEL
button didn't move from LEVEL 1. It **did not come back** in a later check
(logs/2026-11-09-level-button.md: three loads with the same arguments, in and out of the fight, the
rules off too: 1, 3, 1, 3 each time). No fault in the game or the mod; the game's rule for the pages
offered is in the guide.

## "cannot save" used to save

The game's save compare is unsigned (79BBAh), so every −100 ("cannot save") saved. Since
`save_signed` it fails (with the manual's spells only at first; always applied, in no switch, from
2026-11-09).

Two natural 20s in a row came up on one Guard's saves (2026-11-08); nothing wrong was found.

## Quick saves (2026-11-17)

The first plays of quick save, quick load and autosave ([the log](logs/2026-11-17-quick-save.md)).

- **A key pressed with a message box up was lost, and the clicks after it walked the party.** F2
  sent right after `follow.py` (Kurzak's speech still up) opened no window; the clicks meant for
  PAGE 1, a row and LOAD landed on the map, the party walked off, and the "load" was read as done
  (the clock and the journal's id said otherwise). Now: `dismiss.sh`, then the key, then a shot.
- **The QUICK button missed.** A click at y 156 (its y in `savepages.PAGES`, 150, plus a little)
  did nothing: the buttons are drawn 18 lower (165). PAGE 1 at 76 had worked only by its top edge.
- **A window save landed on the QUICK page.** After F9's LOAD window the page stayed QUICK, so the
  next F1 save went to `SAVQ01.SAV`, a slot the rotation writes over. The Loader now puts the
  page back once the window is shut.
- **The research's "590:20" was not a segment to call**: overlay code names other overlays' stubs
  by numbers of its own. The stubs' real segments came from walking the stub table (file 47470h
  on: `CD 3F`, the overlay's file offset, its size, its entries of 5 bytes): the save is
  4242h:0089h, the save window's overlay 428Ah (20h LOAD, 25h SAVE).
- **The session's pauses killed DOSBox twice** in the middle of the arena trip; the quick save
  made with Kurzak's call pending was still in the game folder, and the trip went on from it
  (`loadquick.sh`).

## Turn Undead's unnamed target

A Turn Undead out of a fight starts one, and its line named the target "?" (the number had changed
by the time the dice log read it, the fight having renumbered the combatants); since 2026-11-09 the
record carries the creatures and the line names them (logs/2026-11-09-turn-undead-name.md: Cermak
on Kalzith). DSCLOG's per-fight tables moved to the far block then.

## The inventory's input

(2026-11-09.) For anyone trying a click there again: the stats panel is no cell; the game takes
clicks from its queue of events (the mouse handler at GAME_HANDLER posts (2, 0Eh, 0, x, y, -,
events) through 3164:023Ah; its keyboard reader, 31C48h, posts (1, 0Ah, 0, key, shift) from the
BIOS buffer through the same call), and never polled INT 33h's functions 3, 5 or 6 there. Clicks
with x and y changed to a portrait didn't reach the portrait's handler (70352h); **Space** (3920h)
in the inventory gives the shown member's portrait event 8: drawn again, and its EDIT NAME menu
opened (it then blocks every click; Escape posted after it didn't close it in step); **1-4** (the
table at 6FDD0h + 1E3Bh) give event 7, which doesn't draw the shown member again.

(2026-11-18, logs/2026-11-18-spell-arrows-info.md.) The item box's INFO: the first INFO clicks
missed because the button was read off a full 320x200 shot at about (258,53); a zoomed crop showed
it at (291,57), right of where it seemed. A Spellarcher made in memory by its race, classes and
kit byte alone still showed NO ONE under the spell arrows' USEABLE BY: the sheet's class mask
(+12h, still the preserver's 80h) failed the game's own test before DSCLOG's; with the fighter's
20h added, "Cermak" showed. The first note, an extra row under the list (SPELLARCHERS ONLY, then
SPELLARCHER ONLY), ran into the box's right frame (about 15 letters fit a row): the user chose the
heading, SPELLARCHERS:, in USEABLE BY:'s place.

## The creation screen and the roster

### The roster and the Loader's creation gear

2026-11-15, in-game checks of the kit rebalance (logs/2026-11-15-kit-rebalance-checks.md): a
Myrmidon made in one session had "long sword, polearm" and a polearm in the backpack; ADDed from the
roster in the next session it had the long sword spec alone and only the game's gear. The game
writes the new character to the roster at DONE; the Loader's changes (weapon spec defaults, kit
gear, fuller starting gear) come after, in memory, and reach the party that is played then, never
the roster. The Myrmidon's polearm spec went into DSCLOG (MYRM_POLEARM, written at DONE) and was
seen kept after a restart; the Loader's creation gear for the roster took three fixes (log part 7):
VIEW CHARACTER's GEAR_WAIT cleared the gear flag when STATS weren't fresh (never, on the creation
screen); the Loader cleared it in a pass made while the weapon window was up, giving nothing; and
the character being made reads Okay, not New, until after the roster write, so the Loader's gear
steps skipped it. With DSCLOG naming the character (GEAR_WHO) and holding the roster write
(GEAR_HOLD) for the Loader's heartbeat-checked pass, two fighters ADDed after a restart had their
gear. Along the way: a worker restart killed Xvfb and DOSBox (restart both); clicks at the main menu
did nothing until the mouse was captured (the guide's note); a kit row ignored its click because NO
KIT was still marked; BackSpace in the name field does nothing (Delete does).

2026-11-16 (logs/2026-11-16-roster-gear.md): a review of that fix found it only for weapon
specialization on: with the rule off, CR_WEAPONS returned before naming the character, and kit and
fuller starting gear still missed the roster. DSCLOG's GEAR_MARK names it there too. A Swashbuckler
made with the rule off (Arm and Leg Armor from the Loader) and a Myrmidon with it on (the bone
polearm in the backpack, the sling, specs long sword and polearm) were each ADDed after a restart
with all of it. A worker restart between DONE and the ADD killed Xvfb and DOSBox again, which here
served as the restart; the main menu took about 30 s after the title clicks.

### The Spellarcher's Fine Bow and starting arrows

2026-11-16: Four half-elf fighter/preserver Spellarchers made from CREATE CHARACTERS
(logs/2026-11-16-spellarcher-fine-bow.md). CHOOSE A SPELL came before the weapon window, so the
Loader's kit gear (after the window) saw the picks. A third character, at INT 15, had two picks, not
four: the third click meant for CHOOSE A SPELL took Shocking Grasp's place after the list closed up,
and the fourth landed on the weapon window. Two of the four got a gear pass while their creation
screen was still up (the stand-in record is New), its lines in the dice log before the picks; the
game threw that gear away at DONE. The party of fresh characters then lost the arena's first wave
in melee, so the Fine Bow's shot was taken from `tofight.sh` with Ester's bow renamed in memory.

### CHOOSE A SPELL's grid and the unchanged game

2026-11-16: the user saw the spell icons sit right of centre. The unchanged game (its own DSUN.EXE
in DOSBox, no DSCLOG or Loader) gives a new preserver no CHOOSE A SPELL, so its window was read from
the game's RESOURCE.GFF instead (WIND 17500, the same as the Loader's copy then): 21 places in seven
columns, filled middle five first, then the right-hand column. A level-up in the unchanged game from
fountain-user (Lex's XP to 4,999, the Templar killed by Jenna) didn't come before the party, passing
its turns, was beaten.

## DUAL and level-ups

### The Brute who became an air cleric

2026-11-16: checking the kits' DUAL bans in the game (logs/2026-11-15-kit-rebalance-checks.md part
9): a Brute may not change class to air cleric, and DSCLOG greyed that class, but the DUAL window
has one CLERIC row for all four spheres, lit while any is allowed, and the game's sphere menu after
it makes its title row, or the menu closed, the air class. Cermak, a Brute in memory, became an air
cleric by closing the menu. DSCLOG's PROBE_SPHERE now refuses a barred class there (no change, the
window shut). The same session's stalls: [fights and the turn tools](#fights-and-the-turn-tools) and
[Pehtucl's chest](#pehtucls-chest).

### The level-up and DUAL checks

2026-11-16: the Arcanist's and the Scholar's level-up and DUAL were played from `fountain-user` (log
part 10). DOSBox and Xvfb had died again while the session sat idle. Lessons: the DUAL window's
scores are the creature record's (raising INT on the sheet did nothing); the turn tools' stall is in
[fights and the turn tools](#fights-and-the-turn-tools).

## Pictures for the docs

- `docs/look-box.png` (2026-11-17): the picture had only a Screamer Beetle's HP/AC and THAC0/AL
  lines; no creature with magic resistance was in reach of the saves (all of the pens' creatures
  read with `monsters.monster_lines`), so it was retaken on the pens' Zombie (IMM POISON).
- Checking a figure's glow (2026-11-09): a red patch at Gerakis's feet was taken for the pointer,
  and his boots for missing: the pointer's animation changes pixels too, so move it off first.
- The Loader's own window (2026-11-07): keys typed with DOSBox focused reached the game (the letters
  toggled its animations): focus the Loader before typing.
- The window attached to the kit's game (2026-11-19): a first backstab loop passed turns in a
  running fight for twenty rounds while the free Templar killed Seneca (no hiding, no backstab); a
  reload a try, with Reconnect each time, found one in two loads.

- The window's "Connected" after DOSBox ended (2026-11-19, logs/2026-11-19-older-loader-bugs.md):
  on Linux a read of `/proc/PID/mem` for a process that has ended returns nothing and raises
  nothing, so a window attached to a DOSBox it hadn't started never saw it go, and its party table
  failed on the empty reads at each kit reload; the Loader's reads now raise then.

- The Options tab's tall picture, its earlier set-ups and sizes (moved from the guide's recipe, which keeps the 2026-12-07 one):

    - A tall picture of the Options tab needs a screen taller than the window: Xvfb `-screen 0
      1400x3400x24`, then `xdotool windowsize W 1320 3300` (`xdotool search --onlyvisible --name .`
      finds the window: its title, "Dark Sun Obsidian Edition Loader ..."). The Options tab at
      (1061,132); a section's header toggles it (Rule changes at 720,260 with all closed), or
      settings.json's `options_open` (a list of the sections' keys: `in_game`, `rules`, `custom`,
      `new_content`, `engine`, `speed`, `picture`, `ravager`, `saves`) opens them as the window starts; the picture is x
      608-1314 from y 116 to under Restore defaults (706x1964 on 2026-11-16; with every section open
      and the fewer switches, 706x1536 on a 1400x2400 screen, 2026-11-18), saved as a 256-colour PNG.
    - Retaken 2026-11-27 (the docs audit), no game needed: the Loader alone, `python3.12 -m dsloader
      view` (the container's python3 has no tkinter) from an export of the folder at a neutral path
      (`git archive HEAD:obsidian-edition | tar -x -C /opt/obsidian-edition`: the Engine section prints
      the program's path), with a stub `dosbox-x/dosbox-x` there that answers `-version` with
      `DOSBox-X version 2025.12.01`, so the Engine section shows the default as a player has it, and
      `options_open` with `engine` and `picture` too (nine sections). The Options tab was at
      (1116,132) by then (the Journal tab came before it); the picture 706x2619, y 116 to 2735.
    Retaken 2026-11-29 the same way (squares in reach's new label, the sequel's Shattered Lands' screens
    box): Xvfb `:57` 1400x3400 (`:55` left to the game), HOME pointed at a scratch folder; 706x2685.
    Retaken 2026-12-06 the same way (Day and night, GUS patches): 706x2852, y 116 to 2968 (logs/2026-12-06-options-picture.md).
    Retaken 2026-12-07 (the Dark Sun Recompiled section; `options_open` naming all ten sections, `recompiled` too):
    706x3282, y 116 to under Restore defaults. **Xvfb 1400x4200 and the window resized to 1320x4100**: at 3400 high
    the window stopped short of Restore defaults (logs/2026-12-07-recompiled-options-section.md).
- `docs/dicelog-readable.png`'s first set-up (2026-11-19, logs/2026-11-19-final-audit-fixes.md), before the two-display one of 2026-11-29: Xvfb `:55` at 1700x900 (started by hand before `loadsave.sh`: start.sh only starts one when none runs), DOSBox at 0,0 and the window moved to 340,0 (`xdotool windowmove`; no overlap, so `click.py` still reached the game); attached with **Reconnect** (1462,70 on the screen): first Ctrl+F10 to DOSBox (it lets the mouse go), after it `xdotool windowfocus` DOSBox and a click in it (it takes the mouse back).
- The class outfits and picstart.sh (2026-11-27, logs/2026-11-27-outfit-screenshots.md): picstart.sh started the game without the dice log before that day, so its pictures showed the copy's older looks, not the outfits the Loader puts on live.
- A killed game under the Loader's window (logs/2026-11-19-older-loader-bugs.md): before 2026-11-19 a window attached by Reconnect said "Connected to the game" on after its DOSBox was killed, and Start did nothing; since then it says `Disconnected (process N has ended). Waiting for the game...` within a few seconds.
- An old Loader's window (origin before 2026-11-19) across a kit reload: it needed `kill -9` of DOSBox to show its stale "Connected" and the party table's `unpack requires a buffer of 4 bytes (game.py:798)`; a plain `kill` let DOSBox's own exit give a read error, which it did notice.

## DOSBox-X and the memory file

2026-11-18, an experiment for the modernisation plan ([the log](logs/2026-11-18-dosbox-x.md)): the
mod ran under DOSBox-X 2026.10.01 (built here) with the game's memory in a file the Loader read
and wrote.

- The first start stopped at "Mel Fatal Error #: 26 ... DSP Detect Fail": DOSBox-X's Sound
  Blaster is on IRQ 7 by default, the game is set up for 5.
- `follow.py 29` stalled with the view on a wall: the middle-button drag did nothing, because
  DOSBox-X gives that button to unlocking the mouse unless `middle_unlock=none`.
- With DOSBox-X's default `dos=high` the helper was refused the HMA and put its far block in
  upper memory (its other path worked), leaving no room there for the game's buffers.
- A write to code through the file was acted on at once in the helper and not in the game's own
  code, on the dynamic core; the same test on DOSBox 0.74 (through the process) was stale in
  both. Before that day nobody had tested whether 0.74's dynamic core sees the Loader's writes
  to code: it doesn't, once the code has run.
- The session was paused by a usage limit in the middle; every process was gone afterwards
  (Xvfb and the `/dev/shm` memory file too) and the game was started afresh.

2026-11-19, the engine built from it ([the log](logs/2026-11-19-dosbox-x-engine.md)):

- **The pointer went three times too fast down the screen in a Triple window.** `sensitivity=33`
  is DOSBox-X's speed across only; the speed down wants a second number (`33,33`). The
  experiment never saw it: it played in the single window, where 100 is right either way. Found
  by moving the hand 60 pixels each way and reading the game's pointer on both engines.
- **Plain at Triple and Quadruple was an empty grey window** (`normal3x`, `normal4x` on the
  surface output), while Scanlines and TV at the same sizes drew. The first grabs were taken at
  the dark SSI logo and showed nothing wrong; only a grab at the main menu did.
- **Full screen "switched" with nothing to see** on a bare Xvfb (the window stayed 640x400): it
  needs a window manager. With openbox the picture filled the screen's height at 4:3.
- **A start one second after killing the last game failed**, twice, with nothing on the screen
  to say why: DOSBox-X was still closing, and the Loader rightly refused ("still running"). The
  script's output had been cut by `tail`, which hid the refusal.
- **`fightout.sh` with no edit lost the fountain ambush** (the party defeated in round 8, four
  foes killed): a whole fight all the same, but no autosave follows a defeat, so the autosave
  seen under DOSBox-X is the area change's.
- The menu's first click after the title was lost twice when the game was started by the
  Loader (never from `start_dosboxx.sh`): the clicks again loaded the save.
- A usage limit paused the session; Xvfb, the games and the Loader were gone afterwards, the
  built DOSBox-X and the work folder were still there.

## When things were learned

The recipes in the guide mostly carry no date; a recipe with a log names its date in the log's
file name. The others, by the day they were found. Each day's logs are listed in [the logs'
index](logs/README.md), by date.

- **2026-11-01**: the pointer's cycle; walkable ground only (the user); the middle-button drag
  (the user); clicking ON a message box; the YES/NO check; doors with the look pointer (the user);
  "NO LINE OF SIGHT" at the pens' gold post; the recompiled program as the target; the pens' route
  from the scripts; the arena's waves and the way out.
- **2026-11-02**: the window size; AC in the inventory; the party's item lists; the parts of an
  AC; ability items and memory edits; the inventory screen's places; a spell's description box;
  the first bout that didn't start.
- **2026-11-04**: the game making a region's map objects near the party; `teleport.py`; Psionic
  Blast without a blaster; the weapon rack's contents.
- **2026-11-05**: a Shinobi for a test; hearing the game and the game's table of sounds; the
  see-through figures and `ghostchk.py`; the arena's flags can't be set from outside; route.py
  won't walk through a figure; looting a body (the user); reading a scroll; the inventory panel's
  picture for the docs; passing one member's turn; seeing foes attack; Kalzith.
- **2026-11-06**: people's gear (`people.py` since); a big frame see-through; a hidden walk to
  Move 0; a blow from outside a fight; the environment's setup script; a fresh container by hand.
- **2026-11-07**: the look pointer pauses the game (the user); `pointer.py`; `ghostclear.py`,
  `rec.py`; the game's free things and `arenatrip.sh`; the view in the enemies' turns and in a
  fight; the Loader's own window for a screenshot (the opening show over within about 15 s of the
  seal); picking a pocket.
- **2026-11-08**: a creature's level / hit dice; `rolog.py`; frame rate and cycles; the creation
  screen; the talk keys; View Character (from the inventory); the leader button; talking to
  someone who walks; the Trustee's pocket; an XP award by hand; the panel and the turn tools;
  casting spells for a test (the basics from 2026-11-07); a spell outside the caster's spheres;
  level and class tests on a foe; spells rolling to hit; Turn Undead; test_dsclog's slow failures;
  Wake of the Ravager's level-up.
- **2026-11-09**: a person's new gear and old saves; checking a figure's glow; the feet's place;
  the walkthrough; comparing loudness; where the turn's movement is; a weapon's rule in a fight;
  the combat log's doc pictures; giving an effect in memory; Turn Undead the AD&D way; combatants
  past 64; the panel's level chip; Minute Meteors and Flame Arrow; `foeset.py` and its group;
  monster powers, dual-classing and resting; the picture store and slots; lots of items on the
  ground; the large dice in the item box; an item's icon in the game.
- **2026-11-10**: `setcount.py`; the arena's people made at its first visit; a multiclass
  character; a held item changed in memory; an item type's record; a class in memory; the Loader
  window's Help; a spell box's text; View Character as the first bottom icon; the window Loader's
  `game.lock`; the load window for the docs; a rule by size; `held_hit`; a shot with a weapon put
  in memory; melee reach; a grand master; every HP change with its time; the sound descriptor's
  +0Ah; a clean install and the release zip; the fire room in a new game; someone else's talk
  through Kalzith; water for resting (the user's idea).
- **2026-11-11**: reading a value inside a script; no call from Kurzak after a rest; a
  Spellarcher; a lock barred until a level; pointer trails; the weapon rack's tool; looting with
  T; selling with S; the shop and pocket tools; `docs/viewer.png` retaken; the combat log panel's
  level button and its GIF; bodies under the party's figures and Caps Lock; the grate's Hack for
  the first melee weapon in either hand; the installers' public links removed; Kurzak's door
  barred on the walk map (`doorwatch.py`); psionic powers picked at creation, DROP and ADD from
  the roster.
- **2026-11-12**: a kit chosen at creation (NO KIT clicked off first), a fire cleric/fighter
  Battle Dancer's starting gear.
- **2026-11-14**: an archer's shots and its turn (`turnwatch.py`, the attacks byte +181h); arrows
  set before a fight; readying arrows in a fight; `tofight.sh`; the floating arrow count.
- **2026-11-15**: every kit at creation and the KITS page's rows; a name at creation (Delete, not
  BackSpace); the Loader's gear and the roster (`gearpoll.py`); the DUAL sphere menu; `kitset.py`,
  `canuse.py`, `sheetinfo.py`'s kits; a level-up for a test (XP just short, then a kill).
- **2026-11-16**: the main menu's 30 s after a fresh start; the roster's order (the game's five
  first); a party made on the creation screen into a fight; CHOOSE A SPELL's picks by INT and its new
  grid (`spellgrid.py`); a named weapon for a shot; the unchanged game for a comparison; View
  Character's icons in play and the Effects page's MORE; `levelup.sh` on the first icon (113,71);
  the Spellarcher's Burning Hands arrow button gone.
- **2026-11-16**: the class-outfit pictures (`prototypes/outfits.py`) first put only into each
  party object's own pair in the Loader's copy of SEGOBJEX.GFF, and the game, run without the
  Loader so it wouldn't dress the figures again, drew the party as ever: without the Loader the game
  draws the figure's own picture (2095...), not the pair. `outfitgame.py` writes both
  (logs/2026-11-16-outfit-look.md).
- **2026-11-17**: the guide reorganised (one startup checklist; memory edits in RESEARCH.md);
  `chestuse.sh` as ROUTE.md describes it, `setitem.py` added; the combat log's buttons measured,
  `chestuse.sh` run (and given the answer to Bash it open?), `setitem.py` run, the look box's
  picture retaken on the pens' Zombie, Escape not closing a Look box.
  The picture and the music device: `picpattern.sh` (a DOSBox under another name, so no tool takes
  it for the game), `picstart.sh`; Linux's DOSBox has no DirectDraw and doesn't stretch its full
  screen without OpenGL; no MIDI in the container (logs/2026-11-17-picture-music.md).
- **2026-11-18**: the colour cycler's green and violet runs seen turning in the inventory
  (Greenbright); `setitem.py obj=` and `rec=`; Tanelyv's chest piece found as object 2004; the
  Searing Blade's name whole in the box, label and dice log (logs/2026-11-18-item-glows.md).
  The item box's INFO button and its USEABLE BY list; a Spellarcher in memory needs its class
  mask (logs/2026-11-18-spell-arrows-info.md).
  Most switches always on: settings.json can't turn them off any more (its keys dropped as read),
  so a rule off for a test is a memory edit of DSCLOG's rules words; settings.json's
  `options_open` opens the Options tab's sections for a picture (logs/2026-11-18-fewer-switches.md).
  DSCLOG's signature went to `DSCLOGvb` (the sold items' queue names its items): every playtest
  tool that looks for the header by it changed with it. The buyback with the Loader's dice log
  stopped (its pid killed, 7 s past LOADER_FRESH) frees the item as the game does; T shuts the loot
  window itself, so an Escape after it opened EXIT: SAVE GAME? (logs/2026-11-18-audit-fixes-1.md).
  The champions' bout: one foe's AC read by naming the foes apart in memory, the rest at 1 HP and
  the one at 200, then fightout.sh's loop with the foes' HP kept and the party healed each pass
  (now `KEEP_HP=1 HEAL=1`); one foe's attacks by Paralyzing the others and passing turns; the dice
  log's HP lines lag a hit when two land close together; a click below the view opened EXIT: SAVE
  GAME? (logs/2026-11-18-champions-gear.md, logs/2026-11-18-champion-chill-arrows.md).
  An item box opened by a right-click in the inventory closes by itself about a second after the
  pointer moves off it; `docs/elvenkind.png`'s crops found by matching pixels (the boots' at
  +173+95, not the +183+95 an earlier log gave) (logs/2026-11-18-docs-review-2.md).
- **2026-11-18**: the game's rules of movement in a fight (10 and 14, a step begun with 10,
  diagonal steps first, corners cut, enemies hold nobody), F10 and its limit, DSUN.EXE's overlay
  stubs, the party's squares at DS:0546h, the view dragged in a fight, and the walk tools
  (`movestate.py`, `squarewalk.py`, `squaresweep.py`, `squarecost.py`)
  (logs/2026-11-18-squares-in-reach.md).
- **2026-11-18** (the integration): the six additions of 2026-11-16/17 (journal, picture and music,
  chance to hit, quick save, quests, showing what can be used) rebased onto the reorganised branch
  and checked together in a private game: the helper's signature `DSCLOGvc`, quick save's header
  fields moved to +1868, 29,424 bytes of upper memory free in one piece
  (logs/2026-11-18-integration.md).
- **2026-11-18** (the features, 2.19.0's checks): the stack on #112's helper, which had 224 bytes
  and 36 paragraphs left: two routines moved into the tail and the squares' map into the PSP;
  the game's three key tables read (A and F6 the animations; R free); R, F10's mend (an attack
  that kills leaves the turn, +1ABh counts the commands), the panel under windows; the arena
  reached with no memory edit and its autosave loaded; the Loader's window on a second display,
  where the Characters tab's KeyError showed (logs/2026-11-18-modernisation-features.md).
- **2026-11-18**: DOSBox-X with a memory file (`start_dosboxx.sh`, `PT_DISPLAY`,
  `DSLOADER_MEMORY_FILE`); `codepatch.py`; a dynamic core runs on with old code after a write
  from outside (logs/2026-11-18-dosbox-x.md).
- **2026-11-19**: DOSBox-X as the Loader's other engine: a game the Loader started adopted by the
  kit (`dbxadopt.sh`), the tools finding its memory file by its pid; the pointer's two
  sensitivities; the pictures that draw; the speeds measured on both engines; `dosboxx_memtest.py`
  (logs/2026-11-19-dosbox-x-engine.md).
- **2026-11-20**: F10 after a spell and after a pin, 2.19.0's last "not seen" item: a cast zeroes
  the turn flags (the mend stays out); a pin after the last step got the walk back (fixed: the
  member's Paralyzed or Stuck read at F10); a held member's turn is skipped; `f10watch.py` (logs/2026-11-20-f10-after-spell.md).
- **2026-11-20**: DSCLOG's `F10_PIN`: the game's F10 itself leaves a Paralyzed or Stuck member where
  it is, after the last step and with movement left; the controls unchanged (logs/2026-11-20-f10-held-stays.md).
- **2026-11-21**: the looks by what's worn (`prototypes/wornlooks.py`) in the game, standing,
  walking and in Pehtucl's ambush; with no Loader attached Tab + Return opened the game's menu and
  E the Effects screen (the nearest-enemy pick is the Loader's): attack by clicking the foe. The
  `fountain-user` party was first taken from the screen for a human man's and was four women
  (`dsloader save` lists it) (logs/2026-11-21-worn-looks-in-game.md).
- **2026-11-21**: DOSBox-X's unchecked items played: the start script's settings turned back for an
  autosave (the dice log restarted); Entangle's box over the party; a killed DOSBox-X's memory file
  left in /dev/shm (logs/2026-11-21-dosbox-x-unchecked.md).
- **2026-11-28/29**: the kit sweep in both games: the sequel's fourth character made closed the game (a pop-up
  asked with the creation screen open kept 24 KB of the far heap each time), and a new Wanderer handler in DSCLOG2's
  segment jumped to a tail label, so DOSBox died at the opening talk; found by RAV_SKIP runs, a day's bisecting
  (logs/2026-11-28-kits-both-games.md).

- **2026-12-13**: the recompiled program made as loud as DOSBox 0.74 (the owner's ask). The first comparison
  of the same sounds on both showed the loudest samples level and two hissing sounds still 2.5 and 2.7 dB louder
  on the program: DOSBox joins a stream's samples by straight lines, the program held each. And one sound of
  the sequel's seventeen differed by 5 dB: it had been asked for 3 s after sound 3, a loop played at volume 80,
  and both engines play what follows a loop at 77h or at the loop's 99h by when the request falls
  (logs/2026-12-13-recompiled-sound-levels.md).

- **2026-12-18**. [Script slips](logs/2026-12-18-script-slips.md). A live probe replacement and
  a return from a temporary item probe showed BAD GPL EXIT. Installing the sale dispatch before
  loading worked. The sequel's probe refused even a fresh copy because GPL 140 changed inside
  its long comparison. A shorter checked range worked. Level-up prompts paused both games' XP awards.

- **2026-12-18**. The [restored conversations](logs/2026-12-18-cut-content.md) showed that a
  menu called directly can fail on Bye when the whole conversation works. Gilal called her own
  menu again on the second cry. In Wake, cycling from Look twice put the pointer on Attack.

# Moved from the guide's recipes

History taken out of [PLAYTESTING.md](PLAYTESTING.md)'s recipes on 2026-12-07, under the guide's section
it came from; the
recipe there states how things work today.

## From the guide: Setting up a container

- 2026-11-30: a cloud environment's network policy blocked the Ubuntu archive (`apt-get` failed), so the
  gythka's play check ran on a GitHub runner ([its
  workflow](logs/files/2026-11-30-playcheck-gythka.yml)); a later session that day had `apt-get install
  dosbox xvfb xdotool imagemagick` work again, hence "try it first".

## From the guide: A game in DOSBox-X

- The menu's clicks after the title in DOSBox-X: a wait of 12 seconds was too short once, and the clicks
  landed on the menu as it came up; the recipe waits 15.
- Watching a DOSBox-X game end: the first watch of the process, `/dev/shm`, the lock file and
  `quests.json` showed the Loader reading on for 16 s after DOSBox-X had gone.

## From the guide: Controls

- The game menu (2026-12-25, [log](logs/2026-12-25-esc-menu-and-stone.md)): until that day Tab opened it and Escape with
  nothing open asked EXIT: SAVE GAME?. Older logs click on the game's own smaller menu: the disk (saves) at (141, 100),
  the sliders (options) at (160, 99), the sequel's (158, 100), and the maze (area map) at (184, 100).
- The overhead map's O (2026-12-01): the game's own O opened the overhead map and couldn't shut it; since
  that day O does nothing on the map under the Loader, and M opens and shuts it in both games.
- The squares in reach: since 2026-11-29 a settings.json without `squares_shown` means hidden (they stay
  hidden until R first shows them).
- The combat log panel out of a fight: since 2026-12-06, with no `combat_log_open` in the settings (a
  fresh work folder), it is shown from the start.
- The panel and the screen's edge (2026-12-01, [log](logs/2026-12-01-log-panel-edge-scroll.md)): before
  the fix, with the combat log panel up, scrolling the map at the screen's edge left a row of pointers on
  the map, 64 apart (a scroll step); with the panel hidden there never were any.

## From the guide: Walking, the view and doors

- [2026-12-21](logs/2026-12-21-isles-landing.md). A tunnel entrance
  placed last in the draw list was outside the visible scan even with
  the party directly below it. Restoring the y sort made it visible.

- [2026-12-20, pack kanks](logs/2026-12-20-isles-rewards.md).
  A 31h at the end of the arrival call stopped MAS 19 before it
  registered the east exit. Use 19h to return from a 14h call.
  The party could then reach the Cliff on either roll.

- [2026-12-20, the lamp row](logs/2026-12-20-isles-messages.md).
  Walking sideways from (14,87) to (13,87) in the Collapsed Tunnel
  repeated the night message. Guarding the row until the party leaves
  fixed the lamps, the cave-in sign and the Far Sands stones.

- [2026-12-20, the shore](logs/2026-12-20-isles-tunnel.md). A test
  which filled a roaming registration with bare 61h bytes stopped the
  area's master with BAD GPL EXIT. Jump over the registration to hold
  a speaker. The filler bytes belong after the jump.

- 2026-12-17. In the [borrowed art tests](logs/2026-12-17-area-imports.md) a tile
  assigned number zero decoded in the editor but appeared black in Tyr. Both engines drew
  the menu frame at RESOURCE BMP 12000 instead of the creature at the same number in
  the object file. Reserving zero and excluding RESOURCE numbers fixed the two displays.

- 2026-12-20. The [area 68 check](logs/2026-12-20-wake-ground.md) showed
  black ground at MAP zero. Three zero-bit PLAN objects left a solid tile unchanged.
- 2026-12-20. The [party weapons check](logs/2026-12-20-party-weapons.md)
  found that outfitlive.py looked up Lex as an elf. Using layer 307 gave his
  Fighter/Preserver outfit and both pictures matched with his shield off and on.
  The Tyr javelin hit next to Gerakis. The live pictures matched even when
  the other combatants hid the weapon.
- 2026-12-19. In the [NPC equipment check](logs/2026-12-19-npc-gear.md)
  the full first wave killed the test party before Kraxis could swing.
  Keeping just one guard with him let the log show all three attacks.

- 2026-12-19. [SL slot 32](logs/2026-12-19-walls.md) had 30 WALL banks
  left over from the empty slot. The editor counted them until it used
  the Loader's replacement step.
- 2026-12-18. In the [merged shop check](logs/2026-12-18-shop-merge.md)
  the games displayed the device refusal only briefly. A capture just after
  releasing Sell showed the message. The cure purchase took effect on the
  first click in both games.
- 2026-12-18. [Isles sheets and services](logs/2026-12-18-isles-stats.md).
  Kivssan inherited Dirssa's sheet when two private creatures shared a donor.
  Twelve distinct NPC sheets loaded in each game. Private door numbers
  passed the key check without changing the leaf. Ordinary Sell offered
  zero for an item valued at zero. The no-sale marker is 9999.
- 2026-12-18. The [area service checks](logs/2026-12-18-area-round7-followup.md)
  found that only native door numbers swing and update passage. A zero
  price still permitted a sale in Wake. The stock heal depends on the
  party's powers.
- 2026-12-18. The [watch quest](logs/2026-12-18-area-quests.md) used
  numeric locals (kind 2) to remember a line number across menu replies.
  Kind 14 only holds a yes or no. Both games saved bit 15, kept the lower
  bits separate and ran a 65h handler after the raider died.
- 2026-12-17. The [Grey Isles tests](logs/2026-12-17-area-creatures.md) showed
  that the eye pauses the change walk. A talk that creates a callback must
  reserve separate script numbers for the two. A Shadow base leaves the
  figure translucent. A Screamer Beetle can stay back casting Psychic Crush.
- 2026-12-17. In the [borrowed script tests](logs/2026-12-17-area-import-scripts.md),
  each imported visitor offered the quest. Both borrowed chests showed the chosen weapon.
  The two SL monsters started a fight in Tyr.
- 2026-12-17. In the [area script tests](logs/2026-12-17-area-scripts.md), hunt orders at
  map load brought the guards straight to the party, even from 29 squares away in Tyr.
  Giving the orders from a sight trigger left time to talk to the quest giver.

- 2026-12-17. The [area tests](logs/2026-12-17-area-editor.md) found that a save from the pens
  retained its former triggers even with the doorway first in MAS 41. Re-entering loads the new MAS.
  In the sequel a bare move and return trigger left the new map washed out until reload. Setting
  the view bounds and bracketing the setup with request 37 as Tyr does cleared the colours.

- A member drawn into someone (2026-11-29, logs/2026-11-29-party-formation-npc-feet.md): out of a fight a
  member could rest on a square under a creature's feet, drawn into it; the fix that day made every such
  square count as taken (`onfeet.py` checks it).
- A door's pieces (2026-12-01, logs/2026-12-01-party-through-doors.md): a door's pieces are drawn like
  figures, and the feet marks counted them, so the members stopped at an open door while the leader
  walked on; since that day the marks skip things of kind 1 (objects).

## From the guide: The creation screen

- NEW with nothing chosen: since 2026-12-06 (logs/2026-12-06-creation-nothing-selected.md) the creation
  screen opens with no class, discipline, sphere or kit marked, in both games.
- AGE and the dice log (logs/2026-11-19-older-loader-bugs.md): before the fix (origin up to 2026-11-19)
  the dice log gave the creation screen's stand-in an age of its own each roll (`NAME is N (... = [k])`),
  which disagreed with the age the character kept.
- A portrait click on the creation screen: before 2026-12-06 it gave the sequel's new race fighter; since
  then it leaves the class empty in both games.
- EDIT then a portrait click quit the game before 2026-11-29 (logs/2026-11-29-ravager-edit-crash.md), in
  the sequel with the Loader's rules; **Shattered Lands' EDIT** had the same fault (kitbegin.sh, the
  member right-clicked (64,52), EDIT (110,57), the portrait 8 times to a half-giant, then (250,26) takes
  fighter off: the game quit, return code 01h). These are the steps to check it stays fixed.
- The order of the windows at DONE: since 2026-11-29 (logs/2026-11-29-one-pick-window.md), in both games,
  a preserver's CHOOSE A SPELL, then PICK A PSIONIC POWER, then the weapon window. In Shattered Lands the
  psionic powers' window came after the weapon window until 2026-11-29, and a click past CHOOSE A SPELL's
  last pick landed in the weapon window; in Wake of the Ravager the weapon window came after the powers,
  but from 2026-11-28 to 29 the powers came after it (logs/2026-11-26-ravager-spec-pick.md).
- The weapon window before 2026-11-23 (logs/2026-11-23-ravager-weapons.md), when Wake of the Ravager's
  kinds came in: three rows from (72,46), the cahulaks (245,78), the bow (105,112).
- The rules always on: since 2026-11-18 (`game.ALWAYS_ON`, logs/2026-11-18-fewer-switches.md) the Loader
  drops their keys as it reads settings.json, and since 2026-11-19 (logs/2026-11-19-free-dsclog-room.md)
  DSCLOG no longer reads their bits (`held_hit` among them), so clearing one in memory changes nothing
  (but the saves at a level up, `ruleshi` 8, are read again since 2026-11-26);
  origin's build from before 2026-11-19 is the one that still has the game's own way.

## From the guide: Fights

- A pin put on after the last step (logs/2026-11-20-f10-after-spell.md): `addeffect.py N 34` there, then
  F10, got the walk back from 2.19.0's mend, one step before the game ended the turn; the fix made the
  mend read the member's effects at F10, and DSCLOG's `F10_PIN` (logs/2026-11-20-f10-held-stays.md) then
  kept the game's F10 from moving such a member at all.
- The helper has kept the fight and round it is in (`initiative_fight`, `initiative_round`) since #140.
- `held_hit`: always on since 2026-11-18; DSCLOG has had no off path for it since 2026-11-19.
- From behind on a second weapon (the fountain's fight): until #116's `REAR_FRESH`, a hidden thief's
  second weapon was "from behind" by the first's flags only (the AC from behind, THAC0 2 worse than a
  plain swing).

## From the guide: Casting spells for a test

- Haste cast again on hasted members: the dice log's `in place of the ones they had`, with no ageing,
  dates from #141.
- The sequel's failed power check (5 PSP) has had its dice log line since 2026-12-04.
