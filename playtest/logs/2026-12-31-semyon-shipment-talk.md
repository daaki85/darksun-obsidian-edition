# 2026-12-31 Semyon's hints after their quests: the weapon shipment and the gem

**Under test:** "Seen anything useful?" shown only while no party member has carried Thornwall (flag 758; branch `claude/semyon-shipment-talk`).
Daaki's report: Semyon still told of the weapon shipment with the quest done. The question was always in his menu.

**The play** (Recompiled, wide view at 1920x1080, save `semyon-rack-user`, autosaves off, `startat.py 0x29 97 47`):

| Step | Seen |
|---|---|
| The save as it is (told, Thornwall not carried) | "Seen anything useful?" is in the menu |
| Thornwall carried, set by hand (`gameflags.py 758=1`) | "We found what was in that crate." in its place |
| That reply picked | his answer, 250 XP each, his last line, then the menu with neither |
| A second talk | neither: tied up, heard anything, the gem, the Alliance, Farewell |

**His gem, the same day** (Daaki's choice: the question goes once the gem is found, the game's flag 32):

| Step | Seen |
|---|---|
| The save as it is (its party found the gem: flag 32 set by the game) | no "Where was that gem again?" |
| Flag 32 cleared by hand | the question is there |
| Set again, with Thornwall carried and the reward paid | neither the gem's question nor the shipment's |

No "no function" line in `dsun.log`. Not played: DOSBox (it runs the same script), and picking Thornwall up off the rack (unchanged).

**Learned:** `loadsave.sh` on the program left it at the title when the machine had just built it: the clicks by hand of
[the recipe](../RESEARCH-CODE.md#the-recompiled-program-as-the-target) went through. The Look box opens at another height at each look, so find the
lips on a fresh picture before the click: a miss closes the box.
