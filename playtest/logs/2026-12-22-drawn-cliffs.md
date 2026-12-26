# 2026-12-22: cliffs drawn with the area editor

Under test: `areacoast.py` (branch `claude/cliff-brush`). One island drawn in two strokes, with a crag and a rock face on
it, on SL area 17 (area 33's grass, earth and rock) and Wake area 53 (area 65's own grounds). Started with Test from
here at 12:00, saves `selling-junk-celgor` and `ravager-after-ambush`.

- **Shattered Lands**: the party stops at the foot of the crag and at the north rim, and stands before both in the
  right order. The grass runs up to the rock with no seam.
- **Wake of the Ravager**: the notched west coast, the north rim and the crag's rim stand as in area 65. The party stops at
  the rims.
- **Fixed on the way**: the first Wake start left every new area out ("'NoneType' object has no attribute 'update'" in
  `play.log`). A map whose only new pictures are its rims never had the objects file opened. A test installs one now.
- Not played: a map in the wide view, or the window on Windows.
- Water: none seen.
