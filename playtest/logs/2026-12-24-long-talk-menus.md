# 2026-12-24: talk menus of 14 lines or more

Under test: branch `claude/long-talk-menus`, the patch `menu_places` in both games. The fault is ElWardoLoco's find
(Preserver Engine): the menu command keeps the lines' places in a table of 12 words, and the 14th line's place goes over the
return place of a running script. Nothing saved: the items were given in memory.

**Shattered Lands** (DOSBox 0.74, save `pens-after-scar`, `startat.py 7 55 30`, talked to Alagorn). 21 of the magic weapons
he knows were put in the packs, so his menu has 22 lines with "Nothing".

- Without the patch: his list never came up. The game said BAD GPL EXIT, and said it again each time the message closed
  (132 times in the log before the copy was taken).
- With it: the list came up, all 21 stories were heard one after another, and the talk went back to "What kind of magic item...".
- With 13 weapons (14 lines) and no patch, the talk played to its end: only the outermost script's place was written over, and
  that script had nothing left to say.

[Without and with the patch](img/2026-12-24-long-talk-menus/alagorn.png).

**Wake of the Ravager** (DOSBox 0.74, `ravager-roost`). No talk of the game was found that shows 14 lines at once, so Reyhan's was replaced
with a test talk (`ravprobe.py`): a line, a menu of 20 lines, a second line and a second menu.

- Without the patch (`RAV_SKIP=menu_places`): the talk closed after the first menu. The second line and menu never came.
- With it: both came.

[Without the patch above, with it below](img/2026-12-24-long-talk-menus/wake.png).

**Learned.** A probe talk needs a portrait and a line before its menu (`54 ..`, `4F ..`), or the menu's picture stays on the
screen after a pick and the game looks stopped. Two Otyughs may come while waiting for Alagorn in area 7: load again.

**Water.** None looked for.
