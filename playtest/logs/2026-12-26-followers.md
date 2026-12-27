# Allies who stay behind

Under test: branch `claude/followers-keep-up` (gamepatch and ravager "follower_pace", "follower_next", "far_search",
"far_search_time"; scriptfixes GPL 200). Old reports had the freed dark spiders of Undermountain blocking each other and standing
still, and the map slow in crowds.

## The causes

- **The far search.** A way of over 24 squares is meant to be looked for once in 32 ticks (SL 203C8h, Wake 23C3Bh; a tick is about
  a 96th of a second). The game notes the time only when a way was found (205E9h, 23E9Ah), and tests a distance nobody has
  measured yet. A creature that can't reach the party searches at every turn, 36 ms each. The orders are done one creature at
  a time (the index at 3972:0), so all others wait for it.
- **The wait between two pictures of a walk.** The party's walk has none. Order 11, follow, left it on.
- **GPL 200, 1Fh**: a spider over 30 squares away with nothing to do was put off the map (5Eh, area 255).

## Played: Shattered Lands, DOSBox

The five freed spiders in Undermountain's hall (1Eh), told to follow, the leader jumped from square 60,29 to 14,27. Six more
spiders (object 150, order 18) stand behind a wall and go for the party. Seconds till each stood within 17 squares of the
leader, three runs of each:

| | first | second | third | fourth | fifth |
|---|---|---|---|---|---|
| without the fix | 10.3, 9.9, 12.4 | 10.7, 18.4, 20.2 | 34.4, 32.6, 35.2 | 36.1, 44.2, 42.2 | 50.0, 48.0, 53.1 |
| with it | 5.9, 6.5, 6.1 | 6.2, 8.0, 7.9 | 30.1, 25.5, 19.5 | 31.2, 27.1, 21.5 | 34.3, 33.9, 25.1 |

The index of the order loop changed 222 times in 1.5 s without the fix, 14,437 times with it. The last three still start late: they
stand in each other's way in the narrow hall.

- A follower in Wake of the Ravager was played on [2026-12-27](2026-12-27-bracelet-carriers.md); both games' tests run it too
  (`tests/test_followers.py`).

## Learned

- A creature's order is in the table at 3972:08A6h (Wake 3F49:08A3h), 13h bytes for each of 48: +4 the order (1 run away, 11
  follow, 15 walk, 18 go for the party). The way it walks is at 3972:0366h, 1Ch each.
- A first try let the first in the list search again and again while the others starved. Who searched last is kept now
  (DS:164Eh, Wake DS:19B0h), and those after it go first.
- All five told to follow at once stand round the leader and block each other. Jump the leader away before timing them.
- Water: none, no new area visited.
