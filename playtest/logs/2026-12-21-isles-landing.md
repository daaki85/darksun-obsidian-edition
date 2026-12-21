# The landing, House Tsalaxa and the wade lane

Shattered Lands, DOSBox 0.74-3, 320 × 240, fixed 35,000 cycles.
I used an isolated game and mod copy with quick save and autosave off,
the pens-after-arena save and the dice log attached. No new characters
or fights. I made no save after editing the clock.

## Private connections

I copied the three staged layouts into the scratch copy's active folder.
I selected crawl-open and left both doors on 24 locked. This table
uses the current [shared footprint](#one-footprint-for-the-house-and-warehouse).
Earlier walks below record the positions used at the time.
For this walk only, rectangles in the copied layouts moved the party
with the existing move action. Each arrival is beyond the opposite
rectangle. Coordinates are decimal squares.

| From | x, y, width, height | To | x, y |
| --- | --- | --- | --- |
| 22 | 108,24,1,1 | 36 | 30,39 |
| 36 | 29,35,3,1 | 22 | 108,27 |
| 36 | 62,30,3,1 | 24 | 63,61 |
| 24 | 62,65,3,1 | 36 | 63,32 |
| 36 | 87,41,3,1 | 24 | 88,73 |
| 24 | 87,76,3,1 | 36 | 88,43 |
| 36 | 126,55,1,5 | 16 | 6,57 |
| 16 | 1,55,1,5 | 36 | 121,57 |

After preparation a disposable GPL 80 entry and the pens' SAVE 37
rectangle 113 at (106,19,1,5) moved the party to (108,29) in 22.
All 319 scripts decoded. Right twice reached this test step. I walked
with the arrow keys and used the middle button to pan. I set the
clock with clockset.py, 10800 for 11:00 and 54000 for 23:00.

## Out and back

I walked north up the passage, east from the carved stair to the
relic stall, south to both moorings at (51,83) and (68,83), then
north to the outpost. From the hall I visited the bell, the barracks,
the study and the bed in the sickroom. I returned through the gate.
The warehouse step brought the party to the lower landing. I crossed
the open glyph door, went west along the pens to (57,88), then
retraced the route through the warehouse.

East along row 57 I crossed to 16. The dark sinkhole lay south of the
lane. I passed the landing totems, reached the seat and stood by the
shaman's fire at (82,49). I compared that same camera by day and at
23:00. The flame lights the ground. I visited the grave and crossed
back west. At 23:00 I checked the warehouse, gate and dock lights.
I reset the clock to 11:00, went past the open relic stall and down
the stair. The party arrived back at (108,27) in 22.

The watchdog caught a blank transition during travel. The destination
loaded without intervention. The return view exposed a real drawing
error. Keeping four new rows at the end of the *built* draw list hid
the entrance. drawlist.py reported a visible window ending at 91 and
three drops in y, with the passage at index 217. I restored the
ordinary y sort for the built table. The JSON stays append-only and
the four new fittings take object numbers from the high end.

## Second walk

I rebuilt the private copy with the smoother wade banks and selected
the shuttered stalls. The open arch now appeared in the rock above the
party. I walked through it and saw the stalls shut at 23:00. The two
stall selections and the doors were manual fixtures. I repeated the
crossing on the revised banks, stopping at (104,57), (12,58) and
(18,57) before walking west to the landing at (121,57). There is no
automatic closing, lamp sequence or travel script in the staged maps.

No water source, drinkable jug or waterskin on 36, 24 or 16. The jars
are decoration. Screenshots and the three Check area windows are on
[PR 1227](https://github.com/daaki85/darksun-obsidian-edition/pull/1227).

## Settlement and shoreline pass

I repeated the route above after the Act 1 people and tunnel changes.
The trial build decoded 331 scripts. I used the same save, temporary
connections and hand-opened passages. Check area found no issues.

| Area | Busiest view with party | Draw rows with party | Estimated pictures | Tile numbers |
| --- | ---: | ---: | ---: | ---: |
| Merchants' Isle | 37 | 322 | 61 | 152 |
| Tsalaxa outpost | 35 | 266 | 51 | 77 |
| Tribe's village | 25 | 304 | 65 | 140 |

I entered the market from the stair and walked to the gate at
(63,30). Inside, I approached the bell at (63,29), crossed to the
mess at (32,36), went down to the captain at (28,55), then visited
the master's room at (53,15). I reached the study at (92,34) and
the sickbed at (97,17). Through the warehouse I reached (63,79)
above the open glyph door and walked past the straw to (57,88).
I could retrace the same route out.

I followed row 57 east, checked both banks and stopped beside the
sinkhole at (11,58). From the household fires at (48,57) I visited
the seat at (64,43), then the grave at (43,27). At (82,49) I
compared the shaman's fire at 11:00 and 23:00 without moving the
camera. I went back past the seat in the dark and crossed west to
(121,57). The five clear rows do not depend on the shape of the
painted shallows.

On the way back I checked the warehouse, gate and west mooring at
23:00. I walked to both boarding places and back through the stair
to (108,27) in the tunnel. I checked the shuttered market in a
separate copy on a second display, using the same route to the
relic stall at (59,42). This still requires choosing the shuttered
pictures in the test copy. I reached the camp at (41,66).

After changing the test clock, check the tint before making a
comparison. The dock still showed the night lighting immediately
after the reset to morning. I revisited the pier in daylight.
The new barrels and pots are scenery. The water notes above stand.

## One-floor outpost

This pass replaces the separate lower landing above. I started again
in the disposable tunnel copy with the same temporary connections.
I used the open glyph picture and cleared only (63,81) at the door.

From the landing I entered the gate and arrived at (63,61) on 24.
I walked north to the bell at (63,29), west to the mess at (30,36)
and south past the captain at (30,55). The passage through (40,65)
and (40,75) led to the loading floor at (63,76). The area number
stayed at 24. I crossed the doorway from (63,79) to (63,85), then
walked to (44,86), (44,91), (82,91) and (82,86) in the cells.

I went out through the warehouse to (88,43) on 36. I came back in
and took the east passage from (81,76) past (81,60) to the study
at (92,34) and the bedside at (97,17). I crossed the hall at row 35
and walked out through the gate to (63,32) on 36.

Check area found no problems with the closed layout. It counted
29 records including the party, 353 draw rows and 84 pictures.
The route test excludes both outside exits during the walk. It checks
that the shut door blocks all twelve places and that clearing its one
square makes every walkable tile reachable. The walk tests access,
leaving the glyph's script to the content pass.

## Warehouse steps and the original hall

The hall, apartments, barracks and barred pens use the earlier house
tiles again. Both side passages still run to the warehouse. The steps
are ground tiles on 24. They need no script, change of area or second
arrival square.

I repeated the walk in DOSBox with the glyph door open in the private
copy. I entered by the gate, visited the bell, mess and captain, and
took the west passage to (63,76). I stopped on the steps at (63,78)
and passed under the arch to (63,85). From the pens I could see the
steps above the arch. I walked to all four end places on rows 86
and 91, returned to (63,84), climbed back to (63,76) and went out
through the warehouse to (88,43) on 36.
I re-entered from the yard, took the east passage to the study and
visited the bedside before crossing the hall and leaving through the
front gate to (63,32) on 36.

The first view on the stair sheet is the editor with the glyph shut.
The other five are DOSBox with the door opened for the walk. Check
area counted 35 records in the busiest view including the party,
298 draw rows, 51 pictures and 91 tiles. It found no other issues.

## Trading groups, households and the outpost rooms

I started at the tunnel again. I used the same paired rectangles and
the disposable open glyph copy described above. The new staging test
builds the two door states and checks the art reference, the placement
table and the single change to the blocking grid.

On 36 I visited the spice, silk and relic sellers from (42,42),
(49,37) and (59,42). I stood at (63,44), walked to the trader beside
the warehouse at (74,40) and inspected the yard from (88,44). I used
a second DOSBox copy with the seven shutters selected at 23:00 to
compare the stalls and yard with the open market at 11:00. The
pictures check the two states. No clock script runs in these maps.

I went in through the gate. From the audience rug I visited the
master, mistress and daughter's rooms at (54,14), (74,14) and (81,17).
I crossed west to the mess and captain's desk, then reached the kitchen
at (33,67). I took the guard passage to (40,75) and walked down the
steps into the pens at (63,85). I came back up and went out through
the warehouse. I re-entered from the yard and walked to the receiving
office at (95,66), the study, the stores at (97,53) and the bedside
at (97,17). I returned to 36 through the gate.

I checked the other three stalls at (70,50), (54,54) and (46,50).
I took the wade lane east, passed the sinkhole at (11,58) and walked
between the households at (40,60), (59,65) and (75,66). From (69,55)
I turned north to (64,45). The seat was visible between the horns
with an open approach. I went northwest to the grave at (43,27).

I compared the shaman's fire at (82,49) at 11:00 and 23:00, walked
back past the seat at night and crossed west. I passed the warehouse
and gate and returned through the stair to (108,27) on 22. I did
not save after the time edits.

All three closed layouts passed Check area. The busiest view including
the party, draw rows and estimated pictures were 33 / 311 / 61 on 36,
35 / 322 / 50 on 24 and 25 / 292 / 64 on 16.

## Two south-facing doors

The table above now gives the revised connections. I started from
pens-after-arena in the disposable copy. The screen was 320 by 240
and all 332 scripts decoded. I opened the glyph in that copy only.

I took the crawlway to the stair, passed the relic stall at (59,42)
and entered the hall from (63,30). From (63,61) I walked north to
(63,48), east to (81,50) and south to the freight passage at (81,75).
The loading bay at (88,74) has wooden planks and a step to the south.
I went out at (88,76) and arrived on the sand at (88,43). Walking
north through (88,41) took me straight back to (88,74).

From the bay I went west to (63,76), down into the pens at (63,85)
and back up without leaving the map. The west passage led back to
the hall. I went south across (63,65) and arrived at (63,32) on 36.
Both pairs of thresholds are 25 columns and 11 rows apart.

I walked to the pier at (61,71) and crossed the shallows on row 57.
On 16 I walked past the landing to (64,44) below the seat, then
retraced the lane. At 23:00 I checked the warehouse from (88,44)
and gate from (63,33). I went back to daylight and took the stair
to (108,27) in the tunnel. I restored the clock and made no save.
There was no new water source.

Check area reported no findings. The busiest view, draw rows and
estimated pictures were 28 / 267 / 61 on 36, 35 / 327 / 50 on 24
and 25 / 280 / 64 on 16.

## One footprint for the house and warehouse

I rebuilt the isolated copy with the connections above. All 332
scripts decoded. I walked from the open crawlway at (108,24) to
the stair on 36 and approached the hall at 11:00. The gate took me
to (63,61) on 24. I walked south through the new arch at (63,65),
arrived at (63,32) outside and went straight back into the hall.
I reached (63,53), turned south and took the same exit again.

From the market I walked to (88,44) and north through the freight
door. I arrived at (88,73) inside the warehouse, walked to the
barred hold at (81,69) and turned back east. I went north to
(88,60), east to (96,60) and south down the steps to (96,65).
The glyph door was shut. I retraced the steps and left by the
freight door at (88,76). The party arrived at (88,43) outside.

I followed column 63 to the pier, checked the wheeled skimmers
from (51,83) and (69,83), then walked back to the gate at 23:00.
At 11:00 I took the stair back to (108,27) in the tunnel. I restored
the clock to 1317 and made no save. The watchdog flagged a blank
frame during the gate crossings. The walk continued without a
restart or intervention. The trough is scenery. There is no new
water source.

Check area reported no findings. Area 36 uses 239 draw rows,
28 things in the busiest view and an estimated 61 pictures.
Area 24 uses 134, 35 and 38 respectively. The staging tests
opened the two doors separately in memory and compared the
built floors, walls and sills at the same scale. All 2,188
squares matched after shifting the interior north by 35 rows.

## Merchants' Isle harbor and stair ridge

I used the same temporary links in a private SL build, with the
pens-after-arena party in DOSBox at 320 x 240. I walked from
(108,24) in the tunnel to (30,39) on the isle. At 11:00 I went
west to (21,37) to look along the ridge. The last tread meets
the sand between the two carvings.

I crossed the market and followed column 63 south. From (51,70)
I could see the west cliff end in pale silt. I took the pier to
both skimmers at (51,83) and (69,83), then checked the other
bank from (70,70). I walked to the wade lane at (104,57) and
back through the market to the stair. I arrived at (108,27)
in the tunnel, restored the clock to 1316 and made no save.

Check area found no problems on 36. The build uses 242 draw rows,
28 things in the busiest view, 174 tiles and an estimated 61
pictures. From each of the four arrivals the flood fill reached
all four exits, stopping at the crossing squares.
