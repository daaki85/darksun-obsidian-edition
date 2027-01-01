# The Grey Isles for Shattered Lands

Act 1's path starts at the east ridge of the Elven Slavers (20). It crosses
the Far Sands (19) to the Cliff (1) and ends at the cave-in inside the
Collapsed Tunnel (22). The route is reversible. Acts 2 to 4 go on from the
tunnel's crawlway to the isles (36, 24, 16, 25, 37, 12 and 21):
[the later maps](#acts-2-to-4-the-later-maps).

The City of Draj, the chapter after the last battle, is beside them: nine
files, `draj-*.json`, with [its own page](DRAJ.md).

Keep the maps, stock doorway and the conversation additions together
in this folder. The Loader builds the Isles and Draj in every Shattered
Lands game. The release zip ships
the Isles' twelve JSON files and Draj's nine (this page, `DRAJ.md` and
`trial.py` stay out). A later map can be staged in `grey-isles/areas/sl/` until it
is ready for play.

See [The Grey Isles](../../DEVELOPMENT-AREAS.md#the-grey-isles) and
[The City of Draj](../../DEVELOPMENT-AREAS.md#the-city-of-draj).

From the mod directory, check a disposable build of the Isles with
`python areas/sl/trial.py "C:/Games/Shattered Lands"`.

## Act 1, map by map

**The way in (20).** Ask Laussa or the sage about the old tunnel. Both additions and the doorway belong to
`far-sands.json`. Then walk east from (95,40) through the cut in the ridge, which only `elven-pass.json` opens, and cross
column 126 on rows 28–46.

**The Far Sands (19).** The northern trail passes the ruined lookout, the southern wash the camp. Both lead to the ochre
crossing at the east edge, rows 50–61.

- The crate at (34,70) has the Skimmer Key, a Hooded Lantern and Windlash +1. With new items off, expect a torch and a
  plain staff sling with the key. Rest at the fire at (38,72).
- **The salt traders** camp by their sledge at (29,33). Hadra asks after her brother Toma, who crossed the silt and never
  came back. Bring his tally cord back from the Cliff for 1,500 XP and her salt money (300), which the party can take or
  leave with her. Garr is paid only if she keeps it. Then she leaves for the Cliff, and Garr keeps the camp. With Toma dead
  she takes the cord and stays, with no reward.
- **Soldier kanks**: on entry there is a 35% chance of five, guarding a brood in the south (6th level, 51 hit points, a
  bite that can paralyse). They come back on later visits, even after a win.
- **Silt runners** raid the sands by day on half the visits, at one of [eight places](#the-packs-that-roam-the-isles): a
  leader, two guards of his, four spearmen and five runners. They come back on later days, never at night. Runners claw
  twice and bite (1d3, 1d3, 1d6). Spearmen carry a bone polearm and an obsidian javelin, and the leader a bone short sword
  and a wooden shield. Both bite as well (1d6). Two runners and the leader carry a fruit.
- **Dune reapers**, two or three, hunt there on one day in five in the runners' place (*Terrors Beyond Tyr*, PDF p. 33). At
  night there is a 35% chance of eight sand howlers (PDF p. 91), whose gaze paralyses.

**The Cliff (1).** Climb past the ruins or skirt the wreck to the south.

- Inspect the towrope at (53,54). Open the locker at (56,53) with the key or a thief to find Arrowbane, a silver circlet
  once worn by a caravan master. The key gives each member 100 XP. A thief who picks the lock earns 250 XP alone. With new
  items off the locker holds Arrows +2.
- Move the broken jars at (52,56) to find a dead crewman's Lotulis +1.
- **Toma** lies hurt by the wreck at (49,55). Hear his tale for 1,000 XP and take his tally cord to Hadra. With a full pack
  he says so and offers the cord again, but never once the party has it. Once Hadra knows where he is she waits by him and
  asks the party to find a cure for his bite (the Druid's).
- **Four floaters** hunt in the narrows (columns 64–73, rows 38–63) on a crossing after dark, with four razorwings over
  them. They come back on a later night, once the party has left the Cliff.
- The map keeps its shore music.

**The Collapsed Tunnel (22).** Head north from the Cliff through the arch at (103,21), then follow the lamp fragments past
the fork, through the broken hall and south.

- **The greater earth elemental** at the bend attacks once at (63,59). Bring +2 or better weapons. It drops Kel's Amulet of
  Magic Resistance where it dies. Past column 60 a line warns of the stirring stones before the bend.
- **Wall-walkers**: after the elemental falls and the party leaves, each return has a 35% chance of a pair on the east
  fork. Surviving hunters stay and prevent another pair. The western path avoids them.
- **The keeper's box** at (12,37), in the north-west, is trapped. A thief who opens it rolls their own skill and earns 250
  XP alone. Anyone else leaves the trap to the party's best, for no XP. It holds 300 ceramic pieces and a Lantern of
  Continual Light.
- A crushed sledge guard lies under fresh rubble at (61,61). A crate at (47,79) holds a torch. The boat carving at (25,65)
  opens a question about the sledge rut. Drink at the jars at (99,60) and rest at the fire pit at (96,66).
- **The Old Watcher** is at (91,64): look at him and choose the lips. His tale of the islanders gives 2,000 XP once. Ask who
  he is to hear about the bell, or ask about the road, the traders and the islanders.
- **The fall**: take the north-east passage to the sign at (109,32). Pull stones off the rubble at (113,28) to find a sledge
  guard's Great Sword +2. The road beyond is shut. Reaching it gives 3,000 XP, once: at column 105, or at the crawlway for a
  save made in here before 3.0.5.
- **The crawlway to Act 2.** Promise the Old Watcher to take word to his brother. Then light the five lamps in order,
  (52,16), (57,20), (59,52), (89,68) and (95,59). That opens the crawlway past the fall to the Merchants' Isle. A lamp out
  of turn puts them all out. After the promise, give him Kel's Dreaming Eye (1,500 XP): he sees the last sledge and tells
  the order, or, once the crawlway is open, sees his brother instead. With the Watcher destroyed before the promise, the
  lamps answer all the same.
- Or go back to the south threshold at (14,96), then west across both outdoor maps.

The night messages at the stones and lamps and the sign at the fall appear once per crossing. Step off the marked ground
and return to read them again. Use a pre-campaign save when changing layouts: a save inside an area keeps its old walk
triggers.

The sky follows the clock on the first two maps. In the tunnel the roof
keeps out the sky tint and the psionic lamps cast blue light at night.
For the encounters and tabletop differences see the
[creature ledger](../../../reports/grey-isles-stats/README.md#act-1-on-the-sl-shore).

## Acts 2 to 4: the later maps

| Slot | Layout | Sky |
| --- | --- | --- |
| 36 | `merchants-isle.json` | Open |
| 24 | `tsalaxa-outpost.json` | Indoors |
| 16 | `tribe-village.json` | Open |
| 25 | `druids-isle.json` | Open |
| 37 | `giants-isle.json` | Open |
| 12 | `curse-ruins.json` | Open |
| 21 | `fear-maze.json` | Indoors |
| 49 | `skimmer-crossing.json`, [the ride](../../DEVELOPMENT-AREAS.md#the-skimmers-crossing) of every skimmer between the isles | Open |

House Tsalaxa's patriarch and matriarch live on Merchants' Isle. The false
patriarch's true form wears a Lantern of Continual Darkness: the dark falls
as he changes and ends when he dies.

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
warehouse door and salt to the east. The two skimmers lie south of
the dock, their decks at (41,87) and (68,87), which leaves the
planks free for the dock encounter.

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

The map starts shut. To change the layout, select the
closed object and choose **Scripts → Door**. Keep the anchors. A
switch can use `open 96 67` for the glyph door or `open 81 68` for the
bars. Use `close` with the same coordinates. The game changes the
picture and the passage together. Handle the ward separately.
The tunnel uses toggle and unblock for the seal at (108,23) the same way.

| Object | Anchor in pixels | Use from | Clear | Open preview |
| --- | --- | --- | --- | --- |
| `grey-isles/glyph-door` | (1544,1080) | (96,65) | (96,66) | `grey-isles/glyph-open` |
| `grey-isles/hold-bars` | (1304,1096) | (81,69) | (81,68) | `grey-isles/hold-open` |

For a disposable open copy, see `test_open_glyph_copy` in
[the staging tests](../../tests/test_isles_staging.py). It swaps
the reference and appends `[96,66,0]` or `[81,68,0]` before building.
Neither passage needs an area move. The last two arrivals in the
layout let Check area inspect each locked room.

### Handoff squares

All pairs are (column, row), counted from 0. Rectangles give the north-west square, width and height. An object on a wall
can stand over a blocked square: use the adjacent floor for the party. The editor shows the actual placements in pixels.

| Area | Place | Object, square or strip |
| --- | --- | --- |
| 12 | Sand bar | Skimmer's deck (52,90), arrive (64,86), travel (64,89,2,1). |
| 12 | Street | Centre (63,70), side paths (58,59) and (69,59). South of row 65 the houses and rubble shut both sides, so everybody from the shore crosses (54,65,20,1). |
| 12 | Silt yards | The silt spawn stand scattered: west (39,56), (36,58), (41,58), (37,60), (42,61), (39,62), and one red horror in the east yard at (87,56). The floaters in the street are at (56,59), (58,62), (69,57) and (70,61). In from the street only by the gaps in the walls: (45,56,3,7), strip (44,55,1,12), and (79,56,3,7), strip (82,55,1,12). |
| 12 | Square | Court (51,28,26,18), open except for the obelisk at (63,36). Its base straddles two columns. Approach (63,37). |
| 12 | Tomb | Fork (45,41), doorway (36,39,2,2). Tomb (37,35), approach (37,36). |
| 12 | The judge's court | The tomb's first search gives the plain helm. Every later one runs its `again`: the judge under the small man, the warning on the lid, and the question about the staff. Yes brings the judge in at (36,37), below the talk box and opens his talk. Eight Court Guards come up when he fights: (35,33), (38,32), (41,34), (33,34), (33,37), (41,37), (34,42), (39,42). He carries Last Word and the Judge's Collar, each guard an obsidian long sword and a wooden shield. No other scene needs him. |
| 12 | Ember cleft | Vent (93,33), approach (93,34). |
| 12 | Hall of columns | (90,52,16,16), through the east yard. |
| 12 | Burial court | Beside the tomb, (15,30,14,15). The skeleton at (21,39) holds Greenbright. |
| 12 | Black door | Steps (60,21,9,3), up from row 24 only. Switch (64,20), clear (63,20,3,1). Return from below at (64,24). |
| 21 | Stair | Arrive (118,12). Up (117,5,4,1). Words on the wall (116,16,5,1), down (116,19,5,1). Crack beside the stair (123,5,2,1), to and from the crack over the stand (119,38,1,1). |
| 21 | Four rooms alike | Corners (3,6), (43,6), (3,45) and (43,45). From a corner: arrive (11,16), ways out west (0,17,3,1), north (12,-1,3,1) and east (23,1,3,1). The eye is west, north, east, then north. |
| 21 | Cells | Arrive (3,84). The dead man (17,77), the prisoner (37,92). Into the hall (46,82,1,5), on foot. |
| 21 | Hall of pillars | (50,74,31,20), eight figures on rows 80 and 87, strip (68,74,1,20). Out by (82,82,2,5) into the maze, on foot. |
| 21 | Maze | Columns 83 to 110 north of row 66. Finds at (93,54), with the Boots of Speed, and (107,7), and at the far end of the way behind the four rooms (4,35). It ends at the west side of the chamber (112,45). |
| 21 | Chamber | Stand (119,45), arrive (119,50). |
| 21 | Glass | Words (114,60,11,1), door (119,64), clear (118,64,3,1). |
| 21 | Court | Arrive (119,75), strip (113,67,13,1). Ruler (107,77), seat (107,75). Six of the court at (102,76), (112,76), (101,78), (105,79), (109,78), (114,78). The ruler carries the Cloak of Displacement in his true shape. Way out (105,71,5,1). Three rooms on the south side by gaps at columns 95, 108 and 120. |

| Area | Place | Object, square or strip |
| --- | --- | --- |
| 25 | South shore | Arrive (61,79), travel (61,84,2,1) at the board to the skimmer, deck (57,87). |
| 25 | Thickets | Enter (58,66). Heart (57,42,13,13), fountain (63,49), golem (63,42). Into the heart from the west (56,42,2,6), out through (69,51,2,5). North exit (68,35), strip (67,35,4,1). |
| 25 | Dead ends | (63,38), (68,58), (73,58) and (83,63). |
| 25 | Strips | To the grove (20,28,107,1). |
| 25 | Short way | Gate (88,58). Toggle and unblock (87,58,3,1). Approach (88,59). |
| 25 | Grove | Working stone (57,22), Druid (57,23). Hut (74,19), pallet (76,22), bedside (75,23). Camp at (70,27), fire pit (70,26). |
| 22 | Five lamps | Keep the Act 1 switches at (52,16) and (59,52). The other three have new switches at (57,20), (89,68) and (95,59). |
| 22 | Crawlway | Seal at (108,23), approach (108,24), return to (108,27). Change the picture and enable the step at (108,24) together. |
| 36 | Halfling stair | (30,35), carvings (27,36) and (33,36). Arrive (30,39), leave across (29,35,3,1). |
| 36 | Market | Spice (42,41), (71,39), (54,53). Silk (49,36), (46,49), (70,49). Relics (59,38), trader by day (61,41), house agent by day (72,44). |
| 36 | Camp | Fire (41,65), stand at (41,66). |
| 36 | Dock | Pier (58,68,6,20), decks (54,76,10,6) and (58,78,10,4), arms (47,82,11,5) and (64,81,10,6). Strip (58,74,6,1), and across the whole shore (48,71,26,1). |
| 36 | Skimmers | Moorings (49,80) and (70,80). Board from (51,83) and (69,83). With the old pilot dead, the south edge of the east arm (68,86,6,1) asks where to sail by his chart. One square deep: a strip asks again on every row. |
| 36 | Outpost | Gate (63,29), entry (62,30,3,1), return (63,32). |
| 36 | Warehouse | (88,40), entrance (87,41,3,1), return (88,43). |
| 36 | East shallows | Close (107,55,21,5) in wind. Cross (126,55,1,5), return (121,57). |
| 24 | Gate and hall | Arrive (63,61), leave (62,65,3,1). Bell (63,42), stand at (63,43). Audience (63,54). |
| 24 | Barracks | Twenty beds. Muster (35,53), captain (41,61). West passage (53,54). |
| 24 | Family | Patriarch's room (78,46) (he stands at the audience by day), matriarch (87,46), daughter (95,46). Patriarch's study desk (58,46), stand at (58,47). Strongroom (69,46). |
| 24 | Sickroom | The heir in bed (102,45), bedside (102,46). |
| 24 | Service rooms | Kitchen (49,61), guards' table (78,71), stand at (77,72). |
| 24 | Warehouse | Arrive (88,73), leave (87,76,3,1). Follow the gallery from (71,51) to the east passage (88,54). |
| 24 | Slave hold | Approach (81,69), door (81,68), inside (81,66), trough (77,66). |
| 24 | Pens | Steps (93,62,7,3), alarm (92,61,9,1). Glyph door (96,67), approach (96,65). Clear (96,66). Inside (96,70). The young who talks (95,71), the other eleven around on rows 68 to 74. |
| 16 | West shallows | Winding pale silt that a party can walk: rows 55 to 59, with bays up to row 52 and down to row 62. Close (0,52,17,11). Arrive (6,57), return across (1,55,1,5). Blackwash (7,61,7,4), stand at (12,59): smooth silt until a ranger or druid spots it or the party falls in, then the picture `blackwash` (group Sinkhole) is shown for good. Landing (23,57). |
| 16 | Huts | (35,31), (49,32), (90,55), (74,60), (35,60), (44,61), (56,63), (83,64), (63,66), (60,74). Gathering places (60,52) and (69,55). |
| 16 | Chief | Seat (64,40), Dirssa (64,41), who carries Pehtucl's Ring of Protection +1 in his true shape. Horn totems (60,40), (67,40), (63,37), (65,37). |
| 16 | Shaman | Hut (83,43), shaman (83,45), fire (82,47), approach (82,48). |
| 16 | Burial ground | Kivssan's marker (43,24), approach (43,25). |
| 37 | Outer shoal | Arrive (60,85), travel (57,86) at the board to the skimmer, deck (51,90). Pyre (68,81), light it from (68,82). |
| 37 | Causeway | Cross (62,66,4,1) between the markers (61,66) and (65,66). Clear ground (53,49,20,14). |
| 37 | Camp | Huts: the chief's (67,29), west (34,38), fallen (87,37). Main fire (65,39). Seat (65,32). Five places (65,33), (61,36), (68,36), (60,42), (70,41). The vent the chief warns of (71,38). Killed, the chief drops the 800 ceramic pieces he pays for the silt horror, if he hasn't paid them. Struck, he calls the camp's three giants and the four from the causeway, who come in at (56,53), (61,50), (66,51) and (71,52) unless they have been fought. The herder and two of the four carry a fruit. |
| 37 | Pen | A ring of boulders. Gap (41,48,1,4), trough (32,48). Herd at (31,51), (36,50), (38,52), (33,54), (35,52), (37,54). |
| 37 | East cove | A bay of silt cut into the shore. Approach (100,38), strip (103,36,1,8), the whole way out. The white horror's ten tentacles at (105,37), (108,37), (106,39), (110,39), (107,40), (105,41), (107,42), (110,41), (108,38), (109,42), each a foe. The skeleton at (112,43) holds an Eternal Light Coin. |
| 37 | Terrace | Steps (48,27,4,6), strips (48,29,4,1) and (38,25,20,1). Stones (45,23) and (55,23), bloom (50,22). Approach (50,23). |
| 37 | Wind ledge | Steps (78,14,4,6). Stone (74,6), stand at (75,6). |
| 37 | Great crater | (94,65). Reach it from the north-west, between the crag and the cliff. |
| 37 | Ruined arch | (108,26), on the point north of the cove. |

### The packs that roam the Isles

Each pack stands together at one of its places, picked anew on every visit, sees the party from 18 squares away and
runs at it ([wandering foes](../../DEVELOPMENT-AREAS.md#encounters-and-nightfall)). The chance is for every visit.

| Area | When | Chance | Foes | One of these places |
| --- | --- | --- | --- | --- |
| 19 | By day | 20% | Two dune reapers, and a third a quarter of the time | (34,10), (36,73), (45,33), (70,22), (78,79), (82,56), (95,26), (103,53) |
| 19 | By day, without the reapers | 20% | A mastyrial (the game's desert one, object 162, with 14 hit dice and a CON of 20: 133 hit points) | the same eight |
| 19 | By day, without either | 50% | The silt runners: a leader, two guards, four spearmen, five runners | the same eight |
| 19 | By night | 35% | Eight sand howlers | the same eight |
| 12 | By day | 35% | Six black horrors | (62,62), (50,50), (65,73), (71,45), (25,66), (111,61) |
| 12 | By night, once the street's own floaters have been met | 35% | Three floaters | the same six |
| 12 | At dusk (17 to 20) and dawn (5 to 8) | 35% | A wyvern, and half the time a second (*Valley of Dust and Fire*, PDF pp. 12 and 91; *Monstrous Manual*, PDF p. 369) | (26,39), (25,55), (40,23), (93,15), (94,79), (122,63), (117,26) |
| 16 | By day | 35% | Silt runners | (50,66), (61,69), (51,75), (25,81), (84,69), (88,66) |
| 25 | By night | 35% | Four floaters | (21,63), (27,83), (17,85), (104,66), (104,79), (109,34) |
| 36 | By night | 35% | Four floaters | (104,54), (14,56), (22,71), (105,64), (104,39), (104,26) |

One stays where it always was: on area 37, at any time, a 35% chance of six black horrors on the shoal, at (75,83), (77,82), (75,80),
(73,81), (77,80) and (73,83).

For the lamp hooks use the existing two actor anchors and the new
`lamp-switch-1`, `lamp-switch-2` and `lamp-switch-3` at pixel positions
(912,334), (1424,1093) and (1520,949). The numbers distinguish fittings.
The order is the one in [Act 1](#act-1-map-by-map). Keep the JSON additions at the end.
The game scans the built drawing table in increasing y order.

The judge's scene keeps five flags of `curse-ruins.json`: `Judge seen`, `Judge spared` (the staff given back for ten blows
each), `Judge dead`, `Judge fought` and `Judge woken`. A judge who was spared lies down again, and the tomb can be searched once more. The party
can flee from the fight: he is still there when it comes back, and speaks when somebody comes within six squares.
The sheets are in the [creature ledger](../../../reports/grey-isles-stats/README.md#the-judges-court-in-the-ruins).

The building references are *Dune Trader*, pp. 17 and 25–27, for
the living quarters and the house's black banner with yellow eyes.
The skimmers follow *Dragon Kings*, pp. 33–34, *City by the Silt Sea*,
pp. 21–22, and *Dragon Magazine* 237, pp. 23–28. Olom and driftweed follow *Valley of Dust and Fire*, p. 9. The sinkhole
uses the blackwash description in *City by the Silt Sea*, p. 24.
The ssurran reference is *Terrors Beyond Tyr*, p. 103, and the belgoi that the house's guard would sooner let in is
in the *Dark Sun Boxed Set* (1991), *Rules Book*, p. 87. The trader's
stall reserves the place for the relic from *Psionic Artifacts of
Athas*, p. 65. All references are AD&D 2nd edition.

Four talks take their lore, and no numbers, from *Scale, Tail, and Claw* (athas.org, 2024, a fan book): the shaman's story of the
world as an egg (pp. 38-39), the hatchling carried in its father's mouth (pp. 36 and 41), silt runners who leave House Tsalaxa
alone (p. 105) and the old pilot's far land (p. 107). The shaman's story sets `Heard of the egg`, and
Dirssa can then be asked the same question once the tribe is gathered. His answer unmasks him, as the hunting songs do.

## Small finds

Things to search in the furniture and bones, as few and as plain as the games' own
([how much](../../DEVELOPMENT-AREAS.md#small-finds)). Beside what the story puts there.

| Map | Piece (column, row): what is in it |
| --- | --- |
| Far Sands | skeleton (98, 27): arrows, knife; skeleton (56, 86): boots, 10 ceramic; bag (38, 8): gem; crate (33, 69): club, belt; jars (35, 71): 5 ceramic |
| Cliff | skeleton (30, 83): knife, 5 ceramic; bag (107, 39): 10 ceramic; crate (51, 56): arrows, 5 ceramic |
| Collapsed Tunnel | skeleton (25, 25): pick, 10 ceramic; skeleton (107, 78): helm, gem; bag (78, 32): sling; jars (45, 78): 10 ceramic |
| Merchants' Isle | jars (34, 48): 5 ceramic; jars (44, 65): 10 ceramic; jars (80, 56): knife; crate (82, 42): cloak; crate (48, 85): belt, boots; crate (55, 78): empty; crate (71, 85): arrows; crate (66, 80): torch |
| Tsalaxa Outpost | chest (68, 42): ring, cloak; strongbox (67, 42): 50 ceramic; strongbox (70, 43): gem; chest (29, 45): club, belt; chest (37, 45): empty; chest (80, 46): cloak, 20 ceramic; chest (38, 63): boots; cabinet (56, 43): 10 ceramic; cabinet (43, 60): torch; crate (82, 58): empty; crate (94, 58): arrows, arrows; crate (83, 72): chest armour; crate (79, 74): 5 ceramic |
| The Tribe's Village | jars (38, 31): 5 ceramic; jars (29, 54): 10 ceramic; jars (93, 55): knife; jars (42, 58): empty; jars (77, 60): 20 ceramic; jars (64, 74): gem; skeleton (20, 81): polearm, 10 ceramic |
| Druid's Isle | bag (16, 43): grapes; bag (105, 17): gem, 5 ceramic |
| Giants' Isle | skeleton (101, 18): shield, 10 ceramic; pile of bones (73, 31): mace, gem; skeleton (38, 48): boots, 5 ceramic |
| Curse Ruins | skeleton (35, 57): dagger, helm; skeleton (62, 79): bow, arrows; skeleton (90, 58): club, 10 ceramic; pile of bones (100, 69): ring |
| Fear Maze | skeleton (84, 16): helm, knife; skeleton (94, 29): 10 ceramic; skeleton (25, 34): bow, arrows; skeleton (94, 63): mace; skeleton (12, 34): shield, gem; skeleton (44, 81): 5 ceramic; cabinet (90, 11): cloak; cabinet (102, 11): torch, 10 ceramic; junk (85, 93): club; shelf (77, 30): scroll |

## Terrain references

* Follow a cliff down to the sand in Elven Slavers (20). The face
  continues through several rows of shadow, loose stones and exposed
  sand. Keep those columns together, including the bottom row. In the
  Far Sands the long slopes use the same sequences, such as 5, 15, 25,
  35, 45, 55 beside 6 through 56. The ridge cut leaves row 40 open.
* Compare the Cliff to the Silt Sea in areas 2–5. The pale rippled
  tiles (1–4) mostly mark deep silt. In area 2 only 93 of 3,428 such
  squares have a clear grid byte. Look for streaks along the shallows,
  ochre shelves, outlying rocks and coves. On the Cliff the wash leads
  east to the wreck and the shelf carries the path through the floaters.
  Keep the shallows and the dry shelf distinct from the open sea.
* In the tunnel, follow the change from dark rock to the lighter dirt
  floor in area 30. Break up the edges of the paving where the dirt
  covers the road. Keep the exterior darkness outside the rock.

See the [tile guide](../../art/grey-isles/tiles/README.md) for the
corner pieces. Check the whole width of both crossings after painting.
