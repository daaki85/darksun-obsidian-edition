# The wyvern's wings and the jaguar's tail, more fluid

2026-12-26, a trial. Dark Sun Recompiled at 1920x1080, built from `claude/idle-animations-smoother` 4bd846c (each changed dot fades over its
step). Three wyverns and three jaguars on a test map in each game, turned away, sideways and toward the viewer, filmed at 60 frames a second and
read frame by frame.

| | Before | Shattered Lands | Wake of the Ravager |
|---|---|---|---|
| Wyvern, drawings a beat | 4 | 12 | 10 away, 9 sideways, 10 toward |
| Wyvern, one beat (96ths of a second) | 48, 12 each | 59, 4 to 6 each | 59 |
| Wyvern's picture | 15 frames, 17,620 bytes | 39 frames, 45,183 | 32 frames, 37,111 |
| Jaguar, new frames | 8 | 54 | 35 |
| Jaguar's picture | | 69 frames, 49,673 bytes | 50 frames, 35,919 |

## What was seen

- The steps come in the script's order and last what it asks, within about 2/96 of a second (a few longer).
- **A wing broke up beside a jaguar.** The fade gave the dots where two figures' boxes overlap the time of whichever came last, so a jaguar's slow
  step smeared the wing. With the shorter of the two times it is whole (`ease_figures` in the program's `runtime/wide.c`; tried here, the mend is
  the other branch's).
- **The sequel drew neither beast** at first: 45,272 and 49,673 bytes, over its 37,600. Their scripts ran all the same, so step timings alone say
  nothing: look at the picture. Cut to fit, both are drawn.
- **The same limit hides four of the sequel's own figures** with the breathing of `claude/idle-animations` 8936155ac: pictures 914, 1412, 2469 and
  7404 (objects 198, 140, 214 and 139 tried on the test map, none drawn). Told to that branch.
- With two drawings left out in a row the body rose two dots at once; others are left out now.

## Traps

- A figure that isn't drawn has FFFFh for its picture's slot (map thing +10h in the sequel).
- A wyvern can't be put on a map of the sequel by the area editor: its picture's number and script were written over a person's in memory.
