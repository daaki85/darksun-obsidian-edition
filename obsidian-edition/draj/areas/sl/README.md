# The City of Draj: maps in waiting

Three maps for a chapter after the last battle, what leads to them, and the game's own slave pens as they are after the
war. All of it has its people and can be played from the way in to the endings. It stays here, outside the Loader's search
path and the release zip, until it opens to players. The three were made as 17, 23 and 32 and moved past the game's own
numbers on 2026-12-23, so a player's own map on one of those still loads. Logs from before that day use the old numbers.

| Slot | Layout | Built from | Sky |
| --- | --- | --- | --- |
| 46 | `draj-market.json` | Area 11's houses in the arena's colors, under the arena's own front | Open |
| 47 | `draj-villa.json` | Area 11's houses again, as the house's front court in the market; the pool is area 41's | Indoors |
| 48 | `draj-pyramid.json` | Area 28's walls in the arena's red | Indoors |
| 40 | `draj-sewers.json` | The game's own sewers, with one trigger added | As the game has it |
| 41 | `draj-pens.json` | The game's own slave pens, half empty after the war | As the game has it |
| 38 | `draj-fields.json` | The game's own fields, with the far end of the villa's tunnel | As the game has it |
| 11 | `draj-teaquetzl.json` | The game's own Teaquetzl, with the serf and those who got out of Draj added | As the game has it |

## The way in

Everything waits for the game's own yes/no number 138, set when the last battle is won (GPL 62, 1685h).

- **The news.** A serf waits in Teaquetzl (57, 86) and speaks to the party when he sees them. He walked from Draj to
  tell them that the king is back, and names the dye drain. The party needn't have met him to climb in.
- **In.** The green pool in the sewers (122-125, 36-37) asks, then leads up the pens' old grate into the market (25, 55).
- **Out.** The grate leads back down. The market's north gate leads to the pyramid, the alley on its east side to the
  villa, and each leads back. The Golden Moon gate only turns the party around.
- **The arena.** GPL 2 no longer starts bouts in the king's honor and GPL 3 lets the party out by the pens' corridor
  (hooks in `draj-market.json`).

## The market's people

By day (06:00 to 18:00): the avenue, temple gate and post guards in pairs, the smith, the fruit seller, the cloak
seller, Izel, the hungry woman, the potter, a slave, and four guards at the pen by the south gate. By night: a watch of two
on the avenue, two at the pen, a deserter, a drinker and Balint's son Cuetzal in the pulque house, and the man who feeds
the king's jaguars by the temple gate. Ylakez, the weaver, the bartender and the dyer are always there. The temple gate
can be passed only by night.

- **The guards** ask once who the party belongs to. A good lie, 20 ceramic or going away lets them by. "We don't have
  a master." starts a fight.
- **The alarm.** That answer, or a dead guard, sets it, and every guard then attacks on sight. It dies down once night
  falls or morning comes, seen to on the way up the pipe.
- **Gear and stats.** The guards are 4th-level warriors (Veiled Alliance, PDF page 44) with the abilities of the pens'
  Arena Guards, their armor class from the leather they wear and drop. They carry what the fields' guards do, and some
  have a fruit. Only they and the hired knives can be looted. The townsfolk are 1st level and unarmed.
- **The pen** (gate at 90, 84) holds four captives. By day its guards must be fought. By night the two there wait for a
  priest: whoever says they come from the temple is let in, as Xicotencatl hints.
- **Hired knives** wait by the villa's alley (108, 61-66) on the first night after Balint has paid the party, and say who
  sent them.
- **Four magic wares** (the owner's choice, 2026-12-22): the smith sells the Smoking Mirror (a dagger +3) and the Maca (a club
  +2), the cloak seller a Cloak of the Arachnida and a Cloak of Protection +2. They are the mod's own items under `items`.

## The old slave pens (area 41)

The arena's corridor leads down to them once the war is won. The game's own prisoners and guards are gone (`shifts`) and
GPL 137 no longer sends eighteen guards. Four captives sit chained in one cell. Pehtucl has the key, unless the party killed
him or met him in the sewers (facts 218 and 460): then a frightened new templar does. Pehtucl sells it for 1,000 ceramic
and calls the guards at once, and the money is in his purse when he dies. The captives leave by the grate. Any of the four
can be told where to go: on a full map one of them may find no room on the first visit.

## The villa and Balint's grain

- **Ydris** runs the house (Dune Trader, PDF page 26), by the pool by day and in his study by night. His price for the
  tunnel out of the city is Balint's tally, or the news of his brother, the patriarch of the Isles.
- **The tally** is in the yellow chest of the overseer's office, and only Cuetzal can say so and look the other way (by
  day, once the party has had a jar with him at night). It goes to one of three people, each once: Ydris (the tunnel),
  Izel at the templars' post (Balint is taken away and she hands out some of the grain) or Balint himself (2,000 ceramic, and the
  hired knives).
