# Flesh Armor by the power check for psionicists too (2027-01-01)

Under test: a psionicist's Flesh Armor set by the power check's roll, no longer by the level, on `claude/flesh-armor-psionicists` (23a1c6c51). The
power (number 16), hit points and PSP were given in memory, so nothing was saved.

| Game | Who | Roll, needs | Armor | By the level it was |
| --- | --- | --- | --- | --- |
| Shattered Lands, DOSBox (`fountain-user`, a fight) | Lex, made a psionicist of the 9th level | 11, 16 or less | AC 3 | AC 1 |
| Wake of the Ravager, DOSBox (`ravager-after-ambush`, out of a fight) | Ar'Anda, psionicist of the 6th level | 17, 14 or less: failed, 4 PSP | none | |
| the same | the same | 3 | AC 7 | AC 4 |
| Shattered Lands, Dark Sun Recompiled at 1920x1080 | Lex, as above | 12, 16 or less | AC 3 | AC 1 |
| Wake, Dark Sun Recompiled at 1920x1080 | Ar'Anda | 1 | AC 9 | AC 4 |

- The game's AC on the inventory page follows the kept roll, with DEX and the other things they wear on top:

  | Kept in the effect's record | 1 (AC 9) | 3 (AC 7) | 7 (AC 3) | 8 (AC 2) | 0 (nothing: the level) |
  | --- | --- | --- | --- | --- | --- |
  | Lex | 2 | | -4 | -5 | -6 |
  | Ar'Anda | 4 | 2 | -2 | -3 | -1 |

- In Shattered Lands the next round's upkeep took 4 PSP and kept the armor, in DOSBox and on Recompiled.
- The new description fits its box in Wake. No `no function` in either log of Recompiled.

Learned:

- In a fight the inventory shows only the member whose turn it is.
- `passto.sh` can't open the END menu of a member who stands by the fountain yard's wall. `toturn.sh N` got the turn round.
- The first click of `loadsave.sh` can come too early on Recompiled while the computer is busy: the title menu stays. Click the three places by hand.
- On Recompiled at 1920x1080 the USE screen's first portrait is at window 515,345, the discipline button at 1150,925, and its second row of icons at y 462.
