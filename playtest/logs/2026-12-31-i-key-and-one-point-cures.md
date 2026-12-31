# I during a load, and a cure of one point (2026-12-31)

Issues 2010 and 2015, from Codex's playtest of 3.0.5. Recompiled 0.3.6 with the mod of 3.0.6 and the mended helpers, both games, 1920x1080, quick saves
and autosaves off.

| What | Before | After |
| --- | --- | --- |
| F2, a saved game, I about a second later; the inventory opens by itself, then I (Shattered Lands, `Stone.SAV` of issue 2010) | stays open, two presses | closes at once |
| The same in Wake of the Ravager (the Harbinger's Roost) | stays open | closes at once |
| The same with U and the Use window, both games | not played in Shattered Lands; stays open in Wake | closes at once |
| Inventory opened from the game menu, then I (Shattered Lands) | not played | closes |
| I and U in the smith's shop in Draj | | nothing happens, as before; Escape leaves |
| I, U, I on the map: the inventory, Use, the inventory | | each opens in place of the last |
| Cure Light Wounds that rolls 1 on Gerakis, CON 22 (Shattered Lands, `Kraxis.SAV` of issue 2015) | `Gerakis regenerates 1 HP (CON 22)` (Codex's log) | `Gerakis regains 1 HP from Cure Light Wounds` |
| A cure of 5, 7 or 8 with 1 HP missing, CON 22 (Wake) | not played | `Gerakis regains 1 HP from Cure Light Wounds` |
| 1 HP written into memory with no spell on (Wake) | | `Gerkis regenerates 1 HP (CON 22)`, as it should (the name was hurt by a wrong memory edit) |

A shop in Wake was not played; a unit test has its flag (`tests/test_ravloot.py`).

## Learned

- **The two games load in another order.** Shattered Lands keeps `SCREEN_IS` at 4 for the whole load. Wake keeps it at 2 for about 2.5 seconds with no window
  open, then 4 for a moment, then runs the map for 2 seconds before it answers a key pressed meanwhile. A mend that goes by the load's state in one
  game can miss the other: the window in front (`WIN_LIST`, its number at +8) is the same in both. 13500 is the inventory and a shop, 11500 Use.
- **A cure that gives exactly 1 HP without waiting for a roll of 1**: write the HP to one below the most, then cast.
