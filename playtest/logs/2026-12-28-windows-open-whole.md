# 28 December 2026 · Windows that opened half drawn, and a fight's start among followers

**Under test**: `claude/next-release` of both repositories, with Dark Sun Recompiled's `claude/inventory-opens-whole`, at 1920x1080. The first find is
from a picture of the Windows checks (3.0.1, and 3.0.0 before it). Nothing saved.

**Cause**: both games put a window in their list before they draw it. The wide screen shows the inventory and a talk's boxes by themselves, cut out of
the game's picture, so what stood there before, the map, showed in them till the game had drawn them.

| Where | How | Before | With the mend |
|---|---|---|---|
| Wake, `ravager-roost`, the inventory by I | 14 openings, 1 at full speed, 13 slowed | the map in it for 46 ms, slowed 170 to 440 ms | 10 openings filmed at 60 a second, 5 at each speed: the map, then the whole inventory, nothing between |
| Shattered Lands, `pens-after-arena`, the same | 15 openings, 1 at full speed | 26 ms, slowed 115 to 470 ms | 10 openings, the same |
| Wake, the mine's question ("Do you wish to enter the tunnel?") | filmed at full speed | the map in the portrait's place and the arrows' for two pictures | whole at once |
| Talks: Wake's digging dwarf, a guard's alarm in the pens | filmed at full speed and slowed | not filmed | whole at once |

**A fight's start with followers** (order 11 set in memory, the nearest three or four people):

| Game | Party | As the fight began |
|---|---|---|
| Wake, the Roost, a fight begun by a script | (94, 7) | a member was on a follower's square half a second before; nobody shared one at the start |
| Wake, the same | (93, 9) | nobody shares |
| Shattered Lands, the guards' room, a guard attacked | (91, 30) | nobody shares |
| Shattered Lands, the same, two members put on followers' squares in memory while the guard's words were up | (91, 30) | both stay on them, one still there when their turn came |

The last one wasn't seen without setting it in memory. `party_apart` looks at the party's own four only, and people walk past followers since
`follower_squares`, so by reading a step that ends on a follower's square as a fight begins could leave it so.

## Learned

- **A slow computer, made here**: stop and continue the program in turns (`SIGSTOP` for 9 to 22 ms, `SIGCONT` for 2 to 4), and what lasts one picture lasts ten. Film the
  window with ffmpeg's `x11grab` at 60 a second and count the kinds of picture.
- `startat.py` can wait its whole minute for a square somebody stands on: give the party a free one.
