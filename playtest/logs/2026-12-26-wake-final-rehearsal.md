# 26 December 2026 · Wake of the Ravager on Recompiled, the last rehearsal

**Under test**: the 2.22.0 draft's files (`7d4440c4f`) started by `play --ravager` on Dark Sun Recompiled `c8944e6`, full screen at
1920x1080, then at 4:3. Jumps, a bow given in memory, forced pickpocket rolls and made-up talks in the Journal were test edits, never saved.

| What | Seen |
|---|---|
| A new game's opening ambush, no edits | won in 3 rounds, 4 kills, a level, the autosave after it; Magic Missile's bolt seen in flight |
| An arrow shot straight up the picture | lies along its path |
| The menu, Journal (wheel, a long talk of two speakers), calendar, Keys, both maps, the ADD list | good, wide and at 4:3 |
| Humbleton to Tyr by the world map; El's Temple's grounds; Humbleton's tree houses | 2 hours; refused; refused |
| A caught thief, the Caravan Master | believed: no fight; not believed: the fight |
| A save from an older Loader | loads and plays |
| Ten busy loops on four cores, the party's first move left waiting, then a fight | the wide map stayed, 95 seconds |
| **Two copies of Wake, the Options tab naming the other one** | F5 twice went to one slot, F9 chose no row, the world map lacked Humbleton. **After the fix**: slots 3 and 4, row 4 chosen, Humbleton on the map |

Once, with a screen film being made, "a map pass ran away (634 ms, 507 of them its own)": the small picture for at least 1.8 seconds, wide
again at the next look. Not seen again.

Two small faults (fixed since: [Wake with no Shattered Lands](2026-12-26-wake-alone.md)): with no Shattered Lands folder known the combat log draws nothing (its font comes from there); the
Journal calls the woman of the opening talk Draxan.

## Learned

- **Full screen under Xvfb needs a window manager** (openbox): without one the window came out 970x573.
- **`startat.py --prepare` before the Loader's `play` is lost**: the Loader makes its copies afresh. Run it between the copies and the
  program's start (a wrapper round `launch.subprocess.Popen`), or a jump says "no GPL 4000".
- **A leader who "did not step"** often has a window over the map: look, close it, jump again (the triggers stay and may fire later).
- **Recompiled alone, built by hand**: the Loader looks for `build/ds2o/image.bin` beside the program, and starts DOSBox without it.
- **A watcher that grabs the screen needs `DISPLAY` set**, and should stop when a grab comes back empty: one read "the small picture" for 48 seconds from nothing.
