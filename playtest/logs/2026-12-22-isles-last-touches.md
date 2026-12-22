# 2026-12-22: last touches on the outer isles' maps

Under test: the giants' isle (37), the tribe's village (16), the curse ruins (12) and the fear maze (21) after their straight
edges, boxy crags and even rows of people were loosened, branch `claude/outer-isles-touches`. DOSBox, every staged map copied
into `areas/sl/` for the test and taken out after. Save `selling-junk-celgor`.

- **The village's shallows** on foot, by day: from (6,57) into both bays (5,54) and (15,53), down to (5,60) and (18,60). At 23:00
  (`clockset.py 140400`), at (12,57), with the night's watcher beside the party.
- **The village's runners** by day at their new places. They come on 35 of 100 visits, so `gameflags.py n184=0` and
  another arrival until they stood there: the fourth.
- **The ruins**: both yards entered on foot from the street. Six silt spawn rise in each, scattered now. The west fight was fought
  out (`HEAL=1 fightout.sh`), the east one left. At 23:00 the four floaters came down in the street at (62,65).
- **The giants' isle**: the pen on foot through its gap, then the camp, the way east and the new cove. The first try found shore
  squares at (99,36) to (101,41) that looked open and were not: opened, and walked straight across after. The silt boils at
  (103,39) and the eight silt spawn rise. That fight was not fought to its end.
- **The maze**: the court from (107,81), and "Something is watching you" on the way up by (5,19) and (5,16), which passed it by
  before.
- **Trap**: `startat.py` to a square under a broken wall works, and then `route.py` finds no way out: look at the layout's
  grid first.
- Water: the trough in the giants' pen (32,48), as before.
- Not played: the ruler's fight, the giants' four guards, the Druid's isle (only a note for Check area changed there). Not run in
  DOSBox-X or the recompiled program.
