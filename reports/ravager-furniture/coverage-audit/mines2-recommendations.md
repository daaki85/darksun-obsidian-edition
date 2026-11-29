# Mines 2 and similar furniture decisions

**Keep the Mines 2 equipment at its current height for the first playtest.** The earlier DOSBox pass covered 25 placements. The audit identified another 18 placements across 14 pictures. All 14 use their stock bitmaps. The clearest risk is breaking the machine at the south of the map. The other risk is making a control's setting unreadable at game size.

![Whole Mines 2 map with all 18 placements marked and examples of the four fixture types](mines2-equipment-map.png)

The map and close-ups are reconstructions from the installed region and object artwork. The [earlier DOSBox captures](../mines2-rail-and-elevator.png) show the whistles and winches. The [playtest log](../../../playtest/logs/2026-11-28-ravager-mines2-rail-and-storage.md) records which interactions were reached.

| Fixture | Suggested treatment | What would settle it |
|---|---|---|
| Southern machine, four parts (2500, 3176, 3177, 3179) | Preserve the drive, supports and base as a unit. The drive ends at map row 1409, the supports start at 1410, and the base starts at 1474, immediately below the supports. Three pieces have five stored frames each. | Compare the operating cycle on the actual floor. Watch the shaft between the gears and the frame below. If the machine needs shortening, shorten a plain stretch of support and shift the entire drive with it. Preserve the gear diameter, the shaft alignment and the planted base in every pose. |
| Eight two-position rail switches (2502–2509) and five control panels (3723) | Retain the lever length, pivot and indicator. The small green light in the panel's second frame is an important part of the drawing. | Throw a switch both ways, check the game's up/down description, then call and board the ore car to verify the route. Capture each panel in context and both displayed states where reachable. If the controls disappear against the ground, first try a one-pixel highlight on the handle or indicator housing using the existing palette. |
| Fire ring (648) | Preserve the stone rim and compare the burning and extinguished poses on this floor. Its small silhouette is already close to ground level. | The picture occurs 11 times in nine regions. If contrast needs help only in Mines 2, try a local floor adjustment and compare with the same ring on another floor before making a shared art change. |

The earlier pass already found a workable storage proportion. Keep the 82% barrel-and-sack pile (3558). At 66% the foreground wall in Tyr nearly hid both lids. The two miners drawn into tunnel openings also have an established treatment: preserve the surrounding rock and use the same animation pose when comparing the miner. The eastern winch was raised and lowered in play. The initial whistle check did not witness the car arrive. [Storage and miners](../mines2-storage-and-miners.png) · [Tyr wall and Gedron storage reference](../mines2-storage-rooms.png)

If the goal is to make the passages easier to follow from the whole-map view, try one reversible floor-color sample at a rail junction. Lift the walkable earth by one existing brown palette step and keep the surrounding rock dark. Compare the route at whole-map scale, then check that the switch can still be read at native size. The follow-up below shows the result. [Mines 2 and Gedron whole maps](../mines2-whole-maps.png)

## Follow-up in DOSBox

The western winch was operated twice in range. Its description changed from wound to played out and back to wound. At the rail junction, using the switch changed its description from UP to DOWN. The whistle could be used there. At the southern machine, two uses of the winch moved the basket out of the frame and back again. The upper machinery and lower support meet in both end poses. Keep the equipment at its current scale. The car route, individual intermediate machine frames, the five control panels and the fire-ring states still need separate gameplay evidence. [Equipment states in DOSBox](mines2-controls-in-play.png)

The [local floor-color trial](mines2-local-floor-trial.png) lifts the existing earth colors by one palette step on walkable cells around the rail junction. At room scale the lighter earth is visible below the lever. At whole-map scale the effect is slight. The shipped floor retains its current palette while that choice is under review.

## Where the same reasoning applies

- **Tyr and the Pyramid.** All nine confirmed joins now meet. The barrel correction uses one shared floor line at all four placements. [Table and stalls](repaired-tables-and-stalls.png) · [Four barrel stacks](repaired-barrel-stacks.png)
- **Forest and Mines 1 beds.** Both copies of the Forest bed now use the checked 24-row bed drawing. Mines 1’s empty cots matched to Sicky’s occupied artwork provide a precedent. [Forest rooms](repaired-forest-beds.png) · [Mines 1 cots](../mines1-barrels-and-cots.png)
- **Mines 1 and Mines 3 moving fixtures.** For the Mines 1 fan, compare all four directions against the same housing. For Mines 3's worktables, inspect both halves together and retain the floor contact. The existing DOSBox comparisons provide examples for the southern Mines 2 machine. [Fan directions](../limbo-fans-in-mines1.png) · [Mines 3 worktables](../mine-five-worktables-live.png)
- **Alliance HQ and Under Tyr.** Check wall contact in both Alliance rooms containing bench 521. If the exposed floor makes a bench read as pulled forward, try moving that placement back five pixels and inspect its feet. In Under Tyr, the newly found bier pieces duplicate the reviewed Crypt art byte for byte. Record that shared decision after comparing both rooms. [Alliance wall fixtures](../tyr-alliance-wall-furniture.png) · [Under Tyr bier](other-inventory-examples.png)
