# Grey Isles tiles

Choose **Ground → Isles tiles** and a set. Each square is 16 by 16 pixels.
Keep tile numbers stable. A saved square such as
`[61,60,{"art":"grey-isles/shore","tile":1}]` names a design, independent
of the number it will occupy in the built region.

| Set | Use | Suggested Shattered Lands destination |
| --- | --- | --- |
| shore | Silt edge and tunnel entrance | 1 |
| tunnel | Fallen Green Age masonry and cave-in | 22 |
| market | Streets, docks and compound | 36 |
| house | Outpost interior | 24 |
| tribe | Huts and bone fences | 16 |
| druid | Grass and stone ring | 24 |
| ruins | Curse and lair | 37, 12 |
| maze | Fear maze | 12 |
| giants | Megaliths | 25 |

Both games offer the same numbers. Wake has its own drawing of the first 20 in each set, and of more
in `shore` and `tunnel`. The rest are Shattered Lands' in the nearest colors of the Wake map.

The template supplies the palette. A free destination alone does not select
the terrain. Paint collision separately with the editor's grid tools.

Use source 2 for the shore, 31 for the tunnel, 9 for the trading isle,
35 for the house bank, 7 for the tribe, 35 for the Druid and giants, and 6 for the ruins
and maze. These palettes match the suggested slots exactly. Source 15
also matches 22 but uses 253 tile numbers before edits. The finished
house on 24 uses source 11, the desert town, whose colours match the
trading isle's outside.

In the Shattered Lands house bank, tiles 129–143 form the six stone
steps to the pens. Lay them left to right in three rows of five, with
the brightest treads at the top. Repeat the three middle tiles for wider steps. The landing below leads to the door.

For a drop away from the camera, show just the broken rim of rock.
Use market or tribe 25–28 and 31 along the far shore. On the raised
ground inland use market 39–41, 44 and 46 or tribe 36–39 and 41.
The village's own map (area 16) borrows its cliffs from the game.
In the Far Sands, shore 63–66 follow the same corners as 42, 44, 46
and 48 on the high northeast bank. Keep the flat versions where
the party crosses the shallows. Rock crests alternate between two
stone patterns along a run. The layout always names the same brush.
On a full tile bank the builder keeps the primary stones, giving
explicit ground choices priority over variations.

For the Act 2 coast, keep all four corners of each tile in mind.
Where a raised shelf meets both sand and silt, a two-surface edge
leaves a square corner. The white sand junctions and worn paving
are in house 144–191 and 202–214. The last eleven tiles join the
stair ridge and harbor slopes to sand and silt. House 192–199 supplies the roof
and vent. Use 200–201 for the sleeping mats in the hold. Use 215–218 for the
north–south passage roof. The ridge joins the family wing with 219–226
and the warehouse with 227–234.

Merchants' Isle (area 36) borrows its cliffs, sand and trodden earth
from the game. Its market bank keeps the first 139 numbers. After them come
the silt (140–143), the houses' outer walls and doorsteps (144–154), the
paving's worn edge, the wade lane's edge and the dock's boards and posts.
A map holds 255 designs at most, but an Isles set may hold
up to 999.

Five of the sets (`market`, `tribe`, `druid`, `ruins` and `giants`) leave the plain ground to the
game. Their `clear` colors mark where it shows, and the map's `grounds`
says which area it comes from. The fear maze uses no set: its walls and
floor are the game's own, borrowed with `recast`. The [layout notes](../../../DEVELOPMENT-AREAS.md#what-the-layout-records)
give the format.

| Map | Set | Ground |
| --- | --- | --- |
| Druid's isle, 25 | druid from 103 | Area 33's grass and earth |
| Giants' isle, 37 | giants from 103 | Area 27's basalt and dark earth |
| Curse ruins, 12 | ruins from 103 | Area 31's rose sand |
| Merchants' Isle, 36 | market from 155 | Area 11's rippled and trodden sand |
| Tribe's village, 16 | tribe from 134 | Area 5's brown earth and gold sand |

Each bank contains at least twenty hex strings of 256 one-byte local colour indices
in row order. The accompanying RGB table is the artist's swatch list.
The Loader matches each used colour to the current palette, excluding
transparent and cycling indices. It writes one TILE per distinct reference
and reserves all the source numbers still in use. No palette edits are needed.

