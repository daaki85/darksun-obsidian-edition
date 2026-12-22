# The City of Draj: maps in waiting

Three maps for a chapter after the last battle, and what leads to them. The way in and out works and the
market has its people; the villa and the pyramid are still empty, so all of it stays here, outside the Loader's search path and the release zip.

| Slot | Layout | Built from | Sky |
| --- | --- | --- | --- |
| 17 | `draj-market.json` | Area 11's houses in the arena's colors, under the arena's own front | Open |
| 23 | `draj-villa.json` | Area 11's houses again, as the house's front court in the market; the pool is area 41's | Indoors |
| 32 | `draj-pyramid.json` | Area 28's walls in the arena's red | Indoors |
| 40 | `draj-sewers.json` | The game's own sewers, with one trigger added | As the game has it |
| 11 | `draj-teaquetzl.json` | The game's own Teaquetzl, with one person added | As the game has it |

## The way in

Everything waits for the game's own yes/no number 138, set when the last battle is won (GPL 62, 1685h).

- **The news.** A serf waits in Teaquetzl (57, 86) and speaks to the party when he sees them. He walked from Draj to
  tell them that the king is back, and names the dye drain. The party needn't have met him to climb in.
- **In.** The green pool in the sewers (122-125, 36-39) asks, then leads up the pens' old grate into the market (25, 55).
- **Out.** The grate leads back down. The market's north gate leads to the pyramid, the alley on its east side to the
  villa, and each leads back. The Golden Moon gate only turns the party around.
- **The arena.** GPL 2 no longer starts bouts in the king's honor and GPL 3 lets the party out by the pens' corridor
  (hooks in `draj-market.json`).

## The market's people

By day (06:00 to 18:00): the avenue, temple gate and post guards in pairs, the smith, the fruit seller, Izel, the hungry
woman, the potter and a slave. By night: a watch of two on the avenue, and a deserter and a drinker in the pulque house.
Ylakez, the weaver, the bartender and the dyer are always there. The temple gate can be passed only by night.

- **The guards** ask once who the party belongs to. A good lie, 20 ceramic or going away lets them by. "We don't have
  a master." starts a fight.
- **The alarm.** That answer, or a dead guard, sets it, and every guard then attacks on sight. It dies down once night
  falls or morning comes, seen to on the way up the pipe.
- **Gear and stats.** The guards are 4th-level warriors (Veiled Alliance, PDF page 44) with the abilities of the pens'
  Arena Guards, their armor class from the leather they wear and drop. They carry what the fields' guards do, and some
  have a fruit. Only they can be looted. The townsfolk are 1st level and unarmed.

Saved numbers: 168 (bit 0 News, 1 In the city, 2 Arena quiet, 3 Alarm, 4 Raised by day, 5 Guard passed, 6 Met Ylakez,
7 Sickness known, 8 Grain asked, 9 Fed the hungry, 10 Weaver told), 169 (bit 0 Serf roll) and 170 (bits 0 to 6, who is
out this visit). Kept for this chapter and still free: 195, 197. The five files need each other (`requires`), so the Loader takes all or none.

## Where things are (columns, rows)

**Market.** The Golden Moon gate is in the south wall (79-87, 94) and the way to the temple precinct in the north
(82-83, 9-11), with a broad avenue between them and a blue stone seal in its middle (80-86, 49-55), where captives are
shown. West side: the pulque house (8-34, 15-33), the weavers (42-66, 14-30), a potter (7-20, 40-52), the dyers (28-50,
39-54), a big household (6-25, 58-74), the obsidian smith (32-50, 68-84), the
featherworker (56-73, 71-84). The roofed well is in the yard before the smith's door (30-36, 60-65). The bazaar is two rows of stalls face to face (53-72, 37-67). East side: the
templars' post (98-121, 15-34), House Tsalaxa's front court (106-125, 40-58), the slaves' quarters (97-125, 66-87)
with a bone pen before its door. The grate over the sewers (object
1234, the pens' own) is in the alley west of the dyers at 24, 51. The stone piece in the empty south-west corner (11, 83)
is one of Llod's obelisks (object 1343, as in Teaquetzl): it does nothing until a script gives it a gem and the Rod a stop.

**Villa.** The family's rooms and the court are paved, the servants' side and the stores have a trodden floor. The street passage comes in at the west (0-17, 42-48) to the court and its pool (24-57, 30-58). North:
dining hall, counting room, the patriarch's study, two bedrooms on a gallery. South-west: kitchen, servants, guards
and armory. The hidden school of the mind is at 46-61, 65-77 with two cells below. East, the grain stores: two cart
lanes (88-92 and 110-113) with nine bins off them, one broken into (96-106, 47-54), the weighing hall (70-84, 36-49),
seed and oil (72-84, 55-62), the overseer's room (67-84, 68-76) and the largest store (68-84, 82-93).

**Pyramid.** The way in is in the south (79-87, 83-97), off the middle of the hall of serpents (52-106, 70-83). The
stair to the Crystal Garden (38-88, 25-58) is at 62-68, 58-76, and the king's stair goes on from it (62-68, 19-28) to
his high chamber (54-88, 4-20), with a bedchamber to the west and a room over the arena to the east. West: the shrine
of the Two Moons (8-32, 4-30), the regalia, the vestry, three priests' cells, the captives (4-28, 62-80) and the room
where they are made ready. East, off one long passage (90-94, 20-66): the king's guard, the archive and vault, his
workroom, four jaguar cages (97-123, 51-60) with one burst, their keeper, and the bones of the garden's dead. The
Veiled Alliance hides behind the kitchen (20-60, 86-95), by a gap at 38-40, 83-88 that a script still has to hide.

To try them, copy the JSON files into `areas/sl/`, start the game, and use `playtest/startat.py 17` (or 23, 32).
For the way in, set the war as won first, once the save has loaded: `playtest/gameflags.py 138=1`.
Take the copies out again before the tests and any commit.
