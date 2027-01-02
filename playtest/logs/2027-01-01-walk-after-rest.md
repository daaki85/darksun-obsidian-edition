# The walk arrow after a rest (2027-01-01)

Daaki: "after a party rests or waits, change the cursor away from look so the game doesn't continue to stay paused."
Both games, DOSBox 0.74-3, no memory edits. The pointer's mode and the clock were read from memory after each choice in the
fire ring's menu, twice, four seconds apart. No right-click after the choice.

| Game, save, build | Choice | Pointer after | Clock, then 4 s later |
|---|---|---|---|
| Shattered Lands, `pens-fire-count4`, before the change | Wait one hour | the eye (2) | 5062, 5062 |
| with it | Wait one hour | walk (1) | 5071, 5078 |
| | Rest for eight hours (Kurzak calls; his talk closed) | walk | goes on |
| | Wait until dawn, 22 hours (his call again) | walk | goes on |
| | Move on | the eye, as it was | 79205, 79205 |
| Wake of the Ravager, `ravager-roost`, `startat.py --rav 51 8 63` | Wait one hour | walk | 6108, 6115 |
| | Rest for eight hours | walk | 34922, 34928 |
| | Move on | the eye, as it was | 34930, 34930 |

**On Dark Sun Recompiled**, 1920x1080, its build lifted from these helpers: Shattered Lands' hour (5089, 5098) and rest (Kurzak's talk closed: 33910,
33918), Wake's hour (6121, 6128) and rest (34941, 34947): the walk arrow each time, and no "no function" line in either log.

## Learned

- While a talk or the ring's menu is up the pointer's mode reads 0. The look comes back as it closes, so the change waits for the
  map's main loop (`REST_DUE`), not for the rest's end.
- The sequel's ring at `startat.py --rav 51 8 63`: 6, three squares up, then the ring's stones at game (126, 146).
- Room: joined with the skipped psionic picks (#2103), Shattered Lands' helper is at its upper memory's margin (32 paragraphs). This change takes none of it:
  what it adds to `MAP_TURN_FAR` came out of that routine and `FL_PLAN_FAR`. The sequel's tail keeps its 32 free bytes; its segment gave 16.
