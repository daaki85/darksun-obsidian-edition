# Light sources in Shattered Lands and Wake of the Ravager

## The three carried lights

Left to right in each strip are the fueled torch, hooded lantern and Eternal Light Coin. Their outer radii are **20, 29 and 40 native map pixels** (30, 44 and 60 since 2026-12-08). The torch and lantern give warm light. The coin gives blue-white light. Each character uses their widest equipped source. Across characters, a bright centre survives overlap with a faint outer band.

![Shattered Lands, three pools at the same spot](sl-radii.png)

*Shattered Lands, slave pens at midnight. K’ratchek keeps the torch equipped while the fixture adds the lantern, then the coin. Look at the light on the masonry around the party.*

![Wake of the Ravager, three pools at the same spot](rav-radii.png)

*Wake of the Ravager, Tyr at midnight. Thy’rokh wears the three sources cumulatively in the same order. The cool pool reaches farther along the street.*

Both DOSBox runs used the rebuilt helper, the Loader and a disposable clock and equipment fixture. The equipment bytes changed from torch to lantern to coin with the earlier lights still worn. The shots are enlarged from the 320×200 raster with nearest-neighbour scaling.

## Environmental sources to try first

| Game and place | Asset evidence | Proposed behaviour |
| --- | --- | --- |
| Shattered Lands, slave pens and other settlements | Torch object 1233, picture 140, has 59 placements. Picture 255 shows a burning wall torch in regions 04 and 05. | Centre a 20-pixel warm pool on the flame. An empty bracket gets no pool. |
| Shattered Lands, upper castle and slave pens | Raised coal bowls and open-flame braziers have distinct pictures. Picture 870 occurs nine times in region 27 and three times in the pens. The coal tripod, picture 532, also occurs under two object IDs. | Start with the burning bowls. Place the centre at bowl height. Give banked coals a smaller, dimmer pool. |
| Shattered Lands, camps and rooms | Open fire 260 occurs in regions 04, 14 and 1E. Pictures 206, 208, 790, 882, 1033, 1705 and 1810 depict candles or candelabra. | Give the open fire a lantern-sized pool. Test a smaller pool for a visible lit wick, checking each candle variant at game size first. |
| Ravager, Zorani’s camp | Object 3533, picture 2569, shows live coals near Zorani in region 3B. Objects 1317 and 3119 share the “Campfire” name and picture 648, a stone ring with dark fuel in the first frame. | Light the coals. Leave the cold ring dark unless a lit state is established. Zorani’s own figure, picture 2570, needs no duplicate pool. |
| Ravager, temple and Crypt | Six smoking braziers flank Tantris’s throne, pictures 2732 and 2733. The Crypt has eight coal bowls, pictures 3818–3820, and six candle stands, pictures 3121, 3821 and 3822. | Centre a small warm pool on live coals or lit wicks. Check the temple bowls for visible heat before treating smoke alone as a source. |
| Ravager, Alliance kitchen and region 33 | The soup kettle, picture 3343, has a glowing burner. Object 3015, picture 1162, shows a hot brazier. | Anchor the light under the kettle and inside the brazier. The cooking pot and the room’s occupants should keep separate identities. |

![Shattered Lands wall torch and three braziers](sl-fixtures.png)

*Shattered Lands, slave pens. The camera fixture centres the left view on torch object 1233 at (1060, 291) and the right view on brazier object 9716 at (1612, 295). These captures show the existing fixtures before environmental pools are added.*

![Zorani and the fixed fire bed at noon and midnight](rav-camp.png)

*Wake of the Ravager, region 3B, noon and midnight by clock fixture. The Roost travel fixture brought the party to the camp. The group walked west (left) before both captures. Zorani sits at (1481, 1204), and the coal bed remains at (1469, 1210) in front of him. The red embers stay visible at midnight. This is the current appearance before adding a pool.*

Existing play captures show the castle and temple brazier placements and the Crypt stands at game scale. [Temple and castle views](../ravager-furniture/README.md#els-temple) · [Crypt play notes](../../playtest/logs/2026-11-28-ravager-crypt-shackles.md)

Large luminous surfaces need a separate treatment. Ravager pictures 2805–2807 are adjoining parts of a glowing channel. A pool on every piece would produce a row of bright spots and increase drawing cost. Its ore panels change colour when used (GPL 79). Shattered Lands’ Door of Eyes flashes during an encounter (GPL 47). A persistent circular source would give the wrong result for both scripts.

## NPCs and creatures

**Fire elementals are the first mobile candidates.** Shattered Lands uses picture 1077 for the Fire Elemental and Lesser Fire Elemental, with 22 placements in region 1B. Ravager uses pictures 2540 and 2557 for its ordinary and greater forms. Test a warm pool centred on the visible body that follows movement and disappears on removal, dismissal or death.

**A humanoid needs evidence of a light they carry.** I checked the stock item records inside all 291 Shattered Lands and 352 Ravager creature definitions against the games’ named torches, lamps, candles, campfires and braziers. None had one of those named items. A dialogue search of all 250 and 350 GPL and MAS scripts respectively yielded accounts of lamps and campfires, and temporary effects such as Dagolar’s eyes glowing during his attack. I found no basis for issuing a permanent light to all guards, merchants or miners. If a specific NPC receives a torch later, tie the pool to that NPC’s equipped, fueled item and let it follow a transfer of ownership.

**Fire names need a pose check.** Ravager’s Firegazer shares picture 2452 with three other people. The Aurumvorax has golden fur. A Fire Drake breathing fire can light an attack without lighting its whole body at rest. Check the Fire Eel above and below ground before assigning any persistent light.

## Inventory and limits

I walked every entity placement in all 33 Shattered Lands and 20 Ravager region files, including the FF holding region (Limbo). I resolved the object IDs to their stock picture IDs, grouped repeated art, inspected each distinct first-frame thumbnail, and enlarged the candidate fixtures. Ravager’s placement counts include its Loader region corrections. The inventories give object IDs, region counts in hexadecimal, actor names where present and a review decision. They include Limbo-only art so a stored spell effect or unused prop can be distinguished from an object on a playable map.

| Game | Placement records | Distinct objects | Distinct pictures | Inventory |
| --- | ---: | ---: | ---: | --- |
| Shattered Lands | 13,028 | 2,775 | 2,287 | [Picture inventory](ds1-inventory.csv) |
| Wake of the Ravager | 13,559 | 4,479 | 3,002 | [Picture inventory](ds2-inventory.csv) |

The [candidate placement ledger](candidate-placements.csv) gives the region, entity index, map coordinates and elevation for the 346 entries singled out above and in the inventories.

The census covers placed entities. Baked floor art, later animation frames and event-only changes can reveal additional sources. The two new play captures verify carried equipment. Environmental and NPC entries above are recommendations. Before enabling them, play a crowded room with all four party lights, check light and shadow after the camera scrolls, and measure the redraw cost against the same room with only the party lights.