- **The stores** can also be opened by killing Balint (his award is 5,000, as much as the other ways give), or at night by
  the back door (97-106, 90-91) past two guards, who take 100 ceramic. That turns the house on the party.
- **The counting room's chest** (54, 8) holds the Great Sword +3, trapped. Taking it turns the house on the party too. The
  sword leaves Balkazar's chest when this layout is installed (`areastory.GIFTS`).
- **The hidden school** is lit only by night: Tlotipec teaches the Way to slaves and guards (Will and the Way, PDF pages 13-14), and
  sends the party to the man at the temple gate.
- **The tunnel** goes from the last cell (60-62, 90-91) to a ditch in the fields (83-84, 67-68), and back.

## The pyramid

- **In** by the gate at night, or with Xicotencatl to the jaguar cages. A trapdoor there (112-115, 54-57) and a shelf in the
  kitchen (39, 85) lead to the Veiled Alliance's rooms. Chimali (Veiled Alliance, PDF pages 40-48) says what is above them.
- **The garden's basin** drinks the life of the city for the king (page 48). Queen Tionaca (48; Dragon Kings, PDF page 91)
  wants it gone: she sends the warriors away and says how the bowl turns. Sold to the high templar, she is shamed and every
  guard fights beside him.
- **Maxtlixoco** can be fought as he is, or weakened by the bowl if the queen was trusted or the party has a psionicist or
  a preserver. The bowl can then be broken (STR) or carried down to the Alliance (STR, harder). Whoever uses it is tested, so
  the strongest should.
- **Who stands by him**: two of the game's own Elite Guards (12th level, 90 hit points), two Moon Priests, and whoever is
  left on the stair and at the garden's east door. The queen sends all but the priests away. He and the priests cast from
  the game's templar list (spell set 7: Hold Person, Cause Fear, Blindness, Blood Flow). The priests are 8th level, as the
  game's own templars are.
- **The king** only speaks (portrait 32). He sends an obsidian golem and two Elite Guards down his stair on the way out. If
  the captives are already free the party may run instead. The golem has the book's numbers (Terrors of the Desert, Golems,
  Obsidian: 12 Hit Dice, AC 4, one blow of 4d10) and, by `monster kind` 23, what the books give all golems: only +1
  weapons hurt it, and neither poison nor a charm or hold does.
- By day two Moon Priests stand in the hall, by night two Jaguar Warriors. Both let the party by for the word "jaguars".

## The robes and the obelisk

- **Cuetzal lends robes** once the party knows of the sickness. The avenue's guards and the night watch let them by, and
  the temple gate opens by day too. The hall's priests ask who sent them, and nobody who knows the templars is fooled:
  Izel, Pehtucl and the warriors on the stair take no notice of them.
- **The obelisk** by the west wall (11, 83) has lost its gem. The potter says who dug it out. It lies in a chest at the
  templars' post (101, 31), which Izel watches by day. With the gem in, the obelisk hums and Llod's Rod has a seventh stop
  (`"obelisk"`, `areahooks.obelisk`). The gem is an item of this layout's own, so it fits none of the game's six.

## How hard it is

Played by three parties with the game's Computer Control and weapons alone, their hit points full before nearly every fight
([the log](../../../../playtest/logs/2026-12-23-draj-side-by-side.md)).

Lost is the damage taken as a share of the party's hit points.

