# 2026-11-29: the sequel's thief skill column lined up with SL's

**Under test**: Wake of the Ravager's inventory panel (DSCLOG2's PROBE_CHAR), where the owner saw the thief
skills (PICK..CLMB) sit lower than STR..CHR. Build: `claude/ravager-thief-skill-column`, DSCLOG2 rebuilt.

1. `ravload.sh ravager-roost` (Loader's way, 640x480), I, Ar'anda's portrait (game 28,25). Before: each thief
   row 3 pixels below its ability (rows of yellow pixels at 320x200: STR's text from y 55, PICK's from 58).
   The sequel draws STR..CHR at y 35h like SL, not 38h as DSCLOG2's comment said.
2. DSCLOG2's `c_cells_thief` moved to 35h, 3Ch, ... 58h (SL's), `AGE_Y` 2Dh to 2Bh (SL's AGE_INV_Y).
3. Restarted, `ravdice.py` attached (it sets the rules: the AGE line appears), I, Ar'anda: every skill level
   with its ability, AGE where SL has it.
4. SL (`loadsave.sh pens-after-arena`, I, Cilla's portrait by `click.py 20 171`; a bare xdotool click on a
   portrait doesn't take): unchanged, the same places.

Picture: [img/2026-11-29-ravager-thief-column.png](img/2026-11-29-ravager-thief-column.png) (SL, the sequel
before, after). Water: no new area.
