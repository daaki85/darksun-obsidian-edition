# The manual review's game faults, 2027-01-02

**Under test**: branch `claude/review-game-faults` (issue #2099, findings 23, 30, 40, 69 to 71), DSCLOG `9913bff8`, DSCLOG2 `54fd1427`. DOSBox, both games as the
Loader starts them, the dice log on. Memory edits for the test only, nothing saved.

## Wake of the Ravager

1. **Turn Undead's description** (`ravager-after-ambush`, U, Terrannus, a right click on the icon at 157,146): TURN UNDEAD, with its icon. With the program's old
   bytes put back in memory (`05 49 01` for `05 01 80` before `2D E4 0B`) the same click showed SUNSTRIKE, the fault. A spell's icon beside it still shows its own.
2. **A Scholar's Acid Arrow** (the ambush; Ar'Anda a 12th-level Scholar): "THAC0 10 (a fighter's at the caster's level, 1 worse for a Scholar)", 21 − 12 + 1. It was 9.
3. **Cloudkill** (the same fight): three Draxans made 5th level with saves of 1 died at once with no save rolled; one of 10th level with the same saves took the whole
   1d10 each time, as Terrannus and Thy'rokh did.
4. **Blade Barrier** (Terrannus a 12th-level air cleric; a wall, two clicks): Draxan#21 and Thy'rokh failed and took all of it (45, 38). With a save of 1 Thy'rokh
   saved twice and took half, 19 of 39 both times.
5. **The kit list** (CREATE CHARACTERS, a human fighter, KITS): nothing marked at first; NO KIT marked with the three kits still in black; one click on SENTINEL took
   it (kit byte 2) and greyed the rest; a click on RAVAGER did nothing; SENTINEL again cleared it.
6. **A thief's tenth hit die**: Terrannus a dwarf fighter 8 and thief 9, CON 18, 319,000 XP; the ambush's XP made the fighter 9 and the thief 11. The total was 64, the
   most 70 = (64 + 4 x 19 dice) / 2: nine fighter dice and ten thief dice. With nine, as before, it is 68.

## Shattered Lands

7. **The kit list** (`start.sh`, CREATE CHARACTERS, a human fighter): the same five clicks with the same result as in Wake.
8. **A thri-kreen's first weapon**: a thri-kreen fighter, the pick chosen in the weapon window. The sheet's weapon spec is the pick's, but the character has a chatkcha in the
   missile slot and nothing else. The original gives every new thri-kreen the chatkcha alone (DSUN 67213h); the mod's choice swaps only the long sword (`weaponchoice.finish_new`).
9. **A thief's tenth hit die** (`loadsave.sh fountain-user`): Jenna made a dwarf fighter 8 and thief 9, CON 20, 319,000 XP, in memory (never saved). The ambush's XP made the
   fighter 9 and the thief 11. The total was 25, the most 60 = (25 + 5 x 19 dice) / 2; with nine thief dice it would be 57.
10. **After Daaki's card on a thri-kreen's first weapon** (the weapon chosen, beside the chatkcha): a thri-kreen fighter with the pick chosen has it in the right hand and the
    chatkcha in the missile slot; one with the bow chosen has the bow in the missile slot, 20 arrows, and the chatkcha in the backpack. The dice log tells both. (On a fresh
    start the mouse is DOSBox's only after a click with the X pointer over its window: `xdotool mousemove` there, then click.)
