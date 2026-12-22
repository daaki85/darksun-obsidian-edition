# 2026-11-30: the gythka's piercing attack, played on a GitHub runner

**Under test:** PR #475, the gythka's weapon trait (Weapon traits rule): the round's first gythka
swing at -4 to hit, and each hit that does damage pierces the foe, its AC 1 worse for every attack
on it until the fight ends, no worse than AC 10. Both games.

**Where:** this cloud container could not install DOSBox (the network policy blocks the Ubuntu
archive), so the play ran in DOSBox on a GitHub runner from a temporary workflow on the branch
(run 46429611542, kept as [files/2026-11-30-playcheck-gythka.yml](files/2026-11-30-playcheck-gythka.yml);
the guide's [Setting up a container](../PLAYTESTING.md#setting-up-a-container), item 5). Only the
dice log and the helper's variables were printed.

## Shattered Lands

1. `loadsave.sh fountain-user`, six clicks to start the ambush, `setitem.py 43 44`: Lex's short
   sword made a plain bone gythka.
2. `KEEP_HP=1 HEAL=1 fightout.sh 40`. Lex's first swing of each round showed the -4 (four rounds):

   ```
   Lex attacks Arena Guard with Bone Gythka (2d4): d20 = 18, needs 16+ (25%), hits AC 2, target AC 4 -> HIT
       THAC0 18, +3 STR, -1 bone, -4 piercing attack = 20
     Lex hits Arena Guard for 12: 2d4 = [1 + 4] -1 bone +8 STR 20
       Lex's gythka pierces Arena Guard: AC 5 till the fight ends (1 wound)
   ```

3. Jenna's next attacks on that guard were against **target AC 5**: the wound counted for
   everyone. The helper's table after the fight: `pc_used 1`, `pc_who 46`, `pc_wounds 1`.
4. Found: the Tab line before that swing said "Bone Gythka needs 12+" while the swing needed 16+:
   the Loader's chance to hit knew neither the -4 nor the wounds. Fixed in the same PR
   (`hitchance.predict`'s `piercing` and `wounds`, `DiceLog.pierced`).

## Wake of the Ravager

1. `ravload.sh ravager-after-ambush`, walk to the thieves (x 1839, y 1224), `ravsetitem.py 13 630`:
   Gerakis's sword made a gythka; `ravfight.py tabfight 600`.
2. Gerakis's first swing showed `-4 piercing attack = 13`, hit, and
   `Gerakis#3's gythka pierces Thief#17: AC 4 till the fight ends (1 wound)`; his next swings at
   that thief were plain (no -4) against target AC 4. A second hit on Thug#26 gave AC 6, and the
   next swing was against AC 6. Counters `pc_swings 8`, `pc_hits 2`.

**Result:** works as designed in both games. Not checked: a wound pushing an AC past 10 (the
emulated tests cover the cap).
