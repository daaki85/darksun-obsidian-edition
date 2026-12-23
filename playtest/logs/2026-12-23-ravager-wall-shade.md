# The walls' shade in Wake of the Ravager, redrawn

**Under test**: branch `claude/ravager-wall-shade`: DSCLOG2 draws the walls' shade from a table (`dos/wall_shade.inc`) in Tyr,
the forest ruins, the ruined keep and the tents, and none in the sequel's other fifteen areas. The build before is
`obsidian-edition` at 6ef2e4f2. Two games side by side in DOSBox (640x480, by day), each from its own checkout and copy of
the sequel, `ravload.sh ravager-roost`, then `startat.py --rav` to each place. No dice log. Nothing was saved.

| Area, square | Before | After |
|---|---|---|
| Tyr's street and a house (32h, 43 26) | A narrow strip along the walls, stepped at the corner | Shade as deep as the wall is tall, from its foot, over street and floor |
| Inside a stone building (32h, 99 62) | Black flecks on the brown floor | The floor's own brown, darker |
| The forest ruins (01h, 124 60) | Three dark blocks under a broken wall | One shade in the shape of the broken wall |
| The ruined keep (37h, 119 55) | The bushes darkened too | The bushes as the game draws them, shade only on the grass below the wall |
| A tent (3Bh, 34 24) | Shade up inside the doorways | Shade from the cloth's lower edge, none in the doorways |
| The roost (34h, 30 23) | Grey slabs over the floor and the walls' tops | The game's own floor |

**Against the editor's picture** (`viewmatch.py`): in Tyr, the ruins, the keep and the tent every pixel of the ground is the one the area editor
shows. What differs is people, their shadows, the pointer, the door and furniture that the mod redraws. The same after walking about the keep
with the view scrolling.

**Found on the way, and mended before the pull request**

- The first table gave the stone building's brown floor a purple shade: the nearest colour in the palette was redder, not
  darker. Two colours of one lightness taking turns (a brown and a grey) read as the floor's own brown in shade. The grass had brown specks for
  the same reason. A table made by nearest colour has to be looked at in the game.
- With many pieces in view the shade stopped partway down the screen: a full list of spans is drawn in the middle of a
  piece, and that lost the helper's place in the table. `test_wallshade.py` found it.
- The tents' rooms lie beside the desert on the map, and their walls shaded it across the void.

**For the next play**: a jump to 32h 45 24 left the leader shut in, 37h 107 47 and 32h 60 40 start talks. After any of them load the save again.
