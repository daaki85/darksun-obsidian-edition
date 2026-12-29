# Sunray and the Magma Golem's fire by the books (2026-12-29)

Wake of the Ravager, for 3.0.4, branch `claude/sunray-by-the-book` (`sunray_saved`, `magma_golem_fire`). DOSBox, the Draxans' fight in Tyr
in a throwaway copy, never saved. Test edits: hit points, Ar'Anda taught the spell in memory, the Draxans 400 HP.

| What | What was done | What came |
|---|---|---|
| Sunray on those who save | Cast on four Draxans; its light stands on, so whoever is in it saves again each turn | Draxan 26 (d20 19, then 20) and the golem (12, 20, 16) saved, and none of them was blinded: no such effect in the game's list |
| Sunray on those who fail | the same cast | Blind on Draxans 26, 21 and 27, 1d3 rounds, as before |
| The golem's fire on one who saves | A Magma Golem summoned with Monster Summoning V | "Fire attack (10d6)" 41, Draxan 26 saved: 20, and nothing more |
| ... and on one who fails | Its turn again | 43, Draxan 26 failed: 43, and 10 more at once (the 3d6) |

![Sunray cast: Draxans 26 and 21 fail, 27 saves](img/2026-12-29-wake-sunray-saved.png)

**Not played:** Sunray on the undead (8d6, not touched by the change).

**Learned:**

- A creature in Sunray's light saves at the start of its turn and does little else in it: a summoned golem there only stepped about for
  rounds. Test a summons in a fight of its own.
- The golem uses its fire only when it's below half its hit points, and only so often: the test wrote its record's +0Eh back to 0Ah, and made
  the check at 8782Ah say yes. Its fists' burning (power 297) is another thing, and comes with its ordinary blows.
- Monster Summoning V brings the golem on a roll of 8 only. For a test, write creature 19Eh in all the rolls' places (86782h on) of the
  Loader's own copy (`dos/DSUNLOG2.EXE`) right after the start, before the first summoning reads them.
