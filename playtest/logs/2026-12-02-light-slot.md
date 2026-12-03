# Inventory light square, 2 December 2026

Shattered Lands and Wake of the Ravager both use WIND 13500. The new 18×18 form sits at (57, 141), below the waist. Both installed RESOURCE.GFF files already use APFM 11242 at (245, 80), and both contain APFMs through 11270. The first free form above that range is **11271**. With the stock arithmetic it corresponds to square 59 and item slot byte 55. The pack still occupies item slots 14–25. The recess and the muted lantern silhouette use colours from each game’s empty-square pictures.

| Native inventory capture | 1× | 3× |
|---|---|---|
| Gerakis, Shattered Lands, after the arena | [320×200](../reviews/light-slot/shattered-lands-1x.png) | [960×600](../reviews/light-slot/shattered-lands-3x.png) |
| Thy’rokh, Wake of the Ravager, after the ambush | [320×200](../reviews/light-slot/ravager-1x.png) | [960×600](../reviews/light-slot/ravager-3x.png) |

Captured the open inventories from DOSBox, removed the display’s vertical aspect stretch, and enlarged the 3× versions by nearest neighbour. Both show the empty square. The 10× crops show the lantern ink against the recess in [Shattered Lands](../reviews/light-slot/shattered-lands-slot-10x.png) and [Ravager](../reviews/light-slot/ravager-slot-10x.png).

The dedicated slot is for the hooded lantern, which hangs at the hip. A torch still needs a hand. The Eternal Coin stays at the neck.

Legacy torches in either hand and lanterns at the waist continue to illuminate the carrier. The torch still consumes fuel. The coin works at the neck. These checks use the item’s picture and slot byte, leaving the save layout intact.

## Native inventory work

Opening the window registers inventory callbacks only for APFM 11216–11241. Shattered Lands allocates 96 bytes at file offset 6C30Ah for the 48-word square map. At 6D813h it clears the 26 worn and pack entries from square 4; other ranges have separate initializers. At 6D8B8h it reads the saved slot, adds four, then tests for a regular inventory square at 6D8C9h. At 6F4F1h the form rectangle lookup adds 11212 to the square. The later controls have separate handling. Square 59 needs its own supported entry before native inventory code can use it.

The first two commits drew the square and updated the Loader. The native checks below use the extended square map.

### Native prototype playtest, first review

In disposable DOSBox copies, Gerakis in Shattered Lands and Thy’rokh in Ravager each moved a staged hooded lantern from pack slot 14 to lantern slot 55 and back to 14. Trying the same move with a torch left the square empty and the torch on the pointer (slot 255). Gerakis then equipped the torch in his left hand (slot 10) and Thy’rokh in his right (slot 3). The two refusal screens are [Shattered Lands](../reviews/light-slot/sl-torch-refused.png) and [Ravager](../reviews/light-slot/rav-torch-refused.png). These runs used an isolated helper build and did not produce saves. The refreshed 1×, 3× and 10× images use the subsequent build with the native LANTERN hover line and empty-square frame.

The first Shattered Lands trial staged an RDFF template as a live item without setting its contents link. Zero is a valid list number. On the clean repeat, the staged record kept the existing item's next and contents links, and the other equipped items stayed in place. For Ravager, the displayed member of the after-ambush save was Thy’rokh (member 2).

**Notaku, save/load and selling.** Walked the unedited after-ambush party to Notaku, bought the hooded lantern and moved it from backpack slot 14 to slot 55 in his shop. Saved in Tyr, loaded that save through F2 and checked both the live item and its serialized record. Each held item 157, object 22752, in slot 55. Notaku offered 5 coins when Ar’Anda sold it directly from the lantern square. Accepting the offer removed the lantern from the party. Ar’Anda also bought Notaku’s torch and placed it in backpack slot 14. [Sale from the equipped square](../reviews/light-slot/notaku-sellsquare.png)

**Transfer fixture.** Ran the Loader’s normal party-transfer command on a disposable copy of the Shattered Lands pens save with a worn item replaced by a lantern. The new Ravager roster contained the sequel lantern object (22752) in slot 55 alongside its owner’s 72-byte sheet. This checked the transfer file, independently of the Ravager purchase above.
