# 2026-12-30: shadows that follow the clock, both games on Dark Sun Recompiled

**Asked**: outdoor shadows that follow the sun by day and one moon at a time by night (`DS_WIDE_SUN`, Recompiled's `runtime/wide_sun.c`; the Loader's
`sunshade.py`), seen in the running games in widescreen.

**Played** (headless, 1920x1080, zoom 3): Shattered Lands' slave pens (8:30, 16:30, 21:00), Teaquetzl (8:00, 17:00, 21:00), 1Dh (16:30), the caravan
(1Ah, 21:30), Druid's Isle (8:30), Draj's market (17:00); Wake's Tyr (9:00, 16:30) and oasis (8:00). A day and a night filmed in Teaquetzl and in Tyr (32h, 40 40).

**Seen**: shadows long and to the left in the morning, short at noon, to the right by evening, soft at night; none in rooms. A fight by the pens'
fountain kept them right into round 1. The same walk with and without them: median 4.27 and 4.77 ms a picture. Casting an area anew took 0.4 to 28 ms.

In Tyr the thieves' fight (16:30) began and stood in round 1 with the walls' and people's shadows right. Neither fight was played to its end.
The party walked out by the pens' open main gate (`pens-kurzak-door`, 8:30): the sun falls through the gap, and the shadows of the party and the walls are
right. The same gate shut, then opened by Kurzak's call
(`pens-after-arena`, `startat.py 0x29 94 38`, the clock to 8:30): right both ways, and nothing of it left on the ground. A shut gate casts no shadow.

**Learned**:

- Moving the clock in the pens brings Kurzak's timed call: jump to another area first, then set the clock.
- One mod copy for each game at a time: two dice logs on one folder refuse.
- Turn `species_enemy` off in the copy's settings: its window holds every click on a save with a ranger.
- A film of the window needs a screen larger than the window (2100x1240 for 1920x1080), cropped afterwards.
- The clock can be hurried for a film: a quarter hour each .45 s, and the docked combat log's title shows the hour.
- Wake's thieves without the walk: `ravager-after-ambush`, `startat.py --rav 0x32 123 76`, the left arrow twice for 1.5 s, then 2. (115, 74) is inside the house.
