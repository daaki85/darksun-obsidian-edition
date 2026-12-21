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

The two tiled roofs on 36 share a covered passage. Both entrances face
south. In either view the freight threshold is 25 squares east and 11
south of the hall threshold. Use the loading bay on the east passage
for the warehouse return. The central warehouse floor at (63,76)
leads to the pens and must stay clear of exits.
Keep column 63 clear between the market and gate. The traders set
up beside the paths, with the relic stall at the edge of the paving.
The warehouse takes barrels on the west and salt on the east. Keep
the space between the two moorings free for the dock encounter.

The village households share fires, pots and drying racks. Leave the
approach to Dirssa open from the south. Kivssan's marker lies northwest
of the seat. Follow the wade lane on row 57. All five crossing rows
stay clear on both maps. Blackwash lies just south of them on 16.

### Rooms on 24

The house uses source 35 with the salt palette. Both side passages
lead to the warehouse without stepping on an exit. The light floors
and broad rugs belong to the house. Dark planks mark the work rooms.

| Room | What belongs here |
| --- | --- |
| Gate and hall | A sentry can watch the entrance from the west post. The central runner leads between the petitioners' tables to the raised bell platform. |
| Master's apartment | A canopied bed, chest, chair and private dining table. The study is across the hall. |
| Mistress's apartment | A bed, hearth, storage and table. The small east alcove is the daughter's sleeping room. |
| Study | Desk and shelves. The north passage reaches the sickroom. The south one leads to the strongroom. |
| Sickroom | A pallet for the heir, a bedside chair, a table, a jar and a bowl. Leave the bedside clear for visitors. |
| Strongroom | Strongboxes along the north wall, stores and barrels at the back. No treasure is assigned. |
| Barracks and armoury | Twenty pallets flank three mess tables. The northern bay holds weapons. The west recess holds provisions. |
| Captain's room | Bed, desk and chest near the passage to the kitchen. |
| Kitchen | The west room has a hearth, preparation table, barrels, bowls and sacks for the garrison. |
| Receiving office | The east room has a desk, shelves, chest and sample cargo for checking deliveries. |
| Warehouse | Freight lines both sides. The center stays clear from the entrance to the steps. |
| Pens | Six stone steps descend to one barred entrance. The twelve straw places face a shared aisle. |

### Opening the glyph door on 24

The staged map starts shut. The door is scenery, so assigning the
stock door action alone will fail. Provide a Use hook reachable from
(63,80). The picture's anchor, blocking square and approach differ.

1. Find the single `grey-isles/glyph-door` at pixel (1016,1320), square
   (63,82). Keep the position and flag 08h. Leave the picture and
   blocking byte 64 intact on failure.
2. On success show frame 1 (also `grey-isles/glyph-open`) and clear
   only GMAP (63,81) to 0. Keep the bars fixed. No area move is needed.
3. Keep the lock state in the save and restore the picture and passage
   together on return. Handle the ward separately on crossing.

For a disposable open copy, see `test_open_glyph_copy` in
[the staging tests](../../../tests/test_isles_staging.py). It swaps
the reference and appends `[63,81,0]` to the grid before building.
Walk from (63,76) to (63,85) and back. The test does not install
an interaction in the game.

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
| 36 | Market | Spice (42,41), (74,39), (54,53). Silk (49,36), (46,49), (70,49). Relics (59,38), trader (59,39), house agent (72,44). |
| 36 | Camp | Fire (41,65), stand at (41,66). |
| 36 | Skimmers | Moorings (49,80) and (70,80). Board from (51,83) and (69,83). |
| 36 | Outpost | Gate (63,29), entry (62,30,3,1), return (63,32). |
| 36 | Warehouse | (88,40), entrance (87,41,3,1), return (88,43). |
| 36 | East shallows | Close (107,55,21,5) in wind. Cross (126,55,1,5), return (121,57). |
| 24 | Gate and hall | Arrive (63,61), leave (61,65,5,1). Bell (63,25), stand at (63,26). Audience (63,34). |
| 24 | Barracks | Twenty pallets in four rows of five. Muster (32,35), captain (30,55). |
| 24 | Family | Master (54,14), mistress (74,14), daughter (81,17). Study desk (92,32), stand at (92,33). Strongroom (97,53). |
| 24 | Sickroom | Empty bed (97,15), bedside (97,17). Replace the pallet with the lying heir when placing him. |
| 24 | Service rooms | Kitchen (33,67), receiving office (95,66). |
| 24 | Warehouse | Arrive (88,74), leave (86,76,5,1). West passage (40,75), east passage (81,76). |
| 24 | Pens | Stairs (61,77,5,3). Glyph door (63,82), approach (63,80). Only (63,81) needs opening. Inside (63,85). The twelve places are columns 44, 51, 58, 68, 75 and 82 on both rows 86 and 91. |
| 16 | West shallows | Close (0,55,17,5). Arrive (6,57), return across (1,55,1,5). Blackwash (7,61,7,4), stand at (12,59). Landing (23,57). |
| 16 | Huts | (35,31), (49,32), (90,55), (74,60), (35,60), (44,61), (56,63), (83,64), (63,66), (60,74). Gathering places (60,52) and (69,55). |
| 16 | Chief | Seat (64,40), Dirssa (64,41). Horn totems (60,40), (67,40), (63,37), (65,37). |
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
