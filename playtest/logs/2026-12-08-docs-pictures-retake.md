# Docs pictures retaken for Cilla's outfit, the human paintings, the class-painting cards and the 08:00 clock (2026-12-08)

Under test: nothing new; the docs pictures the pictures review of 2026-12-08 (part 10) found dated by #503 (Cilla's
own outfit), #495 (human paintings), #664 (the Loader's Characters cards show class paintings) and #663 (the clock
from 08:00), retaken. Build: claude/docs-review-2026-12-08 at 16071c6f (branch claude/docs-pictures-retake); nasm's
DSCLOG.EXE and DSCLOG2.EXE the same as the committed ones.

## The Loader's window on a new game (dicelog.png, dialogue.png)
- Xvfb :55 1440x900, `start.sh`, its text dice log stopped by pid, `python3.12 -m dsloader view` (it attached to
  the DOSBox by itself: "Connected to the game"). The DOSBox window moved to (1110,650), the title's two clicks, S
  at the menu, the seal (262,165), boxclick.sh: the opening show (Celgor and the rampager) ran in 9 rounds.
- The cards show the class paintings (Gerakis the gladiator's, K'ratchek's). K'ratchek's line is now "Attacks: 3 a
  round with Obsidian Chatkcha" (the old picture said 5/2).
- **The autosave waits for the Announcer's last box** ("Gladiators: Step forward"): no Autosave line until it was
  clicked away, then `Autosave: "Auto - Day 1, 08:09 - after a fight"` (#663's clock). DOSBox moved off the
  window's area (x 1325) before `import -window` (an overlapping window shows in the grab).
- dialogue.png: the Dialogue tab (744,132); the text keeps a blinking cursor whatever is clicked, so six grabs
  0.27 s apart and the one without it kept. Both quantised to 256 colours (`-dither None -colors 256 PNG8:`).

## The arena's first fight (start.sh, topartyfight.sh), autosave and quick saves off
- `buildcheck.py`: one DIFFERS (`label_put`), the EXE the same as nasm's: the lone DIFFERS the guide expects.
- default-party-armor.png: Cilla's turn, U, the pointer on the first icon (177,59) without a click: ARMOR in the
  bar, WIZ 2/2, Cilla framed in her plum mantle and teal tunic. Armor then cast on Gerakis's portrait (66,62)
  ("Cilla gives Improved AC to Gerakis", 10 charges).
- shadows.png: K'ratchek's turn, `shadowsw.py 0|1`; **scroll.py 1 0 / -1 0 doesn't redraw reliably** (the
  camera moved 8 one way and not back): `scroll.py 0 20` then `0 -20` brings the camera back exactly and redraws.
  The pointer parked at (300,120) after the scrolls (scroll.py leaves it in the view). Crops 194x132 at
  (14,42), a 2-pixel black bar, 200%: the Sligs and the beetle, Cermak, Gerakis and K'ratchek, Cilla on the
  stone slab at the bottom.
- rings.png: the same turn, Tab cycles the target: the Screamer Beetle's ring was the clearest (a Slig's was
  behind Cermak); 320x132 at (0,42), the pointer parked at (250,188) under the crop.
- **toturn.sh's E opened K'ratchek's Effects screen** (his Tab + Return did nothing: Return with the target
  chosen didn't attack, three times); Escape closed it and the game went on to Gerakis.
- floating-charges.png: a Ctrl+F5 loop (a scratch caploop.sh, 0.06 s) while toturn.sh played to
  Cermak's and Gerakis's turns: the Screamer Beetle's hit on Gerakis, "Improved AC on Gerakis: one charge used,
  9 left"; frame 41 of 313 has "Armor: 9 left" over him with the hit's star (5). A Slig's hit later: 8 left.

## The slave pens (`loadsave.sh pens-after-arena`), autosave and quick saves off, nothing saved
- gear.png: clicks (90,140), (130,165), (150,115), the pointer parked; 76x88 at (100,74), 400%: Cilla now in her
  own figure (dark legs and boots, the mantle), the rest as before.
- dust.png: a Ctrl+F5 loop, a click at (230,120) and the pointer moved to (300,30) at once: the party walks east,
  so the four 150x120 crops follow it (frames 6, 8, 10, 13 at x 55, 70, 100, 120; y 30), 1-pixel black bars, 200%.
