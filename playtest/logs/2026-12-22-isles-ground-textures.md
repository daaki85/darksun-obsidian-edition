# 2026-12-22: the outer isles on the game's own ground

Areas 25, 37, 12 and 21 as changed on `claude/isles-ground-textures`, looked at in Shattered Lands.
Pictures: the pull request's.

- Build: the branch with `claude/act-2-map-relief` (#1276) merged in. Save `pens-after-arena`, DOSBox at
  320x240. Every staged layout copied into `areas/sl/` for the play, removed after.
- `startat.py` put the party on 25 (64,51), (38,40) and (88,60), 37 (52,34), (80,50) and (42,59),
  12 (57,52), (29,38), (81,40), (63,24) and (63,26), 21 (23,12) and (63,45). Each arrived.
- The game's grass, earth, basalt and sand run on unbroken from the plain squares into our border tiles, with no
  seam at a square's edge. The paving, silt and walls drew as in the editor's picture.
- On 21 the party was sent to (22,12), beside one of the maze's people, and the game put it on (23,12).
- One picture, at 12 (63,24), came out a single flat blue-grey. Going back to the same square drew the map
  in seven pictures out of seven. The cause wasn't looked for.
- Trees and boulders moved with their blocked squares on 25 and 37. The area check and a flood fill of the
  walking squares found nothing cut off. Not walked through in the game.
- Arrivals only. No talk, no fight. Not run on DOSBox-X or the recompiled program.

## The Druid's hut and the giants' huts

- The Druid's hut had a black oval under it like the reed huts. It's gone, and that hut and the three
  giants' huts now shade the ground one square to the south and east.
- The first try stopped the game with an error on the way into 25. Only four staged maps had been copied. 25 requires
  the outpost, so the Loader had left 25 out. With every staged map in place it loaded.
- Looked at: 25 (74,22) and 37 (62,31). The shade shows the earth's own texture, darker, along each foot.

## Loose pieces off the walls

- The clumps had put 41 plants, stones and bones partly over hedges, walls and cliffs on the four maps. All
  now stand clear, most within 25 pixels of where they were. The game's own maps hardly ever let one overlap.
- Looked at: 25 (82,64), 12 (78,59) and 37 (91,55).
