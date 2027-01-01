# Strong Draw rolled for every arrow

Under test: branch `claude/strong-draw-every-arrow`, both games on DOSBox at 320x240, the parties of `fountain-user` and `ravager-after-ambush`
remade as rangers with `profset.py`. No save was made. `profcheck.py` held every shot's THAC0, HIT or miss, and every hit's damage against the game's.

| Tried | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Arrows with Strong Draw | 25, none wrong | 8, none wrong |
| STR 18 (needs 10 or less) | | 2 shots, both failed: no bonus |
| A Justifier, STR 20 (needs 12 or less) | 9 shots, 4 made: +3 to hit, +8 damage | 2 shots, the first failed and the second made, in one attack |
| STR 24 (needs 16 or less) | 16 shots, 13 made: +6 to hit, +12 damage | 2 shots, both made |
| The shot that begins a fight | | Rolled, once mended: the first build read the fight's row, which is empty before round 1 |
| A Justifier's proficiencies | No Camouflage | No Camouflage |

Then the helpers' code was made shorter, since it took room that Shattered Lands' upper memory keeps free (`test_dsclog_room.py`). On that build: 78 attacks in
Shattered Lands and 38 in Wake, with Arena Acting, Tactics, Exploit Weakness, Identify Weakness, Taunting and Strong Draw, none wrong.

On Dark Sun Recompiled at 1920x1080 (the release branch's 0.3.8 with this build's entry lists): 24 attacks in Shattered Lands and 11 in Wake, arrows that made
the check and arrows that failed it, none wrong.

## Learned

- In Shattered Lands a click with the attack pointer does nothing where the log's panel lies. Hide it first (`panel.sh hide`).
- `ravfight.py shoot [SECONDS]`: every party turn a missile at a foe not beside the member. Arm the members before the fight with `ravsetitem.py`.
- The party stood black in Wake on Recompiled once `ravdice.py` was attached after a class change: it made their pictures anew as DOSBox's. It knows the program now (`PT_TARGET=recomp`).
