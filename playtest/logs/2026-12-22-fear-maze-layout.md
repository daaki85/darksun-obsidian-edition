# 2026-12-22: the fear maze's new layout

Under test: the staged maze (area 21) built afresh from area 28's dungeon walls and floor, branch `claude/fear-maze-layout`.
DOSBox, every staged map copied into `areas/sl/` for the test and taken out after. Save `selling-junk-celgor`.

- **On foot, from the stair**: `startat.py 21 118 12`, then `route.py`. The scratched words at row 16, the step down at row 19
  into the first room, the wrong way north (16,4) with its message and the way back to (14,22), the old pilot's ambush on
  row 19 (fought to its end with `fightout.sh`), then the right ways: west (4,25), north (56,4), east (27,45), north
  (56,43). The four rooms look the same but for the marks by their doors.
- **The cells**: from (3,84) to the open cell at (37,90). The prisoner speaks, "Come with us." sends him ahead, and he is gone.
  The hall is reached on foot now; five of the still figures turned their heads at (71,84) and fought.
- **The great glass**: its words on row 60, then Look and Use on it (`pointer.py look`, a click on the glass, the third
  button). It clears, and the party walks through the doorway at column 119 into the court.
- **By day**, `startat.py` to the maze (96,62), (88,46), the robing room (97,15), the den behind the rooms (38,34), the
  binder's chamber (119,50), the crack (119,36), the court (119,75), (107,82), (104,78) and the back room (108,92). **At 23:00** (`clockset.py
  140400`) the first room, the cells and the glass: the torches and braziers light the walls near them.
- **A picture a script switches keeps both frames in its first file.** The redrawn `mirror-door.chunk` had one frame at
  first: the glass opened the way and stayed black. With both frames in it, it cleared.
- **A click at the screen's lower edge scrolls the view**: `viewto.py` to the thing first, then look at it.
- Water: none in the maze.
- Not played: the matriarch's ambush, the binder, the ruler's fight and the way out. Not run in DOSBox-X or the
  recompiled program.
