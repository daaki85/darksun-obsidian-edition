# The five faults of the 3.0.4 playtest, played (2026-12-30)

Both games on Dark Sun Recompiled, 1920x1080, the helpers with `SHARED_map_open` (DSCLOG 14f44956, DSCLOG2 c20d4208), the wide kit of
`pr-assets` (`playtest-3-0-4/wide`) and the saves of its reports.

| Issue | Before | After |
| --- | --- | --- |
| 1915, F5 makes no save | Wake, 14 other programs busy: 0 of 9 presses saved, "SOUND EFFECTS ON" each time | Wake, 11 busy: 10 of 10 saved. Shattered Lands, 14 busy: 6 of 6. In a window F5 stays the game's |
| 1916, a sale without a line | Celgor, club held 4 s: nothing | `Gerakis sells Wooden Club for 1 ceramic piece`; Tyr: `Pethius sells Ring for 405 ceramic pieces` |
| 1925, 21/10 HP in Look | Dhukkar 21/10 | 21/21, as in the log; Celgor 45/45 as before |
| 1930, damage behind the ward | `Finster hits Announcer for 6` alone | also `Announcer takes none of the 6 damage: a magical ward blocked the attack`, three volleys of three |
| 1931, a smaller Aid as damage | `Finster takes 3 from Aid` | `The new Aid gives Finster 1 extra HP in place of 4, now 38/37 HP`; Wake, 6 in place of 8 |

What was learned:

- **Whether the map is up**: `LOOP_ON` (DS:0BB6h, Wake 0D9Ch) is 1 on the map and in fights, on foes' turns too, and 0 in every window tried: the Escape menu,
  F1, F2, F9's own window, the inventory, U, V, Look and talk. The age of `map_tick` only says how fast the computer is. L, Tab and the M, O, U and I keys still use it.
- **Load for a test**: a few `timeout 40 sh -c 'while :; do :; done' &` make the map's passes last 200 to 500 ms on four cores.
- **A merchant's rate** in Wake: what the party sells brings the word at 3E71h:34h (from the load segment) of its price, -110 for 90% at Tyr's
  stalls (915B8h). The log compared the money with the full 60%, so it never told a sale there, and S paid 450 where SELL paid 405.
- **Tasarla's stall** is on show in `tasarla-password.SAV`: the ranger's species enemy is asked about 15 seconds after the load, before anything else can be clicked.
- F5 in a fight, on anybody's turn, now says `Quick save: not made. The game can't save in a fight`. On a foe's turn it was the game's key before.
