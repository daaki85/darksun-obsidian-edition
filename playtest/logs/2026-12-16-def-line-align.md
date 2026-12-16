# 2026-12-16: AC, DEF and PSI on one line, THAC0 row spacing (both games)

Under test: mod branch `claude/def-line-align` (DSCLOG `DEF_Y` 72h to 71h) and recompiled branch
`claude/wide-inventory-rows` (the wide sheet's THAC0/REAC/AGE row from display y 327 to 320).

1. Fresh container: `apt-get install dosbox xdotool innoextract imagemagick libsdl2-dev`; `setup_game.sh`
   and `setup_ravager.sh` from the private checkout; recompiled's `game/ds1`, `game/ds2` linked to
   `$WORK/inst` and `$WORK/rav`; `tools/build_all.sh <mod>` with the rebuilt DSCLOG.EXE took about 8 minutes
   on 4 cores (everything, both mod builds).
2. DOSBox, `loadsave.sh pens-after-arena`, `buildcheck.py`: one lone DIFFERS (`label_put`, live data), else
   the build. Inventory (I): "AC: 6  DEF -1" now on one row (before, DEF a pixel lower).
3. Recompiled wide (Xvfb :56 1920x1080, `PT_WIDE_SHEETS=1 loadsave.sh pens-after-arena`, window 1920x1080,
   I, pointer moved off the sheet): gold label tops measured down the first column 206/244/282/320, DEF at
   282, PSI at 282.
4. Ravager wide (`ravload_recomp.sh ravager-roost` with `DS_WIDE_SHEETS`/`DS_WIDE_ITEMS` exported by hand,
   then `widedice.py`): the same 206/244/282/320 and 282 for DEF and PSI.

Trick: measure a sheet row by the first row of gold (255,223,64) in a column band, not by eye; the
Shattered Lands step was a single guest pixel (4 display pixels).

Pictures: project files `wide-inventory-rows/` (before/after of both games, the full screens).
No water: no new area.
