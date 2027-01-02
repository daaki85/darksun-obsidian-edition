# The arrow that never landed (2027-01-01)

Under test: fights on Dark Sun Recompiled at 1920x1080 that stood still on a bow shot (its PR 556). Hit points and some places set in memory, nothing saved.

| What | Without the fix | With it |
| --- | --- | --- |
| Shattered Lands (`fountain-user`), the party ending its turns, the pointer hopping between the window's edges | Stood still in 4 of 4 runs, in an Arena Guard's shot | 3 of 3 runs went on |
| The same, the map dragged with the wheel | An arrow hung for the last 25 seconds of the run | Went on |
| Wake (`ravager-after-ambush`, the soldiers' house) | No stop in 3 runs; an arrow was put off its way for one step | 2 of 2 runs went on, a spell's bolt among the shots |

A controller's right stick holds the pointer at the window's edge, so it takes the same path. That was read in the code, not played.

## Learned

- **The cause**: a shot's flight centres the view on a far target. `VIEW_MOVED` ends that centring with `VIEW_AGAIN` while the combat log is shown, and
  the program took this redraw for the player's scrolling and put the view back. DSCLOG notes the panel's place after the redraw, so it came at every step.
  DSCLOG2 notes it before, so Wake lost one step only.
- **The combat log must be on screen to see such a fault.** `ravload_recomp.sh` starts no dice log. With no log, 101 flights in Wake showed nothing.
  A dice log left from the run before also keeps a new one from starting: stop it first (`session.py stop $WORK/dice.pid`).
- **Foes shoot far in `fountain-user`** when the party stays by the gate: Tab and Enter, then Q and E, end a turn.
- **A ranger's "Pick a species enemy" window** can open later than a script expects on a busy computer, and takes its clicks: look for it, don't wait a
  set time.
- No new place was reached, so nothing for the water list.
