# The night's penalty on claws, bites and fists

2026-12-27. Daaki saw -3 starlight on the half-giant's attack and not on the thri-kreen's, in *Shattered Lands* 3.0.0 on
Dark Sun Recompiled 0.3.0.

## What was wrong

The roll itself, in both games. The attack routine sends an attack with no weapon past the part where `NIGHT_HIT` sits, so
claws, bites, fists and most monsters' own attacks never had the night's penalty. The chance under the pointer counted it,
and so disagreed with the roll. `NIGHT_NATURAL` in both helpers now gives it to those attacks too.

The log had a fault of its own beside it: in *Wake of the Ravager* the bite after a gythka's blows was worked out with the
gythka's mastery, so its line read "-2 in bonuses, +3 mastery" and hid the starlight.

## Shattered Lands

Save `arena-celgor-user`, the clock set to 00:23 (`clockset.py 59000`), the arena's bout, nobody carrying a light.

| | K'ratchek's claw |
| --- | --- |
| Before (DOSBox) | THAC0 18 base, +3 in bonuses = 15 |
| After (DOSBox and Recompiled) | THAC0 18, +3 STR, -3 starlight = 18 |

On Recompiled the label over the Screamer Beetle (AC 2) read "16+ (25%)", and the claws and the bite that followed all
needed 16+. Cermak's staff has -3 starlight as before, and Cilla, an elf, has none.

## Wake of the Ravager

Save `ravager-after-ambush`, the clock at 00:23 (`clockset.py 59000 --sequel`), Tyr's thieves. Thy'rokh's bite: THAC0 15,
+3 STR, +1 off-hand and other, -3 starlight = 14, on DOSBox and on Recompiled. The gythka's blows have -3 too, and the label
under the pointer (16+) agreed with the first of them. The thieves have it when they attack.

No "no function" line in Recompiled's log after either play.

## Learned

- The tests of the lock and of the calendar's mailbox fail while a game of the kit's is up (`game.lock`): run those two
  again once it is closed.
- In *Wake* the Loader's own log (`python3 -m dsloader dicelog --pid`) is wanted for a picture at night: `ravdice.py` only
  reads, so the map keeps its daylight colors.
- In Tyr the map goes from the night's blue to the warm light of indoors as the turn passes to someone standing against a
  house's wall. The penalty stays. Seen, not changed.
