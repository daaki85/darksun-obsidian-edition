# Ravager furniture at Shattered Lands scale

## Project progress

**The nine confirmed assembly defects are repaired.** In fresh DOSBox visits, Tyr’s banquet table and four market stalls meet at their seams, and the repeated barrel stack has a continuous rim at all three Tyr sites and in the Pyramid. Both Forest copies of the same bed now draw 24 rows. The wider audit identified 189 additional pictures at 427 placements, including scenery and working equipment. Its remaining candidates are recorded separately. [Two market stalls enlarged](coverage-audit/blue-and-cloth-stalls-repaired.png) · [All nine repairs and whole maps](coverage-audit/README.md) · [Mines 2 equipment](coverage-audit/mines2-recommendations.md)

All **20 Ravager regions** have DOSBox coverage for the furniture and puzzle fixtures in the original inventory. The final room census covers 78 placements in Tyr and 131 in Alliance headquarters. Two more jar piles needed adjustment so their contents could be seen over the wall. [Whole maps](tyr-under-tyr-storage-maps.png) · [Enlarged wall comparison](jar-pile-wall-detail.png) · [Native-size comparison](jar-pile-wall-repairs.png) · [Region table](#region-work-queue)

All 20 shipped region files have been scanned. The first eight passes revised 140 pictures at 387 placements across 16 regions. Follow-up checks added 20 pictures, including the stocked round table used four times in Volcano 1, three silver furnishings and two side-facing counters. Six cover the empty throne summoned from Limbo into El’s Temple, three different mine chests, the kitchen crates and the upright polearm stand shared by three regions. Another eight form five two-piece worktables in Mines 3. The four regions with no new furniture squash in the first eight passes were Mosaic, Volcano 3, the Temple of the Cosmos and Limbo. The first three have recorded decisions on puzzle fixtures or terrain. Limbo holds objects the game can bring into other areas.

## Final checks in the five regions

| Region | What happened in DOSBox | Evidence |
|---|---|---|
| Tyr | Opened all four chests of drawers. Each reveals six slots while the cabinet on the map keeps its closed pose. All six jar piles use an 82% drawing whose base stays on the floor, including when loading an existing save. | [Four drawers](tyr-four-drawers.png) · [Alternate drawer pose](tyr-drawer-states.png) · [Intact and exposed crate](tyr-hidden-crate.png) |
| Veiled Alliance HQ | Entered with the attack bit set. The ruined beds meet their pillows and the red couch meets its stuffing. The red jars show over the wall in both layouts. | [Beds and fixtures, sheet 1](alliance-ruined-fixtures-1.png) · [Sheet 2](alliance-ruined-fixtures-2.png) · [Sheet 3](alliance-ruined-fixtures-3.png) · [Bed and wall comparisons](tyr-alliance-wall-furniture.png) |
| Mosaic | Added seven ingredients and used the opened tapestry to reach Tyr. The workbench has three occupied poses. Attacking Ikibod leaves the bench empty. Picture 703 is Fletch’s movable museum bookcase. | [Potion and return](mosaic-potion-and-return.png) · [Each ingredient in all three runs](mosaic-recipe-builds.png) · [Four bench poses](mosaic-workbench-frames.png) · [Movable bookcase](mosaic-movable-bookcase.png) · [Museum](mosaic-museum-map.png) |
| Temple of the Cosmos | Crossed all four gates from the western temple into the eastern battlefield. Placed the four relics on the western statues in sequence and on the eastern statues individually. The eastern cap rejects the scepter. | [Four crossings](cosmos-gate-crossings.png) · [Gate before use, after use and arrival](cosmos-gate-states.png) · [Western bowls](cosmos-western-bowls.png) · [Complete western ritual](cosmos-western-offerings.png) · [Eastern offerings](cosmos-eastern-offerings.png) · [Relic pixels](cosmos-eastern-offerings.csv) · [Whole maps](cosmos-whole-maps.png) |
| Limbo | Turned the Mines 1 fan through its four stored directions using the original puzzle menu. The Forest entry script brings injured Snaggle to the bed. Utella’s empty loom stands in the same place as her occupied frame in Jann. | [Fan in Mines 1](limbo-fans-in-mines1.png) · [Snaggle in the Forest](limbo-snaggle.png) · [Utella in Jann](utella-loom.png) · [Storage ledger](limbo-placements.csv) |

The [room census](tyr-alliance-room-census.csv) identifies the matching page in the [Tyr and HQ atlas](tyr-alliance-census/). Each row shows the original game, the mod before wall repairs, the corrected room and a Shattered Lands reference at native pixel scale. One crate sits behind a pile that conceals it in stock. Its census row uses a separate diagnostic capture with the pile hidden. The [intact room](tyr-hidden-crate.png) records the normal overlap.

The two newly corrected sites are Tyr (1889, 1128) and Under Tyr (1517, 1105). Tyr shares the new drawing across all six placements of object 9268. Under Tyr uses the existing drawing, raised 13 pixels for its own object. The [eleven jar piles](jar-pile-all-placements.png) cover all five regions using this picture. [Placement measurements](jar-pile-placements.csv) · [Shattered Lands at game size](shattered-lands-furniture-scale.png) · [Playtest methods and results](../../playtest/logs/2026-11-28-ravager-final-furniture.md)

## Wall-side beds, drawers and storage

The Tyr bedroom showed a band of floor between the shortened red headboard and the wall. Its joined head and foot now draw 23 pixels farther back. The two ruined green beds in Alliance HQ move back 19 pixels. The small chest of drawers sits against a wall in four Tyr rooms and two Alliance rooms. Both drawer poses move back seven pixels, keeping the base in the same place when the drawer opens.

The Alliance jars and sacks were already part of the figure redraw. Their shorter outline disappeared behind the front wall in both versions of the storeroom. Moving only the two HQ drawings back 13 pixels exposes the red jar and the sacks again. The later five-region check also found one obstruction Under Tyr and one in Tyr. Both are documented above.

[Whole maps beside the Shattered Lands upper castle](tyr-alliance-wall-maps.png) · [Original, previous and corrected rooms](tyr-alliance-wall-furniture.png) · [Using the Tyr drawers](tyr-drawer-states.png) · [Placement measurements](tyr-alliance-wall-placements.csv) · [DOSBox playtest](../../playtest/logs/2026-11-28-ravager-wall-furniture.md)

## Repairing the split beds and the Alliance storeroom

The whole-map comparison marks both bedrooms and the intact storeroom. The upper castle in Shattered Lands provides a reference at the same map scale.

![Whole headquarters map with both bedrooms and the storeroom marked, beside the Shattered Lands upper castle](split-bed-map.png)

The red bed was already in the figure redraw. Its pillow and upper blanket are picture 524. The foot and legs are 525. Scaling the two pictures separately exposed three full rows of floor through the blanket. All four placements have the same overlap. Scaling the joined 68-row image once gives a 45-row bed with a continuous blanket and the original floor line. The game still draws two objects, with their original dimensions, positions and order.

![Stock, previous PR and corrected furniture in DOSBox, with a Shattered Lands bed for scale](split-bed-and-stacks.png)

The paired bed appears at (55, 423) and (1079, 423) in the Alliance, (407, 95) in Tyr and (1996, 1340) in Mines 1. These coordinates identify the head piece. At each site the foot is 22 map pixels south. All four repaired beds matched the joined drawing in DOSBox.

![The four repaired red beds at their actual DOSBox placements](split-bed-four-rooms.png)

In the intact Alliance storeroom, the rear barrels moved seven pixels toward the foreground. The barrel supporting the sacks moved two, and the sacks moved eleven. The crate carrying the intact red vase also needed to sit on the boxes below. The crate and its vase moved another ten pixels together. The sack piles on the floor and the separate broken-crate arrangements keep their existing placements.

Pictures 2591 and 2704 in the original defect report belong to the red chair and pale table nearby. The placement review covers thirteen chairs and six tables across Tyr and the Alliance. [All nineteen placements, stock and current](alliance-bed-id-review.png) · [DOSBox playtest](../../playtest/logs/2026-11-27-ravager-furniture-joins.md)

## Freestanding shelves

The first pass lowers 19 freestanding shelves at all 54 of their placements. The first version used the 0.66 vertical scale of the Tyr furniture pass on each shelf. The later Mines 3 orb check and Volcano shop checks protect the contents of five shelves by shortening the spaces between their boards. The shelf contents are part of each picture. Its horizontal scale, floor contact and palette are preserved. The originals came from the player's Ravager files during the package build. The Loader applies the resulting pictures through the existing figure option.

## What the first pass looks like

The gold box on the two headquarters maps marks the room enlarged below. The third panel shows the upper castle in Shattered Lands at the same map scale. The two headquarters maps have identical terrain and object coordinates.

![Entire Veiled Alliance headquarters before and after, alongside the Shattered Lands upper castle](alliance-whole-map.png)

Look at the bookcase and potion shelf against the back wall. Their tops come down 20 and 19 pixels, respectively. Both now show 38 rows of artwork. Compare the space above the furniture and the proportions of the shelves in the upper castle.

![Same headquarters rooms before and after, with the upper castle as the reference](alliance-room.png)

## Loose furniture and storage

The second pass lowers 61 more pictures at 217 placements in nine regions. It covers barrels, crates, counters, benches, tables, beds and seating. Three interactive fixtures have separate open and closed drawings. Both use the same bottom anchor and the shipped animation timings.

The gold box marks the Mines 1 storeroom in the first two maps. In the enlarged view, compare the height of the wide worktable against the stacked crates behind it. The Forest scene shows a bed, its foot chest and a neighboring grape plant. In Volcano 1, compare the proportions of the round tabletop and the stool to its right. All three rows use scene renders from the Loader's built object file.

![Whole Mines 1 map before and after, next to the Shattered Lands upper castle](mines1-whole-map.png)

![Mines 1, Forest and Volcano 1 rooms before and after with Shattered Lands references](loose-furniture.png)

### Mines 1 and Under Tyr in DOSBox

After the original furniture pass, three rows of floor showed through the pair of barrels in the northern room. The upper barrel now sits seven game pixels lower, restoring its overlap with the lid beneath it. The other placement of that barrel is in a group of four by the sickroom and still fits at its original position.

The figure redraw already put Sicky on a 37 × 39 cot. Six neighboring empty cots still measured 37 × 54. Shortening their picture from the pillow down to the original foot line brings the four in Mines 1 and the two Under Tyr into proportion with the patients. The separate two-piece red bed retains its joined blanket.

[Mines 1 whole maps](mines1-revised-whole-maps.png) · [Original, previous and revised furniture](mines1-barrels-and-cots.png) · [Under Tyr map and rooms](under-tyr-cots-and-storage.png) · [Placement checks](mines1-under-tyr-placements.csv) · [Playtest](../../playtest/logs/2026-11-28-ravager-mines1-and-under-tyr.md)

The three round Volcano 2 floor displays (3527–3529) keep their depth against the paving.

## Furniture assembled from separate objects

The third pass lowers 18 pictures at 41 placements. The Forest has eight tables and 30 associated pieces. Fourteen stools and benches move closer to their tables so that the far seats tuck under the tabletop. In the Veiled Alliance headquarters, the vase initially dropped seven pixels to meet the newly lowered crate. The later stack repair moved the crate and vase together onto the lower boxes. The same vase drawing appears at nine other locations, which retain their original positions. In Mines 3 the throne back drops ten pixels to meet the seat. The earlier figure redraw supplies the rest of the Mines 3 dining-room layout.

The whole Forest is shown at one quarter of game-map resolution. The box marks the room enlarged in the first row of the detail sheet. Gedron is shown at the same scale. In the detail sheet, compare the space behind the far chair, the bottom edge of the vase, and the join between the two sections of the throne. The right column shows a Gedron table, an upper castle chest, and the throne in Gedron. The Ravager panels use the previous furniture pass on the left and the Loader's built object and region files on the right. These are map renders with the first stored pose of each picture.

![Whole Forest before and after, alongside Gedron in Shattered Lands](forest-whole-map.png)

![Forest dining room, Alliance crate and Mines throne before and after alongside Shattered Lands furnishings](grouped-furniture.png)

### Forest dining tables in play

Seven main tables and seven small side tables now retain their full-size vessels on the lowered wood. Three rear chairs moved four to six pixels from the earlier squash so their backs remain visible. All eight main tables and 30 associated pieces were checked in the game. A hanging cloth covers the middle of one long bench in both builds. Cleave’s occupied bed uses its catalogue redraw. [Playtest and remaining Forest checks](../../playtest/logs/2026-11-27-ravager-forest-dining.md)

[Whole Forest beside Gedron](forest-dining-whole-maps.png) · [Original, previous and revised rooms beside Shattered Lands](forest-dining-live.png) · [All eight tables in DOSBox](forest-dining-all-eight.png)

### Forest plants and both sickbeds

The two stands previously labelled gem tables hold harvestable acorns and grapes. Both plants and all three cup tables now retain the artwork on top of their shortened wooden supports. Cleave’s bed keeps its height when the Hero Flask revives him. Snaggle’s catalogue painting sits on the same shortened frame in his Forest room. The foot chest has two stored poses. The second pose was staged because we found no Use action at that placement.

[Whole maps](forest-plants-whole-maps.png) · [Before and after beside Shattered Lands](forest-plants-and-cups.png) · [Beds, chest and harvest](forest-beds-and-harvest.png) · [Playtest](../../playtest/logs/2026-11-27-ravager-forest-plants-and-sickbeds.md)

## Jann, Mosaic and the Silt Sea Giants

The fourth pass changes 14 pictures at 26 placements. On the maps, the gold rectangles pick out the Sultan’s room and a giant’s plank table. The Shattered Lands references show a furnished room in the upper castle and a table in Gedron at the same map scale.

![Whole Jann and Silt Sea Giants maps before and after with Shattered Lands references](jann-and-giants-maps.png)

![The Sultan’s cushions, a giant’s table and a red chair before and after beside Shattered Lands furnishings](jann-and-giants-rooms.png)

- **Jann.** Around the Sultan, applying the Tyr scale to the whole cushion opened strips of sand between overlapping pillows. On the five thick cushion drawings, the embroidered tops now sit three or five pixels lower. Only the lower edge is compressed. The thin pillows and the Sultan’s own seat keep their original depth in the pile. The two baskets near Utella’s loom use the regular Tyr treatment.
- **Silt Sea Giants.** The red chair drops from 49 to 33 visible rows. At the plank table, look at the stump stool and the giant standing behind it. The table keeps its 48-pixel width and both pieces sit on their original floor lines. The seven revised pictures also include the two angled wooden furnishings, the wall-side table and the low footstool. Generoe’s rocker keeps its three occupied poses and its empty drawing from the figure redraw.
- **Mosaic.** The movable bookcase beside Fletch and Ikibod’s stocked work surface already have the earlier artwork. Eight active busts and eight corresponding displays share a common pedestal height. The [museum playtest](#live-check-in-the-mosaic-museum) covers the seven bust interactions, Terris left in place, and all eight shards of the wall mirror.

The figure sheet shows the rooms from the built mod. Comparing the previous and new Loader output found changes only in the 14 selected pictures. All 26 placements produced a visible pixel change when checked individually. Both furniture columns use the figure redraw. The standing village giants use the idle frame and foot anchor from their animation script. Other pictures in these static renders use their first stored pose. The in-game checks for Jann and the Giants are recorded below.

The giant behind the stump stool is Gilad, object 214 at (500, 602). He also appears at the lower edge of the red-chair view. The earlier preview selected picture 2469’s frame 0, which the mod retains from the original game. For the same facing, the approved animation script selects frame 12. Both furniture builds match the approved picture and script byte for byte. The close-up below holds the furniture fixed to show the pose correction.

![Gilad with the original pose used in the earlier preview and the approved standing pose in the corrected preview](gilad-standing-pose.png)

![Fletch, Ikibod and the Mosaic displays above Utella, the seated Sultan and Generoe](jann-mosaic-giants-figure-review.png)

### Jann camp in DOSBox

The two empty baskets beside Utella’s loom were already lower. Three baskets of produce and one filled with weaving supplies still had the tall woven sides. The revised art lowers the filled baskets by five pixels at the original floor line. Both handles remain visible, and the tools still hang over the rim. All four placements were checked at game size. Keep the overlapping cushions as they are. Their tops stay in contact around the Sultan, and the small front edges read as separate pillows. The round seats in the Shattered Lands upper castle provide a reference at the same scale.

The wagon begins with both pieces hidden. When the camp script reveals them, the cover meets the shafts. Using the cart replaces both pieces with an open wagon and puts the tapestry on the sand. The party picked it up in both builds. The figure comparison pairs the same pose for the Sultan, Utella, Heroga and Zorani.

[Whole maps and cushion rooms](jann-camp-whole-maps.png) · [Basket comparison](jann-filled-baskets.png) · [Wagon and figure captures](jann-wagon-and-figures.png) · [54 placements](jann-placements.csv) · [Playtest](../../playtest/logs/2026-11-28-ravager-jann-baskets-and-wagon.md)

### The giants’ homes in DOSBox

All 12 inventoried placements were checked in the game. The three plank tables keep their 48-pixel width and original floor contact. The two red chairs, footstool, stump stools, wall-side table and angled furnishings also keep their floor positions. Keep these proportions. Generoe’s rocking animation uses three occupied poses. The fourth stored drawing shows his empty chair. It has the same seat height as the settled pose.

The earlier picture of Gilad beside the table used an original standing frame in a reconstructed scene. Gilad was away from the table during our visit. In their own rooms, Velden and Davin both displayed the approved redrawn frame 12 of that same picture, 2469. Stock Ravager displayed frame 0 at the matching cameras.

[Whole islands beside Gedron](giants-furniture-whole-map.png) · [Furniture beside Shattered Lands](giants-furniture-live.png) · [Other furniture placements](giants-other-rooms.png) · [Velden and Generoe in the game](giants-figures-live.png) · [Playtest and placement ledger](../../playtest/logs/2026-11-28-ravager-silt-sea-giants.md)

## Crypt, Cloud and the Temple of the Cosmos

### The pottery and Melantha’s hut in DOSBox

The strongest squash left only a sliver of the open jar visible behind the white cloud west of the doorway. At 82% of their stock height, both jars have legible mouths and the loose lid beside the west jar still looks like a match. The jar and cloud stayed at their original positions. The map comparison marks the west jar and the room behind the doorway. The separate jars beside the screens in Gedron provide a Shattered Lands reference.

Melantha sits in a two-piece chair beside a five-piece straw bed. The blanket and straw meet at the scale set in the figure redraw. Giving her the flute removes the chair and brings the standing giant into the room. The table, stool and rug still meet along the floor at their original size.

[Whole maps beside Gedron](cloud-whole-maps.png) · [Original, previous and revised pottery](cloud-pottery.png) · [Melantha seated and standing](cloud-melantha.png) · [All 13 placements](cloud-placements.csv) · [DOSBox playtest](../../playtest/logs/2026-11-28-ravager-cloud-hut.md)

### The Crypt barracks and Kovar’s shackles in DOSBox

In the barracks, the two blanket designs sit at the same height on all four beds. The benches still run alongside their table. The standing lamps range from 24 to 28 pixels tall, close to the 27-pixel brazier in the Shattered Lands hall. Keep the lamps, stone coffins and their sculpted lids at the reviewed scale. The silver key beside Jumah’s table can be picked up and carried in the party inventory.

Freeing Kovar used to move both shackle plates eight pixels right and seven up on the wall. The rescue swaps his figure for a static picture from Limbo. The Loader now offsets that picture so both wall plates stay where they were while he was chained. His captive and freed figures use the approved figure art.

[Whole Crypt beside the upper castle](crypt-whole-maps.png) · [Kovar before and after release](crypt-kovar-shackles.png) · [Key, tomb and lamp comparisons](crypt-key-tomb-and-lamps.png) · [47 placements](crypt-placements.csv) · [Playtest](../../playtest/logs/2026-11-28-ravager-crypt-shackles.md)

### Temple of the Cosmos in DOSBox

Keep the gates, ritual statues and jewel-topped stone posts at their original height. The eastern gate is offset in the second layout, along with the posts that carry it. The scepter darkens and relights each rune in the first layout. In the second layout the game explicitly declines the scepter. The Shattered Lands entrance in region 27h gives a comparable view of raised figures framing an open passage.

The four relics remain visible in the statues’ hands on the assembled platform. The Cup of Life registers when aimed at the head of the front-right statue. The Lyre of the Winds can be placed from the west side. All four offerings worked in stock and Obsidian Edition with the original placement and collision tables.

[Whole maps beside Shattered Lands](cosmos-whole-maps.png) · [Four gates in both states](cosmos-gates.png) · [Ritual before and after](cosmos-ritual.png) · [88 placements](cosmos-placements.csv) · [Playtest](../../playtest/logs/2026-11-28-ravager-cosmos.md)

### First pass

The fifth pass lowers eight Crypt pictures at eleven placements and three Cloud pictures at one placement each. On the whole maps, the gold rectangles mark the Crypt barracks, the Cloud pottery and the corresponding rooms in Gedron.

![Whole Crypt and Cloud maps before and after, beside Gedron at the same scale](crypt-cloud-maps.png)

In the first row, follow the back edge of the Crypt table and the stools on either side. In the second, the blankets and pillow move down toward the foot of the bed. The third shows a squat clay jar with its lid resting against the side. Its width and contact with the ground match the previous build. The Shattered Lands column shows Gedron’s dining room, upper castle beds and Gedron pottery.

![Crypt tables and beds and Cloud pottery before and after, beside Shattered Lands references](crypt-cloud-rooms.png)

- **Crypt.** The barracks tables, benches, stools and four beds take the Tyr scale. Jumah’s green table partly conceals a key. In a trial render, lowering that table and seat increased the visible key from 48 to 56 pixels. The shipped version keeps the original overlap. Kovar’s shackles were reviewed with his approved figure poses.
- **Cloud.** The open jar, loose lid and jar with a leaning lid take the same scale. An earlier redraw covers Melantha in her chair and the separate straw bed beside her. The table and stool beside her are painted into three adjoining pieces of rug. Those pieces still meet across the floor.
- **Temple of the Cosmos.** The four elemental gate capstones meet the surrounding stonework. The four central statues receive the ritual artifacts. All eight pictures occur in both versions of the temple. Both stored frames of each picture were checked against the previous build. The subsequent DOSBox check confirmed the four offerings at these dimensions.

The two Ravager columns use the Loader’s previous and revised object files and select a standing or stationary pose from the animation script where available. All 14 changed placements were checked individually under the surrounding artwork. Each of the six rooms below rendered identically across the two builds. The later regional playtests below cover these rooms.

![Jumah’s table, Kovar, Melantha, the adjoining Cloud rug, an elemental gate capstone and the ritual statues](crypt-cloud-cosmos-review.png)

## Mines 2 and Volcano 3

The barrel-and-sack pile in Mines 2 also appears twice in Tyr, once in Volcano 2 and once Under Tyr. Lowering the entire pile to 66% almost hid both barrel lids behind a foreground wall in Tyr. At 82% the lids still read separately, the sacks meet the ground and the pile sits lower beside the mine crate. Both Loader builds were rendered in the same room at each of the five placements. The rebuild changed only picture 3558.

![Whole Mines 2 map before and after, beside Gedron in Shattered Lands](mines2-storage-map.png)

![Barrel and sack pile before and after beside Gedron storage jars, with the rejected and accepted heights in Tyr](mines2-storage-rooms.png)

Two separate miners were checked against the earlier figure redraw. The first pair below shows the miner at the tunnel mouth (2479) on the second step of his animation. The second pair shows the miner with the pick (3613) on the first step. Each pair holds the room and animation step fixed. Both frames of each miner differ from stock in the built file.

On the Mines 2 map, twelve similar fixtures (2510–2521) each have three stored states. Picture 3733 has two states and two placements. Their art and animation scripts match the preceding build. The rail whistles and elevator winches are identified in the live check below. In Volcano 3, the three flagged spires (1376–1378) repeat at 128 placements along the lava and rocky ground. The lower map shows the patch enlarged above. Keep the spires at their terrain height.

![Original and redrawn miners, a mine fixture, the lava spires, and both whole maps](mines2-volcano3-review.png)

### Mines 2 in DOSBox

The later audit found 18 more placements, including eight rail switches and the four-part southern machine. [Marked map, recommendations and remaining play checks](coverage-audit/mines2-recommendations.md)

Keep the barrel-and-sack pile at 82% of its original height. Beside the crate, both lids are visible and the sacks still meet the floor. Gedron’s pottery shows a similar grouping of low containers along the room edge. Both tunnel-mouth miners and the miner with the pick already use the figure redraw. The close-ups compare the same animation step in each game.

The 13 rail whistles and both elevator winches retain their original scale. At the eastern winch, one use brought the platform into the shaft and played out the cable. A second use cleared the shaft and rewound the cable.

[Whole maps](mines2-whole-maps.png) · [Storage and miners](mines2-storage-and-miners.png) · [Rail and elevator controls](mines2-rail-and-elevator.png) · [All 25 placements](mines2-placements.csv) · [DOSBox playtest](../../playtest/logs/2026-11-28-ravager-mines2-rail-and-storage.md)

### Volcano Core spires in DOSBox

Keep the three recurring spires at their original heights. The central ridge is easier to follow where the dark tips overlap the orange lava. A private DOSBox trial applied the furniture scale to all 128 placements. The 60-, 63- and 54-pixel shapes became 40, 42 and 36 pixels tall. The eastern row gained more space between tips but lost much of its outline at map scale. In the Shattered Lands Lava Rift, tall rock arches and low outcrops also mark different parts of the channel.

[Whole maps beside the Lava Rift](volcano-core-spires-whole-maps.png) · [Current height and shorter trial in DOSBox](volcano-core-spires-live.png) · [All 128 placements](volcano-core-placement-check.csv) · [Playtest](../../playtest/logs/2026-11-28-ravager-volcano-core-spires.md)


## Ruined Alliance headquarters and the Yuan-ti tunnels

The seventh pass changes 14 pictures at 24 placements. Seventeen placements are in the Veiled Alliance headquarters, five in the Yuan-ti tunnels and two in Mines 3. Across all seven passes, 138 pictures have been revised at 381 placements in 15 regions. The whole maps mark the torn teal bed and the two-piece weapon display. The right column shows upper castle beds and a Gedron table at the same map scale.

![Whole Alliance and Yuan-ti maps before and after beside their Shattered Lands references](alliance-yuanti-maps.png)

In the Alliance rooms, look at the pillow caught on the torn teal blanket and the two loose pillows beside the green bed. Only the pillows that rested against the upper halves of the beds moved, both down 11 pixels. The floor pillows keep their positions. The sideways intact green bed, its damaged counterpart, the upright damaged bed and the torn red couch now use the Tyr scale. The earlier occupied sickbed redraw is visible in the separate review below.

![The torn teal bed, the joined weapon display and the green bed beside their references](alliance-yuanti-rooms.png)

The ruined storeroom uses four broken crate pictures across two piles. The standard squash opened a gap below the red pot. At 82% height, with the rear crates brought closer to the front ones and the pot lowered onto its crate, the stack still reads through the foreground wall. The Yuan-ti jar and two bowls also use 82% so that the pale rims remain visible against the liquid.

The two halves of the weapon display share a floor line in both regions. In each palette the assembled result matches a single 66% reduction of the entire display, pixel for pixel across the join. Earlier art supplies the three Yuan-ti shelves and the sacks and jars elsewhere in the tunnels.

![Yuan-ti vessels, the ruined storeroom trials, the occupied bed and the second weapon display in Mines 3](alliance-yuanti-review.png)

The comparisons use the previous and revised Loader object and region files. All 24 placements were checked individually for a visible difference. The only placement data changes were the vertical positions of two pillows, four crates and one pot. The final room census includes the headquarters after the attack.

## El’s Temple

Six smoking braziers flank the approach to Tantris’s throne. The two pictures differ in the direction of the curling smoke. Lowering the entire picture shortened the smoke. Instead the bowl was reduced from 22 rows to 15, and the 14 rows of exposed smoke were moved down intact. Each bowl keeps its 26-pixel width and its floor line.

![Whole El’s Temple map before and after beside the Shattered Lands hall with six braziers](el-temple-maps.png)

The enlarged views compare the throne approach with the paired braziers in Shattered Lands region 27h. The bottom row shows Pavis’s occupied and empty basins and Tantris’s second pose. All five stored figure frames decode and their pictures and animation scripts match the preceding build. Only the two brazier pictures changed in the built object file. All six placements show the change individually. These were the checks before the throne transition was played.

![Brazier rows and individual bowls with Shattered Lands references, plus Pavis and Tantris in the built mod](el-temple-braziers.png)

In DOSBox, all six lowered braziers stood on the same floor points as their stock counterparts. When Tantris rose, the game brought in a separate empty throne from Limbo. In both stock Ravager and the previous PR the seat moved 37 pixels right and 58 down, into the right-hand aisle. It also grew taller on the previous PR. Picture 789 now has a 34-row bowl, and its object has the drawing offset needed for the rim to stay where Tantris sat. The dialogue and the prisoners’ escape message still play. [Playtest and placement measurements](../../playtest/logs/2026-11-27-ravager-throne-and-workshop.md)

![Tantris seated and the vacated throne in stock Ravager, the previous PR and the repaired build](el-temple-throne-transition.png)

The green coils and red center beside the prisoner occupy the same floor space in the original game and the mod. All 623 visible pixels match in the two DOSBox captures. [Prison room beside the Shattered Lands brazier hall](el-temple-prisoner-fixture.png) · [Playtest](../../playtest/logs/2026-11-28-ravager-temple-prison-room.md)

The inventory also records three earlier figure and scenery reviews more precisely. Each of the six previously flagged stall pieces is visible in the assembled Notaku stall. The Jann wagon body and shafts each have a drawn state and a one-pixel state. The four Elderbrain tank pictures contain 98 frames between them and have no direct region placements. The later Mines 3 playtest identified the separate composite pictures used during destruction.

## Earlier figure work

The figures and their furniture can share one picture. Other scenes use a separate bed, stall front, table leg or place setting. Compared 81 stored frames across 33 pictures with the originals and examined 20 scenes with the mod's object remaps and Mines 3 placement changes applied. The panels show the original Ravager scene on the left of each pair and the existing figure work on the right. These are offline renders of the first stored pose. The Tyr stall has since been checked in DOSBox. Scripted transitions and interactions in the other rooms still need a play check.

![Original and current counters, sickbeds, basins and Notaku's stall](redraws-1.png)

![Original and current loom, seating, restraints, Mines dining table and Elderbrain](redraws-2.png)

| Scene | Finding and decision |
|---|---|
| Nnamdi and Ikibod's bottle counters, Aleka's writing table | The bottles, papers and hands meet the lowered surface. The empty poses use the lower surface too. Keep these three as references for staffed counters. |
| Sicky and the patients under Tyr | The patients' heads rest on the pillows and the occupied cots share a foot line. The chosen proportions are 37 × 39 for the four revised patient cots. Keep Cleave, Snaggle and the separate empty bed in the comparison when reviewing other beds. |
| Pavis and Tantris | The bodies remain distinct above the lowered rims. Pavis's empty basin keeps its low profile. Keep the existing poses. |
| Sultan, Fletch, Utella, Generoe and Melantha | The cushion, seats, loom and giant's bed belong with the figures. Melantha's set has its own approved 82% bed scale. Preserve those individual decisions when comparing neighboring furniture. |
| Notaku's stall | The live Tyr view shows a strip of teal shop floor between Notaku and the joined front halves. His feet, the mortar and the glassware read separately. Retain the approved counter height. |
| Mines 3 | The live dining encounter needed five bowl placements corrected. The Elderbrain tank needed two additional encounter pictures. Both sequences have since been played through. |
| Captives and mine openings | Kovar's supports, the captive's rack and the mine opening frame their figures. Review attachment to the surroundings whenever an adjoining prop changes. |

## Live check in Tyr

The left screenshot shows the approved stall in Shadow Square. In the right screenshot, look for the purple chairs against the left wall of the red-carpeted room. The lower one is picture 2590 at (1341, 238). Its visible pixels match the new, shorter drawing in the Loader’s object file. [Playtest log](../../playtest/logs/2026-11-27-ravager-furniture.md)

![Notaku’s assembled stall and two newly lowered chairs in DOSBox](tyr-live.png)

## Ikibod’s workshop in Mosaic

Picture 1479 contains Ikibod, his hands, the bottles, the tabletop and its legs. The existing redraw leaves the desk 61 pixels wide. In the same DOSBox view the tabletop sits lower, the legs meet the same floor line and the three occupied poses keep the wizard behind the bottles. The later attack playtest also captured the fourth, unattended frame in the room. Keep all four at their present scale. [Playtest](../../playtest/logs/2026-11-27-ravager-throne-and-workshop.md)

![Mosaic workshop on the whole map, upper castle reference and matched DOSBox views of Ikibod](ikibod-workshop.png)

## Live check in the Mosaic museum

The gold rectangle marks the museum on the full Mosaic map. The lower pair shows the same southern display rows from the same DOSBox camera before and after four puzzle interactions. In the lower row, Horace leaves an empty stand at the far left, Khildril breaks into pieces, and Horace takes Ellith’s place at the far right. In the upper row, Biblid holds the book from beneath Fletch’s movable bookcase.

![Full Mosaic region and museum detail above matching DOSBox views of the busts before and after interaction](mosaic-museum-map.png)

Keep the tested displays at their current height. The cream top shows where a bust can be placed, and the book remains visible against the front lip. Ellith’s pedestal moves down one 16-pixel map square when she comes off it. Horace then sits squarely on it in the lower position. The close-ups show both portable busts and the bookcase that already received the figure redraw. [Playtest log](../../playtest/logs/2026-11-27-ravager-mosaic-museum.md)

![Horace detached, Ellith in the backpack, Khildril broken, Horace placed, the exposed book and Biblid holding it](mosaic-museum-states.png)

Tamind’s sheet covers his head. Finali’s hand mirror remains visible on her stand. Kaldumeir acknowledges the coins with a message, and Terris stays as found. The wall mirror still looked cracked after seven shards. The eighth restored the reflective pane. Walking north through it returned the party to Veiled Alliance headquarters. Keep the museum furnishings at their reviewed heights. [Completion playtest](../../playtest/logs/2026-11-27-ravager-mosaic-mirror.md)

![Museum before the puzzle and after the eighth shard, with the coin response and the room beyond the mirror](mosaic-mirror-repair.png)

## Pavis’s basin and the two hinged chests

In El’s Temple the paper rests just inside the curved rim while Pavis works. When he stands, the paper and the basin stay in place. The earlier figure redraw already handles both poses. [Matched DOSBox views of Pavis](pavis-basin-live.png)

Mines 3 has a working loot chest. Its two stock drawings are identical to the closed and open chest in the Pyramid, which already received the furniture treatment. The Mines copy now uses the same proportions and retains its own drawing offsets. The gold boxes show where to find both chests and the upper castle reference in Shattered Lands.

![Whole maps of Mines 3, the Pyramid and the upper castle with the chest rooms marked](mine-chest-maps.png)

The comparison uses the same scale for all four rooms. Look at the front panel when the lid is down, then at the distance between the hinge and the top of the raised lid. In the Pyramid, the foreground wall covers the lower edge. [Playtest and fixture details](../../playtest/logs/2026-11-27-ravager-basin-and-chests.md)

![Both stored poses of the previous and revised Mines chest, the Pyramid chest and an upper castle chest for scale](mine-chest-poses.png)

### Kalak’s Pyramid

The two shelves in the eastern room drop from 64 to 42 visible rows. Keep the present height of the shelves, tables and six narrow chairs. The cabinet between the shelves is a passage large enough for the party to enter. Both placements of picture 2546 retain their original art. In play the eastern doors opened on first use. A second use offered passage and took the party to the Garden. The tall doorway beside the lower seating in the Shattered Lands Upper Castle gives a reference for that difference in scale.

[Whole Pyramid before and after beside the Upper Castle](pyramid-furniture-whole-maps.png) · [Room comparisons and cabinet in play](pyramid-furniture-live.png) · [Measurements for all 25 placements](pyramid-placements.csv) · [Playtest](../../playtest/logs/2026-11-28-ravager-pyramid-furniture.md)

The DOSBox close-ups below show the party opening the Mines chest on both builds. The map renders above show the front edge that the party partly covers.

![Matched Mines 3 DOSBox views with the loot chest closed and open before and after lowering](mines-chest-live.png)

![Pyramid chest default and staged raised pose in DOSBox, with the Mines 3 loot and second-use messages](chests-live.png)

## Mines 3 dining room and Elderbrain

The whole maps show where the two encounters sit and where to find the Gedron table used for scale. The close-ups below show what the game draws as the encounters run.

![Whole maps of stock and revised Mines 3 and the Gedron dining reference](mine-encounter-maps.png)

The earlier figure redraw already supplied the smaller table, chairs and all five diners. In play, their hands hid every red bowl during the meal. Moving the bowls eight pixels toward the front of the table makes all five visible. When the diners slump, they cover their own bowls as they do in stock Ravager.

![Stock Ravager, previous mod and corrected dining room while eating and after the slump, with a Gedron table for scale](mine-dining-live.png)

The previous build still showed stock tank art in play. The Elderbrain encounter draws a separate intact tank and a 29-frame destruction sequence. Both now carry the approved redraw, including the darker fluid, broken glass and ejected brain. The native reward appeared after the flash. [Playtest conditions and script details](../../playtest/logs/2026-11-27-ravager-mines-diners-and-elderbrain.md)

![Elderbrain intact, shattering and thrown clear in the previous and revised mod](mine-elderbrain-live.png)

## The prisoner’s rack and the weapon displays

In Mines 3, the rescuer earns 1,000 experience when the prisoner comes off the rack. The redrawn rack stays in place. The game calls the freed prisoner a miner in the farewell message. Keep the earlier figure redraw for both the occupied and empty fixture. [Stock and revised rescue sequence](captive-rack-live.png)

The lying weapons belong to a two-piece table. Both halves meet in the Mines and in the Yuan-ti tunnels. The tunnel jar and two bowls also keep their outlines against the brown floor. [Both weapon tables and the three vessels in DOSBox](weapon-tables-live.png)

The tall polearms beside the table belong to a third, separate picture, 2796. This pass shortens its shafts and stand while keeping the upper 16 rows of blade detail. The top moves down 14 game pixels and both feet keep their positions. The Shattered Lands rack in the Subterranean Temple beneath Teaquetzl provides a same-scale comparison. [Four placements in DOSBox and the temple reference](polearm-stands-live.png)

![Whole maps of Mines 3, the Yuan-ti tunnels and Volcano 2 before and after, with the Shattered Lands temple reference](rack-whole-maps.png)

[Playtest route, stock controls and rescue conditions](../../playtest/logs/2026-11-27-ravager-racks-and-polearms.md)

## Mines 3 and Yuan-ti shelves

The mine’s orb shelf exposed a problem with scaling the contents along with their support. Stock Ravager uses the same 14 × 10 blue orb on the shelf and on the laboratory floor. At the first-pass height of 33 pixels, the six on the shelf lost the lower part of their facets. Moving the three loaded boards closer together gives a 42-pixel shelf, down from 50, with all six orbs intact.

![Stock 50-pixel shelf, first 33-pixel squash and revised 42-pixel shelf in DOSBox](mine-orb-shelf-live.png)

The eight mine shelves and three tunnel shelves were each compared in DOSBox against the stock figures control. The chemical shelf still lets the party choose a reagent, and touching an orb gives the Mind Flayer’s thoughts. The two piles of jars, barrels and sacks in the Yuan-ti storeroom already use the figure redraw. Their individual containers remain visible. [All eleven shelf placements in play](mine-tunnel-shelves-live.png) · [Interactions and storeroom comparison](mine-shelf-and-tunnel-storage-live.png) · [Playtest route](../../playtest/logs/2026-11-27-ravager-mine-and-tunnel-shelves.md)

The blue box marks the orb shelf. The Shattered Lands comparison is the stocked potion stand in Gedron. It shows how much detail can fit on a low stand at the original game resolution.

![Whole mine and tunnel maps in both builds, with Gedron and its potion stand for reference](mine-tunnel-shelf-maps.png)

## Mines 3 kitchen, chests and loose furniture

The gold squares mark the two chests. The blue square marks the kitchen crates. The Shattered Lands upper castle has a low chest between two beds, shown at the lower right for comparison.

![Entire Mines 3 before and after, and the upper castle in Shattered Lands](mine-kitchen-whole-maps.png)

The previous mod lowered the little box marked “Cooking poisons” and left three neighboring wooden crates at their original height. The revised crates stand 21 pixels tall, down from 31. The party can still open all three.

![The same four kitchen boxes in stock Ravager, the previous mod and the revised mod](mine-kitchen-crates-live.png)

The chest by the lava pool opens and gives plate armor. Unlocking the chef’s chest gives the triangular key and a scroll. It continues to show its closed lid after that interaction in both builds. The comparison shows its other stored drawing in a separate staged visit.

![Both chests closed and raised in DOSBox](mine-armor-and-chef-chests.png)

The five loose chairs and the stone table already use the lower drawings. Their bases align with stock in DOSBox. The separate red bowl by the side chair and the loose blue orb beside the front-facing chair remain visible. [All six furnishings in play](mine-loose-seats-live.png) · [Playtest route, interactions and capture conditions](../../playtest/logs/2026-11-27-ravager-mine-kitchen-and-chests.md)

## Mines 3 worktables, safe and forge throne

The five lab and kitchen worktables share a dark stone top. The vial rack, bottles and coiled tubing are painted into it. Lowering only the bottom 16 rows moves each top down five pixels and leaves every vessel intact. On the long table, the native pictures meet through a bottle. It stays whole because both pieces are lowered together. The short stocked stand in Gedron gives a Shattered Lands reference at the same magnification.

![Previous and revised Mines 3 worktable alongside the potion display in Shattered Lands](mine-lab-worktable-comparison.png)

[Whole maps before and after, alongside Gedron](mine-worktable-whole-maps.png) · [All five tables at their actual placements](mine-five-worktables-live.png)

The Inquisitor’s safe is bolted to the floor. Its clamps extend before the lid comes away and rests in front. All three original poses remain visible through the unlock. [The three poses in DOSBox](mine-inquisitor-safe-live.png)

The forge throne includes a skeleton whose hands release Promere’s Hammer. The two drawings meet through the weapon. They already align in both poses, so the throne keeps its original scale. The kitchen kettle and four winged statues also retain their proportions. [Forge throne, kettle and statues](mine-forge-and-statuary-live.png) · [Playtest conditions, room coordinates and scripted rewards](../../playtest/logs/2026-11-27-ravager-mine-worktables-and-forge.md)

## The Volcano dining hall, shops and storeroom

The dining hall in Volcano 1 used two different scales. Its four set tables had retained the tall stock drawing while the adjacent bare tables and stools were lower. Picture 1321 is an identical copy of 2624, the stocked table used in Volcano 2 and both Alliance layouts. Both now use the lowered bare table beneath the original bowls, cups and platter. The two counter designs keep the painted jugs by shortening the bases below them.

![Whole Volcano maps beside Gedron and the upper castle, with reviewed rooms marked](volcano-furniture-whole-maps.png)

![Stock game, previous mod and revised mod in DOSBox, beside Gedron and upper castle furnishings at the same scale](volcano-furniture-live.png)

The rear barrel in the Volcano 2 southern storeroom moves down eight pixels. Its front partner sits on its original floor point. The side-by-side barrels and the neighboring pile from the earlier redraw keep their placements.

All 21 original Volcano shelf placements were checked against the stock game. Four shop shelves, 2979–2982, had shortened glassware, vials or books. Removing bare rows from the wood and the spaces between boards preserves each occupied row of the original. All 14 placements of these shared shelf, counter and table designs in the Alliance headquarters were checked in play. [All 21 shelf placements in DOSBox](volcano-shelves-live.png)

Another torn blanket was split across the bed pictures from the figure redraw. The head (530) and foot (531) overlap by five rows in both Volcano 1 and Tyr. The repaired blanket uses the joined 68-row drawing, lowered once to 45 visible rows. The turquoise bed nearby already has a single continuous drawing. [Both torn beds before and after repair](volcano-tyr-torn-bed-live.png) · [Playtest and room coordinates](../../playtest/logs/2026-11-27-ravager-volcano-furniture.md)

## Silver furnishings and side-facing counters

Volcano 1 has seven silver stools together in one room. Their 24-pixel width stays the same while their visible height drops from 30 to 20 pixels. The larger silver table drops from 44 rows to 29. The two matching rolled seats behind the tables each need their own placement adjustment. In Volcano 2 the seat still tucks under the table. In Volcano 1 the feet just meet its back edge. The other three tables keep their floor points.

![Silver furnishings and counters in DOSBox before and after, beside original Shattered Lands rooms](silver-furniture-live.png)

The narrow displays along the walls are counters viewed from the side. Compressing the whole picture flattened the jug and shortened the row of goods along the wall. Shortening only the bottom 18 rows lowers the top by six pixels. All 12 counters were reviewed in both builds, including four that face the opposite way and four shared by the intact and ruined Alliance layouts.

![Whole Volcano and Alliance maps before and after, beside the upper castle, Gedron and the lower castle](silver-furniture-whole-maps.png)

Both Ravager close-up columns use the mod’s figure redraws. All five furnishings still matched stock before this pass. [All 11 rooms in DOSBox](silver-furniture-all-rooms.png) · [Placement ledger and both seat joins](../../playtest/logs/2026-11-27-ravager-silver-furniture.md)

## The loom stored in Limbo

Utella and her loom share a drawing in Jann. The approved redraw kept her hands on the cloth and made the loom 45 pixels tall. When she left, a separate 55-pixel empty loom appeared with the upright on the opposite side of the rug. The empty frame now faces the same way and meets the occupied frame at the same floor point. The second camp uses the same empty object.

[Native views of both Jann camps](utella-loom.png) · [Whole Jann maps beside Shattered Lands](utella-whole-maps.png) · [Whole Limbo map](limbo-whole-map.png) · [Snaggle’s Forest bed before and after the injury check](limbo-snaggle.png) · [Using the Alliance travel tapestry](limbo-alliance-tapestry.png) · [25 storage placements](limbo-placements.csv) · [Playtest and script references](../../playtest/logs/2026-11-28-ravager-limbo.md)

## Region work queue

This table summarizes the original 943-placement inventory. The [additional placement queue](coverage-audit/additional-placements.csv) reopens review in 17 regions. The pictures column counts distinct original placement references in each region, including the installed Mines 3 placement override. The two lowering columns count placements in the first eight passes. The last column gives the outcome of the in-game review, including tests that used staged prerequisites.

| Region | Pictures | Shelves lowered | Other furniture lowered | In-game review |
|---|---:|---:|---:|---|
| 001 Forest | 252 | 0 | 56 | All 60 inventoried placements checked in DOSBox. Both fruit prompts and Cleave’s cure played through. Snaggle’s injured state checked through the Forest entry script. The chest’s raised lid was staged. Eight additional bed and covering placements captured. The duplicate bed matches the 24-row comparison bed |
| 032 Tyr | 246 | 1 | 44 | All 78 inventoried placements checked. All four drawers opened. The joined red bed meets the wall and all six jars-and-sacks piles keep their floor line. One hidden crate has a separate diagnostic capture. Repaired and revisited the eight additional banquet, market and barrel joins |
| 033 Veiled Alliance | 195 | 21 | 78 | All 131 placements checked across the intact and post-attack layouts. The 22 listed ruined-fixture placements, both storage piles and both beds are in the room atlas. Audit added damaged tables, work fixtures and wall-side benches |
| 034 Pyramid | 152 | 0 | 23 | All 25 inventoried placements checked in DOSBox. The teleportation cabinet opens on first use and takes the party to the Garden on the second. Repaired and revisited the additional barrel stack |
| 036 Yuan-ti | 104 | 3 | 5 | All eleven inventoried furniture placements checked in play, including three shelves and both redrawn storage piles |
| 037 Temple | 62 | 0 | 6 | All nine listed placements checked in DOSBox, including the six braziers, both occupied furnishings and their vacated states, and the coiled fixture beside the prisoner |
| 038 Mines 1 | 108 | 0 | 12 | All 23 placements checked in DOSBox. The northern barrels touch again. Four empty cots now match Sicky’s figure redraw |
| 039 Mines 2 | 160 | 0 | 1 | All 25 placements checked in DOSBox, including three redrawn miners, 13 ore-car whistles and both winches. The eastern winch raised and lowered the elevator platform |
| 03A Mines 3 | 219 | 8 | 12 | Dining, tank, throne, chest, prisoner release and all three weapon displays checked in play. All eight shelves, loose furniture, five worktables and all safe poses checked. Both forge-throne poses, the kettle and four winged statues reviewed. All 72 inventoried placements have in-game coverage |
| 03B Jann | 173 | 0 | 15 | All 54 listed placements checked in DOSBox. Four filled baskets lowered. Both wagon pieces open together and release the tapestry. The empty loom was checked in both camps |
| 03C Mosaic | 89 | 0 | 0 | All 19 inventoried placements checked. Completed the museum and potion puzzles, used the tapestry to return to Tyr and saw all four workbench frames |
| 03D Volcano 2 | 143 | 15 | 23 | All 57 listed placements checked in play, including 15 front-facing shelves, five side-facing counters, six silver furnishings and the repaired barrel stack |
| 03E Volcano 1 | 133 | 6 | 19 | All 48 listed placements checked in play, including the redrawn beds, six front-facing shelves, four set tables, three side-facing counters and 13 silver furnishings |
| 03F Volcano 3 | 95 | 0 | 0 | All 128 listed spires checked in DOSBox. Keep the original terrain heights. The seven destructible rocks use separate pictures |
| 041 Giants | 216 | 0 | 11 | All 12 inventoried placements checked in DOSBox. Generoe’s three rocking poses played in his house. The stored empty chair was staged |
| 042 Cloud | 131 | 0 | 3 | All 13 placements checked in DOSBox. The revised jar rim shows through the cloud. Melantha stands when given the flute |
| 043 Crypt | 175 | 0 | 11 | All 47 listed placements checked in DOSBox. Kovar’s wall plates stay fixed after release. The key, carved staff tomb and an occupied sarcophagus were used in play |
| 044 Cosmos | 86 | 0 | 0 | All 88 placements checked. Crossed the four western gates into the eastern layout. All four artifacts appeared on the statues in each layout |
| 045 Under Tyr | 135 | 0 | 15 | All 26 placements checked in DOSBox, including both empty cots, all four occupied beds and the storage piles |
| 0FF Limbo | 690 | 0 | 0 | Traced 17 furniture and puzzle placements and eight additional controls. Snaggle appeared through the Forest entry script. The four fan directions played in Mines 1 |

The [picture inventory](inventory.csv) records all eight furniture passes, the redrawn pieces examined and candidates for subsequent passes. It includes all placements found for each listed picture and catalogue package names where applicable. Candidate families are provisional. Compare all orientations and raised or stacked objects as a set before accepting a change. An area is complete when its furniture has a recorded visual decision and the affected rooms and scripted states pass the in-game check. The linked playtests identify the cases where stock conceals an object, a visual pose needed staging, or an interaction is one-way.

## Rest campfire and circular ground art

![Shattered Lands and the original and redrawn Ravager campfires, cold above and lit below](rest-fire.png)

The Loader redraws stock picture 648 for objects 1317 and 3119. Its 11 placements in nine regions share one pair of frames. The visible stone ring is 40 × 23, close to the proportions of Shattered Lands picture 158 at 32 × 18. The canvas stays 40 × 35. Both frames end on row 34. The flame and sparks rise above the fuel. The figure option controls this change and a modified source picture is left alone.

### Volcano floor art

![Original on the left and revised on the right, with the engraved disc above the glowing pit and one patch](volcano-floor.png)

The Loader projects eight stock pictures to the pitch of the Shattered Lands ring. All retain the original canvases, object offsets and script references. A custom disc quadrant leaves the whole disc untouched.

| Pictures | Visible dimensions before | After | Location |
| --- | --- | --- | --- |
| 2634, glowing pit | 57 × 48 | 57 × 32 | Volcano 2 |
| 1298–1301, engraved disc | 119 × 99 | 119 × 67 | Volcano 1 |
| 1341, 2619, 2620, circular patches | 49 × 41 | 49 × 28 | Both Volcano regions |

The disc joins at (59, 48). Its top two pieces keep 33 visible rows against the seam and the bottom two keep 34. The projection carries blue inlay and dark engraving pixels from the omitted rows.

[Compare all placements before and after](volcano-floor-placements.png). The labels give the hexadecimal region, zero-based ETAB entry and picture. The disc label identifies its upper left piece. These are static first-frame renders from the game files using playtest/regionmap.py. See the [DOSBox follow-up](../../playtest/logs/2026-12-18-ravager-floor.md) for the live checks and the limits of the disc test.

All 22 patches sit on flat floors. Volcano 2 (3D) has one 1341, ten 2619 and ten 2620 placements. Volcano 1 (3E) has one 2620. The patterned floors at 3D entries 155 and 228 show through around the new outlines. No placement needed a separate variant or a move.

The separate Jann coal pile (2569) and Mosaic apparatus (1513) have raised parts and remain unchanged.
