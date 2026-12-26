# NPC lights for the held trial

The [same-area reload and loot checks](../../../playtest/logs/2026-12-04-npc-light-loads.md) record how the Loader follows these placements through a save, a walk and combat.


## Eight approved placements

Placement numbers refer to the original region entity table. The pictures show the standing figures. Each row names individual placements so approving a guard does not equip every creature that shares its picture.

| Game and area | Standing figure | NPC (object / picture) | Placement at map square | Light | Loot on death |
|---|---|---|---|---|---|
| SL, Slave pens (29) | ![Arena guard](ds1-90.png) | Arena guard (90 / 1484) | 22 at (67, 14) | torch | Torch on hostile defeat |
| SL, Slave pens (29) | ![Templar](ds1-321.png) | Templar (321 / 980) | 115 at (84, 29) | torch | Torch on hostile defeat |
| SL, Caravan camp (1A) | ![Caravan master](ds1-103.png) | Caravan master (103 / 1053) | 371 at (61, 58) | lantern | None while friendly or neutral |
| SL, Caravan camp (1A) | ![Caravan guard](ds1-105.png) | Caravan guard (105 / 384) | 506 at (80, 81) | torch | None while friendly or neutral |
| Ravager, Tyr (32) | ![Templar](ds2-122.png) | Templar (122 / 2420) | 61 at (102, 5) | torch | None while friendly or neutral |
| Ravager, Tyr (32) | ![Caravan master](ds2-52.png) | Caravan master (52 / 2408) | 827 at (85, 93) | lantern | None while friendly or neutral |
| Ravager, Tyr (32) | ![Miner](ds2-133.png) | Miner (133 / 2422) | 566 at (101, 60) | lantern | None while friendly or neutral |
| Ravager, Mines, level 2 (39) | ![Miner](ds2-275.png) | Miner (275 / 2475) | 26 at (9, 5) | lantern | None while friendly or neutral |

Every approved lit placement uses a drawn source, whether the NPC is hostile, friendly or neutral. A source follows the living figure indoors or at night and goes out on death or removal. The torch radius is 20 native pixels and the lantern radius is 29.

When an approved NPC fights against the party, the Loader stages one matching light in its pack for the native death drop, following the defiler-scroll rule. The game decides hostility during the fight. A party member can loot and use the recovered item. A dropped torch starts with 60 game minutes. NPC ownership consumes no fuel.

## Forty additional approved placements

All forty below are enabled alongside the first eight. The tables below give the original figure, region entity number and starting square. A torch marks a lookout or patrol assignment. A lantern suits a stationary post, tools or reading. These are the approved light assignments. In particular, Gedron’s two villagers and Humbleton’s two traders would take a village-watch shift. Their existing names and movement scripts stay the same.

Pehtucl is the templar by the trapped chest in the Draj slave pens (placement 369, object 37). He carries the lantern. The other templar at placement 115 carries a torch. Both count toward the four lit NPCs in the pens. Urik has no playable city or gate in the two region inventories. The Urik expedition in Ravager’s Crypt is already dead. The two living Draxans in the trial for the Crypt are separate placements.

### Shattered Lands

