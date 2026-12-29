# Clicks on small things on the floor, both games

DOSBox 0.74-3, 320x240, the branch claude/small-things-click. What the eye finds, a click at a time: a look box or nothing.

Shattered Lands, `pens-after-arena`, the party put by `teleport.py` in the room of the bag (map 1351,424) and the chest (1364,447);
nothing saved. A far party's look at them does nothing, so stand near first.

| Click (screen) | Where | Before the change would find | Now |
|---|---|---|---|
| 111,97 | the bag | the bag | the bag |
| 100,104 and 122,104 | inside its ring, off its picture | nothing | the bag |
| 128,104, 94,104 and 111,85 | just outside the ring | nothing | nothing |
| 137,120 / 140,120 | the chest's picture / beside it | the chest / nothing | the chest / nothing |

The walk arrow walks to the spot clicked, on a ring or off it, as before.

Wake of the Ravager, `ravager-templar-offices` with `ravdice.py`: four dead bodies (object 2200, pictures 33 by 24) by the party. 200,112,
241,111, 255,96 and 230,95, on their pictures or in their rings, open the look box; 262,108, 222,122 and 290,90, outside, nothing.
The first build took a body with the sword up too, and the party struck it. So the ring now counts only for the walk arrow and the eye.
Nothing changes with the sword, or with an item on the pointer (the emulator test only: not played).

Not played: Dark Sun Recompiled, which needs new entry lists for these helpers.
