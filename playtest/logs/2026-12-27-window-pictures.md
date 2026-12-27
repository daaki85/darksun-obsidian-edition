# Wrong pictures and scraps round the creation windows in mid-game, 2026-12-27

Dark Sun Recompiled in the wide view at 1920x1080, branch `claude/window-pictures` of both repositories, on `claude/second-patch`. The finds are those of
the playtest of character creation.

## Played

| Test | Before | After |
|---|---|---|
| Shattered Lands, the pens, inventory, DROP the third member, NEW, a druid, EXIT | every small portrait bare | each its own member's |
| the same place, ADD, with the Loader held still for the click so that it answers late | the new one looks like the member dropped | bare until the inventory is opened again; the others keep theirs |
| Wake (`ravager-roost`) and Shattered Lands (the arena's gate), NEW, a preserver, spell after spell | the scroll's middle missing, then a bright square of the small map round it (Wake) | the scroll whole over the dimmed map, both games |
| Shattered Lands, a gladiator's first of two weapon picks | "XIT" | "EXIT" |
| Wake, the ending playtest's save after the last fight in the Cosmos (area 44h) | pieces of the weapon window on the floor | the floor whole |
| Shattered Lands, the gate, a Mind Warrior with a dagger, three times | the magenta blocks did not come | nothing changed |

## Learned

- Shattered Lands draws the inventory's column of small figures **once**, as ADD's list or the creation screen closes. Whatever `SMALL_PICS` says at that
  moment stands until the inventory is opened again. To see it on a fast computer, stop the dice log's process (`kill -STOP`) over the click, and let it go on.
- A dropped member's creature record stays behind; the number in the sheet at +10h is 0 for an empty place.
- The first picture with a pick window drawn can come before the window is in the game's list, and the creation board stays in the list after the map is
  drawn over it. `DS_WIDE_DUMP=file` writes the picture, what the program takes for the map behind it, and the mask.
- The look box writes a tall thing's name across its dividing line in the original's own window too: left as it is.
- **A picture's number has to be free in every file of the game**: a map picture is looked for in RESOURCE.GFF before OBJEX.GFF, so what the Loader adds to the
  one hides the other's. `test_no_map_picture_taken` (`tests/test_ravweaponpicks.py`) holds them apart.
- After a change to what the Loader writes into a copy, delete `dos/DSUNLOG2.EXE`: `ravload_recomp.sh` keeps copies that are there.
- **Wake's ending film** (Recompiled, the endings playtest's save before the four artifacts): the trace said the map's second page (4000h) was on show as the
  film began, the case that was black, and the film showed. Laying the artifacts down: the inventory open, a click on the item, I to close it, a click on the
  statue. The member has to stand near that side: from the west the two eastern statues refuse. The ruby goes north-west, the lyre south-west; the cup and the
  hammer were both taken at the eastern pair's upper half. Keep the pointer below the top fifth of the screen, or the view scrolls away. A click beside a
  statue drops the item on the floor; the eye takes it up again. The film begins once the eye is put away with a right click.
