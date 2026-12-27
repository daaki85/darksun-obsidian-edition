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

## The rides themselves (17:25 UTC, Recompiled 0e1346c with the mod at 931c2ab3a)

From the playtest's save in Rattlenook, both rides that stopped the game before, one time each:

- Switch UP, whistle, the car: Black Furrow, party at 24,4. It walks on.
- Switch turned DOWN, whistle, the car: the Hourglass, party at 73,52. It walks on and the inventory opens.

How to blow the whistle or turn the switch: the look pointer, a click on the thing, then the green button of its page. The car
starts as the leader steps to its right side, no click on the car needed.