- magic-glint.gif: `setitem.py 20 rec=` the Searing Blade (Gerakis's long sword, right hand), `itemplus.py 23|24|25 2`
  (his three leather pieces); 50 frames of a Ctrl+F5 loop in 4.5 s, 76x80 at (178,52), 400%, delay 9.
- A reload. default-party-gerakis.png: I, the pointer on the painting (120,110). **The DAM lines changed since the
  old picture** (main hand first): the Long Sword in the right hand, 1.5x1D8+13 T13, then the Gythka 2D4+13 T15.
- effects-charges.png: U, Cilla (112,108), Armor (177,59) cast on her own portrait (10 charges), Escape, E, her
  portrait, the pointer on the icon: IMPROVED AC (10 CHARGES); her lines are now READ LANG. 5% and SHADOW-WALKER.
- new-spells.png: `sheetbyte.py 3 0x45 or0x70` (Cat's Grace, Erdlu Claw, Fogbolt known); her page 1 shows Erdlu
  Claw (176,77) and Fogbolt (194,77) on its second row; Cat's Grace is a 2nd-level spell: `spellsetup.py 3=5 200`
  (200 isn't taught, so no spell is added; her slots filled, her casting classes 5) and LEVEL to page 2 (177,59).
  A right-click on each icon, the pointer moved off (the box stays): the box is x 88-229, y 56-138 for each, so
  crops 148x90 at (85,52), 2-pixel bars, 200% (896x180, 90 colours: the old one was smoothed).
- new-spells-effects.png: Cat's Grace (DEX 21 -> 24) and Erdlu Claw cast on Cilla: the Effects screen's icons are
  Erdlu Claw, Cat's Grace, Armor; the pointer on the first.
- effects-weapons.png: `sheetbyte.py 0 0x21 9` and `0 0x24 9` (Gerakis a 9th-level fighter): WILD FIGHTING, GRAND
  MASTER OF LONG SWORD and now SPECIALIZED IN GYTHKA.
- wand-charges.png: the Wand of Missiles is SEGOBJEX's RDFF 31007 (its record's name byte +12h is 63, "Wand of
  Missiles"): `setitem.py 16 obj=31007` on Cilla's sling (her missile slot), I, her portrait (22,160), a right-click on
  the missile place (66,48): 65000, Wand of Missiles, Charges: 50; 140x70 at (55,19), 200%. (obj=1014 first: a
  metal long sword; type 63 is not the wand's.)

## picture-modes.png, steady-pace.gif (their own starts)
- `picstart.sh plain|scanlines|tv 3 $WORK/pic` (only this session's DOSBox was running: its `pkill -x dosbox` is
  only safe then): 960x720 grabs; crops 294x270 at (380,222), 2-pixel black bars, 256 colours.
- `PT_CYCLES=20000 pacerec.sh off|on`, the guide's ffmpeg line: **1.7 MB** (701 frames, as the old one's 516 KB had):
  128 or 64 colours, `-layers Optimize` or dropping repeated frames (mpdecimate: 277) all stayed 1.6-1.8 MB. Each
  changing frame is about 3% of the picture (the walk, the puffs, the shadows): kept at 1.7 MB. `steady_pace`
  taken out of settings.json after.

## Kalzith (`loadsave.sh pens-after-scar`)
- walkto (1816,408), (1704,408), (1592,440); the camera was (1520,304), not ROUTE.md's (1392,384), so a
  `walkto.py 1592 570` (it stopped at 1576,488 with the camera at 1392,384), then the click at (200,178) and
  `route.py 1560 880`: ARRIVED. Kalzith's square from memory (openshop.sh's lines): (256,120); the eye, a slow
  press, Talk (163,150), 1, four boxclicks: "And I need ceramic for a guard who can look the other way" with the
  party (Cilla in her outfit) beside him; 1 and a box: the shop.
- **His shop now**: three scrolls (9,000, 9,000 and Cat's Grace's at 6,000: a right-click on it, 299,142), the
  Cloak (24), the Ashen Robe (6,000) and the Quarterstaff (1): no Bracers of Defense (the old caption's).

## The creation screen (start.sh, the title, CREATE CHARACTERS 165,92, a right-click 64,52, NEW 110,57)
- Nothing is chosen at NEW now: FIGHTER (250,29). creation-store-recall.png: 102/102 offered, STORE (113,191), the
  die (155,97: 97/97), RECALL (175,191): 102/102, 33/33 HP, THAC0 M16 R16, 25/25 PSP, AGE 18; the pointer at
  (228,62). The fighter's painting is #495's (the brown vest, the striped sleeves).
- creation-weapons.png: a fresh start, GLADIATOR (250,37), KITS (232,138), NO KIT (240,106), VIEW PSIONICS
  (240,138), P-KINESIS (250,106), DONE (271,182): **PICK A PSIONIC POWER comes first**; four clicks on its first
  icon (123,62) take the powers, and **a fifth lands on the weapon window's pick** (a pick taken: 1 left) — check a
  shot after each click. The weapon window: 22 specs, 2 picks; the pointer parked at (296,188).

## scene-pointer.png
- start.sh's first `shot.sh` is the SSI logo with the pointer (the next two too; the fourth is the title's blue);
  the decree's shot from the first session (after S). 320+2+320 at 200% (1284x400, palette PNG; the old was an odd
  scale of a 4:3 grab).

## Wake of the Ravager (`ravload.sh ravager-after-ambush`)
- The SL game stopped by its pid files first; the sequel folder's `SAVQ*` deleted; `quick_save` on. `ravdice.py 1200
  OUT` attached (the quick save is the dice log's). F5: "Quick - Day 1, 08:04" (slot 1); a minute later F5: 08:06
  (slot 2); F9: the QUICK page, the newest chosen. The 640x480 grab sampled to 320x200 (every second column, rows
  `int((y+0.5)*2.4)`), 200%. Escape closed the window; the sequel and ravdice.py stopped by pid.

## Kept as they were
None: all 22 retaken. Captions changed: README.md (dicelog.png: the cards' paintings, K'ratchek's 3 attacks, round
9, the 08:09 autosave; dialogue.png: the paintings), PLAYER-GUIDE.md (creation-store-recall's numbers, gear's Cilla,
default-party-gerakis's hands, new-spells-effects's order, effects-charges's lines, floating-charges's and rings's
Screamer Beetle), PEOPLE.md (Kalzith's shop page), WEAPON-SPECS.md (effects-weapons' SPECIALIZED IN GYTHKA).

Water: no new area (the arena, the slave pens, Tyr's street in the sequel).