Use 1–4 for ground, 5–8 for detail or another surface and 9–12 for walls
and fences. Lay 13–16 in a two by two square, top left to bottom right,
for the entrance, cave-in, gate, hearth, stone circle, sigil or giant slab.
The house has planks here. Tiles 17–20 give rotated edges or dock boards.
In the maze, 13–16 form a fanged mask. In the ruins they form the forked
curse mark. Use the smaller eye on 10 or 12 for a marked maze wall,
and 7 for claw marks on the floor.

Shore and tunnel also have transition tiles. For each corner covered
by the first material, add its value to the base number. Use 1 for top
left, 2 for top right, 4 for bottom left and 8 for bottom right. For
example, a top edge of rose sand over silt is shore tile 23 (20 + 1 + 2).
Use a normal ground tile for four matching corners.

| Set | Base | Tiles | First material | Second material |
| --- | ---: | --- | --- | --- |
| shore | 20 | 21–34 | Rose sand | Silt |
| shore | 34 | 35–48 | Far Sands ochre | Silt |
| shore | 48 | 49–62 | Silt Sea ochre | Silt |
| tunnel | 20 | 21–34 | Broken paving | Dirt |
| tunnel | 34 | 35–48 | Entrance sand | Dirt |
| tunnel | 48 | 49–62 | Cave rock | Exterior darkness |
| tunnel | 62 | 63–76 | Foot of the rock | Dirt |

For the merchant house you can also choose installed Wake art, region 51
tiles 138–179 or region 65 tiles 240–246. See the
[optional SL sample](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/grey-isles-assets/sl-with-wake.json).

In the Shattered Lands tunnel bank, 77–118 are chipped stone borders.
Each corner pattern from 21–34 has three variants in sequence. For
example, 83–85 fit the same northern edge as 23. Use 119–121 for the
three intact flagstone courses and 122–124 where dirt breaks through.

### Painting with a brush

In either game open **Ground → Isles tiles** and choose **shore** or
**tunnel**. The Brush list offers both directions for each pair above.

1. For a beach, select tile 68 in SL or 64 in Wake and Ctrl-drag a rectangle of silt.
2. Choose **Rose sand on Silt** and drag the shoreline across it.
   The brush paints sand under the pointer and rounds the edge one
   square beyond it. **Silt on Rose sand** cuts a bay back into the land.
   The border leaves other hand-placed tiles alone.
3. Pick a single picture or right-click the map to return to single tiles.
   In any Isles set, **2 x 2 detail** lays tiles 13–16 together. Click
   where the upper left corner belongs.
4. Set **Blocking** separately. Ctrl-drag fills a rectangle there too.
   Undo takes back the entire stroke, including the edges.

The solid pairs in the order above are shore 67–72 in SL (63–66 are reserved for cliff rims), shore 63–68 in Wake,
tunnel 125–132 in Shattered Lands and tunnel 77–84 in Wake. In each
pair the first number paints the first material. These are full tiles
made from the uninterrupted corners of our own transition pictures.
Old numbers stay unchanged.

## Floor shadows

Choose **Shadows** on the button bar. **Preview** lets you compare the
same spot with the added shade on or off. It doesn't change the layout.

* In Shattered Lands, try **Auto walls** in a room with plain flooring.
  It casts shade southeast from squares blocked with 192 or higher.
  Check the edges first. The slave pens already use some darker tiles,
  and the arena bone wall has shading in the picture itself.
* Wake of the Ravager has a wall shadow option in the Loader. The
  editor previews it enabled. Leave it on in play for the same effect.
* Choose **Scenery** and click a fixed object to cast its shadow. Click
  again to remove it. The shadow follows moves and mirrors in the editor.
  Skip things that move or disappear in play.
* Drag **Shade** across a floor, or Ctrl-drag for a rectangle. Use
  **West half** or **North half** to taper an end. **Erase** leaves a
  gap in the added shade. **Restore** removes the brush mark so the
  square follows the walls and scenery again. Wake still draws its own
  wall shade. Shading already in the artwork stays in both games.

Each new pattern on a different floor may need another tile number.
When space runs short the editor first reuses the main picture of a
varied tile with the same shade. If it still won't fit, the editor
undoes the stroke. Try a shorter shadow
or fewer kinds of flooring.
