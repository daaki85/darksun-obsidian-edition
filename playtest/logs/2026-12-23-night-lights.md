# Lamps at night in Shattered Lands (2026-12-23)

Seen while playing Draj at night: the market's torches and a party member with an Eternal Light Coin's light threw no light at all. `NightTint._extended` was
False: DSCLOG's tail held `LIGHT`, then the table of creatures' own spells (#1409), then `NIGHT`, and the Loader wants `LIGHTNIGHT` in one piece
right before NIGHT_ON. DSCLOG2 has its table elsewhere, and Wake of the Ravager had its lights all along.

- Helper before: `49faeb11` (and every one since #1409). After: `58f2f7d9`, the same length; nothing but `LIGHT` has moved.
- Played in DOSBox at 22:00 on one of Draj's streets with the mark moved: both shop torches and the carried light are lit, the carriers' bytes read `03 00 00 00`
  and WORLD_ON 1. Before, on the same street at the same hour: all 0, and no light.
