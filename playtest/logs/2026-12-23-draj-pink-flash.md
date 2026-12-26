# 2026-12-23: the pink flash on arriving in Draj

Under test: branch `claude/draj-pink-flash` (the next area's own palette read from its file while it loads), in both games in
DOSBox and in Dark Sun Recompiled. Filmed at 25 frames a second with the area's number, the hour's table and the helper's palette
read every 10 ms (`arrivalfilm.py`). Nothing saved after a memory edit but one scratch quick save, thrown away.

| Game, way in | Before | After |
|---|---|---|
| Shattered Lands, Far Sands to Draj's market by a jump, noon | bright pink through the whole fade-in (up to 13,328 of 76,800 pixels) | no pink; the right table 0.17 s after the area's number changed, about 6.5 s before the first picture |
| the same, Dark Sun Recompiled | 26 frames with pink | none |
| Shattered Lands, on foot from the sewers' pipe to the market, 22:00 | pale walls, pink edges on 95 pixels | the night's colours from the first picture |
| Wake of the Ravager, the street 0x32 to the mosaic museum (0x3C), 23:00 | pink edges for about a second (up to 1,573 pixels) | none |
| the same, back to 0x32 | no pink, the museum's table until the next palette was read | the street's own |

Then 16 arrivals in one Shattered Lands game at 22:00 and later, a jump each, with the final build: Draj's market (two ways in),
pyramid and villa, the arena, the Grey Isles' maps 0x01, 0x0B, 0x0C, 0x10, 0x13, 0x15, 0x18, 0x19, 0x24 and 0x25, and the wilderness 0x07.
No pink in any frame, and each first picture in the area's own colours. On the maps with green water (0x01, 0x07, 0x0B and others)
the table changed once more 2 to 3 seconds later, as the water's cycled colours (224-239) had moved on: as before the fix.

## What the play taught

- **By day only some ways in flash.** The slave pens' and the sewers' colours are plain by day, the night pass off, so there is no
  last table to use. The Far Sands and the other open maps have it on.
- **The game names the area 5 to 7 seconds before it draws it**, in DOSBox and in Recompiled, and the helper's main loop
  stands still through the load: only the Loader can act in between.
- **The first fix froze the museum's portal at night.** Its colours 32 to 36 cycle, and a table from the file alone never
  moved with them. A table film after an arrival must be read to its end: before the fix the table changed about once a second there. The file's palette
  now counts only until the helper has read the same colours off the screen, in any order.
- **The combat log's frame flashed too**: DSCLOG puts the picture it has back on the new area's first view, though the panel
  is already off by the Loader's reckoning. It is drawn anew while hidden.
- An arrival may open a talk (House Tsalaxa from the sewers), and the next jump then never starts: reload the save.
