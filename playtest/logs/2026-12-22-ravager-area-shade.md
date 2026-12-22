# 2026-12-22: the shade after a move to another area (Wake of the Ravager)

Save `ravager-roost`, then `startat.py --rav` to each area, the old helper (6c886aae) beside the new (62c5c3f1), each
in a game of its own. No Loader attached unless said; no saves.

| Area | Old helper | New helper |
|---|---|---|
| 0x44 33 43 (the Tarrasque's steps) | magenta strips by the walls until the view moves | right at the first drawing |
| 0x3C 39 24 (the mosaic museum) | magenta and black specks by the walls and in the party's shadows | right at the first drawing |
| 0x3F 63 14 (Volcano Core, a talk opens on arrival) | magenta specks in the shadows behind the talk | right behind the talk |
| 0x34 45 32, 1 73 86 | nothing seen wrong at these places | right |

- With the Loader's dice log attached (0x44) the old helper's specks went within a second: the Loader has the view
  drawn again about once a second there. A talk on arrival holds the main loop, so there they stayed till it closed.
- The cause: DARK_CHECK looked at the palette at most once a second, so the first drawing of a new area, just after a
  look, kept the last area's DARK; and nothing looked again while the view stood still.
- The museum turns colours 32-36 round as well as 1-31. A first build made DARK again every second or two there, a
  quarter of a second each; with the sum that doesn't mind the order it is made once per arrival.
- The inventory opened and closed in the museum: DARK not made again, the shade right.
- Dark Sun Recompiled (wide view): 0x3C, 0x3F, 0x44 and the air drakes' fight at 0x42 85 15, right, no missing function.
- Shattered Lands (its helper unchanged; its walls' shade is in its ground pictures): 0x0B 62 37, 0x0A 85 22 and
  7 78 37 with the Loader attached, in DOSBox and Recompiled, a grab about every fifth of a second from the arrival:
  the figures' shadows right from their first drawing.

## Learned

- `startat.py --rav 0x22 45 32` ends the game in both builds: not an area to jump to from the Roost.
- Two games at once from one checkout share the script copy in `obsidian-edition/dos`: a second jump lands where the
  first one's script says. Give the second game its own checkout (`git worktree`), or take turns.
- Water: none seen at the places above.
