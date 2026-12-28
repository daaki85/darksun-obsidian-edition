# Test log: a % typed in a text field (OpenDS bug 10), 2026-12-28

Build: origin/obsidian-edition e1a444241 (3.0.1 plus merged fixes), Shattered Lands, save pens-after-arena.
Under test: the game draws a typed field's text through its own print routine (file 0x344C4) as the
format, so % followed by C, c or s reads arguments that were never passed.

## Steps and what was seen

1. Shattered Lands, before the mend: F1, the second row (`click.py 120 57`), typed `A%sB`. The box showed
   **AB** with the cursor four letters on. Then `%cX%CY`: **ABXY**. SAVE: the file holds `A%sB%cX%CY` as typed.
2. The save window opened again: the row shows the name as typed (the list draws it plainly), but the name box
   below shows **A óóKó 'BXY**: the `%s` now met a stray pointer and printed what lay there. The game went on.
3. The mend (`typed_percent`: the box refuses %), the same name typed: the box and the file hold **AsBcXCY**,
   and the reopened window shows it the same in the row and the box.
4. Wake of the Ravager with the mend (save ravager-after-ambush, Escape, Saves, SAVE, `ravclick.py 127 57`): the
   same name typed is **AsBcXCY** in the box, the file and the reopened window.
5. `hand_searched` (a script's party search reaching the item on the pointer with fewer than four members):
   run in the emulator on both games' own routine (tests/test_hand_searched.py), parties of 0-4 slots, the
   game's bytes reproducing the bug. In play only a smoke run: the save loaded and the party walked with both
   mends in place. No script of the pens was set up for it.
6. The lost-object bug (80E4Ch): not played. It needs an area with no free map record; listed in
   DEVELOPMENT-INTERNALS.md's bugs left alone.

Water: no new area reached.

Pictures: [Shattered Lands, before (left) and after the mend](img/2026-12-28-typed-percent-sl.png); [Wake of the
Ravager with the mend, typed and reopened](img/2026-12-28-typed-percent-wake.png).
