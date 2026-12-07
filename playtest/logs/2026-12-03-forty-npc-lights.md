# Forty more NPC lights

The held trial now covers 29 Shattered Lands placements and 19 Wake of the Ravager placements. All 48 cast drawn light indoors or at night. NPC torches keep burning while the NPC carries them. On hostile defeat the game can drop one matching item. A recovered torch enters the party’s inventory with 60 minutes of fuel. [Individual placements, pictures and loot rules](../../reports/light-sources/npcs/README.md)

## Midnight in the two games

Each pair shows the original NPC at its map placement in DOSBox. The left image suppresses just that NPC’s light for one redraw. The right image restores it. The camera and party were positioned for the comparison. A Loader clock fixture selected midnight for the lighting pass independently of the time printed in the dice panel. Each crop uses the original game pixels at 3×.

![Guard at his post in the Draj slave pens, with his torch suppressed and then lit](../reviews/npc-lights/pens-guard.png)

Shattered Lands, Draj slave pens. The guard at square (90, 28) carries a 20-pixel torch. The flame at the left edge belongs to a separate source and stays lit.

![Pehtucl beside the trapped chest, with his lantern suppressed and then lit](../reviews/npc-lights/pehtucl.png)

Shattered Lands, Draj slave pens. Pehtucl is the templar beside the trapped chest. His lantern adds a 29-pixel pool at square (8, 88).

![Worker in Wyrm Belly, with his lantern suppressed and then lit](../reviews/npc-lights/wyrm-worker.png)

Shattered Lands, Wyrm Belly. The worker at (63, 5) adds one lantern centre above and to the left of the party’s lights.

![Tyrian soldier in position, with his torch suppressed and then lit](../reviews/npc-lights/tyr-soldier.png)

Wake of the Ravager, Tyr. The soldier at (94, 27) supplies the only light in this view. The native renderer counted zero centres on the left and one on the right.

## Identifying individuals

The Wyrm Belly workers occupy entries 52 and 165 in the original region. The game placed them on the square grid and loaded them as live entities 60 and 168. Another worker with the same object number, 251, loaded as entity 61. The Loader uses the authored starting square and object to learn the live entity number. The draw and loot paths share that identification as the actor walks. The regression covers the neighbouring worker walking into the vacated square. The Draj guard at original entry 110 also demonstrated the change in live play, appearing as entity 109. On a cold load, the Loader can match a moved NPC by its stock entity number or learn its live number at the authored square. A moved NPC whose number has also changed can remain dark until that identification is available.

## Busiest real areas

Across the full placement census, Wyrm Belly and the Crypt expedition have the largest local clusters in their respective games. The count uses a 400×280 rectangle around the native 320×200 view, the placed fixtures and elementals with trial profiles, the approved NPC starting positions, and four party lights. The native renderer admitted all 16 and nine centres respectively. Wyrm Belly contributed twelve candle wicks at camera (1608, 1296). The Crypt contributed three candle stands and two coal bowls at (1120, 1296). All four party members carried lanterns in both scenes. The approved workers and Draxans stand elsewhere in these areas. Every world source retained its original position.

The control keeps the four party lanterns on. The comparison enables all world sources. Centres at the viewport border still enter the native draw list, including some whose pool falls outside the displayed pixels. These scenes occupy 96 and 54 bytes of the existing 384-byte centre buffer. The additional placements add no guest allocation or helper entries.

Each run requested 31 redraws per block in control, all lights, all lights, control order. Times below measure the native redraw request through acknowledgment, including host scheduling. DOSBox used 35,000 fixed cycles. The two block medians for each setting are shown independently so timing variation stays visible.

| Game, area and runtime | Centres | Four lanterns (ms) | All lights (ms) | Difference¹ |
|---|---:|---:|---:|---:|
| Shattered Lands, Wyrm Belly, DOSBox | 4 → 16 | 63.7, 46.4 | 66.1, 59.3 | +7.7 ms |
| Shattered Lands, Wyrm Belly, Recompiled | 4 → 16 | 15.6, 14.5 | 15.3, 15.9 | +0.5 ms |
| Wake of the Ravager, Crypt, DOSBox | 4 → 9 | 100.1, 98.9 | 101.4, 98.8 | +0.5 ms |
| Wake of the Ravager, Crypt, Recompiled | 4 → 9 | 28.9, 26.8 | 29.4, 28.2 | +1.0 ms |

¹ Difference between the means of the two block medians. The timings describe these camera positions and this host. Where the difference is smaller than the spread between control blocks, the measurement cannot resolve a per-light cost.
