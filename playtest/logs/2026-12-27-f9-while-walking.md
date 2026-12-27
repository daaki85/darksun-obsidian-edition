# F9 while the party walks (2026-12-27)

Both games, the next patch's joined branch, Shattered Lands in DOSBox and Wake in DOSBox-X 2025.02.01. The party is sent walking with a
click, F9 follows within one to three seconds, the LOAD window is photographed and closed with Escape.

| | Before | After |
|---|---|---|
| Wake of the Ravager | nearly every window spoiled by floor and strange tiles | 14 windows, all clean |
| Wake on Dark Sun Recompiled, its new lists | - | 8 windows, all clean |
| Shattered Lands on Dark Sun Recompiled, its new lists | - | 14 windows, all clean |
| Shattered Lands on Dark Sun Recompiled, after its way out of the loop was put right | - | 6 windows, all clean, and a load from the 7th |
| Shattered Lands | 14 short walks clean, 1 of 14 far walks spoiled by a slab of wall tiles | 42 windows, all clean |

With the party standing, Wake gave shadows and the corner button over the window about once in 12, whenever somebody near had just moved.

**The cause**: the helper opens the window in the middle of a pass of the map's main loop, and the rest of that pass drew the map over it
([DEVELOPMENT-SCREENS.md](../../obsidian-edition/DEVELOPMENT-SCREENS.md), "The pass F9's window opens in"). It is in 3.0.0 and older.

**Learned**: a quick key has to be tried with the party walking, standing clear of everybody shows nothing. A photograph is judged by its
inside alone: fires and people go on beside the window's edge in the last frame.

**The opening told once, on Dark Sun Recompiled**: START GAME, the talk, F9 from the ambush and LOAD. The map was up within 9 seconds, and
`dsun.log` has no second opening of `INTR49.VOC`. No "no function" in either game's log.

**Learned on Dark Sun Recompiled**: F9 needs `notegame.py ... recompiled` before the dice log starts (`start_recomp.sh` and `ravload_recomp.sh`
do it now). A walk in Wake stood still with `ravclick.py`: the pointer stayed at 160,100. `xdotool mousemove` to the spot in the window, then
`mousedown` and `mouseup`, walks. So look at a picture between two windows: a party that never moved proves nothing. `loadsave.sh`'s clicks can come
before the title menu does: click LOAD SAVED GAME (170,109) once more. The `DARKRUN.GFF` that a play leaves
in `rav` makes `test_codex_995` fail ("money bags"), as its party has items from Shattered Lands: take it away before the tests.
