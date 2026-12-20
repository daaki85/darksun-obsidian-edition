# Wake area 68 in DOSBox, 2026-12-20

On 9fffb0aa I loaded `ravager-roost` with the Loader and a temporary
area 68 layout. I checked the 13 bytes at GPL 140 offset 45 against
the original before substituting the move to (33,43). I used Look on
Reyhan and pressed Space on the arrival picture.

![Area 68 with cleared squares on the left and imported ground on the right](img/2026-12-20-wake-ground.png)

I checked both 2×2 patches in the installed RGN0442.GFF. At (29,40)
the MAP bytes were 0. The exposed ground was black with foliage still
visible over the edge. At (36,40) the bytes were 25, assigned to TILE 0
from area 61. The imported ground drew blue.

The camera was at (376,592). The eight-byte draw list entries held the
following anchors and signed object numbers. Subtracting the OJFF offsets
puts all three first frames on the blue patch.

| Anchor | Object | BMP | Top left on the 320×200 game screen |
|---|---|---|---|
| 615,674 | −2958 | 1314 | 208,56 |
| 628,690 | −3109 | 1359 | 224,72 |
| 608,688 | −3258 | 1615 | 208,72 |

The entire interior of the blue patch (x 400–463, y 116–191 in the
640×480 capture) was RGB (56,81,125). None of the three placements
left a visible mark. This checks those examples in this scene.

No water source, jug or skin was visible from the landing. I stopped
without saving and rebuilt the Loader copies without the test layout.
