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

The first form of this log had two rows more, from Shattered Lands' guards' room. They were wrong: guards are things past 47, which have no row
of orders, so they never followed.

By reading, `party_apart` looked at the party's own four only, and people walk past followers since `follower_squares`: a step that ends on a
follower's square as a fight begins could leave the two there. Never seen in play.

## The mend (branch `claude/followers-square-fight`)

`party_apart` and `member_apart` now look at everybody who can have orders (things 0 to 47), and at the leader too. Shattered Lands: area 29h at
(107, 24) from `pens-after-scar`, with Kurzak, Legcrusher and the Trustee told to follow. Wake: area 32h at (94, 7) from `ravager-roost`, with the
Draxans told to. The members were put on followers' squares in memory just before the fight; "taken" is bit 40h of the walk map.

| Game | On a follower's square | As the fight began |
|---|---|---|
| Shattered Lands, first form of the mend | two members, on the Trustee's and Kurzak's | on free squares beside them, but both followers' squares counted as free |
| Shattered Lands, as it is now | two members, on Kurzak's and Legcrusher's | on free squares beside them; both followers' squares taken |
| Shattered Lands, as it is now | the leader, on Kurzak's | the same |
| Wake, as it is now | two members, on two Draxans' | on free squares beside them |
| Wake, as it is now | the leader, whose step ended on a Draxan's square as the fight began | on the free square north of it 0.1 s later; the Draxan's square taken |

Not played: a step ending so in Shattered Lands. The steps end first there too, and what comes after is what the table shows.

**The square that counted as free**: the call that puts somebody elsewhere takes the mark off the square their record names, where the other one
still stands. Their record gets the new square first now. Wake needed two things more. Its call does nothing for somebody who is at the place
already, so the record is one dot off until the call. And it remembers the square each thing marked last (DS:4142h, two words each) and takes that
mark off too, so that memory is put off the map first.

**Seen on the way, not changed**: in Wake a follower who hasn't walked yet has no mark on their square in peace or in a fight, with nobody put
there too (the search for a way marks them only while it looks).

## Learned

- **A slow computer, made here**: stop and continue the program in turns (`SIGSTOP` for 9 to 22 ms, `SIGCONT` for 2 to 4), and what lasts one picture lasts ten. Film the
  window with ffmpeg's `x11grab` at 60 a second and count the kinds of picture.
- `startat.py` can wait its whole minute for a square somebody stands on: give the party a free one.
- Only things 0 to 47 have a row of orders. Before a test with followers, take people with a lower number (`startat.py`'s list, or 3972h:0C34h's rows).
- After somebody is moved, read the walk map's byte for the square they left as well as where they stand.
- `DS_WATCH=<address>` with `DS_LOG=full` names every routine that writes one byte: without `full`, only the first 300 lines are kept.
