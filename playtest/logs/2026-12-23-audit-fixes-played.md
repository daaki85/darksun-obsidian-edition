# 2026-12-23: the code audit's last fixes seen in the games

Four fixes tested only by script so far, played in the mod before them (aabd3eb66) and after (1e8f10280), side by side in
two DOSBoxes, each with its own folder and display. Memory edits throughout, never saved.

| What | Where | Before | After |
|---|---|---|---|
| A save made on a new map, loaded after the map changed | Shattered Lands, the Cliff: a talker, jars, stones and a trigger put first in `cliff.json` after the save | [the wreck moved, Toma and the crates floaters and stones](img/2026-12-23-audit-fixes/older-save.png); [the west way out opened the new talker's talk](img/2026-12-23-audit-fixes/older-save-way-out.png), the party stuck | all in place, the searched jars still empty, Toma's own talk, the way out to the Far Sands |
| The slig is large | Shattered Lands, two sligs (object 269) put on the Cliff | no "a large target" line | Gerakis's long sword: "1d12 = [11] ... (1d12 for 1d8: a large target)" |
| Reverse Winds ends with its fight | Wake, Tyr's street, the next fight's first round | [Ar'Anda's sling: "-5 Reverse Winds", 16+](img/2026-12-23-audit-fixes/reverse-winds.png) | no -5: 2+ |
| Dispel Magic against Turn Undead's fear | Wake, Terrannus made cleric 7 / fighter 12, the foes undead of 5 hit dice | weighed at 12: "needs 20 or less" | weighed at 7: "needs 45 or less" |

A Shattered Lands save keeps its area's people as they were, so the talker put in later isn't there on the way back.

## Found, and fixed in this branch

- **The shot that opens a fight** comes before its first round, so it still took the last fight's -5: 6+ on a miner where 2+ was
  right. Now 2+ (95%), with all four party members still marked.
- **Dispel Magic's line** worked out a chance of its own. It said level 0 behind Turn Undead's fear, and nothing behind an effect
  already gone, so "dispelled" was said of a fear that stayed. The game pushes its chance before the d100: the line reads that.
- **Effect names**: a log joined to a running Wake game said "Poisoned" for Afraid. See below.

## Found, not fixed

- **The new spells' effect records are in memory the game uses** (Wake). Records 113 to 119 (`ns_effects`) were taken as empty, but
  the game's next segment starts one byte into 113 (load + 3D620h). After a few minutes of play Cat's Grace's name was "C" and
  other bytes, and Erdlu Claw's had lost its first letters. Not looked at: what the EFFECTS screen then shows, and what the game
  makes of the names found where it keeps its own.

## Learned

- **Testing a save under a changed map**: put the new pieces first in the layout, run `python -m dsloader.areanumbers`, start again
  and load. A person put in a layout needs a piece in its `objects` too, or the Loader leaves the map out. A save made on a map
  that is left out stops the game as it loads.
- **Starting a fight in Wake at will**: `startat.py --rav 0x32 99 62` (a miner three squares off), the sword pointer (DS:1440h is
  4), a click on him. The leader's missile weapon shoots before round 1. `startat.py` needs the walk pointer (1).
- `ravfight.py state` lists 32 objects; a later fight's foes can be past them (34, 35).
- The USE screen keeps the level last shown: look before counting LEVEL presses.
- Turn Undead's circle needs clear floor under the pointer: a click on a wall or behind one says NO LINE OF SIGHT.
- Water: none seen in the miner's house.
