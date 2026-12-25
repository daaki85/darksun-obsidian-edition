# 25 December 2026 · The crash as the view moved over something wide

**Under test**: `pic_window` (`gamepatch.py`, `ravager.py`), a patch of the game's own code; the helpers are unchanged. Found in Draj's arena
with a crowd in its stands, whose pictures are up to 128 pixels wide (not in this build).

- **What a player saw**: the screen full of stripes, then "The game stopped with an error". `dos/GAMEMSG.BIN` had "Null pointer assignment".
- **The cause**: the map's picture drawer, given a clip window with nothing in it (its right edge left of its left one), skips a row
  that lies wholly to one side, but a row wide enough to pass both edges was cut to a length below 0. Tens of KB of the picture then went over the row's buffer and
  the drawer's own code. The window seen in the crash was 188 to 135, the picture 108 pixels wide.
- **A player's hand is enough**: three games were given the same slanted and straight drags with the middle button about the arena's gate, with
  nothing written to memory.

| Game | Drags |
|---|---|
| Wide pictures in view, the game's code as it was | stopped at the sixth (another run: the fourth) |
| Wide pictures in view, `pic_window` | all 30 done |
| The stock arena | all 29 done |

- With `pic_window`, 200 jumps of the view with the eye pointer up (`teleport.py`, `camera.py`) went by too, and 700 more on a build that counted the
  empty windows. Without it the game was dead at the twelfth.
- **The log's "Memory is running low: 0 KB spare" was that dead game**, read by the Loader's watch, not memory. The marks after it never changed
  again, which is the sign to look for.
