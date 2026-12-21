# Grey Isles Act 1 for Shattered Lands

The path starts at the east ridge of the Elven Slavers (20). It crosses
the Far Sands (19) to the Cliff (1) and ends at the cave-in inside the
Collapsed Tunnel (22). The route is reversible.

Keep the maps, stock doorway and both conversation additions together
in this folder. The Loader builds them in every Shattered Lands game,
and the release zip ships the four JSON files (this page and `trial.py`
stay out). Later acts are staged in `grey-isles/areas/sl/` until they
are ready for play.

See [The Grey Isles](../../DEVELOPMENT-AREAS.md#the-grey-isles).

From the mod directory, check a disposable build with
`python areas/sl/trial.py "C:/Games/Shattered Lands"`.

* Ask Laussa about the old tunnel or ask the sage about its lights.
  Both additions and the doorway belong to `far-sands.json`.
* Walk east from (95,40) through the cut in the ridge. Only
  `elven-pass.json` opens the ground. Cross column 126 on rows 28–46.
* In the Far Sands take the northern trail by the ruined lookout or
  the southern wash past the camp. Both lead to the ochre crossing
  at the east edge, rows 50–61. On entry there is a 35% chance of five
  soldier kanks guarding a brood in the south. They come back on
  later visits, even after a win.
  Use the crate at (34,70) for the Skimmer Key, a Hooded Lantern
  and Windlash +1. With new items off, expect a torch and a plain
  staff sling with the key.
  Rest at the fire at (38,72).
  Salt traders camp by their sledge at (29,33). Hadra asks after her
  brother Toma, who crossed the silt and never came back. Bring his
  tally cord back from the Cliff for her salt money (300) and 1,500 XP.
  Then she leaves for the Cliff, and Garr keeps the camp.
  By day silt runners raid the east of the map on half the visits,
  a leader, three spearmen and four runners. They come back on later
  days, even after a win. They never come at night.
* On the Cliff climb past the ruins or skirt the wreck to the south.
  Inspect the towrope at (53,54). Use the locker at (56,53) with
  the key or a thief to find Arrowbane, a silver circlet once worn by a
  caravan master. The key gives each member 100 XP; a thief who picks
  the lock earns 250 XP alone. With new items off the locker holds Arrows +2.
  Move the broken jars at (52,56) to find a dead crewman's Lotulis +1.
  Toma lies hurt by the wreck at (49,55). Hear his tale for 1,000 XP
  and take his tally cord to Hadra. With a full pack he says so and
  offers the cord again, but never once the party has it.
  Once Hadra has the cord she waits by him and asks the party to find
  a cure for his bite (the halflings' road, for a later act).
  Slot 1 keeps its shore music. Eight floaters hunt in the narrows
  (columns 64–73, rows 38–63) on a crossing after dark. They come
  back on a later night, once the party has left the Cliff.
* Head north through the arch at (103,21). In the tunnel follow the
  lamp fragments past the fork, through the broken hall and south.
  The greater earth elemental at the bend attacks once at (63,59).
  Bring +2 or better weapons. It drops Kel's Amulet of Magic Resistance
  where it dies. After the elemental falls and you
  leave, each return has a 35% chance of a pair of wall-walkers
  on the east fork. Surviving hunters stay and prevent another
  pair from appearing. Take the western path to avoid them.
  A keeper's box at (12,37), near the entrance, is trapped. A thief who
  opens it rolls their own skill and earns 250 XP alone; anyone else
  leaves the trap to the party's best, for no XP. It holds 300 ceramic pieces.
  Past column 60 a line warns of the stirring stones before the bend.
  A crushed sledge guard lies under fresh rubble at (61,61).
  Drink at the jars at (99,60) and rest at the fire pit at (96,66).
  Look at the Old Watcher at (91,64) and choose the lips.
  His tale of the islanders gives 2,000 XP once.
  Ask who he is to hear about the bell, or ask about the road, the traders and the islanders.
  The boat carving at (25,65) opens a question about the sledge rut.
  Take the northeast passage to the sign at (109,32). Pull stones off the
  rubble at (113,28) to find a sledge guard's Great Sword +2. The road
  beyond the fall stays closed in Act 1. Reaching it gives 3,000 XP. Go back to the south
  threshold at (14,96), then west across both outdoor maps.

The night messages at the stones and lamps and the sign at the fall
appear once per crossing. Step off the marked ground and return to
read them again. Use a pre-campaign save when changing layouts.
A save inside an area keeps its old walk triggers.

The sky follows the clock on the first two maps. In the tunnel the roof
keeps out the sky tint and the psionic lamps cast blue light at night.
For the encounters and tabletop differences see the
[creature ledger](../../../reports/grey-isles-stats/README.md#act-1-on-the-sl-shore).

## Terrain references

* Follow a cliff down to the sand in Elven Slavers (20). The face
  continues through several rows of shadow, loose stones and exposed
  sand. Keep those columns together, including the bottom row. In the
  Far Sands the long slopes use the same sequences, such as 5, 15, 25,
  35, 45, 55 beside 6 through 56. The ridge cut leaves row 40 open.
* Compare the Cliff to the Silt Sea in areas 2–5. The pale rippled
  tiles (1–4) mostly mark deep silt. In area 2 only 93 of 3,428 such
  squares have a clear grid byte. Look for streaks along the shallows,
  ochre shelves, outlying rocks and coves. On the Cliff the wash leads
  east to the wreck and the shelf carries the path through the floaters.
  Keep the shallows and the dry shelf distinct from the open sea.
* In the tunnel, follow the change from dark rock to the lighter dirt
  floor in area 30. Break up the edges of the paving where the dirt
  covers the road. Keep the exterior darkness outside the rock.

See the [tile guide](../../art/grey-isles/tiles/README.md) for the
corner pieces. Check the whole width of both crossings after painting.
