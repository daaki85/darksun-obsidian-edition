# Nine pictures in richer colors on Recompiled (2026-12-30)

Under test: `paints.py` and Recompiled's `runtime/paints.c` (both on `claude/richer-paintings`). Dark Sun Recompiled built from that branch, in a
window of 1920x1080, with the Loader's copies made by each game's normal start. Both starts wrote their file (nine pictures in `PAINTS.DAT`, five
in `PAINTS2.DAT`).

**Shattered Lands**, `pens-after-arena`:

- K'ratchek's painting; then Cermak's as Cleric, Druid, Fighter and Preserver, his class set in memory (`sheetbyte.py 2 0x21`).
- The old man's own talk, met by `startat.py 39 17 10`. The other three by their scripts: `--run 14060c0081` the green reptile, `14001f0024` the
  red-haired woman, `1404ce0010` the skull.

**Wake of the Ravager**, `ravager-roost`: Thy'Rokh's painting; then Terrannus's as he is, a Cleric, and as Druid, Fighter and Preserver.

Each picture was compared with its painting, the middle of every dot: all 14 are right in every dot, none off by more than 1 in 255. The same nine in
Shattered Lands with `DS_WIDE_PAINT=0` show the old colors.

Learned: the mod's thri-kreen painting isn't the game's own (it sits otherwise, without straps), so it was painted anew from the approved one's
colors. In the inventory **I** didn't close the window in one run and closed it in another; Escape always does.

Not seen: a fade while such a picture is up, a talk on Windows.
