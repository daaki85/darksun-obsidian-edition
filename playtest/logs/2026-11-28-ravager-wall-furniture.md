# Wall-side furniture in Tyr and Alliance headquarters

Revisited the three rooms flagged in the [independent stock comparison](2026-11-28-ravager-furniture-remaining.md), then checked every placement of the affected objects. The shortened frames remain appropriate. The defect was where they stood relative to the wall.

[Whole maps beside the Shattered Lands upper castle](../../reports/ravager-furniture/tyr-alliance-wall-maps.png) · [Stock, previous and corrected rooms](../../reports/ravager-furniture/tyr-alliance-wall-furniture.png) · [Chest of drawers in DOSBox](../../reports/ravager-furniture/tyr-drawer-states.png) · [All twelve object placements](../../reports/ravager-furniture/tyr-alliance-wall-placements.csv)

| Where | Change | Result in DOSBox |
|---|---|---|
| Tyr, red bed at (407, 95) | Moved the drawings of objects 9247 and 9259 up 23 pixels as a pair. | The headboard again overlaps the pale wall trim. The foot of the bed comes forward only as far as the shorter blanket needs. Both pieces still meet. |
| Alliance, ruined green beds at (1680, 1089) and (1986, 787) | Raised the drawing offset for object 9589 by 19 pixels. | Both pillow ends meet the original wall line. All 1,463 opaque pixels of each revised bed matched the native room capture. |
| Alliance, pile at (129, 1276) and (1153, 1276) | Raised the drawing offset for object 9640 by 13 pixels. Kept the approved jar-and-sack figure redraw. | At each placement, 1,048 of the 1,107 opaque pixels are visible and match the redraw. Previously only 380 matched. The wall still covers the base. |
| Four Tyr and two Alliance chests of drawers | Shifted the shortened artwork up seven pixels in both poses inside the existing frames. | All six closed placements matched all 532 opaque pixels. The wood now backs onto the wall in each room. |

The two-piece bed uses the same pictures in other regions with different object identifiers. The offset correction applies to the Tyr pair together. The other red beds keep their earlier fit. The jars and sacks use picture 3554 in five regions, but only the two Alliance placements use object 9640. The existing piece sizes, map coordinates, collision and draw order all carry through. In particular, relocating the green beds behind the wall in drawing order could hide their pillows.

## The drawers in use

In private stock-art and corrected games, jumped from the Roost to Tyr square (32, 6) with its normal room initialization. Look at the brown chest beside the north wall. Its six-slot container opens in both builds. Moving the pointer away exposes the cabinet drawing behind it. The closed cabinet remains visible while the container is open.

Also checked the alternate artwork separately. Its drawing script gives the closed frame offset (17, 21) and the raised frame (17, 31). At those offsets both frames meet the same bottom row after the seven-pixel shift. Forcing the raised bitmap into the idle slot in a private DOSBox copy showed all 752 of its opaque pixels, but the game still drew it from the idle origin. The comparison sheet uses the packaged offsets for the two isolated poses. The container screenshots show the normal interaction.

The room comparison uses original Ravager, the previous Obsidian Edition art and the corrected mod. The ledger records the camera and the count of native pixels matching each reference, allowing for VGA palette rounding. The close-ups come from DOSBox. The whole maps, including the Shattered Lands bedrooms for scale, are reconstructed from game resources.

On the branch integrated with the independent furniture review, 3,577 tests and 876,174 subtests passed with both games installed. The suite skipped 33 tests.
