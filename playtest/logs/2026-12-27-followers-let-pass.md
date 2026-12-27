# Followers and foes who shut the party in (2026-12-27)

The playtests' finds: Churrr's thugs in the sewers, Scar's men in doorways, a doorway closed after gathering the party, a member
in the arena gate's nook. DOSBox, both games, the Loader's patched copies. Orders and places were set in memory where named;
nothing was saved.

**Causes**

- The walk map (128 x 98 bytes) has 40h on every square somebody stands on. The party's own four are taken off it round the
  party's walk; a follower (order 11) is not. Scar follows the leader and his men follow Scar, so a man in the doorway waits for
  Scar and Scar can't get past him.
- A walker marks the square it walks to and clears the one it leaves. Gathering cleared the square under the member's picture, so
  the mark ahead stayed. The game keeps where it last marked each member (DS:0546h, the sequel's DS:0528h).

**Shattered Lands**

| Test | Before | After |
|---|---|---|
| The stalker pen, a load with Scar and two men | Scar shut out by his own man, the party in | all three come in; the party walks in and out through them |
| The same, clicks to and fro between (14, 51) and (19, 52) | no way out | 26 of 30 got there with the final code; the other four stopped short on the way, and the next click worked |
| Gathering on the move, `doorway-blocked`'s room | 4 gatherings left 7 squares shut, the leader walled in | 30 gatherings, none |
| Five thugs side by side in the high warrens' gate room (order and places set in memory) | not tried | the leader through them 11 clicks of 12 |
| The arena gate's nook, (113, 27), a member in it | the find, 1 of 1, couldn't be brought back | the leader gets in and out |
| A fight that began with the followers in the doorway | | began as always; nobody shares a square in it |

A click stops short when a follower is just stepping to the next square of the way: that square is marked and nobody is on it yet.

**Wake of the Ravager** (the Roost)

| Test | Before | After |
|---|---|---|
| Gathering on the move | squares left shut | 16 gatherings, none |
| Three followers across the room at column 107 (order and places set in memory) | the leader stopped before them, 4 of 4 | 8 of 8 through |

**Seen on the way**

- A follower that shares a square and looks for a better one takes its own mark off first, so the square looked free and it chose to
  stay. Two on a square is now asked of the creatures' places, not of the map.
- A dead member (0 hit points) is never marked by the game. A mark put there for one stayed after a gathering in the sequel; the
  code now leaves the party's marks to the game's own routine.
- The sequel's furniture at (107, 86) and (108, 86) of the Roost blinks on and off the walk map: take several samples before calling a
  square stale.
- `click.py` counts in the 320 x 200 picture; a click on a taken square walks to the one beside it.

Not played: the thugs' own story there, and Dark Sun Recompiled (it needs a new lift).
