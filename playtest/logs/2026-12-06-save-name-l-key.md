# 2026-12-06: L in a save's name (Daaki's report, on Recompiled)

Under test: whether L can be typed in the save name box, with the combat log panel up, before and after
mod #621 (L_ON_MAP checks the map's main loop first; DSCLOG 8e50b93f, DSCLOG2 ed9469bd).

- **Old helper (592b5bef / 214e81dc)**: DOSBox 0.74 SL (`pens-after-arena`, `panel.sh show`, F1, the first
  row at 120,46, End + Backspace, `xdotool type "ALBL"`): typed whole. DOSBox Ravager (`ravager-roost`): F1 and
  the game menu's disk then SAVE: typed whole. Recompiled (`build_all.sh` with a worktree of
  `origin/obsidian-edition`), wide view, window 960x540, both games, panel up: F1 and Escape then S: typed whole.
  **Not reproduced.**
- **New helper**, Recompiled wide, both games: panel up, F1, "LALBLl" typed whole; EXIT (window 712,185), L
  hides the panel, L shows it again. DOSBox SL: the same. No "no function" in dsun.log after converging
  (both clean in round 1, recompiled #121).

Learned:
- On Recompiled at 960x540 (wide view) the save window is drawn bigger: its first row at window (394,133),
  EXIT at (712,185); drive it with `xdotool mousemove --window W X Y click 1`, not click.py.
- The Ravager on Recompiled needs the Loader's own dice log for the panel (`python3 -u -m dsloader dicelog
  --pid $(cat $WORK/dsun.pid)` from `obsidian-edition/`): `ravdice.py` is read-only and reads `rav.pid`.
- A stale `dice.pid`/`dice.owner` from a killed dice log makes `session.py start` refuse ("stop the previous
  session first"): remove both once the process is proven gone.
- The game's keys pressed with a box up never reach the map's main loop (map_tick stands still), which is what
  L_ON_MAP now relies on.
