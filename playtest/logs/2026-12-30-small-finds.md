# The small finds left from the playtests (2026-12-30)

Dark Sun Recompiled, 1920x1080, before (mod 9e6ef7598, Recompiled e54dbb1) and after the mends. Quick saves and autosaves off; hit points, movement
points and the clock were test edits.

| What was tried | Before | After |
| --- | --- | --- |
| Wake, `ravager-aurumvorax`, Tyr at 00:00, the party on (60,27) and (60,28), behind a house | The whole street amber | Blue, as beside it |
| The same, inside the houses at (54,34) and (9,38) | Lit | Lit |
| Wake, the Crypt's revenant, its four straight sides barred on the live walk map, Tab and Enter from 3 to 8 squares off | 8 of 9 stood still with "can't reach" (the ninth was the thri-kreen, who can throw) | 12 of 12 walked to a free corner and struck, 6 of them on the build joined with the rest of 3.0.5 |
| The same with no corner free either | | "can't reach", 8 of 8 |
| The same, nothing barred | 5 of 5 struck | 6 of 6 struck |
| Wake, Notaku's shop, the wide shop | A violet line over the goods from the second row down | Gone |
| Shattered Lands, the pens' defiler's shop | Not looked at | Clean |

What was learned:

- **Sword outside a fight, a foe's sides barred** (Tyr's offices, 91,13): the thri-kreen threw its chatchkas instead, so find 105 of 27 December (a mace that did
  nothing on a foe standing idle in a doorway) was neither seen again nor shown to be the same fault.
- **Fires after a fight (find 73)**: outside a fight Wake's clock runs about a game second a real second, and a round is 60. Flames that last 5 to 10 rounds burn 5 to 10
  minutes. No fault.
- **No autosave on arrival when a fight starts at once (find 76)**: the games can't save in a fight, so it comes after it. No fault.
- **Members on Computer Control standing still far from the last foe (find 70, Shattered Lands)**: not made to happen; cause unknown.
- **The violet screen as a game loads** is a fade of the game's palette (the 4:3 picture fades to it too), up to 7 seconds with software drawing. Not compared with DOSBox.
- **Where a party member stands** in Wake is DS:67C5h + 25h a thing (two words, x and y); the words at 67BEh are where the figure is drawn, a square or more off.
- **A foe that stays put for a test**: its movement points, (load + 3C4Fh):22Eh + 2 x creature, held at 0.
- **A second program needs `build/ds2o` beside it**: with `build/cmake/dsun` alone the Loader starts DOSBox. A link `build/cmake/build` to `..` is enough.
- **The wide view's place read from the program** (`world_left`, `world_top`, `zoom` by `nm`) moves with every build: take the addresses again after one, or clicks go wrong.
