# ElWardoLoco's number mix-ups, Spike Growth and the save list (2026-12-31)

Both games, branch `claude/wards-number-mixups`. DOSBox. Wake of the Ravager: the Draxans' fight in Tyr in a throwaway copy, never saved.
Test edits: hit points, Ar'Anda taught Spike Growth, a Draxan's Strength, Sanctuary and holds put on in memory.

| What | What was done | What came |
|---|---|---|
| Spike Growth's slowing | Cast by Ar'Anda under the Draxans | Draxans 21 and 23 failed and got 8 to move on their next turn, not 12; those who saved 12. Thy'rokh "Move : 10", not 15 |
| ... and its damage | Cast again, two clicks (its two ends) | 2d4 for everyone in it, at the cast and on their turns. It did none before, though the game's text for it says "2d4 points of damage" |
| ... on one who saves | Draxan 26 rolled a 19 | The whole 7, and no slowing. The dice log said "half damage, 3 of 7": mended, "full damage all the same" |
| Sanctuary | On three of the party, all targets cleared | Every foe went for Thy'rokh, the one without it, past the others |
| Breaking free | A held Draxan given STR 25, the creature with its thing number STR 3 | d100 21 broke the hold |
| Save list, Shattered Lands | Copies of a save as SAVE11.SAV and SAVE99.SAV, LOAD SAVED GAME | The list has the one save, and it loads. With `save_list_ten` put back to the game's bytes, the game freezes at the click, for good |
| Save list, Wake | The same | The list has the one save, and it loads. With `RAV_SKIP=save_list_ten` the game quits as the window opens |

![Spike Growth's damage](img/2026-12-31-spike-growth-damage.png)

**Not played:** the outline as a turn begins (Shattered Lands), a blow from inside an Anti-Magic Shell, a bolt with no caster, and the dying
Tarr's turning. Unit tests run the game's code for each (`tests/test_ravwardfaults.py`).

**Learned:**

- Spike Growth is aimed at two points, like a wall: after the first click a row of dots shows its line, and the second click casts it.
- A control for a Loader patch in Shattered Lands: `PT_AFTER_PREPARE` with a script that puts the game's bytes back in `dos/DSUNLOG.EXE`.
- DOSBox's window comes up late when a long test run shares the processor, and `ravstart.sh` then says "no DOSBox window".
