# 2026-12-24: Kurzak takes the broken weapon, not the stone pick

`claude/kurzak-broken-weapon` in Shattered Lands, DOSBox (stock engine, 320x240), from `pens-kurzak-door`. Cilla's staff was
broken in memory (`breakitem.py 18`), Gerakis was given two of the Loader's stone picks (`giveobj.py 0 2746 2746`), and one of them
was given the old number, 1210, as a saved game's pick has. Flag 535 (Kurzak bribed) was set by hand.

| What | Seen |
|---|---|
| The pick with the old number | 2746 within a second; the broken staff stays 1210 |
| The picks in the inventory | a whole pick each; the box: "Stone pick", 8 ceramic pieces, its lines inside the frame |
| "My weapon broke. I need a new one.", with both picks carried | offered |
| A pick bought at 40 | "Here. Hand over the broken one.", 40 paid; the broken staff gone, three good picks left |
| His menu after it | the reply gone |

**Wake of the Ravager**, not played: a party with a pick and a broken weapon was sent across by the Loader's transfer
(`ravtransfer.take_party`, the game's own files). Before, both became stone picks (the broken weapon first) or both broken weapons
(the pick first). Now the pick is the sequel's stone pick (628) and the broken weapon a broken weapon, in either order. Kurzak isn't
in the sequel.

## Learned

- **Clicking Kurzak from `pens-kurzak-door`**: from beside him (1576, 520) or south of the wall he is NO LINE OF SIGHT. `route.py 1560
  472`, `pointer.py look`, his figure at (165, 66), the box's Talk button at (190, 102).

Water: none new.
