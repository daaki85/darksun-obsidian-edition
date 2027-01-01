# Development: Wake of the Ravager's look, items and clocks

Back to [Development](DEVELOPMENT.md).

## Contents

- [Shattered Lands' screens and icons in Wake](#shattered-lands-screens-and-icons-in-wake)
- [Wake's figures and furniture redrawn](#wakes-figures-and-furniture-redrawn)
- [Wake's lost items and the names of its keys](#wakes-lost-items-and-the-names-of-its-keys)
- [Wake's deadlines on the game's clock](#wakes-deadlines-on-the-games-clock)

## Shattered Lands' screens and icons in Wake

`ravui.py` and `ravportraits.py`, Wake of the Ravager
([for players](RAVAGER.md#shattered-lands-look-in-the-sequel)). The Loader reads the player's Shattered Lands
`RESOURCE.GFF` and puts the matching artwork in Wake's `RESOURC2.GFF`. It makes the smaller portraits from Wake's own faces.

- **Pictures.** `PICTURES` pairs 45 BMPs by number. The drawings, sizes and frame counts agree.
  Leave out 11000 and 20029 because one side is cut away, and 13005 because Wake has an extra frame.
  Wake uses different drawings for 20125 to 20134 and larger frames or figures for 12000 and 20000 to 20013.
- **Icons.** `ICONS` maps 221 Wake numbers to drawings matched by size, frame count and colour in advance. Of these, 130 change number.
  Wake keeps MORE and the scroll buttons (12100 to 12102). The dimmed buttons left a lavender shadow on Wake's talk box.
- **Colour.** Match PAL 1000 by least squared RGB distance among colours every region keeps, since the map supplies
  the palette. Exclude zero (clear), 1 to 31 (cycling) and 240 to 248 (system colours). Dither panel 13004 to keep
  its shading when sixteen greys become seven.
- **Order.** Each maker in `ravager.resources_fixed` reads the previous one's result. `ravui.made` skips missing
  pairs and anything already different from stock, preserving the mod's icons. Save buttons, menu labels and the pick
  pointer then use the artwork actually on screen. Without Shattered Lands or usable palettes there are no imports.
- **Talk.** Fit a painted 32-pixel square or a reduced original inside each face's own border (48 by 46 overall).
  Cut WIND 12500 from 72 to 58 pixels high and move EBOX 12400 to x = 58. The program draws the frame at (8, 6).
  If the window, empty frame or any face fails its checks, `prepare` skips `small_portraits` for both scripts and
  program so large faces cannot spill out of a small window.
- **Shop.** Move SELL and MORE to x = 255 only if both are in their expected places. The shop window can stay as
  it is independently of the talk window.
- **Options.** Clearing `sl_interface` (on by default) omits the imports and the Shattered Lands emblem next start.
  The small portraits, shop layout and figure redraws have separate controls. See `tests/test_ravui.py` and
  `tests/test_ravportraits.py`.

## Wake's figures and furniture redrawn

## Wake's lost items and the names of its keys

## Wake's deadlines on the game's clock
