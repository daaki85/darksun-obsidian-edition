# Following a lit NPC through a load

The slave-pens guard, the Wyrm Belly worker and the Tyrian soldier kept their own lights when DOSBox loaded them away from home. Their same-object neighbours stayed dark. The trial used disposable native saves, the prepared region files and the Loader's ordinary light and hostile-loot passes.

## What the games save

In both games, GFF chunk `SAVE 1` contains the 320 map records. The word at +1 identifies an entry in the current entity table. `SAVE 8` contains that table. For a loaded actor its coordinates are its current map position and its last word points back to its map thing. For example, the pens save contained (1448, 456) and thing 256 where the authored ETAB held (1449, 454) and object −293. The Tyr save held (1512, 440) and thing 38 where the authored row held (1518, 439) and object 136. Loading can sort the table again.

`SAVE 3` links each thing to its creature index, as the live game's `combatant_creature` does. The pens guard was creature 8 in fifteen separate pens saves. His thing number ranged from 26 to 295 and his entity number from 106 to 114. The Tyr soldier was creature 14 in ten Tyr saves with entity numbers from 296 to 304. In Wyrm Belly, the five workers had identical creature-record bytes, including names. The guards' and soldiers' differing inventory-list heads were mutable. None of those record fields provides an authored placement number.

| Area and object | Authored ETAB entries | Corresponding creature indices |
| --- | --- | --- |
| Shattered Lands, Draj slave pens, guard 293 | 110, 112 | 8, 9 |
| Shattered Lands, Wyrm Belly, worker 251 | 21, 52, 54, 72, 165 | 5, 6, 7, 8, 11 |
| Wake of the Ravager, Tyr, soldier 136 | 296, 307 | 14, 15 |

The Loader checks that the prepared ETAB contains the expected rows for that object and that every original creature index is present. Once confirmed, the roster survives a death or a scripted reinforcement during the visit. It reads prepared region copies first. The pens copy includes Kalzith at row 410. The Castle Guard at row 121 of region 1C already has a private object, 2560, for his equipment. The resolver also recognises a save carrying his stock object 55.

For an object appearing once in the region, the actor can be anywhere. For other shared objects the Loader pairs unbound creatures with their mutually nearest unbound home squares, including the homes of unlit neighbours. An unresolved tie stays dark. A partial group is reconsidered when more creatures appear. Within a visit, the light follows the bound creature as it walks or its entity number changes. The dice log's party-change or backward-clock signal clears the bindings even when the region is the same. Distances alone cannot recover a historical identity when indistinguishable twins have already exchanged places before a first observation.

## The two same-area reloads

The position fixture edited disposable copies of a native save to put the target one square east of home and, for the first F2 load, one square south as well. Both loads used the same party and region. Reading the live positions distinguished an actual load from merely dismissing the window. The clock fixture supplied midnight, and a camera and party-position fixture brought each original actor into view. The reported light came from the published native light table.

| Actor | First loaded position in map pixels | Second loaded position | Pool |
| --- | --- | --- | --- |
| Pens guard, creature 8 | (1464, 472) | (1464, 456) | Torch. Creature 9 stayed dark. |
| Wyrm Belly worker, creature 6 | (1032, 104) | (1032, 88) | Lantern. Creature 7 stayed dark even when its entity word took the lit worker's earlier value. |
| Tyr soldier, creature 14 | (1528, 456) | (1528, 440) | Torch. Creature 15 stayed dark. |

![The displaced pens guard in Shattered Lands](img/2026-12-04-load-pens.png)

Shattered Lands, pens at fixture midnight. The lit guard is one square east of his authored column.

![The displaced Wyrm Belly worker in Shattered Lands](img/2026-12-04-load-wyrm.png)

Shattered Lands, Wyrm Belly at fixture midnight. The approved worker carries the lantern away from his home square.

![The displaced Tyrian soldier in Wake of the Ravager](img/2026-12-04-load-tyr.png)

Wake of the Ravager, Tyr at fixture midnight. The soldier's torch lights the tiled floor.

## From equipment to the body

The combat fixtures brought the selected enemies into melee reach and reduced their remaining HP to one after their real torch was staged. Normal game attacks delivered the killing blows. The probe followed the allocated item number through the native item lists.

- **Shattered Lands, fountain ambush.** The hostile guard (object 293, thing 39, creature 8) received torch 264. His equipment list 472 held it once. After his death it occurred once in list 453, inside container item 266 on map thing 151, with 60 minutes. His twin, creature 9, remained alive at 50 HP with no torch. The scripted reinforcement, creature 31, also carried no torch. The remaining torch, item 262, belonged to the templar.
- **Wake of the Ravager, Tyr.** The soldier (object 136, thing 38, creature 14) received torch 233. After his death it occurred once in list 465, inside container item 235 on thing 79, with 60 minutes. His twin, creature 15, remained alive at 70 HP without a torch. A separate hostile NPC held torch 234.

The Tyr kill was first recorded before the final change for surplus same-object reinforcements. On that revision and on the final revision, creature 14 received torch 233 after the two reloads and his twin received none. The fountain kill and the surviving reinforcement scan used the final revision.
