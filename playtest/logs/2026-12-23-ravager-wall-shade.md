# The walls' shade in Wake of the Ravager, redrawn

**Under test**: branch `claude/ravager-wall-shade`: DSCLOG2 draws the walls' shade from a table (`dos/wall_shade.inc`) in Tyr,
the forest ruins and the ruined keep, and none in the sequel's other sixteen areas. The build before is
`obsidian-edition` at 6ef2e4f2. Two games side by side in DOSBox (640x480, by day), each from its own checkout and copy of
the sequel, `ravload.sh ravager-roost`, then `startat.py --rav` to each place. No dice log. Nothing was saved.

| Area, square | Before | After |
|---|---|---|
| Tyr's street and a house (32h, 43 26) | A narrow strip along the walls, stepped at the corner | Shade as deep as the wall is tall, from its foot, over street and floor |
| Inside a stone building (32h, 99 62) | Black flecks on the brown floor | The floor's own brown, darker, in one tone |
| Houses (32h, 36 22 and 69 31) | A narrow strip, black beside the pillar | One tone from the wall to the shade's end; the hides on the floor stay lit, as in Shattered Lands |
| The building with tiled floors (32h, 11 77) | Grey-green blocks on pale tiles | The tiles' own brown shade, with the light of the doorways in it |
| The forest ruins (01h, 124 60) | Three dark blocks under a broken wall | One shade in the shape of the broken wall |
| The ruined keep (37h, 119 55) | The bushes darkened too | The bushes as the game draws them, shade only on the grass below the wall |
| The keep indoors (37h, 77 64) | Only the thin line painted in the floor | Shade along the north and west walls |
| A tent (3Bh, 34 24) | A grey box between two carpets, and shade up inside the doorways | The game's own floor |
| The roost (34h, 30 23) | Grey slabs over the floor and the walls' tops | The game's own floor |

**Against the editor's picture** (`viewmatch.py`): in Tyr, the ruins and the keep every pixel of the ground is the one the area editor
shows. What differs is people, their shadows, the pointer, the door and furniture that the mod redraws. The same after walking about the keep
with the view scrolling.

**On Dark Sun Recompiled** (built with this helper, `ravload_recomp.sh ravager-after-ambush`): the same in Tyr, the ruins and the keep, on
the same pixels, and across the whole wide view (640x360) in Tyr. A fight with Tyr's thieves (`startat.py --rav 0x32 111 76`, then Right
until they talk, the second answer, Computer Control on for all four) and a rest ran without a missing function.

**Found on the way, and mended before the pull request**

- The first table gave the stone building's brown floor a purple shade: the nearest colour in the palette was redder, not
  darker. Two colours of one lightness taking turns (a brown and a grey) read as the floor's own brown in shade. The grass had brown specks for
  the same reason. A table made by nearest colour has to be looked at in the game.
- With many pieces in view the shade stopped partway down the screen: a full list of spans is drawn in the middle of a
  piece, and that lost the helper's place in the table. `test_wallshade.py` found it.
- The first pictures showed two darknesses side by side in Tyr's houses. Those floors, and the keep's, have a thin line of
  shade painted along some walls, in tiles of their own (72 beside 71, 75 beside 76), and ours lay on top of it. It now stops at
  the line and goes on in the same tones. To find such tiles: compare the tiles used only beside walls with the floor's others.
- In the tents the shade stopped at the carpets, which are objects drawn over the floor. Shattered Lands leaves a carpet lit where
  it lies in shade (2Bh at 21 50, 0Eh at 9 5, 1Ch at 10 22), but its carpets are few. In the tents they cover most of
  the floor, so our shade is off there. In Tyr nothing but loose hides and rugs meets it, with shade on both sides.

**For the next play**: a jump to 32h 45 24 left the leader shut in, 37h 107 47, 37h 113 46 and 32h 60 40 start talks. After any of them load the save again.
A rest close by for a test: `startat.py --rav 0x3E 55 74`, the fire ring of the volcano's camp. The view doesn't follow the jump: write the
camera (DS:1408h) 704, 1104 and press Up once. Press 6 for the leader alone first: with the party standing on the ring the eye finds a
member, and the USE screen opens.
