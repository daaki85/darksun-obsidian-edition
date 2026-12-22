# Grey Isles: staging for later acts

Act 1 plays: its layouts are in [`areas/sl/`](../../../areas/sl/README.md). Build later acts here,
outside the Loader's search path and the release zip, until they are ready for play. To try one,
see [The Grey Isles](../../../DEVELOPMENT-AREAS.md#the-grey-isles).

## Act 2 art and staging

| Slot | Layout | Sky |
| --- | --- | --- |
| 36 | `merchants-isle.json` | Open |
| 24 | `tsalaxa-outpost.json` | Indoors |
| 16 | `tribe-village.json` | Open |

House Tsalaxa's patriarch and matriarch live on Merchants' Isle.
Keep these three layouts in staging until their scripts are ready.

### Where to put the content

The two maps use the same scale. Keep the column and add 35 to the
row when going from 36 to 24. The two south doors are 25 squares
apart east to west and 11 north to south. Both open straight onto
the market side of their buildings. Leave column 63 clear from
the hall to the docks.

| Roof on 36 | Columns | Rows on 36 | Rows on 24 |
| --- | --- | --- | --- |
| Barracks | 25–53 | 6–28 | 41–63 |
| Raised hall | 54–72 | 4–29 | 39–64 |
| Family | 73–106 | 5–17 | 40–52 |
| Covered link | 85–90 | 18–19 | 53–54 |
| Warehouse and cellar | 75–101 | 20–40 | 55–75 |

The two three-square sills complete the 2,188-square footprint.
The passage ridge joins the family roof on rows 12–13, crosses the
wall on rows 14–17 and runs through the warehouse rim on row 20.
It meets the warehouse slope on rows 21–22. Only rows 18–19 add
floor space between the buildings.
The relic stall stands beside the paving. Barrels go west of the
warehouse door and salt to the east. Leave space between the two
wheeled skimmers for the dock encounter.

The west ridge carries the halfling stair. Keep the narrow path
between the ridge and the barracks open. The cliffs fall away
on either side of the pier to a small beach. The pier is the only way
onto the dock: six columns, 58–63, from row 68. Only the eastern
wade lane leads across the silt.

Both mouths face south. Allow a turning stair under the ridge.
The party goes north through the seal, turns back underground and
comes out facing south above the market path. The turn is off map.
Keep the return squares clear of the crossings. The main road stays
buried under the fall southeast of the seal.

The village households share fires, pots and drying racks. Leave the
approach to Dirssa open from the south. Kivssan's marker lies northwest
of the seat. Follow the wade lane on row 57. All five crossing rows
stay clear on both maps. Blackwash lies just south of them on 16.

### Rooms on 24

The house uses source 11, the desert town, in that town's colours. Its
walls, floors and most of its furniture are the town's own, by area and
tile number. The ground outside the walls is plain black, as on the
game's indoor maps. Walk from the hall east along the family gallery
and turn south at the covered passage to reach the warehouse without
crossing either exit.

| Room | What belongs here |
| --- | --- |
| Gate and hall | A pair of braziers flanks the inner arch. A long carpet leads between two tables and four pillars to the bell. |
| Patriarch's study | Desk and shelves west of the bell. |
| Strongroom | Strongboxes and supplies east of the bell. No treasure is assigned. |
| Patriarch's and matriarch's apartments | Each has a bed, a rug and a picture on the wall. His has a chest, hers a dressing table. |
| Daughter's room | A smaller bed and a folding screen between the matriarch's rooms and the sickroom. |
| Sickroom | The heir's bed, a chair, a table of flasks, jars and bowls. Keep the bedside clear. |
| Barracks | Twenty beds: eight bone beds along the walls and twelve pallets in loose groups round two braziers. The armory is east of the beds. |
| Mess, captain's room and kitchen | Two tables in the mess, a private room for the captain, then a hearth and preparation table. |
| Warehouse | The freight door opens onto trodden sand. The guards' table is west of the entrance. Goods stand along the north wall. The east aisle leads to the stairs. |
| Slave hold | Loose straw, chains on the wall, a trough and a barred entrance. |
| Pens | Steps seven squares wide descend to the glyph door. The twelve young stand on loose straw behind it. |

### Opening the glyph door on 24

The staged map starts shut. For the playable layout, select the
closed object and choose **Scripts → Door**. Keep the anchors. A
switch can use `open 96 67` for the glyph door or `open 81 68` for the
bars. Use `close` with the same coordinates. The game changes the
picture and the passage together. Handle the ward separately.
The staged tunnel already uses toggle and unblock for the seal at
(108,23). Keep that switch and leave the live Act 1 layout alone.

| Object | Anchor in pixels | Use from | Clear | Open preview |
| --- | --- | --- | --- | --- |
| `grey-isles/glyph-door` | (1544,1080) | (96,65) | (96,66) | `grey-isles/glyph-open` |
| `grey-isles/hold-bars` | (1304,1096) | (81,69) | (81,68) | `grey-isles/hold-open` |

For a disposable open copy, see `test_open_glyph_copy` in
[the staging tests](../../../tests/test_isles_staging.py). It swaps
the reference and appends `[96,66,0]` or `[81,68,0]` before building.
Neither passage needs an area move. The last two arrivals in the
layout let Check area inspect each locked room.

### Handoff squares

| Area | Place | Object, square or strip |
| --- | --- | --- |
| 12 | Sand bar | Mooring (59,94), arrive (64,86), travel (64,87). |
| 12 | Street | Center (63,70), side paths (58,59) and (69,59). South of row 65 the houses and rubble shut both sides, so everybody from the shore crosses (54,65,20,1). |
| 12 | Silt yards | The silt spawn stand scattered: west (39,56), (36,58), (41,58), (37,60), (42,61), (39,62), east (87,56), (84,58), (89,58), (85,60), (89,60), (86,62). The floaters in the street are at (56,59), (58,62), (69,57) and (70,61). In from the street only by the gaps in the walls: (45,56,3,7), strip (44,55,1,12), and (79,56,3,7), strip (82,55,1,12). |
| 12 | Square | Court (51,28,26,18), open except for the obelisk at (63,36). Its base straddles two columns. Approach (63,37). |
| 12 | Tomb | Fork (45,41), doorway (36,39,2,2). Tomb (37,35), approach (37,36). |
| 12 | Ember cleft | Vent (93,33), approach (93,34). |
| 12 | Hall of columns | (90,52,16,16), through the east yard. |
| 12 | Burial court | Beside the tomb, (15,30,14,15). |
| 12 | Black door | Steps (60,21,9,3), up from row 24 only. Switch (64,20), clear (63,20,3,1). Return from below at (64,24). |
| 21 | Stair | Arrive (118,12). Up (117,5,4,1). Words on the wall (116,16,5,1), down (116,19,5,1). Crack beside the stair (123,5,2,1), to and from the crack over the stand (119,38,1,1). |
| 21 | Four rooms alike | Corners (3,6), (43,6), (3,45) and (43,45). From a corner: arrive (11,16), ways out west (0,17,3,1), north (12,-1,3,1) and east (23,1,3,1). The eye is west, north, east, then north. |
| 21 | Cells | Arrive (3,84). The dead man (17,77), the prisoner (37,92). Into the hall (46,82,1,5), on foot. |
| 21 | Hall of pillars | (50,74,31,20), eight figures on rows 80 and 87, strip (68,74,1,20). Out by (82,82,2,5) into the maze, on foot. |
| 21 | Maze | Columns 83 to 110 north of row 66. Finds at (93,54) and (107,7), and at the far end of the way behind the four rooms (4,35). It ends at the west side of the chamber (112,45). |
| 21 | Chamber | Stand (119,45), arrive (119,50). |
| 21 | Glass | Words (114,60,11,1), strip (117,61,5,1), door (119,64), clear (118,64,3,1). |
| 21 | Court | Arrive (119,75), strip (113,67,13,1). Ruler (107,77), seat (107,75). Six of the court at (102,76), (112,76), (101,78), (105,79), (109,78), (114,78). Way out (105,71,5,1). Three rooms on the south side by gaps at columns 95, 108 and 120. |

All pairs below are zero-based (column, row). Rectangles give the
northwest square, width and height. An object on a wall can stand over a
blocked square. Use the adjacent floor for the party. The editor shows
the actual placements in pixels. There are no travel scripts in these
three files.

| Area | Place | Object, square or strip |
| --- | --- | --- |
| 25 | South shore | Arrive (61,79), travel (62,81), skimmer (65,88). |
| 25 | Thickets | Enter (58,66). Heart (57,42,13,13), fountain (63,49), golem (63,42). Into the heart from the west (56,42,2,6), out through (69,51,2,5). North exit (68,35), strip (67,35,4,1). |
| 25 | Dead ends | (63,38), (68,58), (73,58) and (83,63). |
| 25 | Strips | Ashore (2,76,102,1). To the grove (20,28,107,1). |
| 25 | Short way | Gate (88,58). Toggle and unblock (87,58,3,1). Approach (88,59). |
| 25 | Grove | Working stone (57,22), Druid (57,23). Hut (74,19), pallet (76,22), bedside (75,23). Camp at (70,27), fire pit (70,26). |
| 22 | Five lamps | Keep the Act 1 switches at (52,16) and (59,52). The other three have new switches at (57,20), (89,68) and (95,59). |
| 22 | Crawlway | Seal at (108,23), approach (108,24), return to (108,27). Change the picture and enable the step at (108,24) together. |
| 36 | Halfling stair | (30,35), carvings (27,36) and (33,36). Arrive (30,39), leave across (29,35,3,1). |
| 36 | Market | Spice (42,41), (71,39), (54,53). Silk (49,36), (46,49), (70,49). Relics (59,38), trader (59,39), house agent (72,44). |
| 36 | Camp | Fire (41,65), stand at (41,66). |
| 36 | Dock | Pier (58,68,6,20), decks (54,76,10,6) and (58,78,10,4), arms (47,82,11,5) and (64,81,10,6). Strip (58,74,6,1), and across the whole shore (48,71,26,1). |
| 36 | Skimmers | Moorings (49,80) and (70,80). Board from (51,83) and (69,83). |
| 36 | Outpost | Gate (63,29), entry (62,30,3,1), return (63,32). |
| 36 | Warehouse | (88,40), entrance (87,41,3,1), return (88,43). |
| 36 | East shallows | Close (107,55,21,5) in wind. Cross (126,55,1,5), return (121,57). |
| 24 | Gate and hall | Arrive (63,61), leave (62,65,3,1). Bell (63,42), stand at (63,43). Audience (63,54). |
| 24 | Barracks | Twenty beds. Muster (35,53), captain (41,61). West passage (53,54). |
| 24 | Family | Patriarch (78,46), matriarch (87,46), daughter (95,46). Patriarch's study desk (58,46), stand at (58,47). Strongroom (69,46). |
| 24 | Sickroom | The heir in bed (102,45), bedside (102,46). |
| 24 | Service rooms | Kitchen (49,61), guards' table (78,71), stand at (77,72). |
| 24 | Warehouse | Arrive (88,73), leave (87,76,3,1). Follow the gallery from (71,51) to the east passage (88,54). |
| 24 | Slave hold | Approach (81,69), door (81,68), inside (81,66), trough (77,66). |
| 24 | Pens | Steps (93,62,7,3), alarm (92,61,9,1). Glyph door (96,67), approach (96,65). Clear (96,66). Inside (96,70). The young who talks (95,71), the other eleven around on rows 68 to 74. |
| 16 | West shallows | Winding pale silt that a party can walk: rows 55 to 59, with bays up to row 52 and down to row 62. Close (0,52,17,11). Arrive (6,57), return across (1,55,1,5). Blackwash (7,61,7,4), stand at (12,59). Landing (23,57), the runners at (22,56), (20,54), (25,54), (19,58) and (26,58). |
| 16 | Huts | (35,31), (49,32), (90,55), (74,60), (35,60), (44,61), (56,63), (83,64), (63,66), (60,74). Gathering places (60,52) and (69,55). |
| 16 | Chief | Seat (64,40), Dirssa (64,41). Horn totems (60,40), (67,40), (63,37), (65,37). |
| 16 | Shaman | Hut (83,43), shaman (83,45), fire (82,47), approach (82,48). |
| 16 | Burial ground | Kivssan's marker (43,24), approach (43,25). |
| 37 | Outer shoal | Arrive (57,85), travel (57,86), mooring (56,92). Pyre (68,81), light it from (68,82). |
| 37 | Causeway | Cross (62,66,4,1) between the markers (61,66) and (65,66). Clear ground (53,49,20,14). |
| 37 | Camp | Huts: the chief's (67,29), west (34,38), fallen (87,37). Main fire (65,39). Seat (65,32). Five places (65,33), (61,36), (68,36), (60,42), (70,41). The vent the chief warns of (71,38). |
| 37 | Pen | A ring of boulders. Gap (41,48,1,4), trough (32,48). Herd at (31,51), (36,50), (38,52), (33,54), (35,52), (37,54). |
| 37 | East cove | A bay of silt cut into the shore. Approach (100,38), strip (103,36,1,8), the whole way out. Eight silt spawn at (105,37), (110,37), (107,39), (112,39), (109,40), (105,41), (107,42), (111,42). |
| 37 | Terrace | Steps (48,27,4,6), strips (48,29,4,1) and (38,25,20,1). Stones (45,23) and (55,23), bloom (50,22). Approach (50,23). |
| 37 | Wind ledge | Steps (78,14,4,6). Stand at (73,6). |
| 37 | Great crater | (94,65). Reach it from the north-west, between the crag and the cliff. |
| 37 | Ruined arch | (108,26), on the point north of the cove. |

For the lamp hooks use the existing two actor anchors and the new
`lamp-switch-1`, `lamp-switch-2` and `lamp-switch-3` at pixel positions
(912,334), (1424,1093) and (1520,949). The numbers distinguish fittings.
They do not prescribe a puzzle order. Keep the JSON additions at the end.
The game scans the built drawing table in increasing y order.

The building references are *Dune Trader*, pp. 17 and 26–27, for
the living quarters and the house's black banner with yellow eyes.
The wheeled skimmers follow *Dark Sun Campaign Setting*, revised,
Silt Sea, PDF p. 34. Olom and driftweed follow *Valley of Dust and Fire*, p. 9. The sinkhole
uses the blackwash description in *City by the Silt Sea*, p. 24.
The ssurran reference is *Terrors Beyond Tyr*, p. 103. The trader's
stall reserves the place for the relic from *Psionic Artifacts of
Athas*, p. 65. All references are AD&D 2nd edition. These are scenery
layouts with no creature statistics, rewards or quest text.
