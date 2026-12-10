# Wide pictures retaken (2026-12-08)

**Under test**: three docs pictures of Dark Sun Recompiled's wide view, dated by mod #676 (the combat log's
colours: monster names #FF8484 in the in-game panel, no area colour under 4.5:1) and by mod #677 + Recompiled #163
(carried lights brighter and wider: torch 30, lantern 44, Eternal Light Coin 60 px; map lights drawn over the whole
wide map). Mod `origin/obsidian-edition` 5eff53aa, Recompiled `origin/main` a382786, built here with
`tools/build_all.sh <mod>` (ds1, ds2, ct, ds1o, ds2o).

**Result**: the three pictures retaken on Recompiled, all as 1920x1080 window grabs (whole game pixels) saved as
palette PNGs: `obsidian-edition/docs/recompiled-wide-view.png` (round 3 of the temple fight, the Short log), and in
darksun-recompiled `docs/img/wide-arena-night-fight.png` (a night bout with a slig and a screamer beetle, the Detail
log) and `docs/img/wide-tyr-day-night.png` (Tyr at noon and 23:00, the Eternal Light Coin's light on the leader by
`lightprobe.py`). The first two were taken at 960x540 first (sections 1 and 2), then again at 1920x1080 once it
showed that 960x540 halves the canvas. No save made; autosave and quick saves off throughout.

## 1. recompiled-wide-view.png (the mod's README)

