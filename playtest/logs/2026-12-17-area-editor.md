# Area editor playtest, 2026-12-17

I used the [two example layouts](../areas/) with the game installs in the playtest work folder.
The test saves were local copies. I changed one rectangle on disk in each starting save for access.
I did not edit live memory or characters. The changed saves and all the game's files stayed outside Git.
The numbers of the generated entries below are for these runs, including the temporary pens connection.

## Shattered Lands, DOSBox 0.74-3

The old save restores its own triggers (SAVE 37). A new MAS alone cannot change a doorway in that loaded room. I prepared a scratch copy of pens-after-arena, replacing one saved rectangle with the temporary doorway from the pens to area 2. No memory writes. The generated MAS 2 registered the new doorway when the party arrived. The rebuilt helper matched nasm byte for byte. buildcheck flagged just the known label_put difference. The game ran in a 320 by 240 window.

Two Right presses led to 2, three Up presses to 1. The leader arrived at (984, 968). F1 saved slot 1. F2 and Load restored the party there. The live return trigger resolved through GPLI 1145 to script 80 at offset 2458. Three Up presses brought the party back to area 2. No water seen by the doorway.

## Shattered Lands, Recompiled

Built ds1o and ds2o with this branch’s helpers. Loaded the DOSBox area 2 autosave, enlarged to 1280 by 720, pressed Up three times. Area 1 loaded. F5, F9 and Return restored the party at (984, 968) with a live trigger pointing at the same routine. Three Up presses took the party back to 2.

## Wake of the Ravager, DOSBox

The baseline leader after the ambush in Tyr stood at (1250, 1380). For the first visit, on a scratch copy of that save, I used the generated entrance in place of one existing rectangle in SAVE 38. The live game resolved it to script 39 at 2198. Left twice and Up four times opened 53. The view was washed out until a save and reload. The live return trigger resolved to 2210. Up four times, Space through the loading picture, and the party was back in Tyr. MAS 50 had now registered the real entrance. Adding the area view and transition requests before repeating.

With the full map bounds and transition requests the view was clear on entry. Saved to slot 1 with Tab, disk, Save, then loaded through Tab, disk, Load. Area 53 came back in full colour. Up four times led to 50 with its real MAS trigger (index 107). The same walk from 50 entered 53 a second time. No water source seen on this part of the street.

## Wake of the Ravager, Recompiled

Started from the same scratch copy of the Tyr save. At 1280 by 720, Left twice and Up four times took the party to area 53. Recompiled logged the open of the generated RGN0352.GFF. The menu’s disk button (560, 360), Save (592, 380), first slot and Save (945, 181) wrote SAVE01.SAV. The disk button, Load (592, 330), first slot and Load read it back. The game opened RGN0352.GFF again and restored area 53 and the door at script 39 offset 2210. Up took the party back to Tyr, area 50. No water seen here either.

![Shattered Lands in DOSBox after loading inside the new area](img/2026-12-17-area-sl-dos.png)

![Shattered Lands in wide view after loading inside the new area](img/2026-12-17-area-sl-wide.png)

![Wake of the Ravager in DOSBox after loading inside the new area](img/2026-12-17-area-wotr-dos.png)

![Wake of the Ravager in wide view after loading inside the new area](img/2026-12-17-area-wotr-wide.png)
