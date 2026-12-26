# The shadows on our maps, before and after

**Under test**: branch `claude/map-shadow-fixes`: the shade and the shadow pieces on ten Grey Isles maps and Draj's
three, and a Loader that keeps every map of ours to 240 ground pictures. The builds before are `obsidian-edition` at
d9ffb1ba (the Isles) and 44eda4f7 (Draj). Wake of the Ravager has none of these maps. DOSBox, 320x240, four games at
once, each with its own checkout, `PT_DISPLAY` and `PLAYTEST_WORK`. Nothing was saved.

Each map: `gameclock.py 12`, `startat.py AREA`, then `mapfast.py OUT.png`, the whole map as the running game draws it,
in under a minute. The Isles from `selling-junk-celgor`, Draj from `war-won-A`.

| Map | Before | After |
|---|---|---|
| Merchants' Isle (36), the Tribe's Village (16) | Cactus shadows loose on the sand, tall cacti bare, cream shade on red earth | Each shadow at its cactus, in the ground's own colors |
| Cliff (1), Far Sands (19) | Mauve patches under plants; flat stubs for shadows | The ground runs on; the shadows fan down and to the right |
| Druid's Isle (25) | Pink shade on green ground, loose pillar feet | Darker green; a foot under each pillar |
| Giants' Isle (37), Curse Ruins (12), Fear Maze (21) | Nearly black shade beside rocks and pillars; two lit notches where a wall of the maze steps out | The ground's own shade; a foot under each pillar; the maze's two notches filled |
| Collapsed Tunnel (22) | Shade east of the walls 32 pixels wide, mirrored rocks lit from the wrong side, blue-black bars across the ground | 24 wide, as in the game's own tunnel; the rocks turned back; no bars |
| Tsalaxa Outpost (24) | Four pillars with no foot | All have one |
| Market of Draj (46), House Tsalaxa (47), the Pyramid (48) | A straight strip under the city wall, gaps at wall corners, shade ending in steps | The outline the game's own city wall has (area 42), corners closed, slants |

## The bars: 240 ground pictures

The bars lay in the lower half of single squares, grey-blue or black. The game keeps the ground's pictures on one page
of the screen's memory, 20 to a row and 12 rows high. The 241st goes in a 13th row, whose lower half is off the page.
A picture takes a place when the view first meets it, and the page is emptied on leaving the area, so the squares that
show bars depend on the way walked: a map can look right at one visit and wrong at the next. The Tribe's Village had
251 pictures, Merchants' Isle 250, Giants' Isle 252, the Collapsed Tunnel 255, and the Market of Draj went from 239 to
244 with its new shade, which is how the rule came to light. The Loader now lets the likest pictures share one
(`areatiles.py`). All four maps over the limit, shot again, have no bar. `tilesheet.py` lists what the page holds.

## Seen and left alone

- **Area 15 of the game itself has 253 pictures** and shows the same bars.
- **Ground that brightens and dims all at once**: the game moves colors 224 to 239 by itself, for the ripple in silt
  and grass. Our recolored grounds use one of them for a whole patch (233 and 238: the village's silt, spots in the Far
  Sands, the trodden ground at Merchants' Isle's market), so the patch pulses.
- **The Market of Draj flashes pink for half a second** on arrival by day, before this branch too. It ends when the
  Loader has caught up with the new area, so the daylight's color table is probably still the last area's until then
  (not traced).
- **Pink specks on Draj's furniture**: 62 pixels in the market, 11 in House Tsalaxa, 27 in the Pyramid (a cabinet's
  bottles, for one). The pictures come from other areas and use colors Draj's palette leaves pink.
