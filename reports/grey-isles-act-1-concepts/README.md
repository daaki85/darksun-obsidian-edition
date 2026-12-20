# Grey Isles Act 1 map review

[Encounter, class and treasure proposals](encounters.md) ·
[Message trigger playtest](../../playtest/logs/2026-12-20-isles-messages.md)

[![All four maps with aligned crossings and enlarged details](overview-preview.jpg)](overview.png)

[Full overview at 7,808 × 3,800](overview.png) · [Area 20 as shipped](stock-20.png) · [Area 20 with the proposed pass](elven-pass.png)

All four maps face north. The three outdoor maps touch at their edges. The tunnel is a cutaway above the cliff. Its entrance lines up with the arch below, so the dashed vertical line represents a change of map underground. Each full map covers 128 × 98 squares at 16 pixels per square. The three close-ups across the top and the entrance detail on the right are enlarged.

**These are the approved drawings.** For the playable version see the
[rebuilt overview](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/b2f4e8afcfb7fef0e53e3157bb347f99ebbdc230/pr-1161/crossing-overview.png)
and the [DOSBox round trip](../../playtest/logs/2026-12-20-isles-crossing.md).

[Elven Slavers](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/b2f4e8afcfb7fef0e53e3157bb347f99ebbdc230/pr-1161/map-elven-pass.png) ·
[Far Sands](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/b2f4e8afcfb7fef0e53e3157bb347f99ebbdc230/pr-1161/map-far-sands.png) ·
[Cliff](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/b2f4e8afcfb7fef0e53e3157bb347f99ebbdc230/pr-1161/map-cliff.png) ·
[Collapsed Tunnel](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/b2f4e8afcfb7fef0e53e3157bb347f99ebbdc230/pr-1161/map-collapsed-tunnel.png)

## A · Through the Elven Slavers ridge

I previously described area 20's east edge as open. That was only true on the far side of the ridge. The [earlier DOSBox walk](../../playtest/logs/2026-12-20-isles-tunnel.md) began at (122, 40), between the ridge and the trigger. It proved the crossing from there. The campaign now opens a pass from the main desert.

| Original Elven Slavers | Proposed pass in the campaign |
| --- | --- |
| [![Stock cliff and blocked approach](stock-20.png)](stock-20.png) | [![Same map with a pass cut through the ridge](elven-pass.png)](elven-pass.png) |

On the stock map, Check area's four-direction fill puts (60, 40) and the east trigger at (126, 40) in separate regions of 6,872 and 1,124 squares. On row 40 the eight squares from column 105 through 112 block the route. The red dots mark them. The proposal cuts a sandy pass through this stretch and flares out to the existing trigger. Shrubs stay above the cut, with cacti and rocks below. The far side continues the same pink sand into 19.

## Crossings in both directions

Coordinates count from zero at the upper left. The rebuilt maps use these arrivals.

| Crossing | Outward trip | Return trip |
| --- | --- | --- |
| A · 20 and 19 | Leave 20 at column 126, rows 28–46. Enter the Far Sands near (3, 40). | Leave by the west pass. Arrive in 20 at (123, 40) facing the new cut. |
| B · 19 and 1 | Both banks frame rows 50–61. Continue east along row 56 to (3, 56) on the Cliff. | Follow the pale channel west to (124, 56) in the Far Sands. |
| C · 1 and 22 | Enter the northward arch near (103, 21). Arrive inside at (14, 94), heading north over sand. | Leave through columns 12–16 on the south wall. Return to (103, 24) below the arch. |

I checked the proposed pass against the stock grid in memory. All 19 trigger squares connected to the desert and the return point. On the other three drawings I traced the connected terrain in both directions and checked the entry and return points. The later DOSBox walk crossed all three joins in both directions and started the night fight on the Cliff.

## 19 · The Far Sands

| Proposed terrain | Shattered Lands 20 · Elven Slavers |
| --- | --- |
| [![Two routes around the mesa](far-sands.png)](far-sands.png) | [![Elven Slavers](stock-20.png)](stock-20.png) |