| Step | Seen |
|---|---|
| `PT_TARGET=recomp DSUN=<program> SDL_RENDER_DRIVER=software loadsave.sh temple-open` | loaded, leader (696,1272), the combat log open (Short), "Day 4, 02:29" |
| `route.py 744 1192` | stalls on the program: its `viewto.py` drags (`scroll.py`) never move the camera with the window 320x240 (the X pointer was at the screen's edge, 1023,663); timed out after one hop |
| window made 960x540 (`xdotool windowsize`), `mousemove --window W 380 300 click 1` | the party walks north, Mikquetzl's talk opens |
| `1` five times, the last box clicked | "Guards!": the fight; Finster dances, Balthbeorn fights wild |
| Tab + Return a party turn at a time | Balthbeorn kills Mikquetzl (20 damage), round 1 ends; a worshipper's natural 20 hits Cenna for 5; round 2, Balthbeorn's turn |
| the pointer parked on the panel (window 765,468) | over the map in a fight it shows "N attacks of opportunity" over the party; past window x 800 (outside the game's 320 columns) it is the no-go sign, on the status box too |
| `import -window`, `convert PNG8:` | 960x540 (3x the game's pixels, no smoothing), 91 colours, the same pixels as the grab. Panel: no #EB6D61 (the old picture had 448); the monster name ("Worshipper") now #F39A82 in the temple's palette (the nearest reading 4.5:1; the party's turn line #FFA6A6) |

Caption ("a fight in Mikquetzl's temple, the combat log at the bottom right") still true.

## 2. wide-arena-night-fight.png (Recompiled's README)

| Step | Seen |
|---|---|
| `loadsave.sh arena-celgor-user` (program), window 960x540, `gameclock.py 23` | time 752 -> 54004, night (KIT_OUTDOORS 0x5f); the arena's sand and walls blue |
| clicks south of the gate (window 500-520, 300-450) | the no-go sign wherever the docked combat log would sit in the game's own 320x200 (game x over about 165, y over about 110), though the wide panel is drawn elsewhere: hide it (`L`) for the walk, as ROUTE.md says for DOSBox |
| panel hidden, clicks at (510,330), (510,400), (510,450), then the platform (440,420) twice | through the bone gap to (488,424): the Announcer, a Slig and a Screamer Beetle (not wild muls this time) |
| `L`, the panel's Short button clicked once | Detail |
| Tab + Return a party turn at a time | 3 rounds, 4 kills, the party took 1; "Yell something back?" No; the boxes clicked away: a second wave (Sand Howler, two Silt Runners, two Tohr-kreen) |
| wave 2, round 2: Cilla attacks the Sand Howler | d20 18, needs 11+, HIT: "Cilla hits Sand Howler for 9: 1d8 = [3] -1 bone +7 STR 19", "Sand Howler now 13/22 HP (-9)", Cermak's turn |
| the pointer at window (720,515) (after "Cermak's turn"), `import -window`, `PNG8:` | 960x540, 55 colours. Monster names in the panel #FF9A75 here (the arena's palette), no #EB6D61 |

The old caption (K'ratchek hits a wild mul for 10) is out of date: the caption now names this bout.

## Whole-number scale: the window at 1920x1080

At the program's default 960x540 window the 1920x1080 canvas is halved, so a game pixel is 1.5 window pixels at
3x (2.5 for the interface): every grab at that size is resampled (runs of 1, 2 and 3 pixels along a row). The
old pictures were all 960x540 grabs. Xvfb restarted at 1920x1200 (mine, by pid), the window made 1920x1080: the
canvas 1:1, the map's game pixels 3 (or 5) window pixels, the interface 5. All three pictures retaken that way.
The zoom the wheel sets is kept in `build/cmake/dsun.ini` (`zoom=`) for the next run: put it back after.

## 3. wide-tyr-day-night.png (Recompiled's README hero)

| Step | Seen |
|---|---|
| `ravload_recomp.sh ravager-after-ambush`, `rav.pid` = the program's pid, `dsloader dicelog --pid` by hand (`session.py`) | Day 1, 08:04; the party in the street outside Uhubito's |
| window 1920x1080, `L` (focused first: `windowfocus --sync`) | the panel hidden |
| the wheel up twice | 5x (buildings, figures as large as the old picture's: it was 5x) |
| clicks north and east of the party (window 960,80; 930,200; 1040,420) | the street with the gate-house door at top right, the shop below: the old picture's framing within 10 game pixels |
| `lightprobe.py` | the helper's radii torch 30, lantern 44, coin 60; the party carried no light (equipment 0 0 0 0) |
| `ravclock.py 23`, `lightprobe.py` 1, 2, 3 on the leader (Thy'rokh) | the torch's pool faint on the cobbles (by design), the lantern's a warm pool, the coin's a wide white one that also lights the shop's corner: the coin chosen |
| the pointer at window (1916,1076), then the X pointer warped out of the window | **both scroll the map**: the game's pointer on the bottom rows scrolls down (the program keeps the last in-window position). An arrow key (Down, then Up) walks a step and brings the view back on the party |
| the pointer parked on the street at window (330,760); `lightprobe.py 3 0 0 0`, grab; `ravclock.py 12`, grab | the two halves side by side: 3840x1080, 141 colours, `PNG8:` the same pixels (runs of 5 along a row: whole game pixels) |

No save made. `grep "no function" dsun.log`: none.

## 1 again, at 1920x1080

| Step | Seen |
|---|---|
| `loadsave.sh temple-open`, window 1920x1080 (zoom 3 put back in `dsun.ini`), a click at window (1124,300) | the party at (744,1192), Mikquetzl's talk; 1 five times, "Guards!" |
| `L` (the panel was left hidden by the arena run: `combat_log_open` carries over), its level button clicked twice | Detail -> Least -> Short |
| Tab + Return each party turn; E when the END menu is up (Tab finds a foe out of reach: "NO PATH FROM HERE", or Tab chosen again and again) | the fight differs each load. The first run's frame had the pointer over ROUND 2: replayed with it parked on the panel's title bar (window 1505,702, after the round's name) |
| round 3, Balthbeorn's turn | "Cenna hits Worshipper for 11 (3 vs 2+)", "Cenna misses Worshipper (2 vs 5+)", "Worshipper now 19/30 HP (-11)"; the party among the worshippers between the two braziers, as the old picture. The mod's "4+ (95%)" chance shows over the chosen foe |
| `PNG8:` | 1920x1080, 90 colours, the same pixels. Monster names #F39A82, no #EB6D61 |

The pointer in a fight: over the map it puts "N attacks of opportunity" over the party; anywhere right of game x 288
or on the status box it is the no-go sign; on the panel's text it covers a line. The panel's title bar, after the
round's name, is the one clear place.

## 2 again, at 1920x1080

| Step | Seen |
|---|---|
| `loadsave.sh arena-celgor-user`, window 1920x1080, `gameclock.py 23`, `L` | night; the panel hidden for the walk |
| clicks at window (1020,660) twice, (1020,800), (1020,900), then (880,840) twice | through the bone gap to (488,424); the Announcer; boxes clicked (window 1000,180): a Slig and a Screamer Beetle |
| `L`, level button once | Detail |
| Tab + Return / E each party turn | K'ratchek kills the first Slig; the Screamer Beetle's Psychic Crush on Gerakis (saved, 1 damage); an Announcer's box mid-fight ("Maybe they're acceptable gladiators after all") stops the Tab loop until clicked |
| round 1, Gerakis's turn | "Slig attacks K'ratchek: d20 = 3, needs 17+ (20%), hits AC 14, target AC 0 -> miss", after its first claw hit for 3 (1d4 = [3]); "K'ratchek now 16/19 HP (-3)". The camera on the arena's south half, the gate house at left, as the old picture |
| the pointer on the panel's title bar (1505,702), `PNG8:` | 1920x1080, 57 colours. "Slig" #FF9A75, no #EB6D61. Clock 54064 (just after 23:00) |

## After

- Captions: Recompiled's README (the hero now names the Eternal Light Coin; the arena's names this bout); the mod
  README's alt text still true (a fight in Mikquetzl's temple, the combat log at the bottom right). The manual links
  the picture by path: no rebuild needed.
- The programs, the dice logs and the watchdog stopped by pid; Xvfb :55 left running at 1920x1200 (it was mine,
  restarted for the size); the lock released; `dsun.ini`'s zoom put back to 3.
- A before and after of the three in the project's files (`docs-review/2026-12-08-wide-pictures-before-after.png`).

Water: no new area (Mikquetzl's temple, Draj's arena, Tyr's street outside Uhubito's).
