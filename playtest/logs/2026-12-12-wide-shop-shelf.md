# 2026-12-12: the wide shop shelf on Recompiled (the audit's finding)

**Under test**: Dark Sun Recompiled's wide shop board (`runtime/wide.c`, `shop_page`). The audit of 2026-12-12
(`reports/audit-2026-12-12.md`) found that since recompiled #172 a module's code segment is its name (F0xxh, set
before the shop's hook fires), and the shelf looked the shop's routines up at `cs*16 + offset`, where dispatch has
nothing. **Builds**: darksun-recompiled `claude/audit-2026-12-12` (`shop_base = code_key(cs, 0)`), and the same with
`origin/main`'s `wide.c` for the before; ds1o and ds2o built from the mod's `claude/audit-2026-12-12` (its helpers
unchanged from `obsidian-edition`). The wide view at 1920x1080 (Xvfb at 1920x1200), `DS_WIDE_SHOP_TRACE=1`,
`SDL_RENDER_DRIVER=software`, `PT_WIDE_SHEETS=1`.

**Result: the bug was real and the fix works, in both games.**

## Shattered Lands with the mod (`selling-junk-user`, Kalzith)

`PT_TARGET=recomp sh loadsave.sh selling-junk-user`, the window made 1920x1080. Kalzith, the old man in green in
the pen beside the party, stands at window (905, 405) as the save loads: two right-clicks at an empty spot (the
sword, then the eye: check the shape in a grab before a left click), the eye on him, a click (his Look box), the
lips at (990, 470), then 1 ("We mean no harm..."), two clicks on his text box, 1 ("Show us what you have"), one
click on "Quietly, now. One of each..." and his shop opens.

- **Before** (`origin/main`'s `wide.c`, a trace line added): `seg=F035 total=9 cur=0 prep=(nil) draw=(nil)`, no
  `[shop]` line: the board's right side was the game's own panel, six goods and MORE.
- **After**: `[shop] page=0 seller=30 buyer=0 offers=9 ready=1 purse=85` and nine `[shop-offer]` lines over two
  pages: the wide MERCHANT shelf with all nine goods (1$, 6000$, 24$, 9000$, 9000$, 6000$, 6000$, 3000$, 3000$).

## Wake of the Ravager with the mod (`ravager-after-ambush`, Notaku)

`PT_TARGET=recomp sh ravload_recomp.sh ravager-after-ambush`, the window 1920x1080; `python3 ravgo.py y 1224 x 296 y
936 PID` (the program's pid: ravgo reads its memory as DOSBox's) walks the party from the street to Notaku's stall
(at 288, 932). Notaku at window (930, 285): the eye, his Look box, its first button at (1134, 372), then 3, 1, 3, 2
("Show me your goods.").

- **After**: `[shop] page=0 seller=33 buyer=2 offers=11 ready=1 purse=5000` and eleven offers over two pages: the
  wide MERCHANT shelf with all eleven. (No before taken in the sequel: the same code path, the same lookup.)

Pictures: the project's files, `audits/2026-12-12/` (before and after in Shattered Lands, after in the sequel).
Water: no new area.
