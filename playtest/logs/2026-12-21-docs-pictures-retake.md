# 2026-12-21: docs pictures retake (in-game)

Under test: the docs pictures dated by #752, #1163, #1180 and #1226, and the default party's gythka hand
(the docs review's audits shotsA/shotsB). Build: the tree at claude/docs-review-2026-12-21 (d427f00a2).

- Fresh container: `apt-get install dosbox xdotool gifsicle`, `pip install capstone unicorn` (Xvfb, ImageMagick,
  ffmpeg, nasm, innoextract were there; both games already set up in /tmp/playtest/inst and rav).
- Xvfb :55 by hand, the lock held by a background flock, `start.sh`, `guard_start.sh` (no Monitor tool in this
  session: guard.log read by hand between steps).
- **default-party-gerakis.png**: a new game: start.sh, then topartyfight.sh's steps by hand up to "Step forward"
  (the boxes clicked away), not the fight (Wild Fighting changes THAC0 and AC as a fight starts). The dice log:
  "Gerakis's gythka goes to the right hand, the weapon hand, and the Long Sword to the left", "Gerakis is 32".
  I, the pointer on the painting (120,110), `shot.sh`, 200%. DAM: Gythka 1.5x2D4+13 T13, Long Sword 1D8+13 T15;
  AGE 32, 54/54. Replaced (old: pens-after-arena's sword first, AGE 34, 21/54).
  A shell that sources env.sh as `. ./env.sh` gets PT=/bin ($0 is the shell): export PT first.
- settings.json `autosave` and `quick_save` false (memory edits ahead), `loadsave.sh pens-after-arena`, 320x240.
  `buildcheck.py`: NOT THE BUILD (2), neither the build's fault: `label_put` DIFFERS with `dos/DSCLOG.EXE` the same as
  nasm's build (HISTORY's 2026-12-06 note), and "names: the copy's chunk is 10050 bytes, not the game's and the
  Loader's" while the names in memory are the Loader's copy's, noted: the tool's size check (25 x (names.OWN +
  names.EXTRA)) is behind the names chunk. Not looked into further (pictures only).
- **gear.png**: in the inventory, Gerakis's hands swapped by clicks as a new game has them (the gythka (173,92), the
  right hand (66,92), the left (173,92): "Gythka 1.5x2D4+13" first). Escape; **`panel.sh hide` said "panel hidden"
  and the panel stayed** (L hid it); the first clicks went into the panel and walked nobody. Clicks (90,140),
  (130,165), (150,115), the pointer to (300,30): 76x88 at (104,70), 400%. Replaced; the alt's "long sword upright"
  is "bone gythka upright" now.
- **`panel.sh` was out of date**: its check pixel (140,150 of the window grab, 215,215,227) is the frame's darker
  inside since the log's colours changed (113,113,138), so it said "panel hidden" with the panel up and never pressed
  L. The frame's light left edge is at x 137 (166,166,190, the same in the 320x200 capture at y 125): panel.sh checks
  that now (the old colour kept as a second try).
- **dust.png**: a fresh `pens-after-arena`, `panel.sh hide`, a Ctrl+F5 loop (30 at 0.06 s), the click (230,120) and
  the pointer to (300,30): the walk starts about 12 frames in; frames 12, 16, 19, 23 cropped 150x120 at x 80, 92,
  100, 108 (y 30), 200%, 2-pixel black bars (1206x240). Frames 13-15 still had the pointer in the crop. Replaced.
- **magic-glint.gif** (memory edits, nothing saved): after the dust walk, `setitem.py 20 rec=` +
  `worldgear.SEARING_BLADE.hex()` (item 20 the long sword, slot 3, type 81 -> 120), `itemplus.py 23|24|25 2`; 50
  Ctrl+F5 captures at `sleep 0.03` took 3.1 s here (16 a second); 76x80 at (178,52), 400%, delay 9 (23.6 KB). The
  sparks show on his leather. Replaced. The gythka swap isn't in this one: the Searing Blade replaces the long sword
  in the right hand, as before.
- **bonescale.png** (memory edit, nothing saved): a fresh `pens-after-arena`, `givebonescale.py 0` (items 193-196
  into cells 14-17), I, Gerakis (25,20), the pointer on the Bone Helm (195,80), `shot.sh`, 180x180 at (50,0), 200%.
  A diff with the old picture: the lantern square below the waist (crop 7-25,141-158) and #733's filled pinholes in
  the painting, nothing else. Replaced.
