# 2026-12-07: dust behind a fast walk (Wake of the Ravager on Dark Sun Recompiled)

**Under test:** Daaki's recording from the combined test build (Recompiled main b787f73, mod 2.21.0 test package):
"graphical glitches as the party moves", the party walking through Tyr's streets and dirt yards in the wide view at 3x.

**What the recording showed** (stills taken with ffmpeg, the only way to look at it): rows of small, solid, pale
dashes behind each walker on the dirt, three rows at the feet' heights, scrolling away with the ground. Not the night
colours (the floor-rect last row of #592 was checked against the redraw's page: both inclusive), not the wide view's
passes: the mod's DUST puffs, which in DOSBox spread, rise and fade over a second.

**Reproduced** on Recompiled built here (`tools/build_all.sh` with the mod, 12 minutes on 4 cores;
`ravload_recomp.sh ravager-after-ambush`, `ravdice.py` attached with `rav.pid` pointed at the program, the window
960x540, the party walked through the house east of the start to the dirt strip south of the long building).
`dustpuffs.py` (new, then a /tmp probe) showed **all 24 puffs live and none older than 8 or 9 ticks** while walking:
PUFF_RAISE took over the oldest each time, so a puff never lived past half of its 18 ticks, its dense first frames
(3 to 7 pixels across) all that was ever drawn. The program's BIOS ticks ran about 11 a second in this container
(18.2 on a real one), but the cause is the rate: the game raised 2.6 puffs a tick, the ring holds 24/18 = 1.3.
DOSBox (GOG's 15,000 cycles) fills all 24 too in bursts (5 walkers raising in one tick), and a faster CPU setting more.

**The fix** (`PUFF_RAISE`, `d_step`, both helpers): while the oldest puff is still live none is raised and the step
grows a pixel; each puff raised takes a pixel back down to 6. Played on Recompiled with the fixed DSCLOG2 (ds2o
converged clean in round 1): ages run to 18 and 19, the counts 14 to 24, the puffs spread and fade behind each
walker as in DOSBox. DOSBox with the fixed helper: dust as before, puffs to their full age.

**Seen on the way:** in DOSBox some puffs read ages 20 to 31 (their tick's retirement waits for DUST_TICK, which runs
from the main loop's scroll probe); harmless, a puff past DUST_LIFE isn't drawn.

![Before: the recording, solid pale dashes; after: Recompiled with the fixed helper, puffs spreading and fading](files/2026-12-07-dust-before-after.png)