[Numbered route](far-sands-route.png) · [Prototype map](../../playtest/logs/img/2026-12-20-isles/map-far-sands.png)

In 20, small plants repeat along the rims, the central dunes interrupt the sand and the fence confines the camp to one corner. Two low shrubs account for 340 of 506 scenery rows. Of those 340, 261 have their anchors on four dark mesa tiles. Of 32 tall cacti of three kinds, 31 stand on the four common sand tiles.

Here a long mesa divides the crossing. The stones at **02** mark the choice between the two paths. Broken columns at **03** identify the high route. Tents, jars and a cold fire sit together on the bank at **05**, where the wash widens. A trail of ribs leads towards the pass. The sand and rocks gradually turn ochre, and a tongue of silt extends west from the Cliff. The desert between those groups stays open so a landmark still reads at game scale.

**Review choice.** Two routes give the return walk a different view. The long mesa also leaves less usable sand than in 20. Shortening its eastern tip would open up the approach to the pass.

## 1 · The Cliff

| Proposed terrain by day | Shattered Lands 2 · Silt Sea |
| --- | --- |
| [![Ochre shelves above the silt](cliff.png)](cliff.png) | [![Silt Sea](stock-2.png)](stock-2.png) |

[Numbered route and night positions](cliff-route.png) · [Prototype map](../../playtest/logs/img/2026-12-20-isles/map-cliff.png)

In 2 the coastline cuts deep into the land. Tall cacti gather on the shelves, low plants trace the pale channels and the bridge and ruins mark narrow crossings. The two most repeated plants account for 193 of 439 on-map scenery anchors. That concentration leaves large stretches of silt empty.

Here the upper shelf and lower bank carry across the boundary from 19. The high path runs under the lookout at **02**. The lower path passes a rib cage and a stranded skimmer with scattered cargo at **04**. Both lead to **05** before the broken columns turn north towards the tunnel. The silt islands give a sense of distance. They have no proposed exits. The cove leaves space for four night floaters and for the party to manoeuvre.

**Review choice.** Both paths meet before the ambush. Players on the lower path get a close look at the wreck while the upper path gives a longer view of the ridge.

## 22 · The Collapsed Tunnel

**Where does it lead?** The Green Age halflings used this road to reach the Grey Isles. In [the current dialogue](../../obsidian-edition/grey-isles/areas/sl/collapsed-tunnel.json), the Old Watcher kept the lamps lit and sent the children on when he heard the roof crack. The eastern road disappears under the fall at **08**. The sign there reserves the onward passage for a later act. Act 1 has one usable doorway, the south arch back to the Cliff. The exact landing beyond the fall is still undecided.

**Story sources.** Laussa describes the collapsed crossing in Shattered Lands. The Watcher's account of sending children ahead was written for Act 1. [What the original dialogue says](encounters.md#the-children-and-the-collapse) includes a separate story about the Druid's son.

**Why go in?** [Laussa points the way and the sage identifies the lights](../../obsidian-edition/grey-isles/areas/sl/far-sands.json). The player can follow those clues, find the surviving lamps, hear the Watcher's account and see what stopped the crossing. There is no rubble-clearing puzzle in this act.

| New concept | Shattered Lands 40 · Sewers |
| --- | --- |
| [![Sand, a rock spur, five lamps and the buried east road](tunnel.png)](tunnel.png) | [![Sewers, the main drain and the Tari passages](stock-40.png)](stock-40.png) |
| **30 · Darkhold** | **28 · Rooms and galleries** |
| [![Rock passages at Darkhold](stock-30.png)](stock-30.png) | [![Separate rooms and dark space in area 28](stock-28.png)](stock-28.png) |
| **43 · Sandy passages** | **31 · Surface ruins** |
| [![Area 43 with tan floors and broken sight lines](stock-43.png)](stock-43.png) | [![Remains of buildings in area 31](stock-31.png)](stock-31.png) |

[Numbered route](tunnel-route.png) · [Earlier concept](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/c59f71d40d6bc07be58f81bee2fccd61b60c989b/reports/grey-isles-act-1-concepts/tunnel.png) · [Prototype map](../../playtest/logs/img/2026-12-20-isles/map-collapsed-tunnel.png)

