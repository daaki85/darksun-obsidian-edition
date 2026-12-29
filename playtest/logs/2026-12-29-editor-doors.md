# The area editor's new doors, walked in both games (2026-12-29)

Under test: branch `claude/editor-doors-names` (e825fce7): several doors on a map, doors between two added maps, map names.
DOSBox. Two throwaway maps a game (not kept in the repository), made with `areas.with_door`. The second one has a guest who
comes on every visit, to see that a door clears the visit flags of the map it leaves.

## Shattered Lands (save `pens-after-arena`, maps 97 and 98)

| Step | Seen |
|---|---|
| The stock map 2, door to 97, and back | Works both ways |
| 97 to 98 (own map to own map) and back, twice | Works; the guest came on both visits |
| F1 save on 98, a new start, load | Party and guest there; the door back works |
| 97 to Draj's market (46) and back | Works both ways |
| A talk on 97 | In the Journal under the map's name, "Raider Camp" |
| The Loader's lines | No map left out, no script error |

## Wake of the Ravager (save `ravager-roost`, maps 90 and 91)

| Step | Seen |
|---|---|
| Tyr (32h), door to 90, and back | Works both ways. The save was made in Tyr, so the door was there only after leaving Tyr once |
| 90 to 91 and back, twice | Works; the guest came on both visits |
| F1 save on 91, a new start, load | Party and guest there; the door back works |
| 90 to Mines 1 (38h) and back | The party arrives, but **the view stays on the map's first room**: nobody in sight |

## The view in the Mines

- Without any added map, a `startat.py` jump to the same square shows the same room: the map's own setup, not the door's.
- The view's limits (DS:14D7h) were 0, 0, 320, 208 with the leader at 552, 712. The game's own doors (GPL 81) set the right
  room's after the move, which a drawn door can't know.
- Mend: `ravview.py`, which already opened the limits after a load that left the party outside them, does it for ten seconds
  after a move from an added map into one of the game's.
- First try: nothing happened, as the area's number changes before the party is placed, with the old limits still good.
- Second try: the view went twice as far as it should. The game had centered it itself once the limits were open, and the
  Loader's move came on top. Now the Loader moves it only when it has stood still for a second without the leader in it.
- Then: three trips from 90 into the Mines, the party in the middle of the view each time (camera 392, 608). Control: from Tyr
  by a jump, the limits stay the game's own (0, 0, 320, 208).

Not tried: Recompiled, and a door into the other maps of rooms.
