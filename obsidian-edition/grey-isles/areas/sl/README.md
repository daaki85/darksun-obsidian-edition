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

These layouts reserve locations for the content pass. The outpost master
and mistress run this post for House Tsalaxa. Ydris remains in Draj
(*Dune Trader*, AD&D 2e, pp. 26–27). Keep the landing, market and
village out of the active layout directory until their scripts are ready.

### Where to put the content

The market runs between the gate and the pier. The walls on 36 enclose
scenery. The gate and warehouse entrances both lead to the same map, area 24.
Keep the area between the two moorings clear for the dock encounter.

The outpost uses the house tiles with source 35 and the salt palette.
The hall opens west to the barracks and east to the study. Either side
passage leads to the warehouse without stepping on an exit. The stone
stairs descend to the pens on this map. Walk down to the glyph door
without adding a travel trigger. Reach the sickroom and strongroom
through the study.

The village households share fires and racks. Kivssan's marker lies
northwest of the seat. Follow the wade lane on row 57. Its visible
banks vary in width, but the five crossing rows stay clear on both
maps. Blackwash lies just south of them on the village side.

### Handoff squares

All pairs below are zero-based (column, row). Rectangles give the
northwest square, width and height. An object on a wall can stand over a
blocked square. Use the adjacent floor for the party. The editor shows
the actual placements in pixels. There are no travel scripts in these
three files.

| Area | Place | Object, square or strip |
| --- | --- | --- |
| 22 | Five lamps | Keep the Act 1 switches at (52,16) and (59,52). The other three have new switches at (57,20), (89,68) and (95,59). |
| 22 | Crawlway | Seal at (108,23), approach (108,24), return to (108,27). Change the picture and enable the step at (108,24) together. |
| 36 | Halfling stair | (30,35), carvings (27,36) and (33,36). Arrive (30,39), leave across (29,35,3,1). |
| 36 | Market | Spice (43,40), (67,40), (57,51). Silk (51,38), (47,50), (67,50). Relics (59,38), trader (59,39), house agent (72,44). |
| 36 | Camp | Fire (41,65), stand at (41,66). |
| 36 | Skimmers | Moorings (49,80) and (70,80). Board from (51,83) and (69,83). |
| 36 | Outpost | Gate (63,29), entry (62,30,3,1), return (63,32). |
| 36 | Warehouse | (88,40), entrance (87,41,3,1), return (88,43). |
| 36 | East shallows | Close (107,55,21,5) in wind. Cross (126,55,1,5), return (121,57). |
| 24 | Gate and hall | Arrive (63,61), leave (60,64,7,1). Bell (63,25), stand at (63,26). Audience (63,34). |
| 24 | Barracks | Twenty pallets in four rows of five. Muster (32,35), captain (30,55). |
| 24 | Family | Master (54,14), mistress (74,14), daughter (81,17). Study desk (92,32), stand at (92,33). Strongroom (97,53). |
| 24 | Sickroom | Empty bed (97,15), bedside (97,17). Replace the pallet with the lying heir when placing him. |
| 24 | Warehouse | Arrive (63,76), leave (61,73,5,1). West passage (40,75), east passage (81,76). |
| 24 | Pens | Stairs (61,77,5,3). Glyph door (63,82), approach (63,80). Only (63,81) needs opening. Inside (63,85). The twelve places are columns 44, 51, 58, 68, 75 and 82 on both rows 86 and 91. |
| 16 | West shallows | Close (0,55,17,5). Arrive (6,57), return across (1,55,1,5). Blackwash (7,61,7,4), stand at (12,59). Landing (23,57). |
| 16 | Huts | (35,31), (49,32), (89,56), (76,59), (36,61), (47,61), (58,61), (84,61), (65,65), (60,74). Gathering places (60,52) and (69,55). |
| 16 | Chief | Seat (64,40), Dirssa (64,41). Horn totems at (60,40) and (67,40). |
| 16 | Shaman | Hut (83,43), shaman (83,45), fire (82,47), approach (82,48). |
| 16 | Burial ground | Kivssan's marker (43,24), approach (43,25). |

For the lamp hooks use the existing two actor anchors and the new
`lamp-switch-1`, `lamp-switch-2` and `lamp-switch-3` at pixel positions
(912,334), (1424,1093) and (1520,949). The numbers distinguish fittings.
They do not prescribe a puzzle order. Keep the JSON additions at the end.
The game scans the built drawing table in increasing y order.

The building references are *Dune Trader*, pp. 17 and 26–27, for
the living quarters and the house's black banner with yellow eyes.
Olom and driftweed follow *Valley of Dust and Fire*, p. 9. The sinkhole
uses the blackwash description in *City by the Silt Sea*, p. 24.
The ssurran reference is *Terrors Beyond Tyr*, p. 103. The trader's
stall reserves the place for the relic from *Psionic Artifacts of
Athas*, p. 65. All references are AD&D 2nd edition. These are scenery
layouts with no creature statistics, rewards or quest text.
