# Ravager furniture coverage audit

**All nine confirmed splits have been repaired and revisited in DOSBox.** Tyr’s blue market stall (#3) had a 15-pixel gap across both side posts. Its counter is now four pixels lower than stock, while the fringe, uprights and feet all meet. The cloth stall (#9) had a 12-pixel gap below its ivory canopy. Both front panels now hang at their original joins. The enlarged comparison uses the same map coordinates in every column.

[Blue and cloth stalls enlarged](blue-and-cloth-stalls-repaired.png) · [Table and four stalls at game size with Shattered Lands references](repaired-tables-and-stalls.png) · [Four barrel stacks at game size](repaired-barrel-stacks.png) · [Whole maps before and after](whole-maps-market-repairs.png) · [Numbered locator](tyr-pyramid-locations.png)

| Marker | Repaired build |
|---|---|
| 1, banquet table | The original lower white hem meets the upper cloth on the six-piece table. |
| 2 and 4, orange and yellow stalls | The lower pieces shorten from their canopy joins. Barrel sides meet lids, and the pottery and its neighboring pole line up. |
| 3, blue stall | Both panels keep their original first and last rows. The contiguous joins at the left and right panels measure 18 and 17 pixels, matching stock. |
| 5–8, Tyr and Pyramid barrel stacks | The separate strip at the right edge uses its neighbor’s floor line. All four placements now have a continuous rim. |
| 9, cloth stall | The red cloth reconnects to the awning across the original ten-pixel join. Both colored front panels match stock in the repaired capture. |

The [repair ledger](repair-placements.csv) records all 29 placed components at the nine sites and nine Forest bed and covering placements, including the comparison bed. [DOSBox playtest](../../../playtest/logs/2026-11-28-ravager-market-join-repairs.md)

## Before the repairs

The original audit below documents the build at `98c0561b`. The 23 component bitmaps and their placements also matched development commit `a66e28ba`. The middle column of the [original nine-site comparison](native-room-comparisons.png) is the **before** build. The repaired images above use a separate, fresh DOSBox run.

| Map marker | Place and anchor in map pixels | What changed on screen |
|---|---|---|
| 1 | Tyr banquet table (618, 222) | One of six pieces, 2581, was shortened. Its top moves from row 208 to 213. Five rows of red carpet show through the white tablecloth. [Banquet table](tyr-banquet-table.png) |
| 2 | Tyr orange stall (670, 959) | Barrel sides in 2352 drop nine rows below their tops in 2349 and 2350. [Orange stall](tyr-market-stalls.png) |
| 3 | Tyr blue stall (547, 1151) | Panels 2359 and 2360 drop 15 rows below 2357 and 2358. Both sides of the stall break. [Blue stall](tyr-market-stalls.png) |
| 4 | Tyr yellow pottery stall (608, 783) | The lower drawing 2365 drops 14 rows. The vessels and the supporting pole in the adjacent drawings keep their original positions. [Pottery stall](tyr-market-stalls.png) |
| 5–8 | Tyr (213, 1087), (437, 1293), (686, 1449) and Pyramid (1947, 640) | The main crate-and-barrel picture 2361 loses 16 rows at its top. The sliver of barrel in 2362 still rises to the old rim. All four rooms show the same stepped edge. [Four barrel stacks](market-barrel-edges.png) |
| 9 | Tyr cloth stall (445, 598) | The red front panel in 2 starts 12 rows lower. Its join to the canopy in 5 opens up. The adjacent purple and yellow panel in 1 has also been shortened. [Cloth stall](tyr-cloth-stall.png) |

[Mines 2 equipment map and recommended treatments](mines2-recommendations.md) covers all 18 additional placements in that region and gives comparable cases in the other regions.

## A scale decision and several inventory omissions

- **Forest beds, now matched.** The repaired package uses the checked 24-row drawing at both sites. A fresh capture of 588 matches all 620 painted pixels of that drawing. The remaining bed and cover designs retain their existing silhouettes. [Repaired rooms and Shattered Lands reference](repaired-forest-beds.png)
- **Forest beds before repair.** Pictures 588 and 2574 have byte-identical stock bitmaps. Both draw 36 painted rows in stock. In the mod, 588 still draws 36 at (1618, 113), while 2574 draws 24 at (438, 95). Six omitted bed or covering pictures account for eight Forest placements. Compare the neighboring and occupied poses before deciding their heights. The earlier figure catalogue flagged these variants for continuity. [Two beds in the game](forest-bed-duplicates.png) · [Figure audit](../../ravager-figure-redraws/catalogue/figure-audit.md)
- **Shelves, damaged furniture and work fixtures.** Tyr shelves 2817–2820 already use the 66% treatment. The Alliance damaged tables 3079 and 3080 and apparatus 2446 still use stock art. The stock comparison shows that the broken wooden pieces were already apart. Wall-side benches 521 in the two HQ layouts at (223, 687) and (1247, 687) merit a separate wall-contact decision. The benches previously touched the wall and their shortened tops sit five rows lower.
- **Other regions and reused art.** The bright giant bed pieces 3144 and 3145 are absent from the earlier inventory. Under Tyr bier pieces 3665 and 3666 exactly duplicate the reviewed Crypt pieces 3004 and 3005. Both pairs retain stock bitmaps. These examples require different decisions even though they all appeared as omissions. [Rooms in Alliance HQ, Silt Sea Giants and Under Tyr](other-inventory-examples.png)

## What the inventory covered

The stock region and object files resolve **13,559 placement records** across all **20 regions** to **3,002 distinct original pictures**. Every regional count for the 339 pictures in the original inventory reconciles, for a total of 943 placements. Four of the pictures are Elderbrain tank resources with zero direct placements. Across twelve published placement ledgers, all 657 distinct inventoried coordinate, object and picture combinations checked against the data. The Limbo ledger also contains eight explicitly separate controls.

Screening the **2,667 placed pictures outside that inventory** identified **189 more pictures at 427 placements in 17 regions**. Of these, 32 pictures at 114 placements already use the exact 66% treatment and 157 pictures at 313 placements have stock bitmaps. A placement can belong to one component of a larger object. The nine defects above count whole structures seen in game. [All 427 placements, pictures and installed treatments](additional-placements.csv)

| Reason to review | Distinct pictures | Placements |
|---|---:|---:|
| Components of the nine confirmed broken structures | 23 | 29 |
| Forest beds and coverings | 6 | 8 |
| Duplicates of the Crypt bier | 2 | 2 |
| Other furniture, storage and market goods | 56 | 182 |
| Work fixtures, mechanisms and possible furnishings | 66 | 124 |
| Scenery or encounter art requiring a decision in context | 36 | 82 |
| **Total** | **189** | **427** |

The counts and installed treatments in this section describe the pre-repair build. The [supplemental placement list](additional-placements.csv) preserves the original ledger and records every placement of each new picture, including stock art, preexisting redraws and provisional scenery. The largest additions are Tyr (120 placements), Alliance HQ (112) and Mines 1 (31). The [DOSBox sample ledger](dosbox-samples.csv) gives per-build camera positions, frame indices and visible pixel measurements for 56 placements from the new camera visits. The cloth stall and Alliance comparisons also reuse earlier DOSBox footage.

A separate screen of 721 other stock bitmaps with no direct placement identified [63 furniture-like drawings](unplaced-candidates.csv). None of the 63 has a stock OJFF object pointing to it. Examples include bed 587, shelf 2495 and chair 3427, which the figure catalogue identifies as a copy of Melantha's empty-chair frame. A direct script or alternate resource can still select artwork. An unplaced picture needs a traced use before it can be assigned to a room. The placement count also excludes scenery baked into map tiles.

Run `python reports/ravager-furniture/coverage-audit/check_inventory.py /path/to/stock/ravager` to reproduce the placement reconciliation. The [playtest log](../../../playtest/logs/2026-11-28-ravager-furniture-coverage-audit.md) records the camera procedure, comparisons and remaining limits.
