# The ADD list's card of the chosen character

Under test: branch `claude/add-list-card`, both games in DOSBox, the ADD window from the creation menu's VIEW CHARACTER (a
right-click on a free place, ADD).

- **Shattered Lands**, a roster of 15 (the game's five, three named Aric, a name of 15 wide letters, characters of one to three
  classes, a Preserver 12, figures past a hundred HP and PSI). The card opens on the first name and changes with each row
  chosen. Both arrows scroll, at the ends too. ADD put the third Aric in the party, and VIEW CHARACTER gave the card's
  figures (Fighter and Preserver 2, 20/20, 39/39, STR 21). DELETE: NO keeps the list, YES draws it again with the card on
  the first name. EXIT closes.
- **Wake of the Ravager**, its own four characters: the same. ADD put Borzak in with the card's 112/112 and 30/30. A click on
  an empty row keeps the choice. Arrows with nothing to scroll do nothing. DELETE then NO, and EXIT.
- **Found and mended on the way**: a long name ran over the row's end and left a mark on the stone once another was chosen (cut
  to the row now); five lines of a thri-kreen with three classes touched the panel's edge (7 pixels a line); "PSI131/131"
  had no gap (nearer the panel's edges now).
- The sequel's first click after its start only takes the mouse. Put DOSBox's window at 0,0 and click once first.
- Not played: the ADD window from VIEW CHARACTER with a game going (the same window and code).
- Water: none, no area visited.

## The parchment behind the painting

Branch `claude/add-list-paper`. The painting now stands on the inventory's parchment.

- **Both games in DOSBox**, a test roster of every race and sex with a class build each: the torn edges whole, nothing left of the
  character shown before, the text beside it as it was.
- **Both games in Dark Sun Recompiled, wide view**: the same (no missing function; the helper isn't changed).
- **Found and mended**: the sequel's own thri-kreen covered the torn edges with a box of cream. Twelve of its fourteen paintings
  have one; the other two, Shattered Lands' and the mod's have none. Cut out now, seen on the card and in the inventory.
- **A roster for a test in the sequel**: change CHARSAVE.GFF's characters 36-39 in place, at the same length, and open ADD again: the
  game reads the file each time. A name there is 16 bytes, and two more empty the list.
- Starting `ravstart.sh` again on another display setting left the first DOSBox running over the second: end it by its pid first.
- Water: none, no area visited.
