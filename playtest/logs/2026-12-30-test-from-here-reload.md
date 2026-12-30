# A save made in Test from here, loaded again (2026-12-30)

Under test: `areatest.py` on `claude/test-from-here-reload` (issue #1937), started with `dsloader play --area-test PLAN` in
DOSBox 0.74-3, a stand-in for GOG's DOSBox.exe. Plans: a copy of area 2 on 97 (Shattered Lands, save `pens-after-arena`,
start 42, 60) and of Tyr on 90 (Wake of the Ravager, save `ravager-roost`, start 25, 67). A watch read the leader's square
and the test's boxes from memory ten times a second.

| Step | Before the mend | After |
|---|---|---|
| Load the save, one step | On the start square, no boxes left | The same |
| Walk off, F1 to slot 2, walk on, F2 | The save's square, eight boxes round the leader | The same |
| One step | To the start square, **the eight boxes still there** | To the start square, the boxes gone |
| Twelve steps more | Back at the start at each step or two, in both games | Shattered Lands 6 squares east, Wake 5 north and 5 east, no jump |

**Why**: the script's move (5Eh) within the area that the party is in doesn't read the area in again, so its triggers stay.

## The save keeps its place (later the same day)

The test now leaves a 2 in its saved number, so a save made in it is known. Plans: the guide's first maps, Shattered Lands on 98
(start 28, 22) and Wake on 91 (start 35, 22).

| Step | Shattered Lands | Wake |
|---|---|---|
| F1 to slot 2 at 29, 19 (Wake 36, 19), four steps off, F2 | On the saved square, no boxes, the clock as saved | The same |
| Steps after it | On to 35, 14, no jump | On to 42, 20, no jump |
| F2 of the save from outside (slot 1), one step | From area 41 to the start square, once | From area 50 to the start square, once |

## The guide's first map, both games

- Shattered Lands as before. In Wake: Forest on 91, Aravinda (object 2) at 33, 22, the start at 35, 22. Both talks opened.
- From the arrow, two right-clicks on open ground bring the eye. **A person the eye is on turns grey.** With the ring
  round the eye instead, a click does nothing. Aravinda turns grey from her chest down to just above her feet.

Not played: Recompiled, a test map with a fight. Water: none seen.
