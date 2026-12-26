# 2026-12-21: Wake of the Ravager stopped answering after an attack

**What**: a bug hunt before 2.22.0 saw the sequel stop hearing the mouse, the keys and the timer after a click with the
sword pointer. Played on Dark Sun Recompiled with the mod, save `ravager-after-ambush` (Tyr, after the opening ambush),
window 1290x753. No memory was edited and nothing was saved.

**The steps**: load the save, right-click once for the sword pointer (DS:1440h is 4), click the man in the shop south of
the party. Then right-click every second and read DS:1440h: the pointer's number goes round 4, 2, 1 while the game answers.

| Helper | After the click |
|---|---|
| DSCLOG2 of 688864f0 | DS:1440h stayed 4 for 37 seconds and more, and the picture stood still |
| DSCLOG2 of 65e2d79b | The number went round from the first right-click, 2 seconds after |

**The cause**: Recompiled's log said `[IF] LOST in int F5 from F014:21D9`, the helper's `AMMO_OKAY`. An INT turns
interrupts off, and the routine gave the game back its flags with `RETF 2` while they were still off. `AMMO_TURN`,
`GL_ARMOUR` and `KREEN_CLAWS` did the same. Each now starts with `KP_IF_FRAME`.

## What was learnt

- **A game that stands still after an attack can have its interrupts off.** Look for `[IF] LOST` in Recompiled's
  `dsun.log` first: it names the INT and the address the flags were lost at.
- **`tests/test_dsclog2_room.py` reads both helpers' sources** and fails on a `RETF 2` that nothing before it covers.
- **The Tyr thieves' fight from this save**: `python3 ravgo.py y 1224 x 1835 y 1253 x 1841` with the walk pointer, answer
  2, then Space. Two thieves and two thugs.
- DOSBox was not tested: the fault is in the helper, so it is the same there, but how long the game stands still can differ.

## The second fault: shadows that flash

**What**: in a fight, and on the map, the shadows on the ground turned white, gold or blue for up to a second. Seen in the
sequel, where the shop's walls and the fighters throw many shadows.

**The cause**: both games turn their moving colours (1 to 31) from the timer. They read them from the VGA's palette, which
leaves its read place at colour 32. The helpers read all 256 colours in one run, so a timer tick in the middle made the
rest of the run start at colour 32 again. The table of darkened colours for the shadows then held the wrong ones until the
next look at the palette, about a second later. The helpers now read one colour at a time with interrupts off
(`DAC_READ` in `shared_routines.inc`).

| Helper | In the Tyr thieves' fight |
|---|---|
| DSCLOG2 of 688864f0 | The table was wrong in 1 of 104 looks; 4 of 70 pictures of an earlier run showed the flash |
| DSCLOG2 of 6c886aae | The table was right in all 618 looks |

Shattered Lands has the same code and the same fix; its flash was not seen in play.

- **A flash too short to catch by eye**: read the helper's table from the game's memory every few milliseconds and compare
  it with the table before. A picture every second misses most of them.
