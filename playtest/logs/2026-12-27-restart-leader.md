# A new game stood still after RESTART

Under test: 3.0.0 with Dark Sun Recompiled 0.3.0, then branch `claude/restart-leader-freeze`. The start was a player's freeze report: RESTART from the game menu, one new
druid with the Shapeshift kit, START GAME, and the game stood still.

| What | Before | With the mend |
|---|---|---|
| Shattered Lands, DOSBox (`pens-after-arena`, the fourth member leading, the party gathered, RESTART, one character, START GAME) | Stood still, 1 of 1 | The Announcer's scene, the show fight and the arena, 1 of 1 |
| Shattered Lands, Recompiled, the same, 4:3 and wide | Stood still, 2 of 2 | The Announcer's scene, 2 of 2 |
| Wake of the Ravager, DOSBox (`ravager-roost`, the same steps) | Nobody of the party on the map, 1 of 1 | The new character in Tyr's street, spoken to, 1 of 1 |
| Wake of the Ravager, Recompiled, the same | | The new character in Tyr's street, 1 of 1 |
| Shattered Lands, DOSBox, the party spread out at RESTART, or in a fight | Began well, 1 of 1 each | |
| Shattered Lands, DOSBox, the fourth member leading, gathered, and a save of one character loaded | | Loaded well, 1 of 1 (the save sets the leader; the mend has no part in it) |

**The cause** is in [DEVELOPMENT-INTERNALS.md](../../obsidian-edition/DEVELOPMENT-INTERNALS.md#the-leader-after-restart): RESTART keeps the number of the last party's leader, and the new
game's first region moves that member off the map. In a smaller party the member isn't there, and the move writes outside the
list of figures. The report's memory showed the same bytes as both runs here: `DF 84 0C 41` or `DF 00 0C 41` at the start of
member 4's empty record, 40 08 60 06 (840h, 660h) further on, and the list's block header written over.

**Who could meet it.** Anyone in the game with or without the mod's kits: the leader second, third or fourth, the party gathered, RESTART, and a new party with nobody in that place.
The kit and the class don't matter. A fresh start of the program is safe.

**Saves.** Those on disk aren't touched. Shattered Lands stops before the new game can be saved. In Wake of the Ravager the broken start could be saved.

No new area was seen; no water to note.
