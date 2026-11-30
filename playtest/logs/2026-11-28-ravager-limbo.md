# Limbo and Utella’s loom

Limbo is Ravager’s storage region, 0FFh. Its 959 original placements reference 690 pictures. Surveying the stored drawings turned up a missed counterpart to Utella’s approved figure. Her working loom stood 45 pixels tall. The separate empty loom still stood 55 pixels tall and faced the other way.

[Whole Jann maps beside Shattered Lands](../../reports/ravager-furniture/utella-whole-maps.png) · [Both Jann camps in DOSBox](../../reports/ravager-furniture/utella-loom.png) · [Whole Limbo map](../../reports/ravager-furniture/limbo-whole-map.png) · [25 storage placements](../../reports/ravager-furniture/limbo-placements.csv)

## Jann

Utella is object 147, picture 2572, at map (82, 164). Her approved arm animation has two poses. GPL 58 at offset 525 replaces her with object 3249, picture 2465. The game places it at her square’s centre, (88, 168). With the former object anchor (14, 54), the empty frame started at (74, 114). The occupied frame starts at (62, 109). The second camp creates the empty loom directly using GPL 74 at offset 4484, at square (79, 43).

The stock bare frame fits the occupied 38 × 55 canvas when reflected and inset three pixels. Resampled that canvas to the occupied redraw’s 31 × 45 drawing area. Used the cloth and right post from the approved drawing where they are visible in both poses. The hidden textile comes from the original bare loom. The empty object’s new anchor is (26, 59). In the working tent both states now draw from (62, 109) and end on world row 163. The same object in the second camp now faces the same way as in the working tent. Its insertion square stays (79, 43).

Compared the shipped figure pack before and after the fix in DOSBox. Staged the original replacement instruction with Utella as its explicit target in the first camp and the original creation instructions in the second. Kept the original maps and collision. All 589 opaque pixels of the corrected bare frame matched the capture at each destination. All 666 opaque pixels of Utella’s captured weaving pose matched the prior approved art. The regression check compares the shared right edge with both poses. Repacking changed only bitmap 2465 and its manifest entry. The Loader sets the anchor only for the matching picture, script and original empty-object offset.

## Storage and the Forest sickbed

Limbo has no player-room entry script. To inspect it under the engine, copied its terrain and placement table into a private test region and selected 23 object IDs. All 25 selected placements kept their original map coordinates, drawing order, elevation and facing. Compared the stock-art control with Obsidian Edition. The [whole map](../../reports/ravager-furniture/limbo-whole-map.png) shows the complete registry and the selected subset. The ledger uses 320 × 200 DOSBox captures. All maps in the comparison sheets are reconstructions from the installed resources.

| Stored placements | Finding |
|---|---|
| Tantris’s empty throne, the empty mine rack, Kovar’s empty shackles (3) | Their placement in the destination room determines the join with the occupied art. [Throne](2026-11-27-ravager-throne-and-workshop.md) · [Miner’s release](2026-11-27-ravager-racks-and-polearms.md) · [Kovar’s release](2026-11-28-ravager-crypt-shackles.md) |
| Mosaic bust and pedestal states (3) | Keep their puzzle poses. The museum playtest detached both busts and moved Horace to the other stand. [Museum playtest](2026-11-27-ravager-mosaic-museum.md) |
| Snaggle in bed (2) | Both stored placements use the approved figure. Checked the Forest entry script at (438, 95). [Forest before and after](../../reports/ravager-furniture/limbo-snaggle.png) |
| Open Jann wagon (2) and empty loom (1) | The two wagon pieces become visible when the player takes the cover. [Wagon interaction](2026-11-28-ravager-jann-baskets-and-wagon.md) |
| Alliance travel tapestry (2) | Both stored views retain the full wall panel. Travel worked with each art set. |
| Mine ventilation fans (4) | Retain all four blade directions. Reviewed them at their storage positions and traced the rotation and gas-clearance checks in GPL 79. The underground puzzle was not replayed. |

The eight additional controls are two fallen miners, two gray architectural pieces, the mine barricade, a packed scenery picture and two crystal effects. These are recorded separately from the 17 furniture and puzzle placements. Sixteen of the 17 matched every opaque reference pixel in a native capture on both builds. The second tapestry matched 4,023 of 4,096 pixels in its best storage view. The crystal controls matched 199 of 440 pixels each. They have no furniture change.

For Snaggle, started the Forest with his traveling figure present and the expedition counter at zero or five in private saves. In both runs the original GPL 48 entry tested the injury conditions. Above four it moved the traveling figure to Limbo and replaced the empty bed with injured Snaggle. The two native captures show the same room and camera. This exercises the injury transition without playing the preceding expedition.

## Using the Alliance tapestry

Staged arrival at Alliance HQ square (120, 5) with the tapestry (object 1713) and feather fan (3073) supplied by the game’s item-award routine. Registered the original HQ item handlers from MAS 51. Used the inventory and clicked the map for each step in both builds.

1. Take the tapestry from the backpack and click the incomplete wall panel. The purple landscape fills the opening. GPL 163 replaces object 1924 with the stored panel, object 1923.
2. Apply the feather fan. The game reports a gust from the tapestry and the fan disappears.
3. Look at the tapestry, choose the green hand and answer Yes. After the transition, both games showed the clearing in the Silt Sea Giants region. The destination captures register at camera (568, 784), consistent with the script’s arrival square (45, 55).

[Before hanging, after hanging, feather-fan response and arrival](../../reports/ravager-furniture/limbo-alliance-tapestry.png)

The full suite with both games installed passed 3,576 tests and 876,173 subtests, with 33 tests skipped.
