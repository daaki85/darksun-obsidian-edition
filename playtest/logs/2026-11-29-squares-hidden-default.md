# Squares in reach hidden by default (2026-11-29)

Build: branch `claude/squares-hidden-default` (`dicelog.SQUARES_SHOWN` False: a settings.json with no
`squares_shown` means hidden). DOSBox 0.74-3, the Loader's patched Shattered Lands, a fresh
`obsidian-edition/settings.json` (start.sh's: game_dir, window_scale 1, no `squares_shown`).

1. `loadsave.sh fountain-user`, `boxclick.sh`: Pehtucl's ambush starts, Jenna's turn (Move 14).
   **No crosses on the floor.**
2. `xdotool key r`: dice log `Squares in reach: shown (R hides them)`, the crosses on every square
   Jenna reaches, round the wall's corner; settings.json `"squares_shown": true`.
3. `r` again: dice log `Squares in reach: hidden (R shows them)`, crosses gone, `"squares_shown": false`.

Wake of the Ravager: RavDiceLog takes `use_settings` from DiceLog, so the same default; not played.
Start-up tests on both games' real files: 3 passed. Water: no new area.
