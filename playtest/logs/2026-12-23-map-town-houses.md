# 2026-12-23: houses and streets drawn in the area editor

Under test: `areahouses.py` (branch `claude/map-town-houses`). One town a game: a paved house of three rooms, one with the
map's own floor, a wall standing alone, a street and a paved court. Shattered Lands' map is made from area 11 itself (17),
Wake's from area 65 (64). Reached with `startat.py 17 18 31` and `startat.py --rav 64 18 31`.

- **Shattered Lands**, save `pens-after-arena`: walked in by the south doorway, through the inner doorway to the north-west
  room, out and into the second house (`route.py`). The party stands behind the lone wall, hidden to the waist by its top.
- **Wake of the Ravager**, save `ravager-roost`: the same walk with `ravroute.py`.
- `route.py` said "NO ROUTE" with the party standing on a wall's top row: it takes a square with a wall picture for shut.
  A click on open ground first, then it works.
- Water: none.
