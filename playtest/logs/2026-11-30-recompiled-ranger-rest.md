# Test log: recompiled caught up with the ranger rest cures helpers (2026-11-30)

Under test: darksun-recompiled branch claude/helper-lists-ranger-cures, the program built for the mod at
obsidian-edition cc477317 (DSCLOG 32c3721f, DSCLOG2 22c15c3d), lists converged clean in one round each.

## Shattered Lands (PT_TARGET=recomp, `loadsave.sh rest-no-call-user`, Loader + dice log, quick saves and autosaves off; nothing saved)

- Loaded, window 320x240, buildcheck.py OK, no "no function" in dsun.log.
- **First rest (04:06 UTC) crashed the program**: `no function at B8A85` and `B8A91`, then "Stack overflow!" and the
  game's exit. Those are the ways back of RP_PASS's two `th_far` calls (GAME_FAR: `push cs / call far_game / dw`,
  the game's routine returns past the two words), code no convergence run reaches (they never rest). 26 of the
  helper's 42 GAME_FAR ways back were in no list. Fix in the program's repository: `helper_symbols.code_labels`
  now seeds every GAME_FAR site's way back, found in the assembled segment by the call's bytes. Rebuilt ds1o.
- Reloaded, Cenna made a 9th-level air ranger (`kitset.py 3 13 9 0`, `sheetedit.py 3 flags=0x200`,
  `knownbyte.py 3 71 1`); first rest: THE PARTY RESTS, her slots 2 of 1st level, no crash.
- Second rest, Cromwell at 5/29, the two priests' slots emptied (`setmem.py`): "At rest: Cenna casts Cure Light
  Wounds on Cromwell (1st-level slots: 1 left)", 1d8 = 3, then "(... 0 left)", 1d8 = 8, now 16/29; the night +8,
  24/29. As in DOSBox (logs/2026-11-30-ranger-rest-cures.md, item 2). No "no function" in dsun.log.
- `restvars.py` reads only DOSBox (pgrep dosbox): not run here.
- `fountain-user` on the program: the ambush fought out with `fightout.sh 120` (DONE after 13 passes, 6 kills);
  no "no function" in dsun.log.

## Wake of the Ravager (`ravload_recomp.sh ravager-roost`, `ravdice.py` with RAV_NO_SAVES=1; nothing saved)

- Reyhan (two right clicks for the eye, game 150,128): 1, 3 (one night), 4, Space; the arrow; 6; `ravroute.py
  1976 1420` (arrived 1968,1396), Up 4 (1968,1332, one square higher than DOSBox's 1348).
- Gerakis made a 9th-level air ranger (`ravkits.py set 3 0x40 5 13`, `levels 3 9`, `flags 3 0x200`: "Gerakis is
  now a 9th level Ranger (air)"), his 1st-level priest slots 2; **the druid's slots all emptied and Thy'rokh at 5
  hit points**: the case the DOSBox play left out (the ranger the only priest with slots).
- The eye on the ring's right edge (game 278,125): "At rest: Gerakis casts Cure Light Wounds on Gerakis
  (1st-level slots: 1 left)", 1d8 = 1, and "(... 0 left)", 1d8 = 6; then Ar'Anda's Cellular Adjustment 19 times
  on Gerakis (98 PSP to 3; the dice log now names it, the fix of #459); THE PARTY RESTS; the night: Ar'Anda +5
  (6/48), Thy'rokh +8 (13/75), Gerakis +9 (103/165), then "Gerakis now 115/165 HP (+12)". Every cure to the member
  with the most hit points missing, as in DOSBox. No "no function", the program running on.
- `ravager-after-ambush` on the program (`ravgo.py y 1224`, `ravgo.py y 1232 x 1839`, 2, Space): Tyr's thieves
  fought out with `ravfight.py tabfight 400` (5 rounds, 4 kills); no "no function" in dsun.log.

The game, the dice logs and the watchdog were ended by pid; nothing was saved.

## Learned

- **A rest reaches helper code no convergence run does**: DSCLOG's GAME_FAR ways back (`push cs / call far_game /
  dw`), RP_PASS's first. The program's build now seeds all of them from the helper's source (darksun-recompiled,
  `helper_symbols.code_labels`); after a helper change, a rest is worth a try on the program as well as a fight.
- **`restvars.py` reads DOSBox only** (it finds the game by `pgrep dosbox`): on the program the dice log's "At
  rest:" lines tell the same.
- **The Roost on the program**: the same clicks and keys as DOSBox (logs/2026-11-30-ranger-rest-cures.md); `Up 4`
  left the leader at 1968,1332, a square above DOSBox's, and the ring's right edge at game 278,125 took the look.
- **Water**: nothing new (no new area).

## Again after #469 and #470 (06:40 to 07:10 UTC)

The mod at obsidian-edition ba1e1a36 (the halfling's +1 for slings only, Kalaobuta's script): the helpers
unchanged (DSCLOG 32c3721f, DSCLOG2 22c15c3d), the program rebuilt for the new game patches; both games converged
clean in one round (recompiled `claude/recompiled-sling-rest`).

- Shattered Lands, `fountain-user`: the ambush fought out (`fightout.sh 120`, DONE after 12), no missed code.
  Reloaded, the speech clicked away, on Seneca's turn (the party's halfling, her Leather Sling) `pointer.py
  attack` and a click 10 above the Templar's feet (`shotinfo.py 3`: screen 240,144, 80 pixels off): "Seneca attacks
  Templar with Leather Sling (1d4) ... THAC0 19, +1 halfling, +4 DEX = 14", a hit for 4. As in DOSBox
  (logs/2026-11-30-halfling-sling.md).
- Shattered Lands, `rest-no-call-user`, Cromwell at 5: the druid's two Cure Serious Wounds, then the night; no
  missed code.
- The sequel, `ravager-after-ambush`: Tyr's thieves fought out (`ravfight.py tabfight`, 4 rounds, 4 kills).
  `ravager-roost`, Thy'rokh at 5: the druid's cures at the ring; no missed code.
- **Learned**: on the program the talk with Reyhan opened only when `ravload_recomp.sh` had settled for ten
  seconds before the two right-clicks; at six the clicks and keys went elsewhere (a USE screen opened, the room
  stayed unrented and `ravroute.py` said NO ROUTE). Grab the window before pressing 1.
