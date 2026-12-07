# The creation screen with nothing chosen (2026-12-06)

Daaki's ask: the creation screen starts with nothing selected (no class, discipline, sphere or kit),
and the die then rolls a whole new set (it changed only the age with no class). Both games, DOSBox,
the Loader's patched copies.

## Shattered Lands
1. CREATE CHARACTERS, right click slot 2, NEW: no class, no discipline, no kit marked; the stand-in's
   class bytes all FFh, `[4980h]` 0.
2. The die (152,96) five times: all six scores new each time, SUM changing (one total read 102 on a
   scaled shot that looked like 162), no `Fighter` hit point line in the dice log.
3. DONE with nothing chosen: nothing happens. Fighter, still no discipline: nothing. P-KINESIS: the
   character is made.
4. Portrait clicks (race and sex change): still nothing chosen. Psionicist clicked on and off: the
   discipline mask goes back to 0.
5. Cleric: no sphere marked; the die keeps the sphere at 0 (it used to come back AIR); EARTH picked,
   rolled again, kept.
6. EDIT on a made character, DONE: kept as made.
7. The kit page: no row marked until one is clicked.

## Wake of the Ravager
The same steps: the same results. The kit byte stays FFh through the rolls (DSCLOG2's NEW_SHEET made
it 0 at every stand-in copy before; now only at DONE's), and the party sheet's kit is 0 after DONE.

## Left
The dice log names a priest's sphere from the class table before one is chosen ("Cleric (air)");
`dicelog.creation_hp_lines` drops the sphere while the mask is 0 (not seen in play yet).
