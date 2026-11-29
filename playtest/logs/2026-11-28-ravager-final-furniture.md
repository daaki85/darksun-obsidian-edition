# Closing the Ravager furniture inventory

Revisited Tyr, Veiled Alliance HQ, Mosaic, the Temple of the Cosmos and the fixtures stored in Limbo after the [independent DOSBox review](2026-11-28-ravager-furniture-remaining.md). Two more placements of the red jar and sack pile needed correction. The final inventory covers all 20 shipped regions.

## Build and comparison

Started DOSBox with private Loader copies and the existing Roost save. Compared original Ravager figure art, the mod before the wall repairs, and the corrected mod. Used the travel callback to put the party near each fixture. The static room tours fixed the camera after entering the region. The event tests used the game’s inventory, conversation, Look, Use and movement controls. Stage-specific prerequisites are described below. No player save or installer was changed.

The room atlas uses the native 320 × 200 image. Each column is cropped to the same map rectangle and displayed at one game pixel per image pixel. Whole maps and the Shattered Lands references are reconstructed from the installed terrain, objects and palettes. Castle beds show the headboard-to-wall relationship. Gedron’s pottery shows how much of a vessel needs to clear its neighbors for its outline to read. [Room atlas and placement ledger](../../reports/ravager-furniture/tyr-alliance-room-census.csv) · [Whole maps](../../reports/ravager-furniture/tyr-under-tyr-storage-maps.png) · [Shattered Lands references](../../reports/ravager-furniture/shattered-lands-furniture-scale.png)

## Tyr and the Alliance

Opened each chest of drawers in Tyr at (515, 78), (687, 334), (967, 877) and (1691, 79) under all three art sets. Each produces a six-slot inventory. The cabinet itself keeps the closed drawing throughout the interaction. The alternate raised drawing was staged separately in the earlier test. The red bed’s headboard meets the wall, and its joined blanket still reaches the foot. [Four containers, before use and open](../../reports/ravager-furniture/tyr-four-drawers.png) · [Headboards and drawer poses](2026-11-28-ravager-wall-furniture.md)

For the ruined headquarters, set bit 2000h of 87h:55h in the travel callback before entering the eastern layout. MAS 51 then processed the attack state. Compared the damaged beds, pillows, couch, stuffing, pots and broken crates on their own floors. The 22 placements of the requested pictures include the two intact-side 2218 fixtures. The 131-row HQ ledger also covers the undamaged side. [Ruined fixtures 1](../../reports/ravager-furniture/alliance-ruined-fixtures-1.png) · [2](../../reports/ravager-furniture/alliance-ruined-fixtures-2.png) · [3](../../reports/ravager-furniture/alliance-ruined-fixtures-3.png)

Registered each native view against the corresponding full map and compared visible pixels to that build’s placed sprite, including its facing, elevation, object origin and animation frame. The ledger records matches, opaque pixels and pixels inside the viewport. The houses and corridors can cover part of a fixture. All 78 Tyr and 131 HQ entries have identifiable artwork in each build. For Tyr crate 533 at (1230, 129), the stock pile stands directly in front. In a separate private copy, hid just the pile bitmap and repeated the room visit. All 438 stock crate pixels and all 291 shortened crate pixels matched. The gallery includes the intact room as well. [Intact and exposed crate](../../reports/ravager-furniture/tyr-hidden-crate.png)

## Eleven placements of the jar pile

Checked all six Tyr sites, both HQ rooms, the Yuan-ti tunnels, Volcano 2 and Under Tyr. Counts below are final-image pixels matching the drawing on the room floor, allowing for VGA palette rounding. A wall can hide the remainder.

| Site | Stock | Before the wall repairs | Corrected |
|---|---:|---:|---:|
| Tyr (1889, 1128) | 699 / 1,658 | 122 / 1,107 | 381 / 1,355 |
| HQ (129, 1276) | 996 / 1,658 | 380 / 1,107 | 1,048 / 1,107 |
| HQ (1153, 1276) | 997 / 1,658 | 380 / 1,107 | 1,048 / 1,107 |
| Under Tyr (1517, 1105) | 985 / 1,658 | 369 / 1,107 | 1,043 / 1,107 |

