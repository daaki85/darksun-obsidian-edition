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

## Later the same day: the item on the pointer in play, a party of three

Asked before the merge: play a script that asks for an item, the item on the pointer, a party of three. On
branch claude/opends-three-bugs with 3.0.2 merged in (33dfe9604), save pens-kurzak-door, `route.py 1592 584` then
`route.py 1352 1048` (beside Mirlon, thing 317 at 1384,1048).

1. Cilla dropped for real: I, View Character (168,187), a right-click on her portrait (115,115), DROP (160,129),
   YES (160,117). Her creature record's +6, which the search tests, went -32003 to 0. (A right-click at 100,100
   instead hits the leader mark: "CILLA IS LEADER".)
2. Gerakis's sling made Mirlon's gem in memory (its item's +0 written -1081; memory edit, no save after), taken from
   the missile place (66,48) onto the pointer, Escape: the pointer's thing 523 is that item (mode 3).
3. A click on Mirlon (182,84): "Thanks for the gem." and the gem is gone, with the mend.
4. Reloaded, the game's own bytes written back over the mend in memory, steps 1-3 again: the same, "Thanks for
   the gem." and the gem taken.
5. The search's look at the pointer needs 3972h:0Ah set. Sampled every 10 ms: it stayed 0 through all of the above,
   an item held in the inventory, and every right-click pointer mode. The game sets it only in 22220h when that is
   asked for pointer 33h, and no call to 22220h was found in the program.

So this bug doesn't show in any play found: the mend is left out, and the bug goes on DEVELOPMENT-INTERNALS.md's
list of bugs left alone. Water: no new area reached.

