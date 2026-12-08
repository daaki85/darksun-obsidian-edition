# 2026-12-08: bite and claw THAC0 on Recompiled's wide inventory

**Under test**: Daaki's Ravager screenshot (0.2.x test build, Windows): Thy'rokh's Bite row on the wide inventory
showed "-" under THAC0, and the class lines under the portrait were missing.

**Cause**: the wide sheet's bite and claw THAC0 come from the Loader's party file (`widesheet.py`: `DSS1`, the four
records, then 8 signed bytes, each member's claw and bite THAC0; `natural_hit` in recompiled's `wide_screens.c`). When
the program doesn't read that file, `selected_hit` is NULL and the row prints "-"; the class lines go with it. On
Windows the program read the item file in place of the party file (the wide inventory thread's fix). Nothing else on
the bite/claw path was wrong.

**Build**: darksun-recompiled `origin/main` 53b2d72 (`tools/build_all.sh` with this repo's `obsidian-edition`), mod
`origin/obsidian-edition` 245560d. Linux, Xvfb, `SDL_RENDER_DRIVER=software`, window 1280x720.

**Steps**:
1. The kit started the program without the Loader's wide sheet files (the Loader's launch makes them, the kit's
   dice log never did). New: `PT_WIDE_SHEETS=1` gives the program `DS_WIDE_SHEETS`/`DS_WIDE_ITEMS` in
   `$WORK/widesheet/` (start_recomp.sh, ravload_recomp.sh), and `widedice.py` runs the dice log publishing them.
2. Shattered Lands, `arena-celgor-user`, I, K'ratchek: party file read (class lines shown), Chatkcha 13, **Claws 15**,
   **Bite 15** (base THAC0 18, STR 19 +3). Picture: [files/2026-12-08-natural-thac0-sl.png](files/2026-12-08-natural-thac0-sl.png).
3. Wake of the Ravager, `ravager-after-ambush` (`ravload_recomp.sh`, then `widedice.py` attached by hand), I,
   Thy'rokh: +1 Chatchka 10, +1 Gythka 8, **Bite 12** (base 15, STR 19 +3), the case of Daaki's screenshot.
   Picture: [files/2026-12-08-natural-thac0-ravager.png](files/2026-12-08-natural-thac0-ravager.png).

**Water**: no new area.