| Area (hex) | Standing figure | NPC (object / picture) | Placement at square | Light | Loot |
|---|---|---|---|---|---|
| Gedron (03) | ![Villager](ds1-116.png) | Villager (116 / 150) | 196 at (29, 32) | lantern | Drawn only while friendly or neutral |
| Gedron (03) | ![Villager](ds1-116.png) | Villager (116 / 150) | 394 at (94, 64) | torch | Drawn only while friendly or neutral |
| Teaquetzl (0B) | ![Lt. Kwerin](ds1-113.png) | Lt. Kwerin (113 / 559) | 105 at (59, 23) | lantern | Drawn only while friendly or neutral |
| Teaquetzl (0B) | ![Guard](ds1-197.png) | Guard (197 / 424) | 384 at (51, 90) | torch | Drawn only while friendly or neutral |
| Teaquetzl (0B) | ![Guard](ds1-115.png) | Guard (115 / 424) | 390 at (56, 92) | torch | Drawn only while friendly or neutral |
| Draj slave pens (29) | ![Guard](ds1-293.png) | Guard (293 / 1781) | 110 at (90, 28) | torch | Torch on hostile defeat |
| Draj slave pens (29) | ![Templar](ds1-37.png) | Pehtucl, Templar (37 / 980) | 369 at (8, 88) | lantern | Lantern on hostile defeat |
| Cedrilte (1F) | ![Villager](ds1-73.png) | Villager (73 / 424) | 198 at (111, 53) | lantern | Drawn only while friendly or neutral |
| Cedrilte (1F) | ![Castle Guard](ds1-55.png) | Castle Guard (55 / 246) | 267 at (102, 73) | torch | Torch on hostile defeat |
| Arant’s camp (04) | ![Arant's Guard](ds1-82.png) | Arant's Guard (82 / 246) | 140 at (90, 29) | torch | Drawn only while friendly or neutral |
| Arant’s camp (04) | ![Arant's Guard](ds1-82.png) | Arant's Guard (82 / 246) | 223 at (73, 39) | torch | Drawn only while friendly or neutral; on watch at night (added 2026-12-22) |
| Arant’s camp (04) | ![Lazy guard](ds1-267.png) | Lazy guard (267 / 246) | 362 at (86, 69) | lantern | Drawn only while friendly or neutral |
| Wagon train (08) | ![Wagon Guard](ds1-94.png) | Wagon Guard (94 / 48) | 470 at (16, 84) | torch | Torch on hostile defeat |
| Wagon train (08) | ![Wagon Guard](ds1-94.png) | Wagon Guard (94 / 48) | 509 at (18, 92) | lantern | Lantern on hostile defeat |
| Elven caravan camp (1A) | ![Caravan Guard](ds1-204.png) | Caravan Guard (204 / 384) | 526 at (73, 87) | torch | Drawn only while friendly or neutral |
| Elven slaver camp (14) | ![Slaver Guard](ds1-123.png) | Slaver Guard (123 / 246) | 84 at (57, 12) | torch | Drawn only while friendly or neutral |
| Elven slaver camp (14) | ![Slaver Guard](ds1-123.png) | Slaver Guard (123 / 246) | 290 at (50, 45) | torch | Drawn only while friendly or neutral |
| Elven slaver camp (14) | ![Templar](ds1-131.png) | Templar (131 / 980) | 257 at (22, 40) | lantern | Drawn only while friendly or neutral |
| Tara’s castle (1C) | ![Castle Guard](ds1-55.png) | Castle Guard (55 / 246) | 121 at (72, 66) | torch | Torch on hostile defeat |
| Tara’s castle (1C) | ![Castle Guard](ds1-55.png) | Castle Guard (55 / 246) | 197 at (65, 88) | lantern | Lantern on hostile defeat |
| Hot springs (23) | ![Guard](ds1-98.png) | Guard (98 / 1484) | 159 at (74, 65) | torch | Torch on hostile defeat |
| Hot springs (23) | ![Templar](ds1-34.png) | Templar (34 / 980) | 170 at (62, 68) | lantern | Lantern on hostile defeat |
| Wyrm Belly (0E) | ![Worker](ds1-251.png) | Worker (251 / 48) | 52 at (63, 5) | lantern | Drawn only while friendly or neutral |
| Wyrm Belly (0E) | ![Worker](ds1-251.png) | Worker (251 / 48) | 165 at (124, 25) | lantern | Drawn only while friendly or neutral |
| Dagolar’s tunnels (27) | ![Dagolar Guard](ds1-100.png) | Dagolar Guard (100 / 1484) | 297 at (46, 64) | torch | Drawn only while friendly or neutral |
| Dagolar’s tunnels (27) | ![Dagolar Guard](ds1-100.png) | Dagolar Guard (100 / 1484) | 399 at (121, 82) | lantern | Drawn only while friendly or neutral |

### Wake of the Ravager

| Area (hex) | Standing figure | NPC (object / picture) | Placement at square | Light | Loot |
|---|---|---|---|---|---|
| Tyr (32) | ![Tyrian Soldier](ds2-136.png) | Tyrian Soldier (136 / 2421) | 296 at (94, 27) | torch | Drawn only while friendly or neutral |
| Humbleton (01) | ![Branch](ds2-105.png) | Branch (105 / 650) | 187 at (66, 9) | lantern | Drawn only while friendly or neutral |
| Humbleton (01) | ![Sureshot](ds2-103.png) | Sureshot (103 / 2455) | 214 at (80, 10) | lantern | Drawn only while friendly or neutral |
| Veiled Alliance headquarters (33) | ![VA Guard](ds2-166.png) | VA Guard (166 / 2412) | 235 at (11, 34) | torch | Drawn only while friendly or neutral |
| Veiled Alliance headquarters (33) | ![VA Guard](ds2-165.png) | VA Guard (165 / 2419) | 288 at (13, 36) | lantern | Drawn only while friendly or neutral |
| Kalak’s Pyramid (34) | ![Templar](ds2-519.png) | Templar (519 / 2427) | 55 at (118, 6) | torch | Drawn only while friendly or neutral |
| Kalak’s Pyramid (34) | ![Templar](ds2-505.png) | Templar (505 / 2427) | 544 at (50, 59) | lantern | Drawn only while friendly or neutral |
| Mines, level 2 (39) | ![Miner](ds2-274.png) | Miner (274 / 2429) | 61 at (9, 9) | lantern | Drawn only while friendly or neutral |
| Mines, level 2 (39) | ![Switchman](ds2-277.png) | Switchman (277 / 2436) | 588 at (65, 79) | lantern | Drawn only while friendly or neutral |
| Zorani’s camp area (3B) | ![Guard](ds2-476.png) | Guard (476 / 2458) | 142 at (88, 31) | torch | Torch on hostile defeat |
| Zorani’s camp area (3B) | ![Guard](ds2-472.png) | Guard (472 / 2459) | 390 at (10, 74) | lantern | Drawn only while friendly or neutral |
| Yuan-ti tunnels (37) | ![Warrior](ds2-458.png) | Warrior (458 / 2419) | 230 at (43, 86) | torch | Drawn only while friendly or neutral |
| Yuan-ti tunnels (37) | ![Warrior](ds2-460.png) | Warrior (460 / 2422) | 238 at (38, 91) | lantern | Drawn only while friendly or neutral |
| Crypt expedition (43) | ![Draxan](ds2-206.png) | Draxan (206 / 2428) | 206 at (45, 27) | torch | Drawn only while friendly or neutral |
| Crypt expedition (43) | ![Draxan](ds2-200.png) | Draxan (200 / 2427) | 796 at (35, 87) | lantern | Drawn only while friendly or neutral |

The loot column reflects each creature’s initial side. Scripted hostility can change it. A hostile defeat yields one light in either game. A friendly or neutral encounter yields no item.

## Per-area drawing budget

These are upper bounds for the named areas. Each row includes all four party lights and every placed fixture or fire elemental with a trial profile, even when the fixtures are on opposite sides of the map or currently cold. Movement can change which sources share a view. The renderer keeps only visible centres, up to 64. The local peak counts starting coordinates inside the busiest 400×280 map-pixel rectangle (the 320×200 view plus the renderer’s 40-pixel border), with four party lights added. Actors can move and the sprite anchor can shift the edge of a pool. The last column shows how much of its 384-byte buffer those records would occupy simultaneously.

| Game and area | Fixtures | Elementals | NPCs, first eight + additional forty | Local peak | Area ceiling including party | Bytes at ceiling |
|---|---:|---:|---:|---:|---:|---:|
| SL, Gedron (03) | 15 | 0 | 0 + 2 | 8 | 21 | 126 |
| SL, Teaquetzl (0B) | 11 | 0 | 0 + 3 | 7 | 18 | 108 |
| SL, Draj slave pens (29) | 19 | 0 | 2 + 2 | 10 | 27 | 162 |
| SL, Cedrilte (1F) | 5 | 0 | 0 + 2 | 6 | 11 | 66 |
| SL, Arant’s camp (04) | 5 | 0 | 0 + 3 | 10 | 12 | 72 |
| SL, Wagon train (08) | 0 | 0 | 0 + 2 | 6 | 6 | 36 |
| SL, Elven caravan camp (1A) | 3 | 0 | 2 + 1 | 7 | 10 | 60 |
| SL, Elven slaver camp (14) | 1 | 0 | 0 + 3 | 6 | 8 | 48 |
| SL, Tara’s castle (1C) | 28 | 0 | 0 + 2 | 9 | 34 | 204 |
| SL, Hot springs (23) | 0 | 0 | 0 + 2 | 6 | 6 | 36 |
| SL, Wyrm Belly (0E) | 24 | 0 | 0 + 2 | 16 | 30 | 180 |
| SL, Dagolar’s tunnels (27) | 17 | 0 | 0 + 2 | 10 | 23 | 138 |
| Ravager, Tyr (32) | 0 | 0 | 3 + 1 | 5 | 8 | 48 |
| Ravager, Humbleton (01) | 0 | 0 | 0 + 2 | 6 | 6 | 36 |
| Ravager, Veiled Alliance headquarters (33) | 1 | 0 | 0 + 2 | 6 | 7 | 42 |
| Ravager, Kalak’s Pyramid (34) | 0 | 0 | 0 + 2 | 5 | 6 | 36 |
| Ravager, Mines, level 2 (39) | 0 | 0 | 1 + 2 | 6 | 7 | 42 |
| Ravager, Zorani’s camp area (3B) | 1 | 0 | 0 + 2 | 5 | 7 | 42 |
| Ravager, Yuan-ti tunnels (37) | 0 | 0 | 0 + 2 | 6 | 6 | 36 |
| Ravager, Crypt expedition (43) | 14 | 0 | 0 + 2 | 9 | 20 | 120 |

The Loader supplies two bytes per map thing in the world trial’s 640-byte table. Each visible NPC takes one six-byte centre in the existing buffer. The additional conventional, upper and helper-segment memory attributable to all 48 approved placements is **0 bytes in DOSBox and Recompiled**. A hostile drop consumes one existing game item record. The trial retains the memory pass’s segment margins of 1,072 bytes in SL and 1,568 in Ravager. [Memory budget](../../memory-pass-2026-12-03.md)

[Midnight photographs and redraw timings from the busiest approved areas](../../../playtest/logs/2026-12-03-forty-npc-lights.md)

The earlier crowd benchmark timed 15 requested redraws per block in off/on/on/off order with four party lanterns visible. The values below are averages of the two block medians. The added sources included native fixtures and torch or lantern profiles on visible actors used as a crowd fixture. They measure the renderer used by this proposal. The results below are the earlier crowd-fixture measurements.

| Runtime and crowd | Centres before → after | Redraw before → after |
|---|---:|---:|
| DOSBox, slave pens | 4 → 13 | 85.5 → 89.7 ms |
| Recompiled, slave pens | 4 → 12 | 14.2 → 14.2 ms |
| DOSBox, Ravager Crypt | 4 → 10 | 129.0 → 138.5 ms |
| Recompiled, Tyr templar offices | 4 → 8 | 78.2 → 81.0 ms |

The DOSBox pens baseline varied by 44.6 ms between blocks, so it cannot resolve the cost of an individual guard. The census totals also exceed the tested visible crowd in some areas. Linear extrapolation would overstate what the timings establish. [Raw measurements and scenes](https://github.com/daaki85/darksun-obsidian-edition/blob/297dfb7c/reports/light-sources/world-trial/README.md#crowded-redraws)
