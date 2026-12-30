# The magic resistance in the Look box (issue 1961, 2026-12-30)

Both games on Dark Sun Recompiled, 1920x1080. Shattered Lands' elemental from Codex's save in the issue. Lower Resistance (level 5), and the
other two creatures' numbers and amulet, were test edits in memory. Nothing was saved. "Before" was seen on the elemental (the issue) and the soldier with
the amulet; the other three are what the old code gives.

| Creature | Its sheet | On it | Look before | Look now |
| --- | --- | --- | --- | --- |
| Earth Elemental, Collapsed Tunnel (Shattered Lands) | 25% | Amulet of Magic Resistance, its own | 25% | 40% |
| The same | 25% | the amulet, Lower Resistance | 25% | 5% |
| A Templar at the fountain (Shattered Lands) | 50% | Lower Resistance | 50% | 15% |
| A Draxan soldier in Tyr (Wake of the Ravager) | 25% | the amulet | 25% | 40% |
| The same | 25% | the amulet, Lower Resistance | 25% | 5% |

- A Magic Missile at the elemental met 5% as well (d100 89, not resisted).
- The number was wrong in two places. The Loader gave the box the sheet's. Then Recompiled's wide box read the sheet by itself for a creature
  with no special defences, so the first mend showed on the elemental and not on the soldier. Try both kinds of creature in a change to Look.
- A bare `RavGameData` in a test script says `spells_manual()` is False: the Loader's `attach` points it at the spell records. Go by the log.
- Look's box in the wide view closes with its Exit button (1800,732); a click elsewhere can leave it up with the old numbers.
