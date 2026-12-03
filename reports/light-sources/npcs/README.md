# NPC lights proposed for the trial

Placement numbers refer to the original region entity table. The pictures show the standing figures. Each row names individual placements so approving a guard does not equip every creature that shares its picture.

| Game and area | Standing figure | NPC (object / picture) | Placement at map square | Light | Loot on death |
|---|---|---|---|---|---|
| SL, Slave pens (29) | ![Arena guard](ds1-90.png) | Arena guard (90 / 1484) | 22 at (67, 14) | torch | Loader proposal |
| SL, Slave pens (29) | ![Templar](ds1-321.png) | Templar (321 / 980) | 115 at (84, 29) | torch | Loader proposal |
| SL, Caravan camp (1A) | ![Caravan master](ds1-103.png) | Caravan master (103 / 1053) | 371 at (61, 58) | lantern | None while friendly or neutral |
| SL, Caravan camp (1A) | ![Caravan guard](ds1-105.png) | Caravan guard (105 / 384) | 506 at (80, 81) | torch | None while friendly or neutral |
| Ravager, Tyr (32) | ![Templar](ds2-122.png) | Templar (122 / 2420) | 61 at (102, 5) | torch | None while friendly or neutral |
| Ravager, Tyr (32) | ![Caravan master](ds2-52.png) | Caravan master (52 / 2408) | 827 at (85, 93) | lantern | None while friendly or neutral |
| Ravager, Tyr (32) | ![Miner](ds2-133.png) | Miner (133 / 2422) | 566 at (101, 60) | lantern | None while friendly or neutral |
| Ravager, Mines, level 2 (39) | ![Miner](ds2-275.png) | Miner (275 / 2475) | 26 at (9, 5) | lantern | None while friendly or neutral |

Every approved lit placement uses a drawn source, whether the NPC is hostile, friendly or neutral. A source follows the living figure indoors or at night and goes out on death or removal. The torch radius is 20 native pixels and the lantern radius is 29.

For Daaki’s approval, have the Loader add one real torch or lantern to an approved hostile NPC’s loot when the party defeats it. Use the death and loot handling in `defilerscrolls.py` as the precedent. The two Shattered Lands placements marked “Loader proposal” are the initial loot candidates. If another approved lit NPC becomes hostile and the party defeats it, the same rule applies. A party member who equips a recovered torch uses the normal 60-minute fuel rule. This keeps the helper at the drawn-only budget and uses one existing item-pool record per eligible drop.

The proposed drawing record is six bytes per visible source (two signed coordinates and a light profile stored as words). Four guards would use 24 bytes in that buffer. A lootable item also uses one record in the existing item pool. Redraw timing still needs measurement with the party’s four lights and the fixtures enabled.
