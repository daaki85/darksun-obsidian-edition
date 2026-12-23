# 2026-12-23: Test from here starts on the first step

Under test: `areatest.py` on `claude/editor-trigger-and-test`, started with `dsloader play --area-test PLAN`. A stand-in for
GOG's DOSBox.exe ran Linux's. Plans: a copy of the forest on 53 (Wake), a copy of area 2 on 17 (Shattered Lands).

- **Before, Wake of the Ravager, save `ravager-fayina`**: Right and Down moved the party to the test's square. Up and Left
  did nothing, with the eight boxes in place.
- **Why**: the program runs a box's script only if the mover's kind is at most the box's byte +0Ah (file C0C3h-C24Eh; the
  kinds at 27290h: 0 the leader, 1 another member, 2 anyone else). The boxes stood round member 0. Member 2 leads in
  that save (the word at the load segment + 3C13h, +369h), so some of the leader's steps met no box.
- **After, the same save**: the boxes stand round the leader and follow it. Up, Left, Down and Right each moved the party
  to 32, 40 on the first step, with a load in the game before each.
- **After, Shattered Lands, save `pens-after-arena`**: key 3 gave the lead to member 2 and the boxes followed. One step Up
  started the move to area 17.
- `startat.py` had the same fault and has the same fix: `--rav 0x3C 39 24` from `ravager-fayina` arrived.
- No save was made. Water: none seen.
