# A merchant who talks first and a watchman who comes at night, made in the area editor (2026-12-25)

## The merchant in Wake of the Ravager

The map was a copy of area 50 on number 53. In the area editor's **Scripts** the Preserver at 73, 85 became a **Merchant** with two
goods, and **Talk before the shop** got **Put in an example**. **Test from here**'s plan started the game (`dsloader play --ravager
FOLDER --area-test PLAN`, the save `ravager-arslan`), two squares away at 10:00.

| Step | Seen |
|---|---|
| Look, then the lips | "Looking to buy?" with both replies ([picture](img/2026-12-25-merchant-talks-wake.png)) |
| **Not today.** | The talk ends, no shop |
| **Show me your goods.** | The shop opens at once with both goods and their prices ([picture](img/2026-12-25-merchant-shop-wake.png)) |

The game heads the replies WHAT DO YOU DO? here and WHAT DO YOU SAY? in Shattered Lands; **Try the talk** does the same.

Learned: a DOSBox window of 960x720 shows the game's 320x200 at 3 across and 3.6 down, so work clicks out with both. In the title
menu 159, 110 is LOAD SAVED GAME, and 159, 130 leaves the game.

## The merchant and the watchman in Shattered Lands

A copy of Gedron on map 98, from the save `pens-after-arena`. Every step was made with the editor's own pages: a villager became the
**Merchant** as above; the mayor got the group Night watch, a visit on **Visits** (every visit, `if hour 18 6`) and one lane on
**Nightfall**, 1 square by 11 at 52, 66. **Check area** found nothing but the missing way in.

| Step | Seen |
|---|---|
| The villager's lips | "Looking to buy?" ([picture](img/2026-12-25-merchant-talks-sl.png)); **Not today.** ends it, **Show me your goods.** opens the shop ([picture](img/2026-12-25-merchant-shop-sl.png)) |
| Arrival at 16:00 | No mayor |
| `gameclock.py 19`, nobody moving | Still no mayor |
| A step over the lane | The mayor stands at 71, 48, far off the screen; the flag is set |
| A walk to him | He is there ([picture](img/2026-12-25-watchman-sl.png)) |
| `gameclock.py +7`, then over the lane | He is gone; the flag is clear |

## The watchman in Wake of the Ravager

The same on a copy of area 50, map 53: a warrior at 10, 36 as the Night watch, a lane 1 by 11 at 78, 80 (`ravwhere.py 10 37`).
Over the lane by day: nobody. `ravclock.py 19`: nobody yet. Over the lane: the warrior stands at 10, 36. `ravclock.py +7` and over
the lane: he is gone. He was seen in the game's list only, not walked to.

Learned: after a test that didn't end by itself, the next **Test from here** opens a box ("The last area test ended early"), and the
Loader follows the game only once its OK is pressed. It can lie behind the DOSBox window: then the first step goes nowhere.
`route.py` needs the map's `RGNxx.GFF` in the game's folder: copy it from the Loader's `dos/`.
