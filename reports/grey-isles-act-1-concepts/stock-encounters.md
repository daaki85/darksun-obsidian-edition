# How Shattered Lands brings in wandering foes

I decoded the original Shattered Lands scripts. The numbers below
come from the scripts. I did not measure rates in play. Area numbers and
script IDs are decimal. Offsets ending in `h` are hexadecimal.

## Rolling on arrival

The area master script (MAS) sets saved word 77 and calls GPL 98 at
`0001h`. A roll from 0 through 99 must be less than that word. The
percentage gives the chance to **try placing foes**. A party can miss
the group entirely by taking another route.

| Area | MAS offsets | Chance on this branch |
|---|---|---|
| 34 · Nazca Lines | `0084h–0095h` | 35% |
| 20 · Elven Slavers | `0000h–0030h` | 70% with flag 217 clear, 100% once it is set |
| 9 · Messenger Route | `00E7h–0128h` | 10% normally, 25% with flag 245, 80% with both 245 and 338 |
| 10 · White Sands | `00A6h–00E0h` | 80% with 270 clear, skip with 270 set, 100% after victory (138) |
| 7 · Red Sands Plateau | `008Fh–00A0h` | 75% |
| 5 · Silt Sea Ssurrans | `0084h–0095h` | 100% |

There are 18 direct calls to this entry point in 14 area scripts
(3, 4, 5, 7, 8, 9, 10, 15, 20, 27, 31, 33, 34 and 35). Other areas can call it indirectly. For instance,
area 18 at `0072h` goes through GPL 109, which has a conditional
65% branch at `0EE7h–0EF8h`.

## Picking a group and a place

1. GPL 98 at `0040h–00DFh` rolls for the group and selects a local
   roster and places to put it. The Slavers branch at `08A3h` uses
   the roster at `0C33h`. The Nazca Lines branch at `0A2Fh` uses
   `0CF3h`. They share some creatures but have different odds for
   others. For example, a Wild Mul occupies slot W13 in the first
   roster and W27 in the second.
2. At `0359h–0466h` there are nine weighted choices. Before victory,
   0–49 out of 0–999 picks one creature from W62. At the other end,
   875–999 picks three to seven from W27. Victory narrows the initial
   roll to 0–666 and adds one or two creatures to the count.
3. At `00EDh–011Eh` a separate 50% roll enables a second group. Flag
   394 lets that group reroll the roster choice. The script picks
   from two sets of four sites (`02CFh`, `0314h`). If placement
   fails, it tries another draw, up to seven attempts per group
   (`0178h`, `020Ch`).
4. A successful percentage roll sets flag 189 even if placement
   failed. At `0280h–028Bh` the script clears word 77 and flags 394
   and 395, even on a miss. On leaving, the Slavers' west exit
   (GPL 80 at `03F7h`) goes through `053Ch`. At `05F3h` it checks 189
   and calls GPL 99, which clears 189 and sends encounter creatures
   off the map to area 255 (area 20 cleanup at `0184h`).

**A different pattern underground.** Palace Ruins (MAS 43 at
`01CDh–01DCh`) uses two narrow strips to arm and disarm a local
encounter. GPL 106 at `003Dh` checks flags and elapsed time. At
`008Eh–00D8h` it requests a creature and count with request 8,
then chooses between (15,90) and (15,8) according to the leader's
position. A death callback at `00F7h` rearms the timer. This suits
a defended passage where reinforcements make sense.

## Underground in the sewers

The sewers have several local rules. A **single kind** of monster
can mean several individuals. In MAS 40 at 03B3h and 03C2h the
walk strips at (66,28) and (117,22) call GPL 120 at 0924h. The
branches at 09A5h and 0A03h call 0A2Bh. That routine checks the
area state, elapsed time and flags 431 and 432. At 0A68h–0A80h
it tests a 35% or 75% chance. At 0A97h–0AACh it creates
`random(3) + 2` Sligs (269), two to five. The same script can
also place Tyrian Slimes in groups at 097Eh–098Ch. For a single
creature example, GPL 119 at 102Eh–103Bh has a conditional 60%
roll for one Worshipper (63).

The Worshipper roll is inside a loop during Mikquetzl's scene.
It is the Slig encounter that can repeat. At 0ADFh GPL 120 records
the clock, at 0A83h it requires more than 180 game seconds, and
at 0ACFh it clears the timestamp after a spawn. The Slime ambushes
at the two strips instead set flags 461 and 462.

The tunnel uses the book's pair size and the 35% entry roll.
It replaces the sewer clock with an exit check. After the
elemental falls, the next visit can bring hunters. Clear both
hunters to allow another roll on a later visit.

## Implications for the Isles

Neither GPL 98's area switch nor the separate `MONR 1` table in
`RESOURCE.GFF` has entries for 19, 1 or 22. The [Far Sands encounter](encounters.md#encounters)
uses a local roll and five authored sites. SSI's rosters stay intact.

The east doorway explicitly calls GPL 99 before moving the party out
of area 20. That routine tests flag 189 itself. In DOSBox I crossed with
189 set and read it clear in the Far Sands.
See the [play log](../../playtest/logs/2026-12-20-isles-rewards.md).

## Checking the scripts

From the repository root, point `DSUN_SL` at an original installation
and leave `GPLDATA` unset. The last two arguments are hex offsets.

```sh
DS_GAME="$DSUN_SL" KIND="MAS " python3 playtest/dec.py 20 0 35
DS_GAME="$DSUN_SL" python3 playtest/dec.py 98 1 B
DS_GAME="$DSUN_SL" python3 playtest/dec.py 80 5F3 5FF
```
