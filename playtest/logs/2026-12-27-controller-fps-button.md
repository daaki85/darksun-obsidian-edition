# The frames a second on a controller (2026-12-27)

Dark Sun Recompiled (`-O1`, both games with the mod, branch `claude/controller-fps-button` in both repositories), started by the
Loader itself (`python3 -m dsloader play --recompiled PROGRAM`), 1920x1080. A pretend controller (`DS_PAD_PLAY`) held RT and pressed the
left stick every 9 to 12 seconds while the game was played on; the window was grabbed before and after each press.

| Played | Seen |
|---|---|
| Wake (`ravager-roost`), on the map | FPS and Game in the corner, gone with the next press; the zoom stays |
| There, the left stick pressed without RT, then the right | the map zooms out, then in, as before |
| Wake (`ravager-after-ambush`), the thieves' fight on Ar'Anda's turn, then the inventory | on and off in both |
| Shattered Lands (`pens-after-arena`), on the map | on and off |
| Shattered Lands (`fountain-user`), Pehtucl's talk box, then the fight on Lex's turn | on and off in both |
| The mod's Keys page | *LS press: FPS on or off* under HOLD RT AND PRESS; the press does nothing there, and the numbers are as they were after it |
| `dsun.ini` after an odd and an even number of presses | `fps=1`, `fps=0` |

`no function`: none in either log. Not tried on a real controller or on Windows.
