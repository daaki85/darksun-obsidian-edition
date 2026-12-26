# 2026-12-22: two keys close together stop the game

The games' own keyboard interrupt and its guard (`keys_once`), after a freeze in a fight in Tyr
(the play of the feyrs, the same day). DOSBox (stock engine), `keyhammer.py`: X and Z pressed with no pause between,
on the map, the emulator slowed step by step with Ctrl+F11 to make the moment between the look for a key and its read
longer. Saves `selling-junk-celgor` and `ravager-roost`; nothing saved.

| Game | Cycles | The Loader's copy before | With the guard mended |
|---|---|---|---|
| Shattered Lands | 35,000 to 3,000 | goes on | goes on |
| Shattered Lands | 2,000 | stopped after at most 200 keys | goes on after 200 |
| Wake of the Ravager | 15,000 to 2,000 | goes on | goes on |
| Wake of the Ravager | 1,000 | stopped after at most 200 keys | goes on after 400 |

A stopped game stayed stopped with the speed put back up (7,000 and 8,000 cycles). At the games' own speed the freeze
is rare: once in this session, on a key in a fight. `tests/test_keysonce.py` runs both games' own code in the emulator
with a second key at that moment: the stock one waits for ever, the mended one hands every key on in turn.

Not played: Dark Sun Recompiled.
