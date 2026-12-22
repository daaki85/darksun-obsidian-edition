# 2026-12-22: the tribe's village's new layout

Under test: the staged village (area 16) on the game's own cliffs and area 5's ground, branch `claude/village-relief`.
DOSBox, every staged map copied into `areas/sl/` for the test and taken out after. Save `selling-junk-celgor`.

- **On foot, by day**: `startat.py 16 6 57`, then `route.py` over the shallows to (13,57) and up the sand at (18,56).
- **On foot, at 23:00** (`clockset.py 140400`): the shallows, the landing (30,56), the huts (40,57), between the totems
  (53,51), the open ground before the chief's seat (64,46), the way past the stone ring (53,34) and up to the seat (65,43).
  Nothing in the way on any leg.
- **By day**, `startat.py` to (22,57), (26,57), (46,58), (47,57), (64,46), (64,45), (44,29), (44,30), (88,35), (90,34),
  (40,78), (42,77), (100,46), (100,47) and (84,49). The game moved the party from (100,46) to the next open square.
- **What still works**: the five runners by the landing by day, who start their fight on their own (not fought out: the save was
  loaded again), and the shaman, who speaks first when the party comes to his fire.
- **The ground**: gold sand with its ripples where people walk, brown earth behind the huts and under the crags. The edges
  between them are uneven, and both darken with the rest at night.
- Water: none, as before. The jars by the huts are scenery.
- Not played: the talks to their ends (the text is unchanged) and the sinkhole. Not run in DOSBox-X or the recompiled program.