Tyr’s saved region retained its existing pile coordinates after re-entry. A placement-only trial therefore failed on the Roost save. The final fix gives Tyr object 9268 its own 82% drawing, picture 3975, packed from the stock pile when the imported redraw matches its approved digest. All six piles keep their original feet and drawing order. In the other five Tyr rooms, at least 1,069 of 1,355 opaque pixels matched on the corrected save. Under Tyr has its own object, 11864. Its 13-pixel drawing-offset change brings the approved 66% artwork up into view. The two HQ piles use object 9640. Yuan-ti and Volcano 2 keep their existing art and anchors. Repacked with the module’s pack command. The package comparison changes the manifest and adds the single Tyr bitmap. [All eleven rooms](../../reports/ravager-furniture/jar-pile-all-placements.png) · [Measurements](../../reports/ravager-furniture/jar-pile-placements.csv)

## Mosaic

Asked Ikibod where the other tapestry goes. In three private sessions, supplied ingredients 4413–4419 using the game’s item-award routine. Used each on the workshop cauldron in order. The seventh changed the potion to rainbow and awarded 15,000 XP per character. Used the tapestry after the last ingredient in that same session. All three arrivals registered against Tyr at camera (312, 0). The game opens the existing tapestry through the potion quest. Hanging a separate tapestry on a wall is the Alliance quest. [Potion and return](../../reports/ravager-furniture/mosaic-potion-and-return.png) · [Seven steps in all three builds](../../reports/ravager-furniture/mosaic-recipe-builds.png) · [Alliance hanging and travel](../../reports/ravager-furniture/limbo-alliance-tapestry.png)

Captured the three occupied bench frames during idle and potion work. In a separate session, attacked Ikibod and waited for his disappearance. The fourth frame shows the bottles and work surface without the wizard. All four native poses keep the same foot line. Picture 703 belongs to Fletch’s movable bookcase in the museum. Picked it up and set it on a clear square in stock, before and corrected runs. This exposed the red book used on Biblid. [Four workbench poses](../../reports/ravager-furniture/mosaic-workbench-frames.png) · [Moving the bookcase](../../reports/ravager-furniture/mosaic-movable-bookcase.png) · [Museum interactions](2026-11-27-ravager-mosaic-museum.md)

## Temple of the Cosmos

Supplied the Cosmic scepter, moved hostile actors out of the way in the private test copy and registered the original MAS 68 item and step handlers. Started west of the layout division, outside the Tarrasque cinematic trigger. Used the scepter on the capstone and moved through the gate. The north (34, 14), east (52, 27), south (34, 45) and west (14, 26) approaches all led to the eastern battlefield under all three art sets. GPL 124 rejects the scepter on the eastern side. There is no corresponding reverse-open state to photograph there. [Gate states and arrivals](../../reports/ravager-furniture/cosmos-gate-states.png) · [Both layouts and Shattered Lands](../../reports/ravager-furniture/cosmos-whole-maps.png)

The western ritual was played cumulatively through the fourth offering. To compare individual relic states at the same camera on both sides, started four isolated sessions per layout and build with the corresponding relic already in inventory and two hostile actors removed. Clicked the appropriate statue and compared the empty bowl with the offered frame from the same camera. The Cup contributed 103 of 103 distinguishable pixels, the Lyre 77 of 116 under the lightning overlay, the Hammer 44 of 44 and the Ruby 26 of 26 in the corrected capture. The original gate capstones, statues and platform remain at their original dimensions. [Western bowls](../../reports/ravager-furniture/cosmos-western-bowls.png) · [Western measurements](../../reports/ravager-furniture/cosmos-western-offerings.csv) · [Cumulative western ritual](../../reports/ravager-furniture/cosmos-western-offerings.png) · [Four eastern bowls before and after](../../reports/ravager-furniture/cosmos-eastern-offerings.png) · [Pixel counts](../../reports/ravager-furniture/cosmos-eastern-offerings.csv)

## Limbo’s destination rooms

Used the ventilation fan at Mines 1 map (201, 345). Selected north, east, south and west under all three art sets. GPL 79 uses the stored fan objects 1300, 1301, 1302 and 1304 (pictures 927–930) to change the working fan’s appearance. The blades stay on their post in each direction. The scope of this replay was the fan mechanism. The earlier Forest entry check brought out Snaggle’s occupied bed through its own injury condition. The storage ledger and earlier playtests also identify the empty loom, the open wagon, the tapestry, the museum busts, the throne, the rack and the shackles. [Fan on the mine floor](../../reports/ravager-furniture/limbo-fans-in-mines1.png) · [Limbo placement and destination checks](2026-11-28-ravager-limbo.md)

## Verification

With both games installed, the full suite passed 3,588 tests and 876,179 subtests, with 33 tests skipped. A separate run passed all ten startup and DOS helper checks for Shattered Lands and Wake of the Ravager.
