# 27 December 2026 · Celgor on a character sheet of his own

**Under test**: branch `claude/celgor-own-sheet`. Times are UTC. Nothing was saved after a memory edit.

- 03:33 Before the fix, DOSBox, `selling-junk-celgor` (Celgor won the show): the Trustee, Gilal, Mirlon, Dinos and Scar's three
  henchmen are on Celgor's sheet, number 12: defiler 10 and fighter 7, 16/45 hit points, 3/2 attacks, 2,000 XP each. The save
  itself has that sheet as a 5th-level defiler's: so were they in every game with a defiler in the pens.
- 03:44 With the fix, the same save: Celgor on sheet 9 (10/7, 45/45), the seven on sheet 12: gladiator 3, 16/16.
- 03:45 `warren-gate`: five Tari on sheet 9 (HD 3), six Low Warren Thugs on sheet 14 (2nd level). The same save without the
  fix: all eleven on sheet 14, the thugs 3rd level with the Tari's AC 6 and bite.
- 03:50 Dark Sun Recompiled, 1920x1080, a new game, the Rampager held at 1 hit point in memory: Celgor won, spoke at the
  gate, 138 at 5. `startat.py 0x29 113 48`: Celgor on his own sheet from the start, Look box level 10, 45/45, AC 1; Gilal's level 3,
  16/16, 1 attack. Eight sheets of the twelve in use. No "no function" in `dsun.log`.
- No water, jug or waterskin met.

**Learned**: the sheet's own word (+10h) decides who shares a sheet; see [`ownsheet.py`](../../obsidian-edition/dsloader/ownsheet.py).
For a Look box in the wide window, `startat.py` two squares from the person: farther off it says NO LINE OF SIGHT. The look
pointer up first, since the Trustee walks his rounds.
