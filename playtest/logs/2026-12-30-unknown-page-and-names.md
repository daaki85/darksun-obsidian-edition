# U after Tab, the empty page, a plus twice and a name in one word (2026-12-30)

Dark Sun Recompiled, 1920x1080, quick saves and autosaves off. Issues 1985, 1986, 1987 and 1989, all from Codex, with Codex's saves (`pr-assets`, `playtest-3-0-5`).

## U after Tab (1985)

Codex's build had no mend for the I key (1975) yet. On the one with it (DSCLOG 38d36b71, DSCLOG2 dc8c0fe1), with nothing else changed:

| Keys | Shattered Lands | Wake |
| --- | --- | --- |
| U, Tab, U on the map | the map | the map |
| U, Tab, Enter, U, U in the grate fight in Draj, on Jaardoon's turn | open, open, open, the fight, open | not played |

## The empty page (1986)

A right-click on an item, then a right-click on its page:

| Item | Before | With the fix |
| --- | --- | --- |
| Shattered Lands, the relic trader's Manual of Quickness in Action | UNKNOWN | the shop |
| Shattered Lands, the trader's Ring of Fire Resistance | not played | Resist Fire's page, as it should |
| Wake, a longsword given power 100 and no spell to show (a memory edit) | not played | the inventory |
| Wake, the same with the Tome's numbers (317, type 77) | not played | the inventory |
| Wake, the same with Hold Person | not played | Hold Person's page |
| Wake, the same with 326, one of the game's effects with no text | not played | the inventory |

- An item's record has the spell its page turns to at +2 (one past its number). It is 0 for the Storm Ring, El's Drinker, the Belt of Might, the
  Helm of Might, Phrain's Bow and others: they opened UNKNOWN as well. None of these was played.
- A new byte in the program needs Recompiled's program built again (`tools/build_mod.sh`). Without it the old code runs on, and the fault seems to be still there.

## The plus twice (1987)

Grate.SAV, templars and defilers chosen, the grate clicked with the walk arrow from beside it (the eye only looks at it). C'lex'at, Tab and Enter:

- before (Codex): "with Bone Gythka +3 +3 (2d4+3)"
- with the fix: "C'lex'at attacks Jaguar Warrior with Bone Gythka +3 (2d4+3): d20 = 8, needs 10+ (55%), hits AC 5, target AC 3 -> miss"

No item name in Wake ends in a plus.

## The skeleton warriors (1989)

BeforeCamp.SAV, west down the north corridor to the campfire. The turn box says "Skel. Warrior", and so does each line of the log ("Zontorra attacks Skel. Warrior with
Dragonsbane +4"). A creature's name is 16 bytes with the zero at its end, so "Skeleton Warrior" doesn't fit.