### How the route reads

* **01–03.** Windblown sand continues north from the Cliff. Two passages wind around a rock spur and meet again before the first surviving lamps. Short stretches of paving and a snapped pillar hint at the buried road.
* **04–06.** Two orbs light a broken floor pattern. One survives at the bend above the buried stores, where pots and a crate sit against a wall. Two more flank the Old Watcher. The side passages end in rock.
* **07–08.** Beyond the Watcher, straight wall fragments make the old road recognisable again. The marker stands just before the roof fall. Rubble covers the full width of the paving. The way back is south through **01**.

### What the stock dungeons show

The sewers are region 40 in decimal, or 28h in the [play notes](../../playtest/ROUTE.md). Area 28 is a different map. The broad sewer drain is easy to follow, while the lower passages have many short turns, grates and heaps of debris. The tunnel uses the same contrast between open and tight ground. Its fork rejoins, so players returning from the collapse can take the other side.

Darkhold has frequent bends, rock projections and objects tucked into niches. Area 28 separates distant rooms with darkness. Area 43 shows how plain sand can carry the eye between landmarks. Here those choices keep the first stretch dark and rough. As in the surface ruins of 31, fragments of a structure tell the player where it used to stand.

The drawing has **3,276 connected floor squares**. Of those, 1,014 retain paving and 2,262 are bare ground, about 69%. The earlier concept had 4,240 connected squares. The surviving lamp groups and the Watcher's hall are intentionally easier to see across than the lower sewer passages.

| Map | Connected squares | Share with three squares of clearance |
| --- | ---: | ---: |
| Sewers (40) | 4,936 | 4% |
| Darkhold (30) | 3,137 | 9% |
| Rooms and galleries (28) | 2,695 | 10% |
| Sandy passages (43) | 5,183 | 8% |
| Tunnel concept (22) | 3,276 | 24% |

For clearance I counted centres where every square within a three-square radius belongs to the same connected patch. This compares roominess, including the effect of the big chambers. Stock measurements use the game's blocking grid. The drawing has no object blocking yet. It has a single connected floor, an opening at columns 12–16 on the south edge and no path through the fall. Passage in the engine, the lighting and picture limits still need a build after review.

## What the measurements cover

| Map | Prototype connected squares | Proposed connected terrain | Scenery marks in drawing | Stock connected squares |
| --- | ---: | ---: | ---: | --- |
| Far Sands | 514 | 5,495 | 494 | 20 · 6,872 |
| Cliff | 514 | 3,814 | 421 | 2 · 3,180 |
| Tunnel | 289 | 4,275 | 224 | 28 · 2,695 / 30 · 3,137 / 31 · 7,632 |

For the stock and prototype maps I used Check area's four-direction fill on the blocking grid and took the largest connected patch. A separate fill on the drawings counts square centres connected to each entrance before blocking by objects. The dashed paths were sampled against those terrain masks. These estimates show how much of the map the design uses. Only a built layout can establish actual passage, picture budgets and gameplay.

For the placement comparison I counted scenery with an anchor inside the map and no matching RDFF record. This excludes actors and many interactive objects. I counted another such anchor within three squares in both axes, excluding the row itself.

| Stock area | Scenery anchors | With a neighbour | With the same object nearby |
| --- | ---: | ---: | ---: |
| 20 | 506 | 487 | 330 |
| 2 | 439 | 404 | 240 |
| 28 | 152 | 119 | 8 |
| 30 | 201 | 150 | 19 |
| 40 | 222 | 190 | 44 |
| 43 | 235 | 165 | 18 |
| 31 | 332 | 298 | 142 |

This is why the outdoor drawings repeat a few kinds of plants in clusters, while the tunnel puts different objects together according to the room. The drawing counts include hand-placed props and plants, excluding characters, terrain and labels. They are separate from the game's object records, draw rows and distinct pictures. The seven original images are full editor screenshots. The proposed pass, revised maps and combined overview are review drawings.
