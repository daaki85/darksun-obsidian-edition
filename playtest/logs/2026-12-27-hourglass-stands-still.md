# 2026-12-27: the Lower Mines' Hourglass stands still

Wake of the Ravager on Dark Sun Recompiled, `claude/second-patch`, from a playtest's save in the Lower Mines (area 39h) just before the mine
car's ride. `startat.py --rav 0x39 75 54` puts the party on the landing without the ride.

| | |
|---|---|
| Before, 2 of 2 | The map is drawn, the pointer moves and the clock (DS:145Eh) runs, but I, the arrows and clicks do nothing |
| With `still_script`, 1 of 1 | The inventory opens, the party walks |

The cause: thing 10163 at (1234, 873) has script 3626 (OJFF +0Ch), 72 bytes long: its 36 sequences are all "none" and no step follows. The
game keeps scripts in 64 records of 9 bytes at DS:6577h (users, number, far pointer to the steps, number of steps). With 0 steps, 29999h goes
back to step 0 and plays it all the same, from whatever lies in the heap. No other file has a script without steps.

Learned: a clock that runs and a pointer that moves don't show that the game is alive: both come from interrupts. Press I.
