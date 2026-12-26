# 2026-12-22: Arant's camp by night

The guards' hours in the Loader's copy of area 4's master script (`arantnight.py`), played in DOSBox (stock engine,
320x240, save `selling-junk-celgor`, the clock moved with `gameclock.py`, `startat.py` in and out through area 34, no
saves).

| Arrival | Guards on the map |
|---|---|
| 12:00, first visit | all twelve, at the game's squares |
| 23:00, first visit (another start) | two, at (90, 29) and (73, 39) |
| 02:00, back again | the same two |
| 10:00, after a night | all twelve |

- **Torches**: the watchman at (73, 39) stands in his own light. The light is not drawn while a talk box is open.
- **Talk**: the watchman comes up with "Halt! State your business." as by day.
- **The Double Spear +2**: after a night away its guard was back at (74, 68) with the spear in hand.
- **A night raid**: the attack pointer on the watchman. Flag 351 went to 1 as the fight began. The foes were both
  watchmen, Arant and the Lazy guard: 4 kills in 4 rounds, with the foes cut to 1 HP by `fightout.sh`, so this says who
  fights, not how hard the fight is. The next arrival, at 10:00, had no guard and no Arant. The ten gladiators were there.
- Not played: Arant's own call for his guards, the gladiators' rising at night, the sale at night, Dark Sun Recompiled.

## Learned

- A `startat.py` arrival within eight squares of a guard opens his talk, and the next jump then says "did not step".
  Land at (118, 50) to only count the camp. Key 4 is "Goodbye." in that talk.
- An attack on someone friendly: `pointer.py attack`, then `click.py` on the figure's chest. The red sign means the
  pointer is on open ground.

Water: none seen (no walking in the camp beyond the fight).
