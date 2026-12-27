# The combat log's faults from the playtests, both games

Branch `claude/combat-log-faults`, on `claude/second-patch`. Loader's Python only: no helper and no game file changed. DOSBox, the
Loader's dice log (`python3 -m dsloader dicelog`, `ravdice.py`), against the old code (7acc1f22) in a worktree beside it. A "before"
not played here is from the playtests' own logs of the same day (the save loaded in a fight, the ranger, the panel after a load).

## Shattered Lands

| What | Before | After |
|---|---|---|
| `fountain-user`, a save loaded in the middle of round 3 | "Fight over ..." and a loss of XP told, an autosave named "fight" | nothing told, no autosave |
| The next fight there, foes at 1 HP, won | "the party dealt 92 damage" (the dice) | "Fight over: 3 rounds, 6 kills; the party dealt 6 damage and took 33"; autosave "Auto 15 Macro, 08:55 fight" |
| A ranger (Stalker) hiding in the pens | "not halved indoors" | "not halved away from the wilds" |
| `temple-saved`: old halfling | "Cenna's saving throws worked out again: PPD 6 to 11 ..." | the same, with the reason |
| `temple-saved`, then the same party with another weapon by F9 | no line | no line |

The line "Metal Axe is gone from Cromwell's right hand" did not come up here in the old code either, over six loads of three saves and one of a
save with another axe. Its mend (a load is known by the clock and the area, and the watch starts afresh) rests on
`test_dicelog`'s `test_another_save_with_the_same_xp`.

## Wake of the Ravager

`ravager-after-ambush`, and a quick save of it an hour and a half on with other hit points.

| What | Before | After |
|---|---|---|
| The later save loaded by F9 | "Terrannus now 20/64 HP (+19)", "Thy'rokh now 30/75 HP (-45)", "Gerakis now 60/165 HP (-83)" | nothing told |
| Tyr's thieves and thugs, 9 HP each, won | not played | "Fight over: 2 rounds, 4 kills; the party dealt 36 damage and took 28": 4 times 9 |
| A save loaded after that fight | the fight's lines stay on the panel | the panel is empty |

## Not seen in play

"Fear attack" and Wake's other names of attacks (the foes' race set to the feyr's gave none in this fight), the eye's and a spell's line
without "Enter attacks it", "something in the way", a weapon's own name as it breaks: tests only. All real logs of the playtests were read again
through the new summary: "dealt 111" is 69, "9 rounds, 1 kill" is 15 rounds and 5 kills.
