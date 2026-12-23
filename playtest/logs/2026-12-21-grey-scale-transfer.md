# 2026-12-21: Grey's Scale carried into Wake of the Ravager (#1254)

**Under test**: branch `claude/grey-scale-transfer`. The Loader's transfer makes the SL objects' Grey's Scale +2
before pairing (so the arms always take the Loader's own type, `ravager.GREY_ARMS_OWN`, AC 1) and an old save's
pieces with no plus cross +2 (`ravtransfer.item`). Control: `origin/obsidian-edition` (99dee954 and on) in a
`git worktree`.

**The saves**: `pens-after-arena`'s SAVE01.SAV with Gerakis's worn arm and leg items (25, 24) made SEGOBJEX's 2518
and 2531 (the list links and slot kept), plus 0 (an old save, "old") and plus 2 (a save opened since 2.22.0, "new").

## Shattered Lands (DOSBox 0.74, `loadsave.sh` of the old save)

`carried.py Gerakis` a few seconds after the load: both pieces "Metal Grey's Scale +2", plus 2 (mend_items); AC 2.
Inventory (`xdotool key --window W i`: an `xdotool windowactivate ... key i` did nothing), right-click (66,70) and
(173,128): "Metal Grey's Scale+2, AC BONUS:3" each.

## The transfers (no play)

`python -m dsloader.ravtransfer SAVE RAVCOPY /tmp/playtest/inst DOSCOPY 0`, four runs:

| Case | Code | Arms (obj, type, plus) | Legs |
| --- | --- | --- | --- |
| A: new save, no Loader SEGOBJEX copy in DOSCOPY | control | 819, 2, +2 | 824, 63, +2 |
| B: old save, the Loader's SEGOBJEX copy in DOSCOPY | control | 22518, 153, +0 | 22531, 63, +0 |
| A | fixed | 22518, 153, +2 | 22531, 63, +2 |
| B | fixed | 22518, 153, +2 | 22531, 63, +2 |

## Wake of the Ravager (`RAV_LOADER=1 RAV_MENU=1 ravstart.sh COPY`, DOSCOPY's RAVITEMS.GFF in dos/)

CREATE CHARACTERS, slot (70,56) right, ADD, Gerakis (the list's fourth row, y 78), ADD (252,47); then the
inventory (75,171), the arm piece (65,69 right), the leg piece (172,125 right). `ravdice.py` attached for the names.

- Control A: AC 1; the arm piece "Metal Chain Armor, AC BONUS:4" (the bug).
- Control B: AC 6; "Metal Grey's Scale, AC BONUS:1" (no plus: the bug).
- Fixed A and B: AC 2 (as in Shattered Lands); both pieces "Metal Grey's Scale+2, AC BONUS:3".

**Clicking the title menu**: the first `ravclick.py` on a fresh `ravstart.sh` menu started a new game (the dragon
picture with its progress bar) instead of CREATE CHARACTERS: the pointer isn't captured yet. `xdotool mousemove 510
405 click 1` first (the window at 192,184), then `ravclick.py 160 92` opens CREATE CHARACTERS.

Pictures: project files `grey-scale-transfer/`. Water: no new area.
