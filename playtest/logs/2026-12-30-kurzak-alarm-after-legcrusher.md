# Kurzak's alarm after Legcrusher dies at the fountain (2026-12-30)

Daaki: "Sometimes when I kill legcrusher at the fountain, Kurzak signals an alarm when i return to the pens (head back to where Dinos
is, happens almost immediately at the doorway)". Shattered Lands, `legcrusher-fountain-user`, watched with `kurzakcall.py`, in DOSBox
and on Dark Sun Recompiled at 1920x1080. First the cause, then the change Daaki chose.

**The cause, all in the original's scripts:**

- Legcrusher's speech (GPL 136 at 30Dh) puts the call (number 136) from 3 to 4 and notes the clock. At 4, Kurzak sounds the alarm
  once 60 game seconds have passed (17Dh, then GPL 137 at FA5h), wherever the party is, and whether Legcrusher lives or not.
- The check runs only while flag 497 is clear. The tiles west of Dinos's doorway (92, 93 to 95) set it, those east of it (95, 93 to 95)
  clear it (area 29h's MAS, GPL 137 at 1h and 85h). So nothing happens by the fountain, and a minute already gone brings the alarm at
  the first step through the doorway.
- Each full round of a fight puts the clock 60 seconds on, so a fight that goes past its first round uses up the whole minute.
- At 3 there is no countdown. Legcrusher struck before he speaks leaves the call at 3 for good.

**The mod's part:** `kurzak.with_fountain` changed his words there and made him attack, but the call still goes to 4 before them. The
original's warning, the only sign of the countdown, is not said, and the fight it starts uses the minute up.

| Play | Seconds after the speech | What came |
|---|---|---|
| Killed in round 1, waited by the fountain (DOSBox) | 86 by the fountain, 198 at the doorway | nothing by the fountain, the alarm at the doorway |
| Killed in round 1, into Dinos's room, waited there (DOSBox) | 43 at the doorway | quiet, then the alarm at 61 |
| Killed in round 1, straight to Kurzak (1920x1080; Legcrusher at 1 HP, a memory edit) | 13 at the doorway, 49 at Kurzak | no alarm: "So Legcrusher found you. Then where's he got to?" |
| Killed in round 2 (1920x1080) | 62 as the fight ended | too late already; an earlier play like it had the alarm at the doorway |
| Struck before he spoke, two rounds, waited (1920x1080) | no countdown, over two minutes | no alarm: "I sent Legcrusher after you, and he never came back." |
| The original's words (`kurzak.py` switched off for the play), killed after his warning | 121 as the fight ended | the alarm at the same doorway |

## The change, played (the same day)

Daaki: "Increase the time to 120 seconds. Fix bug that attacking legcrusher before his dialogue never started it." `kurzak.with_patience`
makes the time 120 seconds; `kurzak.with_blow` starts it when he is struck before he speaks. All on Dark Sun Recompiled at 1920x1080,
`legcrusher-fountain-user`.

| Play | Seconds | What came |
|---|---|---|
| Struck before he spoke, killed, then waited in Dinos's room | the call went from 3 to 4 with the clock noted at the blow; 121 | the alarm |
| His speech, killed in round 1, straight to Kurzak | 44 at Kurzak | no alarm: "So Legcrusher found you. Then where's he got to?" |
| His speech, killed in round 2 (1 HP for it, a memory edit), straight to Kurzak | 66 as the walk began, 76 past Dinos's doorway | no alarm, the same greeting |
| His speech, killed in round 3 | 120 as the fight ended, 133 at the doorway | the alarm: a third round still uses the time up |

Wake of the Ravager has no such scene. Water: the fountain, known.

**Learned:** Recompiled's wide view stays put since its #486, so a script that clicks by the leader's place presses H first and waits
0.4 seconds.
