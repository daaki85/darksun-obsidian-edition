# 2026-12-21: start the party here (`startat.py`)

A tool to put the party in a chosen area and square for a test, with no talk and no click.
Pictures: the pull request's.

## How it works

- The start scripts add the tool's own scripts, GPL 4000-4063 (each `19h`, room, `31h`), to the
  Loader's GPLDATA.GFF / GPLDAT2.GFF copy (`startat.py --prepare`). The game reads that index once,
  at start.
- A jump writes `5Eh 7FFEh region col row 0` into the next of them, in place, then puts a 1x1 walk
  trigger (13-byte record from the free list, onto the box list) on each of the 8 squares round
  the leader, and steps with an arrow key. The game runs the move like any door script.

## Shattered Lands, DOSBox (save `selling-junk-celgor`)

| Asked | Arrived at (map units) | Notes |
|---|---|---|
| `cliff 103 24` | yes | then on through the next four in one go |
| `tunnel` | (232, 1512) | first arrival square (14, 94) |
| `far-sands 29 35` | (472, 568) | |
| `cliff 50 57` | (808, 920) | |
| `0x0B 62 37` | (1000, 600) | Teaquetzl, before the council hall |

Walking after a jump works (`walkto.py` in the tunnel). No autosave, no BAD GPL EXIT in any run
since the in-place write.

## Wake of the Ravager, DOSBox (save `ravager-roost`)

`--rav 0x3C 39 24` (632, 392), `--rav 0x34 45 32` (728, 520), `--rav 1 73 86` (1176, 1384), Ptar's cave.
The region's picture shows a moment, then clears by itself.

## The recompiled program

- SL (`start_recomp.sh`): tunnel, far-sands, cliff arrived (once by the click fallback after a key
  step didn't take). `dsun.log`: no "no function".
- Ravager (`ravload_recomp.sh ravager-roost`): `0x3C 39 24` arrived on (38, 25), the nearest open
  square; `1 73 86` arrived, and a story talk ("Help me! Help!") opened at once, the map undrawn
  behind it until Space.

## Found

- A walk trigger fires on a step INTO its box from outside; standing in it or stepping inside it does
  nothing. A 3x3 box round the leader in the pens was set off by a passer-by: 1x1 boxes only.
- The game keeps a script it has run: a second jump through the same number repeats the first. The
  tool takes the next number each time (`$WORK/startat-<copy>.turn`).
- Rewriting the whole GPLDATA.GFF while the game runs (open for writing empties it first) gave "BAD
  GPL EXIT" twice and once "Memory is running low: 0 KB" and a crash, even with no change to the
  script. This is the flaky BAD GPL EXIT seen at kalprobe jumps.
- Right after a load the leader's place reads 65535 for a moment: the tool waits.

## Not tried

DOSBox-X (`start_dosboxx.sh` runs `--prepare`, untested). Water: no new area was explored.
