# One way of following the game (2026-12-26)

Branch `claude/one-game-session` at 9e087510, on `claude/joined-2-22-0`. Linux, DOSBox 0.74-3 and Dark Sun Recompiled built
from `claude/joined-0-3-0`. Started as a player starts them ([how](../PLAYTESTING.md#setting-up-a-container), 6), saves
`pens-after-arena` and `ravager-roost`.

| What | Shattered Lands | Wake of the Ravager |
|---|---|---|
| `play`, DOSBox | attached; the save there copied; saved as LAST from the EXIT menu, which quits: copied 2 s after the game had gone | attached, loaded, F5; DOSBox killed (signal 11): told, crash report written |
| `play`, Recompiled | the same save-and-quit: copied; a missing build: told, crash report written | not played |
| The window, DOSBox | Play, load, the party's cards, quit: "DOSBox closed.", no report | Play in the same window after Shattered Lands: its own dice log attached |
| The window, Recompiled | not played | Play, attached, the save copied; loaded, F5; killed (exit code 139): told, crash report written |
| `dicelog` | not played | attached to a game whose Loader had closed; the save copied |

- With the CPU full (a build beside it) a mouse click on the title menu in DOSBox did nothing though the entry lit up; L
  opens the load list and Return loads the first save.
