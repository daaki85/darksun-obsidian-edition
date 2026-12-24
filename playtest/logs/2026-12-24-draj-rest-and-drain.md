# 2026-12-24: where to rest in Draj, and the way out of the sewers

`claude/sewers-drain-first-yes`, DOSBox (stock engine, 320x240). Shattered Lands from `temple-saved` and `sewers-entry` and from a
save with the war won; Wake of the Ravager from `ravager-roost`.

## Resting

| Where | Seen |
|---|---|
| The pyramid (48), the jaguar keeper's ring at (117, 73) | "THE PARTY RESTS", 8 hours |
| The pyramid, the Veiled Alliance's ring at (36, 93) | "THE PARTY RESTS", 8 hours |
| The sewers (40), the ring at (90, 46), after the war | rests as before the escape |
| The old pens (41) | no ring: GPL 137 takes it away at the escape |
| The market, the fields, Teaquetzl | none |
| The villa | no ring; the guest bed is for Count Kalkin's friends (read, not played again) |

**The gates to the sewers' ring after the war.** With Mikquetzl's temple lost (flag 431 clear), leaving the sewers opens the Skull
Temple's gate and the guard room's north gate, and the wheel by (45, 42) opens the one between. With the temple saved all three are
shut again: the wheel in the guard room (62, 50) opens both its gates, and they stay open after leaving and coming back; from
outside, the Tari guard at (68, 77) said "Hold on a minute and I'll open the gate." and opened it.

## The first "Yes" at the way out did nothing

| Build | First "Yes" | Second |
|---|---|---|
| The plain game, no mod | the manual's question | not tried |
| The mod before (script 20 ends with 31h) | nothing, 5 of 5, both saves | out |
| Script 20 ends with 15h | nothing | not tried |
| Script 20 ends with 19h | out, both saves | |

**Wake of the Ravager.** Its question (GPL 331) had the 15h. A script of the test's own, which calls 331 as GPL 137 does and then
moves the party: with 15h the party stood where it was, with 19h it was moved to Tyr's south gate. In play the slip hasn't shown:
at Tyr's west gate the first "Yes" left the city with the old build too, since 137 runs 331 only when 22h's action 50 gives 0 for
whoever is leaving, and it gave 1 for the party's leader.

A sweep of every call into another script (14h: 731 in Shattered Lands' copy, 805 in the sequel's) found no other part of the mod's
that ends with 15h.

## Learned

- **15h, 19h and 31h**: a part called with 13h ends with 15h, one called from another script (14h) with 19h; 31h ends all. The wrong
  one says nothing: the caller just doesn't go on.
- **Press a fire ring's stones, not its middle**: over the hole the eye is red.
- **A script of your own in a run**: `startat.py --rav AREA COL ROW --run HEX`, the bytes from `gpl.encode`. It showed in a minute
  what a walk to a rare place would have.

Water: none new.
