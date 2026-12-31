# A rest that goes dark, and the inventory's long messages (2026-12-30)

Two small faults for the release after 3.0.6. Dark Sun Recompiled 0.3.6 with the mod of 3.0.6, both games, 1920x1080, quick saves and autosaves off.

| What | Before | After |
| --- | --- | --- |
| A paid night at the Harbinger's Roost (Wake of the Ravager), the darkest moment: the street's brightest dots (99th percentile of 255) with the room at 0 | 51 | 0 to 4 |
| "CANNOT USE TWO HEAVY WEAPONS" in the inventory's message bar, Wake | the last S cut | whole |
| The same, Shattered Lands | not played | whole |
| "CAN'T CHANGE LEADER IN COMBAT", Wake | not played: the bar leaves out its last dots | whole |
| "CANNOT PUT CONTAINER IN BAG", Wake | | whole, as before |
| "CAN'T USE ITEM W/ITEM IN A BACKPACK", Wake | cut | cut: it is longer than the original game's bar too |

The messages were put in the bar by a memory edit (below), not by the refusal itself. In Shattered Lands a click on another member's leader mark in a fight moved the
mark and wrote no message.

## Learned

- **The message bar with any words**: the empty quiver slot's name, `AMMO`, stands in the game's data segment. Write other words over it (they run into the names behind
  it, so load a save afterwards and never save), open the inventory and rest the pointer on that slot, (320,200) at 1920x1080: the bar shows them.
- **A dark moment in a film**: measure the brightest dots of one part, not its mean. Grey specks on a street barely move the mean.
