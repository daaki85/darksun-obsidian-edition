# NPC lights proposed for the trial

Placement numbers refer to the original region entity table. The pictures show the standing figures. Each row names individual placements so approving a guard does not equip every creature that shares its picture.

| Game and area | Standing figure | NPC (object / picture) | Placement at map square | Light | Equipment |
|---|---|---|---|---|---|
| SL, Slave pens (29) | ![Arena guard](ds1-90.png) | Arena guard (90 / 1484) | 22 at (67, 14) | torch | item |
| SL, Slave pens (29) | ![Templar](ds1-321.png) | Templar (321 / 980) | 115 at (84, 29) | torch | item |
| SL, Caravan camp (1A) | ![Caravan master](ds1-103.png) | Caravan master (103 / 1053) | 371 at (61, 58) | lantern | drawn only |
| SL, Caravan camp (1A) | ![Caravan guard](ds1-105.png) | Caravan guard (105 / 384) | 506 at (80, 81) | torch | drawn only |
| Ravager, Tyr (32) | ![Templar](ds2-122.png) | Templar (122 / 2420) | 61 at (102, 5) | torch | drawn only |
| Ravager, Tyr (32) | ![Caravan master](ds2-52.png) | Caravan master (52 / 2408) | 827 at (85, 93) | lantern | drawn only |
| Ravager, Tyr (32) | ![Miner](ds2-133.png) | Miner (133 / 2422) | 566 at (101, 60) | lantern | drawn only |
| Ravager, Mines, level 2 (39) | ![Miner](ds2-275.png) | Miner (275 / 2475) | 26 at (9, 5) | lantern | drawn only |

Hostile placements receive one lootable item while friendly and neutral placements receive a drawn light. NPC torches keep their fuel while the NPC owns them. Once looted and equipped by a party member, the normal 60-minute fuel rule applies. A source follows the living figure indoors or at night and goes out on death or removal. The torch radius is 20 native pixels and the lantern radius is 29.

The proposed drawing record is six bytes per visible source (two signed coordinates and a light profile stored as words). Four guards would use 24 bytes in that buffer. A lootable item also uses one record in the existing item pool. Redraw timing still needs measurement with the party’s four lights and the fixtures enabled.
