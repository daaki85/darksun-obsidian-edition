# The City of Draj: maps in waiting

Three maps for a chapter after the last battle. They have no people, exits or story yet, so they
stay here, outside the Loader's search path and the release zip.

| Slot | Layout | Built from | Sky |
| --- | --- | --- | --- |
| 17 | `draj-market.json` | Area 11's houses in the arena's colors, under the arena's own front | Open |
| 23 | `draj-villa.json` | Area 41's brick and stone (the slave pens) | Indoors |
| 32 | `draj-pyramid.json` | Area 28's walls in the arena's red | Indoors |

## Where things are (columns, rows)

**Market.** The Golden Moon gate is in the south wall (79-87, 94) and the way to the temple precinct in the north
(82-83, 9-11). West side: the pulque house (8-34, 15-33), the weavers (42-66, 14-30), a potter (7-20, 40-52), a big
household (6-25, 58-74), the obsidian smith (32-50, 68-84), the featherworker (56-73, 71-84). East side: the templars'
post (98-121, 15-34), House Tsalaxa's front court (106-125, 40-58), the slaves' quarters (97-125, 66-87) with a bone
pen before its door. The well is at 63-66, 53-55 and the sewer shaft at 75, 65.

**Villa.** The street passage comes in at the west (0-17, 42-48) to the court and its pool (24-57, 30-58). North:
dining hall, counting room, the patriarch's study, two bedrooms on a gallery. South-west: kitchen, servants, guards
and armory. The hidden school of the mind is at 46-61, 65-77 with two cells below. The east half is grain stores.

**Pyramid.** The way in is in the south (58-69, 84-97). Then the hall of serpents (46-81, 68-86), the Crystal Garden
and its basin (38-89, 27-57), and the king's high chamber (48-79, 4-18). West: the moon priests' shrine and beds, and
the captives. East: a locked store, the archive, the king's workroom and the guards.

To try them, copy the JSON files into `areas/sl/`, start the game, and use `playtest/startat.py 17` (or 23, 32).
Take the copies out again before the tests and any commit.
