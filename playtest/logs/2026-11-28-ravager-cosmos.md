# The Temple of the Cosmos

Compared stock Ravager art with the installed Obsidian Edition figure pack in DOSBox. The temple occupies region 44h. Both layouts share a placement table. Keep the original height of the gate caps, their supports, the colored stone posts and the ritual sculpture. Lowering any of these separately would change where pieces meet or reduce the space for a relic in the statue’s hands.

[Whole maps beside Shattered Lands](../../reports/ravager-furniture/cosmos-whole-maps.png) · [The four gate runes](../../reports/ravager-furniture/cosmos-gates.png) · [The four offerings](../../reports/ravager-furniture/cosmos-ritual.png) · [Placement ledger](../../reports/ravager-furniture/cosmos-placements.csv)

## Both layouts

Reviewed the region’s 86 distinct placed picture references. The earlier furniture list covered 24 placements. Adding the gate columns and the two-piece colored posts brings the ledger to 88. The original and installed bitmaps, drawing scripts and object anchors agree for these fixtures. Eight other placed picture families use changed figure resources. Among them, objects 429 and 428 use installed pictures 3955 and 3954. The stock control disables the figure pack. The mod captures include those redraws.

The eastern gate cap in the second layout sits five pixels farther right and three lower than a translation of the first by 1,024 pixels. Its rear post also moves three pixels right. Its front post and foot move six right and two down. The cap still spans them. Moving it to the translated position alone would alter the join.

The Ravager whole maps and the Shattered Lands reference are reconstructions from installed resources. The close-ups of Ravager are native 320 × 200 captures enlarged with nearest-neighbor sampling. In Shattered Lands region 27h, winged figures stand above the entrance and leave an open passage between the walls.

## Gates

Start from the Roost in private copies with quick save and autosave disabled. Use Reyhan’s travel callback to reach the temple. For gate tests, give the leader the Cosmic scepter (object 30004) using the original item-award routine in GPL 27. Register the original MAS 68 item handlers, then fix the camera on the gate.

From the scepter’s inventory slot, carry it back to the map and click the cap twice. The north circle, west zigzag, east square and south triangle each went dark and lit again in the western layout. The north gate was reachable from square (34, 12) and the west gate from (14, 26). A click from the wrong side can produce “NO LINE OF SIGHT”. In the eastern layout, using the scepter on the square cap produced “The scepter has no effect on the gate.” GPL 124 gates that response on the leader’s column.

## Complete ritual

Repeated the following sequence with the current merged helper in both the stock-art control and Obsidian Edition. Stage the four items using the same award routine, move hostile objects 3 and 548 to Limbo, and register the original handlers from MAS 68 bytes 297–416. Leave the original placement table, collision map, dais, vegetation, relic counter and GPL 124 reward code intact. Start at (37, 25). The playtest staged the late-game prerequisites and exercised the actual inventory and map interactions.

| Offering | Where to click, in map pixels | What appeared |
|---|---|---|
| Cup of Life | (583, 422), the head of the front-right figure | Dark blue cup |
| Lyre of the Winds | (509, 451), on the musician, after walking around the west side | Gold instrument |
| Promere’s Hammer | (567, 406), on Promere | Blue hammer |
| Fire Ruby | (530, 410), on the figure with fire in its eyes | Red stone |

The first three placements each awarded 25,000 XP per party member. The fourth awarded 690,000 per member with this save’s flags. After dismissing the level-up screens, both builds showed all four offerings on the intact sculpture. The party did not play through the preceding campaign or the subsequent ending.

The centre of the Cup of Life statue can look like a good target while the pedestal behind it intercepts the click. The top of the head worked in both builds. Clicking the musician from the northeast produced a line-of-sight refusal. Walking around the dais made the same target reachable.

## Placement evidence

The ledger gives the object, bitmap, map coordinates and matching native pixels for each build. The comparison allows VGA palette rounding. Animated runes, other objects and an overlay visible in the eastern fixed-camera captures account for partial matches. The two lowest matches are the posts at the southern gate in the eastern layout, with 43–45% of their reference pixels visible and matching in both builds. Their unobstructed counterparts and the whole-map comparison show the construction.

One small piece at (574, 500) is entirely behind vegetation in the western room. In a separate private run, moving the foreground shrubs to the side exposed all 193 opaque pixels of that piece in both builds. The final ritual captures use the original vegetation.

The merged helper passed all ten startup and segment checks with both games installed. The full suite passed 3,574 tests and 876,173 subtests, with 33 skipped.
