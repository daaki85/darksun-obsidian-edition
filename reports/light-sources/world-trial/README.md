# World lights at midnight

[The 48 approved NPC lights, midnight pictures and redraw timings](../../../playtest/logs/2026-12-03-forty-npc-lights.md)

DOSBox, with the Loader clock set to midnight. Each pair shows the same spot with world lights switched off (left) and on (right). The camp has a single exposure. The camera was positioned for the captures. The games ran at 320×200. On the staged slave-pens screens the source being compared is close to the horizontal centre, above the dice panel. For pictures 255, 260, 206, 208, 790 and 882 the test script gave a spawnable prop the original scenery graphic. This allowed each picture and its native light profile to be viewed in the same area. The wall torch 140, raised bowls and Ravager scenery were captured at their map placements.

![Original fire elemental in Shattered Lands region 1B at midnight, with its pool suppressed and restored](sl-elemental-1b.png)

Shattered Lands, region 1B at fixture midnight. A scripted region entrance loaded the original actors. The fire elemental in the middle is picture 1077, live thing 38 at camera (136, 56). Suppressing just its pool took the native draw list from four centres to three. Restoring it added the warm centre at (160, 103). The three neighbouring pools stay on in both pictures.

![Shattered Lands, slave pens. The 20-pixel pool is centred on the burning wall torch, picture 140. The four party lanterns stay lit in both views.](slwall-original.png)

Shattered Lands, slave pens. The 20-pixel pool is centred on the burning wall torch, picture 140. The four party lanterns stay lit in both views.

![Shattered Lands, slave pens. The flames in the raised bowls light the tent fronts.](sl-bowl.png)

Shattered Lands, slave pens. The flames in the raised bowls light the tent fronts.

![Shattered Lands, slave pens. Native wall flame, picture 255, placed by the test script.](staged-255.png)

Shattered Lands, slave pens. Native wall flame, picture 255, placed by the test script.

![Shattered Lands, slave pens. Native coal tripod, picture 532, placed by the test script.](staged-532.png)

Shattered Lands, slave pens. Native coal tripod, picture 532, placed by the test script.

![Shattered Lands, slave pens. Native open fire, picture 260, placed by the test script.](staged-260.png)

Shattered Lands, slave pens. Native open fire, picture 260, placed by the test script.

![Shattered Lands, slave pens. Native candlestick, picture 206, placed by the test script.](staged-206.png)

Shattered Lands, slave pens. Native candlestick, picture 206, placed by the test script.

![Shattered Lands, slave pens. Native candlestick, picture 208, placed by the test script.](staged-208.png)

Shattered Lands, slave pens. Native candlestick, picture 208, placed by the test script.

![Shattered Lands, slave pens. Native candelabrum, picture 790, placed by the test script.](staged-790.png)

Shattered Lands, slave pens. Native candelabrum, picture 790, placed by the test script.

![Shattered Lands, slave pens. Native candle, picture 882, placed by the test script.](staged-882.png)

Shattered Lands, slave pens. Native candle, picture 882, placed by the test script.

![Shattered Lands, slave pens. Native candle stand, picture 1033, placed by the test script.](staged-1033.png)

Shattered Lands, slave pens. Native candle stand, picture 1033, placed by the test script.

![Shattered Lands, slave pens. Native wick, picture 1705, placed by the test script.](staged-1705.png)

Shattered Lands, slave pens. Native wick, picture 1705, placed by the test script.

![Shattered Lands, slave pens. Native wick, picture 1810, placed by the test script.](staged-1810.png)

Shattered Lands, slave pens. Native wick, picture 1810, placed by the test script.

![Shattered Lands, slave pens. Native fire elemental, picture 1077, placed by the test script.](staged-1077.png)

Shattered Lands, slave pens. Native fire elemental, picture 1077, placed by the test script.

![Wake of the Ravager, Zorani’s camp. The embers in front of Zorani give a small warm pool.](zorani.png)

Wake of the Ravager, Zorani’s camp. The embers in front of Zorani give a small warm pool.

![Crypt candle stand, picture 3121.](crypt-3121.png)

Crypt candle stand, picture 3121.

![Crypt coal bowl, picture 3818.](crypt-3818.png)

Crypt coal bowl, picture 3818.

![Crypt coal bowl, picture 3819.](crypt-3819.png)

Crypt coal bowl, picture 3819.

![Crypt coal bowl, picture 3820.](crypt-3820.png)

Crypt coal bowl, picture 3820.

![Crypt candle stand, picture 3821.](crypt-3821.png)

Crypt candle stand, picture 3821.

![Crypt candle stand, picture 3822.](crypt-3822.png)

Crypt candle stand, picture 3822.

![Wake of the Ravager, picture 2540. The ordinary fire elementals are moving between the exposures.](fire-elemental.png)

Wake of the Ravager, picture 2540. The ordinary fire elementals are moving between the exposures.

![Wake of the Ravager, picture 2557. The larger elemental lights the ground beneath its body.](greater-elemental.png)

Wake of the Ravager, picture 2557. The larger elemental lights the ground beneath its body.

![Wake of the Ravager, Alliance kitchen in region 3A. The glow starts below the kettle.](real-kettle.png)

Wake of the Ravager, Alliance kitchen in region 3A. The glow starts below the kettle.

![Wake of the Ravager, region 33. Hot brazier 3015 lights the ground under the bowl.](real-brazier.png)

Wake of the Ravager, region 33. Hot brazier 3015 lights the ground under the bowl.

## Midnight cave transition

The party crossed from Humbleton Forest into Ptar’s cave through the game’s entrance prompt. The forest uses the blue outdoor palette. The arrival square (20, 20) uses the warm indoor palette.

![humbleton forest](humbleton-forest.png)

![humbleton cave](humbleton-cave.png)

## Crowded redraws

Each measurement timed the game acknowledging a requested map redraw. Four actual party lanterns were visible throughout. The comparison enabled the room’s fixtures and assigned torch or lantern profiles to additional visible draw records to simulate a lit crowd. No humanoid received equipment. Each block gives the median of 15 redraws. The order was off, on, on, off.

| Runtime and location | Centres with four lanterns / with crowd | Off, ms | On, ms | On, ms | Off, ms |
|---|---:|---:|---:|---:|---:|
| DOSBox, SL slave pens | 4 / 13 | 63.2 | 82.8 | 96.6 | 107.8 |
| DOSBox, Ravager Crypt | 4 / 10 | 133.0 | 142.1 | 134.8 | 125.0 |
| Recompiled, Ravager templar offices in Tyr | 4 / 8 | 84.8 | 88.0 | 74.0 | 71.6 |
| Recompiled, SL slave pens | 4 / 12 | 14.3 | 14.5 | 13.8 | 14.1 |

The two medians in the Recompiled pens stayed within 0.5 ms of the baseline. In the DOSBox Crypt the paired averages increased by 9.45 ms, and in Recompiled Tyr they increased by 2.8 ms. The 44.6 ms spread between baseline blocks in the DOSBox pens exceeds the change with fixtures. Those samples cannot establish a reliable incremental cost there. The host was shared during these runs.

The active area reserves 640 bytes for 320 two-byte thing records. The visible list reserves 384 bytes for 64 six-byte centres. Each additional lit NPC would occupy one of these centres while visible. An NPC’s presence would not grow either allocation. A real loot drop would use one slot in the game’s item pool.
