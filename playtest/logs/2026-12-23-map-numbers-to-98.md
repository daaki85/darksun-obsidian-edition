# Map numbers up to 98: people, shops, fights and rest on them

**Under test**: `claude/map-numbers-to-98`, with both helpers assembled again (DSCLOG 76101e88, DSCLOG2 31bad56c). In both
games, on DOSBox and Dark Sun Recompiled: talk, a shop, a chest, a fight, a rest, doors, and saves on a high number; saves made before the
change; and how long a save takes in a long game.

## The maps played

- **Shattered Lands**: a throwaway build of that branch with Draj's staged chapter in `areas/sl/`, its market, villa and
  pyramid renumbered 46, 47 and 48. The market got a chest and a fire pit of the test's own, and the sewers' stock way out led
  into it (a hook on GPL 120 before 3593).
- **Wake of the Ravager**: `areas/stories/tyr-watch.json` on 71, with a merchant, a crate and a campfire added and Tyr's south
  gate leading to it (a hook on GPL 137 before 3076).

No memory was edited before a save, but for the pointer's mode (`pointer.py`). The fights were fought as they came
(`PT_NO_EDIT=1`).

![Maps 46 and 48 in Shattered Lands, 71 in Wake of the Ravager](img/2026-12-23-maps-46-48-71.png)

## What was seen

| | Shattered Lands, DOSBox | Recompiled | Wake, DOSBox | Recompiled |
| --- | --- | --- | --- | --- |
| Talk with answers | the night watch, the pen guards (46), the villa's guard (47) | the night watch's alarm, the villa's guard | the watchman: blades given and taken, a strength check | the same |
| Shop | the smith: sold for 27, bought for 20 | bought for 20 | bought for 6 | bought for 6 |
| Chest | gives once, then "The chest is empty." | still empty after the load | gives once, then empty | gives |
| Rest | eight hours, dawn comes | eight hours | eight hours | eight hours |
| Fight | two guards, 1 round | two guards, 2 rounds | the raider, 1 round | the raider, 1 round |
| Bodies | looted one item | the same bodies, less that item | none (he goes when he dies) | none |
| Doors | 40 to 46 to 47 | 46 to 47 and back | 50 to 71, back and in again | not tried here |
| Saved, then loaded by a fresh start | on 46 and 47 | DOSBox's save from 46 | on 71 | DOSBox's save from 71 |

48 was only looked at, by `startat.py`. Recompiled's log had no "no function" line. The song and colour cycles (`RDAT`) of 46 to 48
are in the Loader's RESOURCE.GFF; the music wasn't listened to.

**Saves made before the change**: `sewers-entry` and `pens-after-arena` in Shattered Lands and `ravager-fayina` in the
sequel load and play on.

## A save's time in a long game

A save of the game's own (party on 47, or on 71 in the sequel) with one visited map's chunks copied by script under more
numbers. Shattered Lands' `SAVE` numbers are area x 60 + 1 to 16, the sequel's area x 61 + 1 to 18.

| Maps visited | What that is | File | DOSBox | Recompiled |
| --- | --- | --- | --- | --- |
| Shattered Lands, 5 | the play above | 0.2 MB | 0.6 s | |
| 34 | every stock map | 1.2 MB | 2.4 s | |
| 47 | the Isles and Draj as well | 1.7 MB | 3.3 s | 0.36 s |
| Wake, 2 | the play above | 0.1 MB | 0.9 s | 0.05 s |
| 21 | every number up to 69 | 0.9 MB | 4.0 s | |
| 41 | and all of the new ones | 1.7 MB | 7.3 s | 0.33 s |

**Memory** (Shattered Lands, DOSBox): just loaded, 5 or 47 visited maps leave the same room (81,600 bytes in one piece). A save takes a
place for the file's index, about 260 bytes a map, and until another screen has been open it splits the free room:
72,384 bytes in one piece with 34 maps, 69,312 with 47. So the dice log's "Memory is in pieces" line can come after
a save in a long game, with 34 maps as with 47. The inventory opened and closed four times after it and the map screen once,
and the room was whole again (83,648).

## Learned

- **An item on the pointer stays there**, through a save and a load too. The Look box's Talk did nothing with one held:
  put it in a pack first.
- **The sequel names an autosave on a new map "Area 47h"**, not by the layout's name (`ravlog.region_short`).
- **Dark Sun Recompiled for these tools**: `DS_WIDE=0`, or the wide map puts every click elsewhere.
