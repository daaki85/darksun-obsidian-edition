# The wide character sheet's columns (2026-12-27)

Under test: Dark Sun Recompiled's pull request 457, which gives `DEF`, `REAC`, `PSI`, `AGE` and the birthday one place each
on the wide inventory's page. Both games on the program with the mod, 1920x1080, `PT_WIDE_SHEETS=1`.

- **Before** (`pens-after-arena`): as in Daaki's recording. `PSI` moved by 16 pixels between `REAC 0` and `REAC +4`, the
  birthday by 24 between ages 6 and 22.
- **After**, all four members in Shattered Lands and in Wake of the Ravager (`ravager-after-ambush`): every field in one place.
- **The widest numbers**, written into memory (never saved): `PSI 188/188`, `REAC -6`, `DEF -6`, `THAC0 -10`, age 128,
  "Mountain's Contemplation". All fit, inside the page's torn edge.
- **4:3** (`DS_WIDE=0`, Wake): the helper's own places, fixed already. Recompiled's `tests/wide_sheet.py` matched each
  member's 4:3 page with the wide one, glyph for glyph.

Learned: the wide window and the 4:3 comparison, in
[the recompiled program as the target](../RESEARCH-CODE.md#the-recompiled-program-as-the-target).
