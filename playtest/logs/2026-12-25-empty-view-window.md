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

## Nothing else is drawn differently

One game with the fix and one without it (`obsidian-edition` at 318b6822), the same save, the same middle-button drags and, in Shattered Lands,
jumps of the view with the eye pointer up. The screen was taken each time the view had come to rest, and screens with the same camera were
compared pixel by pixel.

| Game and area | Each game's drags and jumps | Views compared | Pixels that stay put | Different |
|---|---|---|---|---|
| Shattered Lands 0x0B (Teaquetzl) | 24 and 12 | 18 | 1,318,915 | 2, glow of the party's magic weapons |
| Shattered Lands 0x19 | 24 and 12 | 18 | 1,005,307 | none |
| Shattered Lands 0x0A | 24 and 12 | 18 | 1,098,097 | 64, glints in the moving sand |
| Wake of the Ravager 0x32 | 24 | 21 | 244,507 on the map | none |
| Wake of the Ravager 0x3C | 24 | 13 | 138,150 on the map | 1, a twinkling star |

- **The few that differ are the games' own moving colours**: two screens of one game, taken at the same camera, differ there by as much
  (348 pixels in area 0x0A without the fix; 345 and 350 between the games).
- Wake's Roost had the same 24 drags in both games too, all done, but its screens can't be compared: the pointer near the edge had
  scrolled the view between the reading of the camera and the picture.

## Dark Sun Recompiled stops there too

The same mod with the crowd in the stands, built twice with [Dark Sun Recompiled](https://github.com/daaki85/darksun-recompiled) (d184bd3), one
program without `pic_window` and one with it. The two differ in one lifted function. Both had the same drags about the arena's gate (`DS_WIDE=0`).

| Program | Drags |
|---|---|
| Without `pic_window` | stopped by the fifth: the picture stood still, and the timer's interrupt vector was full of the picture's colour (`vector 08 -> 1E1E:1E1F is not code` in its log) |
| With `pic_window` | all 37 done, no error in its log, the view still moved by hand afterwards |

- **No new entry list is needed**: the helper is unchanged, so its list (`entries/ds1o-675060cf`) was found for both builds, no function failed to
  lift, and neither log has "no function". Wake's program wasn't built with the fix.
