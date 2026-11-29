# Release pictures retake and pre-release play check (2026-11-29)

Under test: the docs pictures on DEVELOPMENT.md's release retake list (outfit colour round two, squares in reach hidden since #369), and a pre-release play of both games. Build: obsidian-edition at 6c82d7a9 (#384). Settings: autosave and quick save off (memory edits ahead).

## Pehtucl's ambush (fountain-user)
- Loaded, window 320x240, buildcheck run.
- `dismiss.sh`, then the party's turns to round 3, Jenna's turn (Jenna 9/24, her hide seen). **toturn.sh and passto.sh stalled
  here**: when a member's turn stays after Tab + Return (Lex out of reach, Seneca with Move 1), toturn's E opened the
  Effects screen (E is Effects with no END menu up), and passto's screen-diff test took a scroll for the END menu and
  pressed E too. A click above the figure (memberpos.py) opens END; E there ends the turn. A scratch endturn.sh did that,
  checking for the menu's grey (125,125,150: over 2,100 pixels with the menu, ~1,390 without) before E.
- The view: camera.py's y clamps at 1368 here (the map's foot); scroll.py -40 0 put Jenna at x 72 with the fountain above.
- `combat-log.png`, `-expanded.png`, `-detail.png`: round 3, Jenna's turn, the panel in short, expanded (+), and Detail
  (the level button cycles Short, Detail, Least). No squares in reach on the floor (hidden since #369).
- `hit-chance-hover.png`: L hid the panel, the pointer on an Arena Guard: 13+ (40%).
- `floating-names.png`: a Ctrl+F5 loop (13 a second, `caploop.sh`) through the guards' turn: "Miss" over Jenna, Ester and Lex.
- `fogbolt.png`: Lex's turn, round 4, `sheetbyte.py 0 0x45 or0x40` (memory only), U, Fogbolt the third icon (212,59), a click
  on the Templar (40,60) with the capture loop on: the Templar darkened in the fog, "Fogbolt" over Lex with the casting
  sparkle (frame 9); the Templar failed its save. Crop 230x130 at (15,48), 300%.
- **shot.sh inside a capture loop** moves the loop's captures too (its `mv capture/*.png`): take the END-menu check from
  `import -window` while a loop runs.
- `combat-log-live.gif`: a reload, the panel shown once the fight began (L had been left hiding it), the capture loop for
  45 s while Tab + Return played the party: Ester's dance, Lex's hit on the Templar, the guards' arrows at Seneca, Jenna
  hidden and her hits from behind, Ester's kill, Seneca hidden. 116 frames (every other of the first 232), 200%: 620 KB.

## The rest of the retake list
- `shadows.png`, `rings.png`, `default-party-armor.png`, `floating-charges.png` (the arena's Slig fight: "Armor: 9 left"
  over Gerakis), `whirlwind.gif` (the funnel beside the party on the sand), `see-through.png`, `steady-pace.gif`,
  `picture-modes.png`: as their recipes in the guide, the squares in reach hidden.
- `magic-glint.gif` and `dust.png`: the arena party was beaten in the Slig fight (healparty.py doesn't raise a member at
  0 HP), so both were taken in the slave pens from `pens-after-arena` (Gerakis's +2 leather and the Searing Blade put on
  by setitem.py, memory only).
- `effects-charges.png`: Cilla with Armor (spellsetup.py, cast from USE). `new-spells-effects.png`: Cilla with Cat's Grace,
  Erdlu Claw and Armor (NEW_KNOWN bits at sheet +45h: Cat's Grace 10h, Erdlu Claw 20h; the dice log: Cat's Grace 1d8 = 7,
  DEX 21 to 24). `effects-weapons.png`: Gerakis made a 9th-level fighter for the picture (SHEET_CLASSES 21h = 9, the
  level 9, the long sword's kind first: GRAND MASTER OF LONG SWORD, WILD FIGHTING). Never saved.
- `weapon-picker.png`: `kitbegin.sh` (a fresh start, a human fighter in slot 1), NEW in slot 2, an elf (two portrait
  clicks a race), CLERIC and FIGHTER, DONE: the weapon window, four rows of six; the pointer moved (not clicked) to the
  dagger's slot (143,35): SPECIALIZE IN DAGGER, the cleric's barred weapons greyed. The elf cleric's sphere stayed AIR
  (a click at FIRE (240,121) did nothing: EARTH, FIRE and WATER greyed for that cleric). Crop (52,7)-(268,187), 200%.
- `kalzith.png`: from `pens-after-scar` (not `selling-junk-user`, whose shop holds the party's sold junk) by ROUTE.md's
  Kalzith; the look box at (163,150) here, not openshop.sh's (163,86): openshop.sh's pointer missed him in this save.
  Talk, 1, four box clicks: "And I need ceramic for a guard who can look the other way" (the talk half); 1 and a box:
  the shop (the shop half): his scrolls (6,000 and 9,000) **and his own gear, the Cloak 24, the Ashen Robe 6,000 and the
  Quarterstaff 1**, which PEOPLE.md's old caption (six scrolls) left out. The reply lines take a click (40,187 for
  Farewell): the number keys didn't answer after the shop.
- `kalzith-body.png`: after the talk the attack pointer over him showed the barred sword and did nothing; a reload of
  `pens-after-scar` without talking, the route, `camera.py 1320 752`, `pointer.py attack 120 185`, a click at (262,126):
  Gerakis killed him (20, STR 24), "Kalzith leaves: Scroll of Blur". Then `walkto.py 1544 856`, the look pointer: the
  recipe's (262,129) showed the barred eye; a slow press at (252,140) opened the body (a scroll, the Quarterstaff, the
  Ashen Robe, the Cloak). 200%.
- `show-usable.png` kept: none of the party is in it.

## Wake of the Ravager (ravager-after-ambush)
- `ravload.sh ravager-after-ambush`, then `ravdice.py 880` attached: rules 0xFBE5, rules_hi 0xFF3F; Notaku's stock of the
  mod's items, the kits (Ar'Anda a Shadow-walker, Terrannus a Crusader), saves worked out again for all four.
- ravtail.py: the tail's parts as built. The inventory (I): Thy'rokh's painted picture, SL's layout; Effects (E): GROVE
  WARDEN AC, MASTER OF GYTHKA. No fault seen.
- Water: no new area reached.
