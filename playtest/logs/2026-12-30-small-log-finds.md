# Small faults in the combat log (2026-12-30)

From the reports of Codex's playtest of 3.0.5. Both games on Dark Sun Recompiled 0.3.5, 1920x1080, with quick saves and autosaves off. Hit points, a
death, spell slots and a foe's side were set in memory for the tests.

| What | Before | After, seen in play |
| --- | --- | --- |
| Color Spray on empty ground, the fight over at the cast (Wake, the Feyr) | no line | `Color Spray affects nobody`, then `Fight over` |
| Burning Hands on empty ground (Shattered Lands, the Skull Temple's fight) | a line only while the fight went on | `Burning Hands hurts nobody` |
| Fireball by a caster under Prayer (Wake) | `= 27`, and 14 HP lost on a save | `+1 Prayer = 37`, and 37 lost; four of four agree |
| Lightning Bolt by a caster under Prayer (Shattered Lands) | `= 22`, and 23 HP lost | `+1 Prayer = 20`, and 20 lost; seven of seven agree |
| Fireball by a caster with no Prayer, the targets with one (Wake) | | no bonus in the line, and the HP lost agree |
| A saving throw for a dead member (both) | `failed: full damage, 29` | `Pethius is already dead -> unaffected` |
| Prayer in a saving throw (both) | `-1 Prayer, the other side's +2 DEX 16 dodging` | `+1 Prayer +4 DEX 20 dodging`, `-1 Prayer = 5` |
| The game stopped for 20 seconds in the middle of a blow (Wake) | `takes none of the 10 damage`, then `(-10: 10 of the 13 rolled)` | `(-13)` alone |
| The area editor's Check all maps | a blank rectangle over the map | the map stays |

- The games add Prayer's 1 to a spell's damage before a save halves it: 36 + 1 rolled is 18 on a save, 27 + 1 is 14. The caster's Prayer counts, not the
  target's.
- **Not faults**: the village fire's dim buttons (its green hand explains it: the shaman hasn't asked the party to stay), and two autosaves of one minute (two fights).
