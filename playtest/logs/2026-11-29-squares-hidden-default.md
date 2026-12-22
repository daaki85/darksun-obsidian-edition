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

## Wake of the Ravager, and the squares flipping on their own (same day)

The user's Ravager log (DOSBox-X) had "Squares in reach: hidden/shown" five times on Thy'rokh's first turn.
Cause: the keyboard's own repeat. A held key puts a word in the BIOS buffer about ten times a second after
half a second (DOSBox 0.74 here too: a 2-second `xdotool keydown r` put about twenty), and the Loader
flipped the squares at every look that saw an odd number of Rs. Fix: `KeyWatch.pressed`, an R seen
within 0.6 s of the last R seen is the same press.

1. `RAV_LOADER=1 sh ravstart.sh`, the talk (3, Return x4), the click up the street: the Draxans' ambush.
   `python3 kbwatch`-style reads of 0040:001Ah-3Dh: the buffer works as in SL (the talk's 0433h, 1C0Dh).
2. The Loader's dice log attached (`python -m dsloader dicelog --pid PID`), settings.json without
   `squares_shown`: Gerakis's turn, Move 12, **no crosses**.
3. `r`: `Squares in reach: shown (R hides them)`, the crosses on the street.
4. R held two seconds: one line, `Squares in reach: hidden (R shows them)`, crosses gone.
