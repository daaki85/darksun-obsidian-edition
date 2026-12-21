# Grey Isles art

These figures ship with the area editor and Loader. The
[original art archive](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/grey-isles-creatures/pictures.zip)
records the first designs. Use the banks here at run time. The SL
redraws have their own anchors in `sl/anchors.json`. Wake keeps the
original pictures and registration points.

* `sl` holds the Shattered Lands pictures. `wr` uses Wake of the Ravager's
  stable region colours. Each figure has a base and combat bank.
* Base frames 0–2 stand south, north and east. Walks have four frames per
  direction from frame 3. Combat has three attack frames per direction,
  then hit and death. West mirrors east.
* Each change bank holds four frames for each of those three directions.
  The final form uses the doppelganger banks.
* `anchors.json` gives the foot point of each cropped frame, in pixels from
  the top left. Keep the frame order and anchor order together.
* The original six 32 by 32 talk faces in `sl` serve both games. `wr/talk-map.json`
  maps the colour numbers used by those portraits to Ravager colour numbers.
  The Loader adds the frame from the player's own installation.

Layouts refer to a figure by name. The Loader chooses picture numbers and
reads the base creature's rules from the local game when building a map.

The wall-walker has its own 15 base and 11 combat frames. Four feet
plant while the other four swing forward. The front legs lift and
reach as the head strikes. The scales use stable colours in both games.
Stone-grey highlights catch the joints. Dark brown and grey shadows
reach the edges of the limbs. The front,
rear and side views share the same ground contact across cropped frames.
Each walk pose moves four pixels per active axis, including on diagonals.
The planted feet move back by the same amount in the side view. The
knees fold on the return swing. The attack raises the forelegs, extends
the head and claws, then lowers them before returning to stance.

The ruler uses the common doppelganger’s grey ramp. In Wake its front stance is
26 × 39 pixels beside the common 21 × 33. Pale raised scars cross the
chest and arms. A single glint marks the obsidian point in the brow.
Use the disguise’s face before `reveal-ruler self` and `ruler` for the true form. The five additional
32 by 32 talk faces have separate SL and Wake chunks. See the
[tiles](tiles/README.md), [equipment](items/README.md) and
[review sheets](https://github.com/daaki85/darksun-obsidian-edition/blob/obsidian-edition/reports/grey-isles-assets/README.md).
Scenery defaults to frame zero. Names in
`dsloader/islesart.py` determine which pictures the editor offers.

The Old Watcher is a separate halfling raaig. His 22-pixel figure
carries a lamp. Gaps in his robe let the floor show through. His hair
and robe carry their own highlights and shadows to the outer pixels. Each
game has its own 32 by 32 portrait palette. Kivssan keeps his
original face and banks. The smaller wall-walker raises its sting
above its back and has a 33 by 28 front stance including the claws.

The skimmer has two 64 × 57 pictures in both palettes. Use `skimmer`
for the wreck with the detached wheel and `skimmer-intact` for the
whole vehicle. They share the same foot point and blocking width.

The wall-walker's overlapping grey and brown scales and articulated
sting appear in both banks in each game. Its stance, stride and attack
anchors are unchanged. It has no talk portrait.

## Act 1 additions for Shattered Lands

Use the following names after `grey-isles/`. The three people supply
their own talk portraits automatically. Each portrait also appears in
the Shattered Lands face picker.

| Figure | SL base object | Picture |
| --- | ---: | --- |
| `silt-runner` | 114 | Unarmed, with a string of teeth |
| `silt-spearman` | 114 | Wooden haft and bone point |
| `silt-leader` | 84 | Wooden sword and round shield |
| `salt-trader` | 118 | Wrapped head, dusty indigo robe and belt tallies |
| `salt-guard` | 105 | Tattooed mul with an obsidian blade |
| `survivor` | 78 | Crewman lying on bedding with a bandaged arm |

These are art templates. The numbers identify stock records for the
Loader. The encounter author still needs to supply the rules. Keep the
survivor stationary. All his slots hold the same lying pose.

The two blocking scenery names are `salt-stack` and `salt-sledge`.

## Act 2 art for Shattered Lands

The pose references are SL object numbers. They describe the movement
and proportions of the drawings. No donor pictures are shipped.

| Pose | Figures |
| --- | --- |
| 78, the Sage | `patriarch` (outpost master) |
| 118, Linara | `matriarch` (mistress), `daughter` |
| 55, Castle Guard and 271, Army Commander | `guard` and `captain` respectively |
| 284, Armor Merchant | `agent`, `relic-trader` |
| 17, Druid of Waters | `druid` |
| 84, ssurran | `dirssa`, `chief`, `warrior`, `female`, `shaman`, `young` |
| 312, unarmed | `doppelganger`, `ruler` |
| 182, Gilal | `heir` (reclined, keep stationary) |

The new art templates supply no encounter stats. The five new figures
use editor record templates 55 (captain), 78 (heir), 84 (shaman and
young) and 284 (relic trader). Use the existing captain and son
portraits for the captain and heir. The shaman and relic trader have
their own 32 × 32 faces.

For spice, relic and silk stalls, frame zero shows the goods and
frame one draws the shutter. The `-shut` entries also let you preview
the closed picture in the editor. For `glyph-door` and `crawl-seal`
the order is closed then open. Use `glyph-open` or `crawl-open` to
preview the far side. Opening a passage also requires an accessible
square. The [handoff](../../grey-isles/areas/sl/README.md) lists them.
