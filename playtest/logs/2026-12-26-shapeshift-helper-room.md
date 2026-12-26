# 2026-12-26: room for Shapeshift in both helpers

Under test: branch `claude/shapeshift-helper-room` (DSCLOG e154cf3a, DSCLOG2 271894a9) against `obsidian-edition` a468b74b
(DSCLOG e3e96303, DSCLOG2 184a9cd1). `KIT_FORBIDS_ONE` of both helpers, DSCLOG's `NS_SETUP` and DSCLOG2's `SCROLL_LEARN`
run from the tails.

| | Segment past its margin | Upper memory left (`UMB_KEPT`) |
|---|---|---|
| DSCLOG before | 0 bytes | 414 paragraphs, 382 past the test's 32 |
| DSCLOG now | 1,040 bytes | 412 paragraphs, 380 past the test's 32 (6,080 bytes) |
| DSCLOG2 before | 112 bytes | 307 paragraphs |
| DSCLOG2 now | 912 bytes | 303 paragraphs (4,848 bytes) |

**Old against new** ([the script](files/2026-12-26-shapeshift-room-equiv.py), an emulated CPU on random game memory: the same
registers, flags, game memory and helper variables):

- `KIT_FORBIDS_ONE`: 1,500 cases in each helper, forbidden and allowed, a specialized kind and none.
- `NS_SETUP`: 300 cases, the new spells on and off, with and without room for the records and the objects' copy.
- `SCROLL_LEARN`: 240 cases, known and unknown spells, a full level, wizards and others.

**Tests**: the 163 files that touch the helpers, with both games' files: 3,735 passed; the 48 that failed are the area
editor's in `test_areas.py`, all "No module named 'tkinter'" (the container has none). The other 342 files: 2,369 passed, 240
skipped, and 90 failures and errors with that same reason.

The start-up tests on the real game files (`test_start_files.py`): 7 passed.

**Shattered Lands in DOSBox** (`buildcheck.py`: every vector at its handler; `label_put` DIFFERS as always, live data):

- `pens-after-arena`, the inventory: Gerakis a Brute (kit byte 67 written in memory) can't take a dagger (type 17), CANNOT
  USE THIS ITEM; with no kit (64) it goes in the right hand.
- `fountain-user`, the ambush: Ester an air priest 12 in memory. Her 6th page has HEAL, HARM, BLADE BARRIER, WHIRLWIND and RESTORE
  YOUTH; Whirlwind on the Templar: "2d8", saves, "swept off its feet: loses its next turn". All 16 records, the four effects'
  names and icons and Reflected Image's read right in memory.
  ![](img/2026-12-26-shapeshift-room-sl-whirlwind.png)

**Wake of the Ravager in DOSBox** (`ravload.sh ravager-roost`, `ravdice.py`; `ravtail.py`: every table as built):

- Ar'Anda a Spellarcher (`ravkits.py set 0 0x81 4 9 11`): her Leather Armor, taken off, is refused, CANNOT USE THIS ITEM; with
  kit byte 0 it goes back on.
  ![](img/2026-12-26-shapeshift-room-wake-kit.png)
- Her left-hand item made a spellbook of Grease: "d100 = 46, needs 85 or less (INT 18) -> learnt", YOU LEARN THE SPELL, the book
  used up. A failed try and a full level were not played (the comparison above covers them).

**Dark Sun Recompiled** (branch `claude/shapeshift-helper-room` there, whose `helper_symbols.py` finds where SEG_NEAR comes
back): both games built with these helpers, and `converge_mod.sh` clean in its first round (six runs of Shattered Lands, four of
Wake). A trial: the entry lists are not kept, since Shapeshift changes the helpers again.

Memory edits only; nothing saved.

Learned: DSCLOG writes the new spells' records and effects the first time something asks for them (a spell list, a fight),
not at a load: until then `ns_state` is FFh and spells 196-211's records in memory are zeros or the game's old data. Look
at them only after the fight or the USE screen has opened.
