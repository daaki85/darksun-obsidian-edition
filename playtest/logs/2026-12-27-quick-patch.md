# The quick patch, played (3.0.1 and 0.3.1)

2026-12-27, Dark Sun Recompiled 239aa70 (4:3 window) with the mod at 148463c5, helpers DSCLOG 1f1b02bb and DSCLOG2 a6b35e70. No "no function" line in any log.

| | Shattered Lands | Wake of the Ravager |
|---|---|---|
| A save loaded, the party walked | `pens-after-arena` | `ravager-after-ambush` |
| F9 while walking | 1 window, clean | 2 windows, clean; a quick save loaded from it |
| A fight | `fountain-user`'s ambush, won in 9 rounds, 6 kills, 239 damage dealt | The opening ambush with one new Fighter, to the party's defeat |
| RESTART (fourth member leading, gathered), a party of one, START GAME | The show fight, the Announcer, the autosave | A new Fighter made (psionic power, weapon, kit pages), the opening and its talk |

Dark Sun Recompiled 0.3.0 with this mod: both games built from its own tree and converged clean in round 1.

**Found:** after RESTART from a game the creation screen opens with psionic disciplines already marked
(Shattered Lands P-KINESIS, `[4980h]` 80h; Wake all three, `[42C0h]`), left from the last party. A fresh start of the program opens it with none.
A click on a discipline puts it right.

**Learned**

- `ravclick_recomp.py` loses the pointer in the lower right of Wake's creation screen (DONE): use `xdotool mousemove 258 216` and a held click.
- `ravfight.py` reads `$WORK/rav.pid`: on Recompiled copy `dsun.pid` over it first.
- `walktime.py` takes `PT_TARGET=recomp`. The pace reads low while a build runs beside it.

## The joined release, played the same day

3.0.1 was widened to hold everything meant for the patch after it. Mod 9c83a27c (DSCLOG 707391db, DSCLOG2 cfcd3c47) on Dark Sun Recompiled 1161147, 4:3 window; both games' lists clean in round 1; no "no function" line.

- *Shattered Lands*: `fountain-user`'s ambush won (3 rounds, 6 kills, foes at 1 HP), the autosave, F5, F9's window; RESTART, the creation screen with no discipline marked; a Gladiator with three Psychokinesis powers and the club made; START GAME: the show fight, with the wall, the crowd, the bones and the figures all drawn.
- *Wake of the Ravager*: `ravager-after-ambush` loaded, walked, F5 and F9's window; RESTART, the creation screen with no discipline marked; one click marks one and the others go grey, DONE opens the power picks.

**Learned**

- `click.py` reads *Shattered Lands*' pointer: on Wake its clicks land elsewhere and walk the party. Use `ravclick_recomp.py`.
- In Wake F5 and F9 do nothing until `ravdice.py` runs (`cp $WORK/dsun.pid $WORK/rav.pid` first).