- **combat-log-live.gif**: `fountain-user`. The first run showed no panel: settings.json had `combat_log_open` false
  (L pressed earlier in the session is remembered): set it true and reload. Then a Ctrl+F5 loop (0.04 s, 900
  captures) started before `dismiss.sh`, and `PARTY="Lex|Jenna|Ester|Seneca" untilturn.sh Nobody` under a 55 s
  timeout. Round 1: Ester's dance, her two hits on the Templar (15 each), Lex's miss, the Templar's miss on Ester,
  the guards' arrows at Lex and Seneca, Seneca hidden (18 vs 33) and unheard, her backstab with the Shadowseeker
  (9), the Templar's natural 1 against the poison: killed, the XP. Then untilturn.sh stalled at Seneca's END menu
  (frame 440 on). Frames 20-430, every other (206), delay 15, 200%, `-layers Optimize`: 452 KB. Replaced; alt
  rewritten for this run.
- **The stills** from the same fight: E closed Seneca's END menu, `PARTY="Lex|Ester|Seneca" untilturn.sh Jenna`
  (round 1's Jenna: hidden, so no "can't hide" line), Tab + Return, `untilturn.sh Jenna` again: round 2, Jenna's
  turn, "Jenna can't hide in shadows: Guard is right beside them" after Ester's two hits (11, 17) on an Arena Guard.
  `camera.py 1010 1368` put the party and the guards in a clump left of the panel (memberpos.py and foepos.py give
  the screen places); the pointer parked at (266,40). **combat-log.png** (docked, Short); **+ (311,129) with a
  click** (`click.py X Y none` only moves the pointer) for **combat-log-expanded.png**; the level button (272,74)
  cycles Short, Detail, Least: Detail for **combat-log-detail.png**; back to Short and - (297,74) docks it.
  **hit-chance-hover.png**: `panel.sh hide`, the pointer on Arena Guard 37 (foepos 104,134: at (104,140)) shows
  "6+ (75%)"; at (121,128), on the floor between them, "3 attacks of opportunity". **squares-in-reach.png**: Seneca's
  turn, a click at (64,132) (Move 12 to 3), R, Tab: light crosses west, red ones east of the guards (a walk there
  draws attacks of opportunity), the ring under the Arena Guard with 2 HP. **floating-names.png**: two Ctrl+F5
  runs over the next turns (458 and 1379 captures), the "Miss" labels found by a template match of the label's text
  pixels (#D7D7E3; its outline #180C04): two at once at best (over Seneca and a second figure), never three. All
  200% of `shot.sh`/Ctrl+F5's 320x200, replaced, captions rewritten to what each shows.
- **fogbolt.png** (memory edit, nothing saved): a fresh `fountain-user`, `sheetbyte.py 0 0x45 or0x40`, `dismiss.sh`,
  `passto.sh 0`. **The first load's Lex had been hit before his turn**: U showed "YOU WERE HIT" on clicking Fogbolt
  and nothing cast; reload until his USE screen's icons aren't crossed. Then `panel.sh hide` (the Templar,
  foepos (240,134), stood under the docked panel), U, Fogbolt (212,59), a loop of 60 `import -window` grabs 0.03 s
  apart, the click on the Templar (240,126): grab 15 the Templar dark, 17-18 "Fogbolt" and the cast's light, 19 the
  sparkle over Lex, **20 the grey bolt in flight** (kept), the Templar's save failed. 230x130 at (50,100) of the
  320x240 grab, 300% (690x390, the old size). Lex is on the left this time: the alt says so.
- **semyon-escape.png** (memory edits, nothing saved): `semyon-rack-user` (Semyon in his pen: `whereis.py semyon`,
  map 1592,728). **`route.py 1560 744` from the party's place (632,648) went north into an Arena Guard: a fight**;
  reload. Then `gameflags.py 782=1` (ESCAPING), `teleport.py 1576 744 1416 640` and `walkto.py 1576 760` (the
  live walk grid, `live_map()` at 128 squares a row of 16 units: the pen is squares 96-100 by 41-49, his square
  99,45), the look pointer, a slow press on him (176,72: his feet less 16, from the camera): the look box at
  x 190-275, its buttons three diamonds at y 101: **Talk is the first (200,101)** (the second closes the box and
  leaves a talk pointer). His line, as semyon.py has it now: "...side by side! Stay close to Scar. He knows the way
  out, and I'm right behind you." The pointer parked at (170,170), `shot.sh`, 200%. Replaced: the party (the
  user's Cromwell, Balthbeorn, Finster, Cenna) now stands beside him in his pen in place of Scar's runners; the
  caption still holds.
- **ravager-save-pages.png** (Wake of the Ravager, no memory edit): the SL game stopped by its pid files,
  `quick_save` on, `ravload.sh ravager-after-ambush`, the folder's `SAVQ*` deleted, `RAV=$WORK/rav ravdice.py 1200`
  in the background, F5: "Quick - 15 Octavus, 08:04". **The second F5, a minute later, reached the game: "SOUND
  EFFECTS ON"**, and no save (the window F9 had opened in between was not the cause: F9 came after). EXIT on the
  window (ravclick 252,66), F5 again: "Quick - 15 Octavus, 08:06". F9 on QUICK, the newest chosen. The 640x480 grab
  made exact: every second column, rows `int(r*2.4)` (the first of each repeat), then 200% (640x400). Replaced;
  RAVAGER.md's italic note on the old `Quick - Day 1` names dropped and the alt gives the new names.
- **picture-modes.png**: `picstart.sh plain|scanlines|tv 3`, crops 294x270 at (380,222) of the 960x720 grabs, 2-pixel
  black bars (886x270), quantised to 256 colours (293 before; PNG8, 15 KB). **The first run had the combat log
  panel across the crops' bottom**: picstart.sh loads pens-after-arena as settings.json last left the panel
  (`combat_log_open`), so set it false first. Replaced.
- **steady-pace.gif**: `PT_CYCLES=20000 sh pacerec.sh off|on`, then the guide's ffmpeg line with `trim=0:6.5` after
  `setpts=2*PTS` and `palettegen=max_colors=48`: 229 frames, 644x240, **822 KB** this time (608 KB on 2026-12-08;
  32 colours gave 755 KB, not worth it). The walk east, the dust. Replaced; `steady_pace` taken out of settings.json.
- **The arena** (a new game: `start.sh`, `topartyfight.sh`, `panel.sh hide`): Gerakis's turn first, `toturn.sh 1`.
  K'ratchek's turn: **shadows.png**: `shadowsw.py 0|1`, `scroll.py 0 20` and `0 -20` each, the pointer to
  (300,120), `shot.sh`; 194x132 at (14,42), a 2-pixel black bar, 200% (780x264). The Sligs and the beetle, K'ratchek,
  Gerakis and Cilla in one clump this time. **rings.png**: Tab three times (two Sligs, then the Screamer Beetle:
  its ring the clearest), the pointer parked at (250,188), 320x132 at (0,42), 200%. Both replaced.
- **floating-charges.png: not retaken.** Cilla's first turn: "YOU WERE HIT" on the USE screen (a hit before her
  turn), so no Armor; `toturn.sh 0` then played her round-2 turn as Tab + Return, and **toturn.sh's E opened the
  Effects screen twice** (K'ratchek's and Gerakis's turns; Escape). Round 3: Armor cast on Gerakis's portrait (66,62)
  ("Cilla gives Improved AC to Gerakis"), but nothing struck him before the wave ended (3 kills, 18 rounds with the
  opening show). **A Ctrl+F5 loop and shot.sh at once break both**: shot.sh moves every capture (the guide warns).
- The second wave: "Yell something back?", 2 (No), boxes clicked: the fight (Wild Muls, Sligs, a Defiler, a Daggoran).
- **whirlwind.gif** (memory edits, nothing saved): Cilla's turn, `sheetbyte.py 3 0x22 5` (air druid),
  `spellsetup.py 3=12`, U, MAGE (150,171) to CLERIC, LEVEL (190,171) five times to 6, Whirlwind (230,59), then
  **camera.py alone doesn't redraw the view** (the foes stayed off screen); `scroll.py 100 -60` showed them south-west.
  A click on the Daggoran (foepos 64,142: at 64,136): the funnel, 10 to a Wild Mul, 6 to a Slig. A first loop of
  window grabs at 0.01 s had the hover label and a few torn grabs; then K'ratchek's turn with the pointer parked on
  the status box (266,40): 130 `import -window` grabs at 0.04 s (8.9 s), three torn ones dropped (a stable patch of
  the slab compared, `compare -metric AE -fuzz 5% -extract 100x80+220+155`), 240x180 at (0,44), 200%, delay 7:
  219 KB, 480x360. Replaced.

## Not retaken
- `floating-charges.png`: no hit on Gerakis while Armor lasted (above).
- `backstab-see-through.gif`: the trailer's clip, left as it is (its caption says so).

## After
- The game, the dice log, the watchdog, the lock's holder and Xvfb stopped by pid; settings.json put back as it
  was (no autosave, quick_save, panel or picture keys). Nothing saved in any game.
- Captions rewritten where the new pictures show other moments: README.md (combat-log.png), PLAYING-WITH-THE-MOD.md
  (the GIF, detail, expanded, floating-names, gear), PLAYER-GUIDE.md (hit-chance-hover, squares-in-reach),
  MAGIC.md (fogbolt), CHARACTERS.md (default-party-gerakis), RAVAGER.md (ravager-save-pages, its italic note gone).
  The manual's HTML (`manual/`) not rebuilt here.

Water: no new area (the arena, the slave pens, Tyr's start in the sequel).
