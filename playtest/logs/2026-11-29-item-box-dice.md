# The item box's damage dice running into INFO (2026-11-29)

**Under test:** Daaki's find: Wake of the Ravager's item box for a Bone +1 Gythka showed `2D4+1/1D10+1` on the
row the box's INFO button shares, its last characters under the button. The fix (branch
`claude/item-box-dice-fit`): DSCLOG2's `BOX_PICS` (the sequel's box draws tall weapon pictures 16 at most, as
Shattered Lands' does) and, in both games, `SIZE_PRE` making the box's line before the draw and `BOX_FIT`
shortening a line that would reach INFO.

**Build:** DSCLOG.EXE and DSCLOG2.EXE rebuilt from the branch; `buildcheck.py` OK in Shattered Lands; in the
sequel the DOSBox started after the rebuild (`ps -o lstart=` against the EXE's time) and the Loader's
OBJEX2.GFF held the 39 copies (BMP 4100-4138).

## Measuring the box (Shattered Lands, `pens-after-arena`)

- The box's window: text x 13, rows from 28 (a picture of 16 or less, framed) or the picture's height + 12, 7
  apart (DSUN.EXE 8BBE4h; the sequel's 99F3Ah is the same code). INFO's button: x 73 to 95, y 51 to 58 in the
  window (a Bone Long Sword's box at screen 75,61: the button's border at 148,112).
- The font is 6 pixels a character, letters y to y+4 (y+5 below the line). So the fourth row (y 49) meets the
  button, and only ten characters fit before it (13 + 60 - 2 = 71, the button at 73).
- In Shattered Lands every weapon picture is already 16 at most in the box (BOX_PICS), so the dice line is on
  the third row unless the name takes three: Kreenfang (`2 Handed Bone` / `+1 Kreenfang`) shows
  `2D4+1/1D10+1` on the third row, clear of INFO.

## The sequel before (`ravager-roost`)

- Gerakis's item 13 made object 630, the Bone Gythka, plus 1 (`ravsetitem.py 13 630:1`). Right-click on his
  right hand (game 66,92): the gythka's picture 23 by 23 drawn bare, the text from 35: `2 Handed Bone`,
  `+1 Gythka`, and `2D4+1/1D10+1` on y 49, its `+1` under INFO: Daaki's picture exactly.
- The sequel's item pictures are mostly PLNR (`\xFFPLNR` after the width and height): `icons.decode` reads them
  as empty rows, so the first build's copies were blank (the box showed an empty frame). `doccreatures.rav_frame`
  reads every form; the copies are made from it.

## After

![The sequel's box before, after, and with a tall picture left in place](img/2026-11-29-sequel-item-box.png)

- The sequel: the gythka 16 by 16 in the frame, the text from 28, `2D4+1/1D10+1` on the third row, clear of
  INFO, as Shattered Lands' box.
- The guard, both games: the item's own picture (+0Ch) set in memory to a tall picture not in the lists (the
  sequel's 2194, 26 high; Shattered Lands' 260, 24 high), so the line falls on INFO's row again: it reads
  `2D4/1D10+1`, ending a pixel before the button (that first build's short form; the coordinator's review: it
  reads as if the small dice had no +1, so the merged build cuts the line to `2D4+1`, the game's own line, the
  same code's other branch, which this test's `1D6+12` case had shown).

![Shattered Lands' box: Kreenfang as before; with a tall picture, the short line](img/2026-11-29-sl-item-box.png)

## Every carried item's picture (Daaki's ask)

Daaki: make sure every icon is small enough for the box's three rows. The lists had only weapons. A scan of the
Loader's copies for every item of a type not scenery (Shattered Lands' types with 20h in +08h, read from the
running game's table: 23, 51, 53, 61, 67, 91, 92, 95, 100, 103, 108, 114; the sequel's +4) found ten more pictures
taller than 16 in Shattered Lands and 24 in the sequel (the four quarterstaffs' 18 among them, missed by the
weapon scan). Both added; tests now check every carried item (`test_every_tall_weapon_icon_in_box_tall`, the
sequel's `test_every_tall_item_icon_in_box_tall`, with the game files).

![A Genie Bottle in Shattered Lands, a Quarterstaff in the sequel, both 18 high, both framed](img/2026-11-29-every-item-small.png)

- Shattered Lands (`pens-after-arena`, `giveobj.py 0 31`, the Genie Bottle, picture 2139, 18 high): framed, the
  name from row 28.
- The sequel (`ravager-roost`, `ravsetitem.py 13 632`, a Quarterstaff +1, picture 2315, 18 high): framed, the
  three rows from 28, INFO clear.

## Water

No new area visited.
