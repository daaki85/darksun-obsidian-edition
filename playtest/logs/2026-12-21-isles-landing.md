# The landing, House Tsalaxa and the wade lane

Shattered Lands, DOSBox 0.74-3, 320 × 240, fixed 35,000 cycles.
I used an isolated game and mod copy with quick save and autosave off,
the pens-after-arena save and the dice log attached. No new characters
or fights. I made no save after editing the clock.

## Private connections

I copied the three staged layouts into the scratch copy's active folder.
I selected crawl-open and glyph-open and cleared (63,81) in area 24.
For this walk only, rectangles in the copied layouts moved the party
with the existing move action. Each arrival is beyond the opposite
rectangle. Coordinates are decimal squares.

| From | x, y, width, height | To | x, y |
| --- | --- | --- | --- |
| 22 | 108,24,1,1 | 36 | 30,39 |
| 36 | 29,35,3,1 | 22 | 108,27 |
| 36 | 62,30,3,1 | 24 | 63,61 |
| 24 | 60,64,7,1 | 36 | 63,32 |
| 36 | 87,41,3,1 | 24 | 63,76 |
| 24 | 61,73,5,1 | 36 | 88,43 |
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
