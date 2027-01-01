# Project Force's damage and its log line (issue 1976, 2026-12-30)

Both games on Dark Sun Recompiled, 1920x1080, built with the change. Shattered Lands' ambush at the fountain (`fountain-user`) and a fight in Tyr
(`ravager-after-ambush`, area 32h). The power, the power points and the hit points were test edits in memory. Nothing was saved.

| Target | Die | Save against breath | The log's line now | HP lost |
| --- | --- | --- | --- | --- |
| Guard, AC 10 (Shattered Lands) | 2 | failed | full damage, 12 (2 rolled, AC 10) | 12 |
| The same | 1 | made | half damage, 5 of 11 (1 rolled, AC 10) | 5 |
| Arena Guard, AC 4 with DEX and shield, 8 from behind (Shattered Lands) | 6 | failed | full damage, 10 (6 rolled, AC 4) | 10 |
| Draxan, AC 1 (Wake of the Ravager) | 3 | failed | full damage, 4 (3 rolled, AC 1) | 4 |
| Tyrian Soldier, AC 1 (Wake of the Ravager) | 4 | a natural 1 | full damage, 5 (4 rolled, AC 1) | 5 |
| The same | 2 | made | half damage, 1 of 3 (2 rolled, AC 1) | 1 |

- Before, the Guard's line gave the die alone ("full damage, 4" for 14 HP, in the issue), and the Arena Guard would have lost 14, not 10.
- A held target gets no save, so there is no such line. Its die counts as 6: the Guard, held, lost 16.
- The AC the log gives is the one that attacks on the same creature met. A bare `RavGameData.attack_ac` in a test script said 6 for the soldier
  whose AC was 1. Go by the log.
