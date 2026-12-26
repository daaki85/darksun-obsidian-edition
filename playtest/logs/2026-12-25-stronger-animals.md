# 25 December 2026 · A stronger jaguar and stronger soldier kanks

**Under test**: `claude/stronger-animals`, Shattered Lands in DOSBox, up to three games at once, each with its own worktree, game
copy, work folder and display. Computer Control played every fight, with the party at full hit points first. Parties: `temple-saved`
raised to levels 7 and 8, and the raised saves after the war (A: levels 8 to 10, C: 9 to 12). All have magic weapons and scores up to 22.
The kanks' chance was set to 100% in the test copies.

## The kanks (`startat.py far-sands 63 84`)

| Kanks | Party | Rounds | Damage taken | Paralyzed |
|---|---|---|---|---|
| 5, 33 hit points, DEX 12 | levels 7, 8 | 2 | 0 | nobody |
| | A | 2 | 22 | Cromwell, twice |
| | C | 2 | 4 | nobody (three saves) |
| 5, 51 hit points (CON 18), DEX 16 | A | 3 | 27 | nobody |
| | A | 3 | 19 or more (the log's end was lost) | Cromwell |
| | A | 3 | 22 or more (the same) | Cromwell |
| | C | 4 | 18 | Finster |
| | C | 4 | 16 | nobody |

- **The bite**: "Paralysing attack: lasts 13 rounds unless saved against (2d8 = [6 + 7] = 13)", then the saving throw. The paralysis ends
  with the fight.

## The jaguar (`startat.py 48 106 63`, the Ranger's and the Druid's bits off: `sheetbyte.py 1 0x12 0x20`, `3 0x12 0x80`)

| Jaguar | Party | Rounds | Damage taken | Turns it had |
|---|---|---|---|---|
| One, 8th level, 52 hit points, DEX 12 | levels 7, 8 | 1 | 0 | none |
| | A | 1 | 0 | none |
| | C | 1 | 0 | none |
| One, 8th level, 76 hit points (CON 20), DEX 18 | levels 7, 8 | 1 | 1 | one |
| | A | 1 | 0 | none |
| | A | 1 | 16 | one |
| | C | 1 | 0 | none |
| One, 12th level, 114 hit points | A | 2 | 0 | none |
| | C | 2 | 12 | one |
| Two, 8th level, 76 hit points each | A | 1 | 9 | one |
| | C | 2 | 1 | two |
| The two as the branch has them | A | 2 | 15 | two |
| | C | 2 | 4 | two |

- **Why the first one fell**: initiative is 20 + d10 + the DEX adjustment. With DEX 12 it has none and each member of these parties has
  3 or 4, so it was last each time, and one round of such a party deals 49 to 61 hit points.
- **With a Druid and a Ranger** (nothing changed in memory): "The jaguars look at you for a long time. Then they turn, and walk back into
  the dark.", and both are gone.
- **The rake**: five attacks a turn in the log: 1d3, 1d3, 1d4+1, 1d4+1, 1d8.

## An older save

A quick save made beside the five kanks with the build before this change loads. Those five keep their old numbers (13 hit points) until the
next visit brings new ones.

## Learned

- `startat.py` out of the Far Sands and back doesn't roll the kanks' visit again: load the save afresh for each fight. The way out by the
  map's own exits does roll it.
- `foeset.py`'s list goes to a file before `head` reads it, or the tool stops on the closed pipe.
- A layout holds a creature's stats twice, in the objects list (one line) and in `actors`: change both.