| Fight | Levels 8 to 10, +1 weapons | Levels 8 to 11 | Levels 9 to 12, the best gear |
| --- | --- | --- | --- |
| Maxtlixoco, two Elite Guards, two Moon Priests, six Jaguar Warriors | 53% | 65%, one fell | 50%, one fell |
| Maxtlixoco weakened by the bowl, two Moon Priests (the queen's way) | 0% | 3% | |
| The golem and two Elite Guards | 30% | 28% | 23% |
| The last patrol | 9% | 10% | 14% |
| Ydris's men | 16% | | |

The guards of the city and the villa are 4th to 7th level, as the books have them, and cost such a party next to nothing.
The end is the test.

Played again by a party that casts, and by small ones with weapons alone:

| Fight | Levels 8 to 11, casting | Three people | Two people |
| --- | --- | --- | --- |
| Maxtlixoco at full strength | 45% with Stoneskin and Haste, else lost | Lost | Lost |
| Maxtlixoco weakened by the bowl | 15%, turned by the party's own preserver | 0%, by the queen's help | 9 to 11%, by the queen's help |
| The golem and two Elite Guards | 21% | 40% | Lost once, 76% once |
| The last patrol | 34% | 52%, one fell | Lost |
| Ydris's men | 10% | | |

No fight changes with the size of the party. Two people can still see the chapter through without the three hard fights: the
queen's help (or a preserver or psionicist at the bowl), the captives freed before the bowl breaks, so that they may run from the
golem, and Balint's grain opened, so that the market's people stand in the patrol's way.

## The endings

- **The grate** (25, 55) is the way home. Once the basin is dealt with, the first step onto it brings one of three things:
  Ydris's men (the house was robbed or fought, and Ydris lives), the people of the market, who stand in the guards' way
  (Balint's grain was opened), or the king's last patrol (neither): an Elite Guard, four Jaguar Warriors, two archers and
  a Moon Priest. Ydris sends three half-giants and three house guards.
- **The serf in Teaquetzl** hears that everybody woke up and goes home. What became of the city follows, page by page:
  the crops, the bowl, the queen, the grain, the house and the captives, each as the party left it.
- **Those who got out** live in Teaquetzl from then on: the pen's captives, the old pens', the pyramid's, and Chimali and
  Cocoton if they have the bowl. Behind the pyramid's kitchen the Alliance's rooms are then empty.
- **The Journal** has eight quests, under "The city of Draj" (`quests.py`; `tests/test_quests.py` names their bits).

## Saved numbers

| Number | File | Bits |
| --- | --- | --- |
| 168 | market | 0 News, 1 In the city, 2 Arena quiet, 3 Alarm, 4 Raised by day, 5 Guard passed, 6 Met Ylakez, 7 Sickness known, 8 Grain asked, 9 Fed the hungry, 10 Weaver told, 11 Pen freed, 12 Met Xicotencatl, 13 Keeper inside, 14 Serf home, 15 Obelisk lit |
| 170 | market | 0 to 6 who is out this visit, 7 Pens key, 8 Old pens freed, 9 Old master dead, 10 Pens passed, 11 the cages' visit, 12 Pens seen, 13 Robes, 14 Grate passed, 15 the hideout's visit |
| 169 | pyramid | 0 the serf's visit, 1 Passage shown, 2 Captives freed, 3 Met Chimali, 4 Raam news, 5 Nauhyotl shamed, 6 Met queen, 7 Queen trusted, 8 Queen betrayed, 9 King spoke, 10 Basin done, 11 Basin broken, 12 Basin carried, 13 Golem up, 14 and 15 who is in the hall this visit |
| 195 | villa | 0 Cuetzal told, 1 Tally, 2 Balint gone, 3 Balint paid, 4 Grain opened, 5 Met Ydris, 6 Tunnel, 7 House hostile, 8 Ydris dead, 9 Met Tlotipec, 10 Tlotipec vouches, 11 Brother told, 12 Balint dead, 13 Knives done, 14 Izel has tally |
| 197 | villa | 0 to 6 who is in this visit, 7 Watch paid, 8 Tally found, 9 Sword taken, 10 to 13 the freed people's visits (pen, cell, garden, Alliance) |

Free: 195 bit 15, 197 bits 14 and 15. The files need each other (`requires`), and the villa the
Isles' `merchants-isle.json`, so the Loader takes all or none.

## Where things are (columns, rows)

**Market.** The Golden Moon gate is in the south wall (79-87, 94) and the way to the temple precinct in the north
(82-83, 9-11), with a broad avenue between them and a blue stone seal in its middle (80-86, 49-55), where captives are
shown. West side: the pulque house (8-34, 15-33), the weavers (42-66, 14-30), a potter (7-20, 40-52), the dyers (28-50,
39-54), a big household (6-25, 58-74), the obsidian smith (32-50, 68-84), the
featherworker (56-73, 71-84). The roofed well is in the yard before the smith's door (30-36, 60-65). The bazaar is two rows of stalls face to face (53-72, 37-67). East side: the
templars' post (98-121, 15-34), House Tsalaxa's front court (106-125, 40-58), the slaves' quarters (97-125, 66-87)
with a bone pen before its door. The grate over the sewers (object
1234, the pens' own) is in the alley west of the dyers at 24, 51. The stone piece in the empty south-west corner (11, 83)
is one of Llod's obelisks (object 1343, as in Teaquetzl).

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
Veiled Alliance hides behind the kitchen (20-60, 86-95), by a gap at 38-40, 83-88 behind a shelf.

The king's three rooms past the bars can't be entered, so Check area finds no path to their chests. Every other chest, and
both coffins, in the villa and the pyramid has its own `loot`: a copy left as it is would hold the game's own armor and
arrows again. The two weapon racks keep theirs.

To try them, copy the JSON files into `areas/sl/`, start the game, and use `playtest/startat.py 46` (or 47, 48).
For the way in, set the war as won first, once the save has loaded: `playtest/gameflags.py 138=1`.
Take the copies out again before the tests and any commit.
