# Kalzith gone as an old game saved in the slave pens loads (2026-12-20)

**Under test:** DSCLOG's THING_OFF (the header's +196, THING_GONE: a thing the Loader names, taken off the map
from the main loop by the game's own routine, 1DF3h:0909h, the one GPL 5Eh to region 255 calls) and
`celgor.Show.gone_on_load`, branch `claude/kalzith-gone-on-load`. Found from Recompiled PR 293's pictures: its Look
box on the pens' defiler read "Kalzith, level 5".

**Why he was there:** `pens-after-arena` (2026-11-01) was saved inside the pens with number 138 at 0 (a game from
before the arena's opening show was the Loader's). The pens' master script (MAS 41, `celgor.pens_part`) takes him
off the map only as the party comes in; a load runs no master script, so he stood in his pen until the party next
entered the pens.

## Steps

1. Before (origin/obsidian-edition 9fffb0aa): `loadsave.sh pens-after-arena`; `gameflags.py n138` 0; `whereis.py`
   `thing 220 creature 33 Kalzith 1576 888`. `viewto.py 1576 888`: he stands by the straw in his pen
   (before-pen.png). The eye on him (`pointer.py look`, `click.py 158 88`) drew his outline and the no-entry
   pointer: too far for a look from the party's place; the picture of him standing was enough.
2. After (the branch, DSCLOG.EXE rebuilt with nasm): the same load. A few seconds on, n138 7 (`celgor.OLD_GONE`)
   and `whereis.py` lists no Kalzith; the same view shows the straw alone (after-pen.png). `buildcheck.py`: only
   the lone `label_put` DIFFERS already in HISTORY.
3. The game went on: `follow.py 29` took the party after Kurzak to (1592, 520). `qsave.py 1 KGONE`, that save
   loaded as a set (SAVQ01.SAV as SAVE01.SAV with the folder's CHARSAVE and DARKSAVE): n138 7, no Kalzith.

## Learnt

- `walkto.py 1600 900` from `pens-after-arena`'s start did nothing (clicks at 156,128, the leader stayed at
  1672,344), with the combat log panel shown (a click on its date asked for the calendar: "The calendar needs Tk")
  and hidden alike; `follow.py 29` moves the party from there.
- `click.py` takes the game's 320x200 coordinates: a figure seen at y 105 of the 320x240 grab is at y 88.
- The whole suite in this container: `test_areas`' editor cases fail with no tkinter in /usr/local's Python 3.13
  (python3-tk is the system Python's); they pass where tkinter is (CI).
