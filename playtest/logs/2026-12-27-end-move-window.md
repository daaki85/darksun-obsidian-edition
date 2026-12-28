# The END MOVE window at the screen's left edge (2026-12-27)

Under test: branch `claude/final-play-faults` (`menu_left` in both games) on Dark Sun Recompiled a1871ee, 1920x1080, against the
build of the day before.

- **The cause**: the game opens the window right of the figure, or 146 pixels left of it if the right has no room. With a figure 60
  pixels wide that is past the left edge for every place from 114 to 145 pixels into the 320-pixel picture. Both games.
- **Wake** (`ravager-after-ambush`, `ravgo.py y 1224`, `ravgo.py y 1232 x 1839`, 3, Space twice, Q): Thy'rokh at 137, 62 wide.
  Before: "ND Thy'rokh's MOVE", "UARD". After: whole, at the edge.
- **Shattered Lands** (`fountain-user`, the ambush, Seneca at 142, 37 wide, Q). Before: the window's frame was cut. After: whole, and a
  click on GUARD ended the turn.
- **The grey-green screen on START GAME** (*Shattered Lands*) is the original game's: it fades the arena in from that colour. The
  unmodded game on the program shows it for as long, and it comes without RESTART too. In the wide view the arena shows small in the
  middle while it fades in (about half a second): `draw_fallback` in Recompiled's `runtime/wide.c`. Left as it is.
