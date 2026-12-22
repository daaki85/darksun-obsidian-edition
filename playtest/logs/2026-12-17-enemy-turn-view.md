# 2026-12-17: the view in the enemies' turns, both games (DOSBox 0.74)

Under test: what moving the map does while a foe acts, for Daaki's ask (more control of the map in
the enemies' turns). Build: `obsidian-edition` at 48183310, the Loader's patched copies (start.sh,
ravstart.sh RAV_LOADER=1). No memory edit, nothing saved.

## Shattered Lands (`fountain-user`, the fountain ambush)

The speech clicked away, then on each party turn G (Guard). A probe sampled whose turn it is and the
camera (DS:1178h) every 30 ms, and in a foe's turn tried one input:

- **Drag with the wheel held** (a 240-pixel drag right) in an Arena Guard's turn: the camera never
  moved for it while foes acted.
- **Pointer at the left, right or bottom edge** in a foe's turn: nothing until a party member's turn
  started, then the view scrolled 16 a step at once (to 520 from 744 on Ester's turn).
- **Left arrow** six times: nothing, in the foe's turn or after.
- With nothing done, the view moved onto each foe at its turn's start (744, 760 ...), and the camera word
  flicked to about 950 and back within 0.1 s during some foes' turns (the game's own work; the picture
  didn't jump).
- G on every party turn for two minutes lost the fight ("YOUR PARTY HAS BEEN DEFEATED"): reload after.

## Wake of the Ravager (new game, Tyr's ambush)

The talk (3, Return four times), `ravclick.py 160 45`, then G on each party turn; camera DS:1408h,
turn DS:426Dh.

- ravclick.py read the pointer at (158, 99) whatever it was asked until a plain click in the window took
  the mouse.
- **Pointer held at the left edge** for 30 s: on party turns the view scrolled 16 a step (to 8 from
  1008), on every foe's turn it went back onto the foe at the turn's start and then stayed still.
- **A drag held across turns** (12 pixels to and fro): nothing moved for it in the foes' turns; the foe's
  turn's start moved the view to 1024 from 0.

## Not played

Dark Sun Recompiled's wide view: not built in this session. By its code the drag and the edge go
through the game's own loop (the same lock), while the wheel's zoom is the runtime's own
(`wide_zoom_wheel`, any time the map shows).
