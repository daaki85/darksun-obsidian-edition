# Rhone never comes to open the temple (Wake of the Ravager, 2026-12-27)

- Recompiled with the mod at 283795b88 and this mend, in the wide view. Test copies of saves only: the scene's state after a broken-off fight was set by a
  tool (flag 480, one Draxan -207 with 1 HP, the fight-over event as GPL 232 sets it), then the shot was the game's own.
- **Why**: the same gap as [the headquarters](2026-12-27-headquarters-assault.md). The Draxans' attack on the Verini guards (area 3Eh) ends at GPL 232's
  C0Eh, on the "fight over" event, and that brings Rhone. A last Draxan killed by a shot from outside a fight raises none.

| What was done | Before | After |
| --- | --- | --- |
| A sling stone kills the last Draxan, no fight on | No Rhone, flag 513 stays 0 | Rhone comes (2 of 2) |
| The attack begun (flag 480), nobody left, the leader walks over 35,46 to 35,49 | Nothing | Rhone comes (2 of 2) |
| The whole scene from the talk, eleven Draxans killed in the fight | Rhone's scene starts | Not played again |

- **From the scripts, not played**: before the mend another fight on the map still brings Rhone, unless it is the Draxan camp's (GPL 234), which puts its own
  event in place and then takes it away.
- **The Draxan camp can't hang**: played twice on the hardest difficulty, its flag 469 is set as the first fight ends, a Draxan sixty squares off still alive.
- **The Elder Brain can't either**, from the scripts: every death on its map asks again (GPL 93 at 4F7h).
- **Harmless, from the scripts**: GPL 30, 35, 45, 49, 56, 58, 74, 133, 187, 188, 246, 272, 324 say a line, or start the fight again while anybody is near.
