# 2026-12-27: every picture of the manual beside the games as they are

**Asked for:** before 3.0.1, open every picture that the manual's 18 pages show, compare it with the newest build, and take the ones that are out of date again, in
widescreen. Builds: the mod at 7b7cba775 (claude/first-evening, with claude/second-patch b6ccbb738), Dark Sun Recompiled claude/second-patch 2da4f73, both
games. No game saved.

**The 903 pictures.** 830 are small ones, made by the Loader's own code from the games' files: 324 item icons, 23 outfits and 483 creatures. Made
again, every one was the same. The other 73 are screens and films.

**Out of date and taken again (12):** `wide-inventory-sl`, `wide-inventory-ravager` and `wide-inventory-thief` (the sheets' columns moved, and the gythka's
parchment has a new line), `wide-creation-sl` (the Battle Mage's longer words), `wide-creation-panels` (the small figure is each member's own), `creation-weapons`,
`weapon-picker-options` and `weapon-of-choice` (the picks left are a button beside EXIT), `xp-next` (MOVE and THAC0 in the panel), `game-journal-talks` ("beg on
the streets"), `show-usable` (more names), `celgor-shop` (the large picture of Gerakis's great axe). How: [the retakes'
recipes](../RESEARCH-PICTURES.md#retakes-of-2026-12-27).

**Out of date in a small thing, left for the next release (2):** `journal-tour.gif` and `world-map-tour.gif` show the pages with a plain white arrow; the pointer
there is the game's own stone one now.

**Right:** 43 compared on the newest build, side by side, or dot for dot where the Loader draws them itself (the Keys page, the calendars, Wake's world map, the
half-elves). 16 more were looked at one by one, and what they show is still so: `semyon-escape`, `draj-market`, `lantern-continual-light`, `floating-charges`,
`fogbolt`, `picture-modes`, `shapeshift`, `recompiled-wide-view`, `skimmer-ride`, `wide-zoom`, `steady-pace`, `magic-glint`, `backstab-see-through`, `whirlwind`,
`moving-figures-beasts`, `moving-figures-monsters`. None of the 73 shows the map moving by itself, which it no longer does in the wide view.

**What the comparing found:**

- `celgor-own-figure` was right and the game wrong: [Celgor stood as the stock old man](2026-12-27-celgor-figure-recompiled.md) on Dark Sun Recompiled. Mended.
- The wide item parchment writes the Cloak of Protection +1 in dark blue (32,32,56), where every other item has brown, and cuts its picture at the right: the
  cloak's picture is wider than `ITEM_PIC`, so its brown lies outside the square `box_paper()` leaves out (runtime/wide_screens.c), and the letters' brown counts
  as paper. Open.
- A click far off on the ground just as a talk opens (`fountain-user`, 8 seconds after the load, at (1870,160), the pointer then left alone) sent the view to the
  map's corner in 2 of 5 tries. With the thread on the still map.
- Wake's ready-made party has the hidden numbers 8016h to 8019h, which Zontorra, Meggyn and Clk'whrr share, and the game writes a dropped member into the ADD
  list's place with their number: Gerakis dropped, Zontorra was gone from the list. The original game does it too. Shattered Lands' party (82FDh to 8300h) shares
  its numbers with nobody. Open; a mend would give Wake's four those numbers.
- Not a fault: the foe under the pointer blinks black in a fight at 4:3, in DOSBox too (58 of 120 pictures).
- A test copy of one game needs the other's files beside it, or the Loader draws stand-ins for six kinds of item.

## The page on the wide map, played (evening, Recompiled 4134a0d, both games at 3x)

- **The map stays**: Tab to a foe out of the game's small view, a far shot and a foe's turn leave the picture where it is, and **H** brings it back to the
  leader. Seen in `fountain-user`'s fight and in Wake's first fight.
- **The chance to hit** floats only over a foe within the game's small view: the Templar 5 squares off, not the guards 15 off; in Wake the Draxan in the
  street, not those in the house. Tab to the far one moves the small view there, and then it shows over them. The page tells it so now. Letting it show over
  every foe in the picture would be better: open.
- **Enter attacks as the pointer would**: with Walk the member walks up and strikes, with Attack a bow or sling that can shoot is shot (Lex's bow, Ar'Anda's
  sling; Ester and Ar'Anda with Walk used their swords). The top line of the combat log shows the first melee weapon's number in both cases
  (`hitchance.brief`): with Attack up it said "Backstab: 2+ 95%" before a sling's shot at 4+ (85%). The guide's page tells it so; a mend would pick the
  weapon as `hover.py` does. Open.
- **Fault found, with the thread on the still map**: with the party near the map's edge, H (or a load, or coming into an area) puts the picture's camera
  beyond the last place the picture goes to, and scrolling back from the window's edge did nothing. `fountain-user`, talk closed, H, pointer to (960,1).
