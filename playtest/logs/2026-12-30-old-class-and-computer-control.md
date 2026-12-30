# A human's old class, and Computer Control when an effect ends (2026-12-30)

Both games in DOSBox and on Dark Sun Recompiled, with test edits in memory. Nothing was saved. Shattered Lands: `pens-after-arena`. Wake of the Ravager: `ravager-after-ambush`.

## The old class

A human's sheet was made a thief of level 9 with another class now, and the inventory opened.

| Game | New class's level | Before the fix | With it |
| --- | --- | --- | --- |
| Shattered Lands | 3 | the skills of a level 9 thief | every skill 0 |
| The same | 10 | not tried | pick pockets 80, locks 77, traps 65 |
| Wake of the Ravager | 3 | the skills of a level 9 thief | every skill 0 |
| The same | 10 | not tried | pick pockets 75, locks 72, traps 60 |

- The psionic power check, the druid's saves and the other users of the same routine were run in an emulator, not played.
- The helper shows the thief skills of anyone with the class from the numbers the Loader sends. With the Loader's log not attached it works them
  out itself, and shows a resting thief's in full. The game's rolls are right all the same.

## Computer Control

The creature's byte (+21h in Shattered Lands, +18h in Wake): 20h the computer plays, 40h locked, 10h the setting kept.

| Game | Effect that ended | Before the fix | With it |
| --- | --- | --- | --- |
| Shattered Lands | Protection from Evil | stays on | stays on |
| The same | Afraid, on a member with Computer Control on | off | 70h while it lasts, then 20h |
| The same | Afraid, on a member with it off | not tried | 60h while it lasts, then 0 |
| Wake of the Ravager | Protection from Evil, on two members with it on | off | stays on |
| The same | an effect made to hold the member (below), on and off | not tried | 70h and 60h, then 20h and 0 |

- **To hold a member in Wake without a foe who casts fear**, a poke in the program makes Protection from Evil do it: `RAV_POKE=0x826A3=4b`.

## Dark Sun Recompiled

Both games built from this change (`fountain-user` starts in a fight: use `pens-after-arena`), with the entry lists of the helpers as they were. Every row
of the two tables above came out the same with the fix. For the holding effect, Protection from Evil's number was changed to Afraid's in memory
(38 to 17 with `effects.py`; 122 to 35 in Wake) and the byte set to 60h or 70h, as a poke in the program does nothing there. "no function" came
up in neither log.

- `ravdice.py` looks for `$WORK/rav.pid`. On Recompiled, copy `dsun.pid` there first, or the inventory shows the helper's figures.
