# 2026-12-22: the game's own people moved by the hour

Under test: a layout's `shifts` (`areahooks.py`, branch `claude/area-hours`), with test layouts on the stock maps, started
by the area editor's Test from here. Between looks the party left the map and came back, the clock put forward.

- **Shattered Lands**, area 4, save `selling-junk-celgor`, on the map 06:00 to 18:00. At 22:00 all twelve of Arant's
  guards (one object number, 82) were gone. At 10:00 all twelve were back at their posts, and the nearest walked up with
  "Halt! State your business." The next night they were gone again.
- The Lazy guard (267) with a night square: at 91, 28 by night, back at 86, 69 by day.
- **Wake of the Ravager**, area 50, save `ravager-after-ambush`: the two Draxans of number 206 in the hall gone at 23:00
  and back at 10:00. The Draxan 207 stood on his night square.
- **Tried and dropped**: 5Eh back to the map brings nobody back once 5Eh has sent them to area 255. 5Eh to another square
  of the same map makes the figure walk straight at it, and a wall stops him. Maris (area 34) wanders on his own, so
  he is no use for a check of squares.
- **The dead stay dead** (`"left"`, branch `claude/shift-counts`). Shattered Lands, area 4: the party killed one of eleven
  guards of number 82 and left in the middle of the fight. At 22:00 the counter read 10, and at 10:00 ten came back, again
  the next day. A twelfth guard has a number of his own (2628) and stays. Wake, area 50: one of the two Draxans of 206
  killed the same way, the counter read 1 at 23:00 and one came back at 10:00.
- A jump with `startat.py` in the middle of a fight works on the leader's own turn (END TURN: Q, then E, until it is), and
  the fight goes on at the other end.
- Not played: someone killed by night staying dead, and `{"hour": ...}` in a talk (a test checks every half hour of
  three days).
- Water: none seen.
