# Ravager market and Forest furniture repairs, November 28

The comparison uses stock Ravager, the mod before repair and the repacked figures on the public mod branch. DOSBox loaded a fresh copy of the repaired object file. The test party entered Tyr, the Pyramid, the Forest and Mines 2 from the Roost. The jumps and camera fixtures were confined to the playtest copies. The installed figure package changes ten pictures. It keeps the stock map placements and object anchors.

## Tyr and Pyramid

At marker 3, follow each blue stall upright through the canopy seam and down to its foot. The old gap was 15 game pixels. The counter top now starts at local row 25, four rows lower than stock. Posts extend through those four rows and both feet stay put. At marker 9, both colored front panels hang at the original height. The 12-row gap is closed. In the repaired game screen both front panels match all 1,138 and 1,883 painted pixels. The yellow ticks in the enlarged views indicate the same world row in each build. Vendor pose and party position can differ between visits. [Blue and cloth stalls enlarged](../../reports/ravager-furniture/coverage-audit/blue-and-cloth-stalls-repaired.png)

The orange barrel sides join their lids and the yellow pottery and pole meet their upper drawings. The six-piece banquet table has a continuous white hem. At all four barrel stacks the thin right-hand sliver follows the shortened barrel rim. The Pyramid wall and Tyr foreground objects still cover parts of their stacks. The native crops preserve those overlaps. The Shattered Lands column uses the installed upper castle and Gedron maps at the same scale. [Table and stalls](../../reports/ravager-furniture/coverage-audit/repaired-tables-and-stalls.png) · [Four barrel stacks](../../reports/ravager-furniture/coverage-audit/repaired-barrel-stacks.png) · [Whole-map reconstructions](../../reports/ravager-furniture/coverage-audit/whole-maps-market-repairs.png)

## Forest and Mines 2

Forest bed 588 at (1618, 113) now uses the same 24 painted rows as the empty pose 2574 at (438, 95). All 620 painted pixels of 588 match the installed drawing in the room capture. The ledger also records visibility in the surrounding beds and covers. Its pixel counts compare the installed picture with the game frame and include natural occlusion. [Beds in both rooms](../../reports/ravager-furniture/coverage-audit/repaired-forest-beds.png) · [Placement ledger](../../reports/ravager-furniture/coverage-audit/repair-placements.csv)

In Mines 2, the western winch description returned to wound after two uses. The rail switch described itself as UP before use and DOWN afterward. The whistle's action was selected. The southern winch moved its basket out of the cage and returned it on the second use. The drive and support remain aligned. A separate map reconstruction lifts the earth around the switch by one brown palette step for comparison. [Original game interactions](../../reports/ravager-furniture/coverage-audit/mines2-controls-in-play.png) · [Floor trial and outstanding checks](../../reports/ravager-furniture/coverage-audit/mines2-recommendations.md)

A 40-frame-per-second recording of a second southern winch round trip captured matching drive and support artwork for stored frames 4, 1 and 4 in that order (zero-based). The other stored frames did not appear in that recording. The whistle interaction and an additional camera visit to the boarding platform did not establish a completed car ride.

## Verification

The longest continuous contact on the banquet join spans 50 pixels, the two orange joins 22 each, the two blue joins 18 and 17, the two yellow joins 32 and 5, and the cloth join 10. Each length matches stock at the original coordinates. Running the pack again reproduced every archive entry, and applying the join repair to the finished pictures left them byte-identical. The full suite with both games installed passed 3,590 tests and 876,181 subtests, with 33 skips. The separate figure and real-file startup run passed 35 tests and 30 subtests.
