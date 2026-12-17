# Area scripts in both games, 2026-12-17

[Story layouts](../areas/stories/) and [screenshots](../../reports/area-editor/).
I used the same route as the [doorway tests](2026-12-17-area-editor.md).
For access I changed a saved rectangle on disk in local copies of pens-after-arena
and ravager-after-ambush. No live memory edits. I kept all saves outside Git.
I ran DOSBox 0.74-3 on a private display and Recompiled on another.

## Shattered Lands

An older autosave restored the original placements. I restarted from the pens
with the temporary doorway to area 2 registered as GPLI 1142. The window was
320 by 240. Right twice went to 2. Up three times went to 1.

First I gave two monsters hunt orders at map load. They crossed the map and
interrupted the conversation. Moving them farther west gave time to talk.
I used the eye on the druid at 1016,968 and the first button in his Look box.
I chose reply 1, clicked the response, returned to Walk and pressed F5.
The quick save held 1 at word 147 in SAVE 30. F9 and Return restored area 1.
The third button in the chest's Look box opened it. The second picks up the
chest. Inside was a single Gythka. Escape, Walk and Up twice gave the message
"You kept your word. The passage is safe."

I loaded that same save in Recompiled. The default executable did not match
the helper build and exited. The executable built for the editor with the
matching ds1o loaded correctly. I enlarged its window to 1280 by 720.
Up twice gave the same [message in wide view](../../reports/area-editor/sl-wide-quest.png).

I changed the orders to fire on sight, then started both engines from the
pens to test the final placement. All 263 scripts in the prepared SL file
decoded. The Daggoran and Mountain Stalker waited at 840,1000 and 856,1000.
In DOSBox I repeated the talk and quick save. F9 and Return restored area 1
at 984,968. The chest at 936,968 had the weapon. Up twice to 984,936 showed
the quest message. After a click, Down four times then Left four times
started combat at 936,1000. Both monsters rolled initiative. In Recompiled
I walked south and west from the entrance and the fight started there too.
No usable water, jugs or waterskins seen.

![Druid's answers](../../reports/area-editor/sl-talking.png)
![Chest after reload](../../reports/area-editor/sl-items.png)
![The quest after reload](../../reports/area-editor/sl-trigger.png)
![The group attacks](../../reports/area-editor/sl-combat.png)

## Wake of the Ravager

I started from the Tyr save after the ambush. I pointed rectangle 104 in
SAVE 38 at the generated entrance, GPLI 1316 in this run. Left twice and
Up four times led from area 50 to 53. Even guards placed 29 squares west
came straight to the party with hunt orders at map load. With commands
registered on sight instead, both waited west of the entrance. All 355
scripts in the prepared game decoded.

In the 640 by 480 DOSBox window I clicked the thief, cycled the pointer to
the eye, clicked the thief again and used the first Look button. Reply 1
accepted the watch. I clicked the next line and returned to Walk. Tab, disk,
Save, first row and Save wrote a 1 at word 151 in SAVE 31. Tab, disk, Load,
first row and Load restored area 53. The third Look button on the chest
showed a single Gythka. Two Up presses in quick succession carried the party
through the door. After loading again I checked the live number was 1, and
the rectangle at 75,84 led to script 335 at offset 1. Left twice and Up once
displayed the quest message. After I dismissed it the number read 0. Walking
south and west turned both guards to side 7 and started combat. No usable
water, jugs or waterskins seen.

I loaded the DOSBox save in Recompiled with the matching ds2o build, made
the window 1280 by 720 and pressed Up then Left. The saved quest gave the
[same message](../../reports/area-editor/rav-left.png) in Tyr Gardens.

![Thief's answers](../../reports/area-editor/rav-talking.png)
![Chest after reload](../../reports/area-editor/rav-items.png)
![The quest after reload](../../reports/area-editor/rav-step.png)
![The group attacks](../../reports/area-editor/rav-sight.png)
