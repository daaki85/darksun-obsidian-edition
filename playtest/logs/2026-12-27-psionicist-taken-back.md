# A psionicist taken back on the creation screen (2026-12-27)

Daaki's video (3.0.0 on Recompiled 0.3.0): a halfling fighter, the psionicist clicked on and off: all three
disciplines greyed out, none marked, DONE out of use.

| Step | Unmodded SL (DOSBox) | Before | With the fix |
|---|---|---|---|
| Human or dwarf, psionicist on and off (`[4980h]`) | P-KINESIS marked, the others grey (80h); a click on P-KINESIS frees them | None marked, all grey (0); clicks do nothing | None marked, all free (0); a click marks one |
| Dwarf fighter/psionicist, psionicist off | The same | The same | The same |
| Dwarf cleric/psionicist, psionicist off | All three kept (E0h) | All three kept (E0h) | None (0), all free; P-METAB picked (40h) |
| Psionicist on again, first class off | | | All three marked (E0h), right |

Way out before the fix: a new race or sex, or the class that is left clicked off and on.

Shattered Lands in DOSBox (all of it) and on Recompiled's wide board, Wake of the Ravager on Recompiled's wide
board (the dwarf's cases). Recompiled's tests: `sl-mod-board-psionicist-back`, `wotr-mod-board-psionicist-back`.

For the next one: the cleric's row takes a click at (250,12), not (250,15), which falls between two rows; the
unmodded game needs two clicks on an empty place (160,12) before the menu takes one.
