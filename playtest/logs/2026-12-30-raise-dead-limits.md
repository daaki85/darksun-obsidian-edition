# After Raise Dead, the arena's opening, and the I key (2026-12-30)

Dark Sun Recompiled, 1920x1080, quick saves and autosaves off; the original Shattered Lands in DOSBox. Issues 1965, 1966, 1970 and 1975.

## Raise Dead's limits (1965, 1966)

Wake: a save with Zontorra raised (Codex's). Shattered Lands: Ulf dead and raised by the Loader's rules (a memory edit), against sand howlers.

| Check | Before | With the fix |
| --- | --- | --- |
| Wake, a won fight | all four limits gone | all four stay (two fights); the Effects screen shows them |
| Shattered Lands, a won fight | Stuck gone, the other three stay | all four stay |
| Wake, the log at the turn | "Zontorra can't move. To shoot, right-click until you have the attack pointer" | "Zontorra can't attack until a rest, Heal or Free Action" |
| Shattered Lands, the log at the turn | "Ulf can't move, and Sand Howler is out of reach", with a chance to hit and "Enter attacks it" at Tab | the same line as Wake's |
| Wake, the limits taken off in mid-fight | not played | "Zontorra can act again", and they stay off after the win |

- The limits were taken off by a memory edit. Heal or Free Action cast in a fight, and a rest after one, were not played.

## The arena's opening (1970)

Celgor got 500 HP and each foe 1 HP (a memory edit), so that he killed all three each time. XP of Gerakis, K'ratchek, Cermak and Cilla:

| Game | Before the fight | After it |
| --- | --- | --- |
| the original in DOSBox | 4,000, 2,500, 1,000, 2,500 | the same |
| the mod before | the same start | 6,896, 3,434, 3,896, 3,464 |
| the mod with the fix | the same start | the same |

- The party is on side 4, no side, while the fight is on (creature +1Dh).
- No script of Wake sets a creature's side (field 23 in the 350 scripts of its GPLDATA.GFF).
- In the original the opening waits for a click of the game's pointer on the message: `click.py 160 20`, not a bare click of the display's.
- The party's next fight still pays: a sand howler worth 420, killed by three living members, gave 140 each before their bonuses. The dead one got nothing.

## The I key (1975)

Both games, the inventory opened with I. DSCLOG 38d36b71, DSCLOG2 dc8c0fe1.

| Pressed in the inventory | I then, before | I then, with the fix |
| --- | --- | --- |
| Escape on an item's description | nothing | the map |
| 2, the second member | nothing | the map |
| V, View Character | the inventory (the game's) | the same |

- E, C and U also lead to other screens, and I leads back from them (seen in Shattered Lands before the fix).
