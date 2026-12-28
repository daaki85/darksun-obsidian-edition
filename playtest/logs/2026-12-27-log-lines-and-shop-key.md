# 2026-12-27: the log's new lines, S in a shop, creation's score points, both games

Under test: branch `claude/log-lines-and-shop-key` (Codex's lines, Lifebinder roll and S in a shop, with the mends below), DSCLOG 06bd7269,
DSCLOG2 165dfbd6, both games lifted anew on Dark Sun Recompiled, 1920x1080. Nothing saved after a test edit. "no function" lines: none.

## The dead keyboard (N1 of the first half's playtest)

Shattered Lands, S while the fruit serf says "Let's get down to business." The shop's mark is 1 from the start of that talk, but its boards aren't
made yet. The sale drew through empty pointers and wrote over the interrupt table at the bottom of memory. The old build stopped in DOSBox and lost
its keys on Recompiled. With the branch S does nothing in the talk, sells in the shop, and the keys work after it. Wake, Notaku: S in three
steps of his talk and as the shop opens does nothing; in the shop "I'll give you 1$"; after it the talk goes on by its number keys.

## What was played

| What | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Lifebinder's Cure Light Wounds | both dice shown, the hit points rise by their sum, 3 of 3 | 7 of 7; near full (62, 63 of 64) it stops at 64 |
| The same spell from others | one die, as before | one die, 10 of 10 |
| A class change | "Tezral changes class from Druid (earth) to Fighter (1st level)" | "Ashara changes class from Preserver to Thief (1st level)" |
| Haystack | the roll and the gem, "Goraktus receives Gem" once | none there |
| A safe | Gedron's: d100 10 of 25, opens; two things "received", the third left on the ground has no line | Mines 3's: "pulls at", "hacks at", "but it holds" (its script run in Tyr) |
| A gift in a talk | the safe's | Dariya's fruit (her script run in Tyr), three times, one line each |
| No line for | a swap between packs, a drop and pick up, a load (F9) | a purchase, two like fruits to two other packs, a torch picked up some ten minutes after its drop, a load |
| A class clicked on and off in creation | the scores come back, also with STORE, ROLL and RECALL | the same |
| A figure under a message window | 16 of 16 purse tries in their own colors | 17 of 17, Notaku |

A pocket picked says both "lifts Dye from Notaku unnoticed" and "Ar'Anda receives Dye".

## Mended on the way

- A class change logged "XP ... -14937". Wake's scroll limit didn't count the mod's own new spells.
- What a class's least scores added stayed after the class was clicked off: free points at every click.
- A person blinking under the pointer as a window opened kept one flat color under it.

## Left

- S typed in the name field inside a shop still asks to sell.
- Not played: a Lifebinder near full hit points in Shattered Lands (the same routine; its test passes).

## Learned

- **The view left behind in Tyr** was the test's own fault: a save copied to another slot loads that slot's view limits (GREQ). Write
  `0 0 2048 1568` at DS:14D7h before a walk to Notaku.
- **Any gift or talk of the sequel's scripts, from anywhere**: `startat.py --rav 0x32 21 68 --run HEX`, HEX a call (14h: address, script):
  `140efb0026` Dariya's fruit, `140ac50057` the safe of Mines 3.
- In the sequel a sheet's classes are at +1Bh, levels at +1Eh, the kit byte at +3Dh. A Lifebinder for a test: classes `070000`, levels
  `0b0000`, kit `02`, and casts left at DS:446Ah + 22h a member + 0Bh.
- Gedron's safe is under the rug by Wyrmias's bed (area 3, party at 57,42).
- The purse in the wide view: scroll the map (pointer at the top edge) until the person is between the two windows, else they are covered.

## Later the same day: gifts that had no line (#1870, #1871)

The Loader alone (`itemwatch.py`); helpers unchanged. Each arrival and going was written down with the item's number.

| | Shattered Lands | Wake |
|---|---|---|
| Something like it lying on the ground | the haystack's gem dropped, another given: its line comes | Dariya's fruit dropped, her next two: a line each |
| The dropped one picked up | no line | no line, fruit and chatchka |
| Three gifts at once to someone with nothing | the 2,000$ treasure (`--run 1419ad0047`), K'ratchek empty-handed: three lines | the same routine, its test passes, not played |

- **An item keeps its number** on the ground and when it is taken up again, both games, until the area changes. So a like item with
  another number, the first still lying there, is another item.
- The script command that gives an item: `18e28c398f01` + `91` and the object's number less its sign + `8925270fe1d78f003e000067`
  (`9105dc` the haystack's gem, object -1500), for `--run`.
