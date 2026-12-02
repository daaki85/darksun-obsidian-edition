# Inventory light square, 2 December 2026

Shattered Lands and Wake of the Ravager both use WIND 13500. The new 18×18 form sits at (57, 141), below the waist. Both installed RESOURCE.GFF files already use APFM 11242 at (245, 80), and both contain APFMs through 11270. The first free form above that range is **11271**. With the stock arithmetic it corresponds to square 59 and item slot byte 55. The pack still occupies item slots 14–25. The recess and the muted torch silhouette use colours from each game’s empty-square pictures.

| Native inventory capture | 1× | 3× |
|---|---|---|
| Gerakis, Shattered Lands, after the arena | [320×200](../reviews/light-slot/shattered-lands-1x.png) | [960×600](../reviews/light-slot/shattered-lands-3x.png) |
| Thy’rokh, Wake of the Ravager, after the ambush | [320×200](../reviews/light-slot/ravager-1x.png) | [960×600](../reviews/light-slot/ravager-3x.png) |

Captured the open inventories from DOSBox, removed the display’s vertical aspect stretch, and enlarged the 3× versions by nearest neighbour. Both show the empty square.

The figure renderer draws the torch above the supporting fist, just outside the shield rim. The lantern hangs at the hip. The following comparison is rendered from the game’s figure frames with a shield and a torch in the dedicated slot. It exercises the dressing code separately from equipping in the inventory.

[Shield alone, with the torch while walking, and with the torch in combat](../reviews/light-slot/shield-and-torch.png)

Legacy torches in either hand and lanterns at the waist continue to illuminate the carrier. The torch still consumes fuel. The coin works at the neck. These checks use the item’s picture and slot byte, leaving the save layout intact.

## Native inventory work

Opening the window registers inventory callbacks only for APFM 11216–11241. Shattered Lands allocates 96 bytes at file offset 6C30Ah for the 48-word square map. At 6D813h it clears the 26 worn and pack entries from square 4; other ranges have separate initializers. At 6D8B8h it reads the saved slot, adds four, then tests for a regular inventory square at 6D8C9h. At 6F4F1h the form rectangle lookup adds 11212 to the square. The later controls have separate handling. Square 59 needs its own supported entry before native inventory code can use it.

At this stage only the empty window and Loader-side consumers have been verified. Equipping through the native inventory, saving the equipped item, buying and transferring it with this build still require play checks.
