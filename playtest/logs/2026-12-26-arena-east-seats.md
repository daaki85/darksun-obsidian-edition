# 26 December 2026 · The arena's east stands (#1664)

**Under test**: `claude/arena-east-seats` on Dark Sun Recompiled (0.3.0's branch), Shattered Lands, 1920x1080, from a save after the war.

- **Before**: with the crowd in, the view pulled east shows one narrow column of people beside the sand and bare seats behind it, all the way to
  the map's edge (column 127).
- **After**: 25 more groups of the same strips in columns 63 to 91, thinner to the east. Looked at in daylight and at night, at the north-east
  corner, the middle and the south-east corner, and while the view scrolls. Every strip whole.
- **The braxat fight** with all 52 strips in: talked to Papan, the crowd came in, the fight by Computer Control won in 6 rounds, the call, the money.
  No drawing of the map gave up.
- **Load**: the program took 161% and 159% of a processor with the new groups in view and 167% at the bone gate, where the picture is as it was.
- Not played: the slaves' bouts with the new groups (the same `show`), and DOSBox, whose view reaches only the first rows.

**Learned**

- `startat.py 0x2A 30 12` and four clicks bring the crowd in: Papan speaks first ("People! In the arena!"), then row 4, row 4, row 1.
- The pointer at the window's edge scrolls the wide view. Put it in the middle before a picture.
- L hides the combat log in the wide view, and only while the game has the keys (no box up).
- `gameclock.py 11` turns the arena to daylight at once.
