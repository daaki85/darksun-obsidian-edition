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
