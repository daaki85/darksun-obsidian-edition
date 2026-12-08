# Docs pictures retaken for the combat log's colours (#676) (2026-12-08)

Under test: nothing new; the six docs pictures #676 dated (the monster names' red #FF8484 in the Loader's window,
the in-game panel's area colour replaced by the nearest that reads 4.5:1). Build: obsidian-edition at b3ce9658
(branch claude/docs-pictures-log-colours). Settings: autosave and quick save off.

## Pehtucl's ambush (`loadsave.sh fountain-user`)
- Loaded, window 320x240.
- buildcheck: one DIFFERS (`label_put`), nasm's DSCLOG.EXE the same as the committed one (the lone DIFFERS expected).
- A first run to round 3 (Jenna's turn, hide seen 70 vs 52, "Arena Guard misses Lex"): short and expanded good, but
  Detail at that turn shows only round 3's initiative lines. toturn.sh's E opened Lex's Effects screen once (Escape).
- A reload for the GIF: `dismiss.sh`, a Ctrl+F5 loop (scratch caploop.sh, 0.04 s) while `PARTY=... untilturn.sh
  Nobody` played Tab + Return for 50 s: 715 frames. The GIF: the first 330, every other (165), `-delay 15 -scale
  200% -layers Optimize`: 380 KB. Round 1: Ester's hit on the Templar and its poison save, Lex's misses, Jenna's
  kill of the Templar, the guards' arrows at Jenna, Seneca's backstab from hiding.
- The three stills from that run's round 2, Jenna's turn (she can't hide: a Guard beside her), `camera.py 1000
  1368` (the party in a melee clump left of the panel), the pointer parked on the status box (266,40): a pointer
  on the map shows "N attacks of opportunity". Detail: an Arena Guard's swing at Seneca with the THAC0's make-up.
- **The monster names' ink in the fountain's palette is now #FF9A75** (was #EB6D61, 3.7:1): no #EB6D61 or #FF7070
  pixel in the panel of any still or GIF frame (the map has #EB6D61 pixels of its own, at 258,116).

## dicelog-readable.png (`fountain-user` again, the Loader's window on Xvfb :56 1700x900)
- loadsave.sh, its text dice log stopped by pid, the window from a scratch `viewwrap.py` (`view --pid`, its
  `_append_dice` also appending to `$WORK/dice.txt` so the kit's loops still read the dice; run from the repo's
  `obsidian-edition/`, with that folder put on `sys.path`: a script in the work folder doesn't find `dsloader`).
- **Seneca's hide is now "halved in daylight"** (57 +10 cloak = 67, needs 33 or less; the old picture said "out of the
  sun", 67): about one try in four is hidden and unheard. `untilturn.sh` stalled at Ester's END menu, and
  `passuntil.sh` lost the party once the camera moved ("member 0 off screen"): so a scratch loop: load, every foe
  held (`foeset.py C eff=34`, 30 of them), `panel.sh hide` (Seneca stands under the docked panel), `passuntil.sh 3`,
  `passn.sh 1` between tries. Round 2 on the first load: hidden (21) and unheard (14).
- `addeffect.py del 25 34` (the Templar, 41 HP), Tab: **the Shadowseeker is the backstab weapon now** (needs 6+,
  75%), the Hayneedle 12+. Return: the backstab for 9 (the dice 1 x2), the poison saved, the Hayneedle's hit for 9,
  saved again, the Templar's miss back.
- The window 1320x880, the sash dragged from 609 to 120 (the dice pane 1192 wide), three wheel clicks up, grabs
  with Show details ticked (its box at 141,234) and unticked; x 138-1288, "Paralyzed ends on Templar" cut out of
  both halves as before, a 10-pixel (37,37,47) bar between: 1150x575. The monster names #FF8484.

## dicelog.png (a new game, the Loader's window on :55 1440x900)
- autosave on for this one (the picture shows the autosave line; no memory edit in this game). `start.sh`, its text
  dice log stopped by pid, `python3.12 -m dsloader view --pid` (window 1320x780 at 0,0, the old picture's size),
  DOSBox moved to (1110,650). The title's two clicks at (1270,770), S twice (the first came too early: the menu
  stayed), the seal.
- **click.py and boxclick.sh did nothing once the Loader's window had taken the focus** (the game's pointer stayed at
  160,100 while the X pointer ran off to the screen's edge: DOSBox had let the mouse go). DOSBox moved to 0,0 and one
  real `xdotool mousemove 160 40 click 1` on it took the mouse back; from then click.py worked.
- The window writes no `dice.txt` (no Step forward to wait on): `msgbox.sh && boxclick.sh` every 4 s, 25 times.
  The opening show ran **5 rounds** this time; the Announcer's boxes clicked away, then `Autosave: "Auto - Day 1, 08:04
  - after a fight" (the QUICK page, slot 6)`. DOSBox moved to x 1325, `import -window`, 256 colours (94 KB).
  Monster names #FF8484.

## recompiled-wide-view.png: not retaken
- No Dark Sun Recompiled build here: `darksun-recompiled` has no `build/`, its submodules (pcrecomp, munt,
  nuked-opl3) are not checked out and SDL2's headers are not installed; a build is the whole lift, the mod's
  `tools/build_mod.sh` with its convergence runs, then `temple-open`'s fight. The old picture does have the old ink
  (#EB6D61, 448 pixels): it stays dated until a session with a Recompiled build retakes it.

## After
- Captions: README.md (combat-log.png), PLAYING-WITH-THE-MOD.md (the GIF, detail, expanded), LOADER.md
  (dicelog.png: round 5, 08:04; dicelog-readable.png: halved in daylight, the Shadowseeker's backstab, the
  Hayneedle's hit), the manual rebuilt (`python3 -m dsloader.manual`).
- The game and the window stopped by pid, the lock released; autosave back off.

Water: no new area (the arena, the slave pens' fountain).
