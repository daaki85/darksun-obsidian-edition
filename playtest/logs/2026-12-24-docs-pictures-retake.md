# 2026-12-24: the docs' pictures retaken before 2.22.0

About 50 pictures, most for the party's redrawn weapons (#1406, #1438). Four games side by side, each with its own worktree,
work folder and display. The recipes are in [the docs' pictures, one by one](../RESEARCH-PICTURES.md#retakes-of-2026-12-24).
The faults seen went to the bug hunt before 2.22.0.

## The fights, the pens and the story people

- **fountain-user**: rounds 1-4 of the ambush. combat-log (small, detail, expanded), combat-log-live.gif (round 1), hit-chance-hover, squares-in-reach, floating-names. Fogbolt: Lex given the spell, foes held with `foeset.py C eff=34`, Lex at (96,150), DOSBox slowed.
- **arena-celgor-user**: first wave. shadows, rings, floating-charges (Armor cast from USE before the fight), whirlwind (Cilla given the spell).
- **pens-after-arena**: dust, picture-modes, steady-pace. Walk timed: off 1.33 s, on 0.93 s.
- **skull-temple-attack**: backstab-see-through (26 damage, then the poison kills). First load started Cenna behind the wall; the second was good.
- **New game**: default-party-armor, default-party-gerakis, celgor-wins.
- **selling-junk-celgor**: celgor-pens, -shop, -own-figure (right half), -body, pens-asks, pens-asks-dead (Dinos).
- **semyon-rack-user**: flag 782=1, teleport to the cell: semyon-escape.

Seen once each, not investigated: pointer in the fight's status box leaves a patch of floor; a stale second pointer stayed on the map after a walk in the pens (pictures in bugs/fights-*.png).
No game was saved after a memory edit. No water found in a new area (none reached).

## The Loader, the area editor and the inventory

Worktree /home/user/pics1 (6f1a6dce), PLAYTEST_WORK=/tmp/pt-loader, display :71 (and :171-:174 for windows).

1. No game: the area editor (python3.12) and the Loader window, driven in-process, on copies of the game.
   Seen: Catching a thief on the talk page, 15 story flags in Test from here, the "Enemies cast their
   strongest spells" box, compare's new figures, scatter's 6 loose pieces in area 2 (was 7), trigger's 42 of 43.
2. buildcheck.py: "NOT THE BUILD (3)" (label_put; the types and names chunk lines). Everything else matched.
3. DOSBox, save pens-after-arena (reloaded between edits, never saved): gear, magic-glint (Searing Blade 20,
   staff 18 +2, metal long sword 15 +2, gythka 21 +3), effects-charges (Armor first, then spellsetup),
   effects-weapons, new-spells-effects, shadowseeker-box, inventory and inventory-ranger (0 pixels differ).
   Seen: a bone long sword +2 shines in fire colours, not blue.
4. DOSBox, new game (kitbegin.sh): a fighter and a half-elf air cleric/fighter up to the weapon window.
   Seen: the count of picks beside EXIT; weapon names pile up as the pointer moves over the tiles.
5. DOSBox at window_scale 3, pens-after-arena, Plain, Scanlines and TV: picture-modes.
   Seen: the party's and the half-giant guard's redrawn weapons.

Ended: my game, dice log, windows and Xvfbs stopped by pid. No game was saved.

## The Isles and Draj

Detached worktree at 6f1a6dce (DSCLOG.EXE the same as nasm's build; buildcheck.py's DIFFERS: label_put, kit_names, item types and names).
Shattered Lands, DOSBox 0.74, `PLAYTEST_WORK=/tmp/pt-isles`, :73, the save `temple-saved`, autosave and quick save off. Clock, places and the
lantern set in memory. Nothing saved.

- `gameclock.py 12`. `startat.py 0x13 124 56` (Far Sands) and `0x10 60 57` (village), `scroll.py 0 20` and `0 -20`, the pointer at
  (95,198) and (80,198), `shot.sh`, 200%.
- A waiting hourglass stayed on the Far Sands map after every arrival looked at, where the pointer had stood; also seen in the village and on
  the merchants' isle. A scroll clears it. Not seen in Teaquetzl (one arrival) or Draj's market. Only `startat.py` arrivals were tried.
- Draj: `startat.py draj-market 60 42`, the Fruit Seller's line clicked away. Also seen: the gate (83,90), weavers, smith, guards' question.
- The skimmer: `startat.py skimmer 66 49` filmed with ffmpeg at 10 a second, every 6th row dropped. It landed on the merchants' isle.
- The Lantern of Continual Light: `giveobj.py 0 2758`, I, a click on it and on the lantern square (66,150). `gameclock.py 22`,
  `startat.py far-sands 26 37`.
- Hadra's quest taken by talk at `far-sands 29 37`, then `python3.12 -m dsloader view --pid` on a 1440x900 display: Journal, Quests, "Grey Isles".
- Water: none new.

## Dark Sun Recompiled

Dark Sun Recompiled bf8244e (PR 357's lists for 28d2d97b / 59153104) built with the mod at 6f1a6dce; 33 minutes at
nice 10, -j2 on a busy machine. PLAYTEST_WORK=/tmp/pt-wide, Xvfb :74 at 1960x1200 (a 1930x1113 window fits whole at 0,0), autosave and
quick_save off, nothing saved by hand. Memory edits: the clock (Tyr, the arena) and lightprobe (Tyr by night).

| Picture | Save and steps | Seen |
| --- | --- | --- |
| wide-map-sl.png, wide-zoom.gif | pens-after-arena, DS_WIDE=0 and wide | 15 Macro, 08:21 both halves; the wheel's 8 steps 3-2.5-2-2.5-3-4-5-4-3 |
| wide-inventory-sl.png, -thief.png (top) | the same; Gerakis's hands swapped; Cilla | every number as before; weapons in the small figures |
| wide-map-ravager.png | ravager-after-ambush | 15 Octavus, 08:04 both halves; a passer-by through the shop's back window (wide) |
| wide-inventory-ravager.png, -thief.png (bottom) | the same; Thy'rokh, Ar'Anda | numbers as before; the sequel's small figures carry no weapons |
| wide-creation-ravager.png | RAV_MENU=1, DS_WIDE_CREATION; PSIONICIST, KITS, M-WARRIOR | THAC0 and AGE go at the M-WARRIOR click; back after a click on the hit points and on CON |
| recompiled-wide-view.png | temple-open, 1 five times | Round 1, Balthbeorn's turn, Finster's two hits on a Worshipper |
| wide-tyr-day-night.png | ravager-after-ambush, 5x, ravclock 12 and 23, lightprobe 3 0 0 0 | the old framing |
| wide-arena-night-fight.png | arena-celgor-user, gameclock 23 | Round 1, Cermak's turn: sligs and a Screamer Beetle |
| install/6-picker.png, 9-not-found.png | a dsun with no game in it, the mod beside it | the state of 0.3.0 |

Water: no new area.

## The Isles and Draj again, after the new ground edges (#1537)

At 7ffd67390 (the base with #1537), the same steps as above, DOSBox 0.74, `temple-saved`, nothing saved. Retaken: `isles-far-sands`,
`isles-village`, `draj-market`, `lantern-continual-light`, and the area editor's `compare` and `test-from-here`. The changed squares were found first by
comparing the layouts' `tiles` and `grid` before and after with each picture's view; `skimmer` has none.

- Seen: the dust trail's ends and the shore's edge are uneven now, the plateaus' corners whole. No hourglass left after an arrival (#1539).
- The combat log panel was open: L hides it. `panel.sh hide` said "panel hidden" and it was still there.
- Water: none new.
