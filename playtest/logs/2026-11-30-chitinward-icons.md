# Test log: Codex's Chitinward icons (#491), 2026-11-30

Under test: branch codex/chitinward-icons (the Loader's copies built from it at the start). Saves: pens-after-arena,
ravager-after-ambush. Memory edits only, nothing saved.

## Shattered Lands
- setitem.py made K'ratchek's item 19 the Chitinward chest and Cermak's 18 and 17 the arms and legs
  (`worldgear.CHITINWARD`'s records). Inventory (I, then the party faces at game 15,70 and 15,110): the chest in
  K'ratchek's missile slot, the arms and legs in Cermak's. All three read as green shell plates at game size,
  with the green shine; K'ratchek's AC line -2 with the chest held (moved to the worn list).

## Wake of the Ravager
- ravsetitem.py 10 22740:2 1 22742:2 3 22744:2 (Thy'rokh's chatkcha the greater chest; Ar'Anda's items 1 and 3
  the arms and legs). The chest in Thy'rokh's missile slot and the legs in Ar'Anda's: the same pictures in the
  sequel's colours, a darker teal, the green shine showing.
- The arms (Ar'Anda's slot 10, the left hand) weren't in the grab's crop; the same picture as the legs' path.

Verdict: passed; merged (#491). The user then asked for the +2 to differ in colour from the +1: the colour note is
in the project's codex-notes (2026-11-30-chitinward-greater-colour.md). Both DOSBoxes stopped by pid.

## The greater set in amber-bronze (#496), the same day
The user chose amber-bronze for the +2 (option A). Under test: branch claude/amber-chitinward. Save
ravager-after-ambush; `ravsetitem.py 10 19907:2 3 19908:2 1 19909:2` (the greater set's own picture objects now,
`ravgear.picture_object`). The chest in Thy'rokh's missile slot, the arms and legs in Ar'Anda's missile slot and left
hand: amber-bronze shell plates at game size, a little redder than in Shattered Lands' palette, with the green
shine; clearly not the lesser set's green. Full suite and start-up tests passed; merged (#496). DOSBox stopped by pid.

Sheets of both sets made for the review: [the armour](files/2026-11-30-chitinward-armour.png), [the two sets side by side](files/2026-11-30-chitinward-sets.png).
