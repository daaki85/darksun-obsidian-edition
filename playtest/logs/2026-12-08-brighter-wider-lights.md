# Brighter, wider lights at night (2026-12-08)

**Under test**: Daaki's ask, every light at night wider and the map's own lights brighter, both games. The helpers
of branch `claude/brighter-wider-lights` (DSCLOG `cdbcffb4`, DSCLOG2 `b9ff8799`: `dos/light_sizes.inc`, torch 30,
lantern 44, coin 60, wick 18, coals 24, wicks and coals to the brightest firelight) and the Loader's brighter bands,
against `origin/obsidian-edition` (a worktree of it, its own playtest kit) as the before. DOSBox 0.74-3, then Dark
Sun Recompiled built from both games with these helpers (`tools/build_all.sh`).

**How**: `loadsave.sh pens-after-arena` (`gameclock.py 23`, one click on Kurzak's call) and `ravload.sh
ravager-after-ambush` (the dice log started by hand, `ravclock.py 23`, the combat log hidden with `L`). The party's
light set by `lightprobe.py` (no item edit): none, torch, lantern, coin on the leader. No save made.

## Shattered Lands, the slave pens at 23:00

Top row before, bottom row after; left to right none, torch, lantern, coin. The three braziers on the north wall
now light the wall and the floor before it (before: a faint glow on the bowls only), and each pool is half as wide
again.

![](img/2026-12-08-lights-sl-pens.png)

## Wake of the Ravager, Tyr's street at 23:00

The same four steps. The torch's warm light is faint on the sequel's cobbles in both builds (its palette has few
warm darks: the colours are left as they are, Daaki's rule); the lantern's and the coin's pools reach much farther.
The soldier at the bottom carries his own light.

![](img/2026-12-08-lights-rav-tyr.png)

## Recompiled's wide view, Shattered Lands

Top: today's `runtime/wide.c` (origin/main) with the new helpers; bottom: the branch's. Torch, then coin. Before,
only the middle 320x200 (drawn by the helper) had the map's lights: the west brazier and the torch-bearing guard
in the room below were dark. Now the wide view draws every map light from the helpers' own sizes (read after
`WORLD_PROFILES`), so the rim matches the middle. The old code also had the torch's and the coin's sizes swapped
for a carrier past the middle (`radius[3][3]` in coin, lantern, torch order); gone with it.

![](img/2026-12-08-lights-wide-sl.png)

## Recompiled's wide view, Wake of the Ravager

Torch, then coin, on the branch's program. `grep "no function" dsun.log`: none in either game's run.

![](img/2026-12-08-lights-wide-rav.png)

**Learnt** (in RESEARCH-PICTURES.md's "The map at night and the lights"): `lightprobe.py` and `ravclock.py`;
`gameclock.py 0` from a morning save sets the clock below zero (use 23); `ravload.sh` starts no dice log, and
`session.py stop` clears a left pid file; `panel.sh` finds the first window, not the sequel's; an older `wide.c`
can run against today's lists.
