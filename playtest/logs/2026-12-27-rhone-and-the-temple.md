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

## The Cosmos and the keep (for the release after 3.0.1)

The same set-up by tool, and the leader's THAC0 lowered so that the shot hits.

| What was done | Before | After |
| --- | --- | --- |
| Area 44h: the Tarrasque's death noted (flag 317), a sling stone kills the Lord Warrior (-3, 1 HP) | Flags 317 and 318 set, nothing follows | "A cool breeze plays against Ar'Anda's cheek", Aravinda's voice, and a Bit o'Tarrasque at 108,32 |
| Area 43h, level 6 (number 13): a sling stone kills the last Giant Skeleton (-418) | Nothing | "Each party member receives 100000!", flag 20 |

- **In the real scene it's rarer**: the Tarrasque (-430) and the Lord Warrior stand in the same fight with skeleton warriors and elementals about. Foes near the
  shot start a new fight, and that fight's end goes on with the scene by the scripts. In the forest by 14,88 the shambling mounds did so.
- **Not played**: the Tarrasque as the last to fall. Its size put scenery in the way of the shots.
- For a play at 14,88 take Aravinda (-2) off the map by script at once, or her talk opens. In area 43h the view stays with the first level: `cam.py`-like limits
  (DS:14D7h) must be set by hand.

Learned: **a watch (1Bh) can end the script that sets it.** Set first in the Cosmos' death script, it lost the flag that script sets after it, so set it last.
