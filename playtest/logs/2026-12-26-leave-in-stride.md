# The game stood still at PLEASE WAIT as the party left an area

Under test: branch `claude/draj-side-stories` (8ed0d26a) with Dark Sun Recompiled built from `claude/joined-0-3-0` (fcbe051), then both with
the mend (`leave_in_stride`). Shattered Lands, save `war-won-A` (project files, the final rehearsal's), `DS_WIDE=0`. The party was put near the
gate in memory (`teleport.py`); nothing saved.

| What | Before | With the mend |
|---|---|---|
| Recompiled, `startat.py` to the hemp fields right after the thankful villager's talk, the game just started | Stood still, 1 of 1 | Left, 2 of 2 |
| Recompiled, out of Teaquetzl by its own gate (Yes to "Do you wish to leave Teaquetzl?"), Balthbeorn in mid-stride, the game just started | Stood still, 1 of 1 | |
| The same, the bytes the loop looks at made to hold no end (the bad case made sure of) | | Left, 2 of 2 |
| Recompiled, the jump again after some minutes of play | Left, 3 of 3 | |
| DOSBox, the jump | Left, 4 of 4 | |

Another session had 4 of 4 on Recompiled, jumping out of the pyramid with Balthbeorn beside Chimali. Those were not played again here.

**The cause.** The game's own routine at 23FCCh plays the walk of a figure in mid-stride to its end before it takes the figure off the map. The
others walk while the leader steps onto a way out, and stay in mid-stride while its question is up. By then their records hold the number of
their script below 0, for the save, and the routine takes it for a place in its table and looks for the walk's end somewhere else in memory.
The game's own numbers (1 to 256) all lead to the interrupt table, where it finds one. Ours for the figures that move while they stand
(20000 and the picture's) lead elsewhere: Balthbeorn's (22474) to FFFF:FFFF, where DSCLOG keeps its list of rolls. With that list still nearly
empty there is no end to find. After some play there is, so it came and went.

**Who could meet it.** A player of Shattered Lands on Recompiled with the standing figures, in any area, most likely soon after a start. Not 2.21.7: it has
no script of such a number. DOSBox gives the figures the game's own scripts, but a game saved on Recompiled keeps our numbers
there, so the mend is in every program's copy. Wake of the Ravager has a test of its own for it (279FAh), so nothing is changed there.

**Saves.** The game stops while it writes its running file, `DARKRUN.GFF`. `SAVE01.SAV` was the same to the byte afterwards. What is lost is the play since the last save.

Teaquetzl's wells are in the guide already; no new area was seen.
