# Ready-made people, played (2027-01-01)

The area editor's **Ready-made** window (pull request 2050) made three things on a copy of the tutorial's Dry Well (area 62h), with nothing
written by hand. Played in Shattered Lands on DOSBox, `loadsave.sh selling-junk-celgor`, then `startat.py 0x62 56 87`. Nothing was saved.

| Step | Seen |
| --- | --- |
| The villager (**Wants an item brought back**, an axe) | "You there! Can you spare a moment?", the two replies, the request. "We'll see to it." ends with "Good! Come back when it's done." |
| Back without the axe | "Did you find my axe?" with only "Not yet. Goodbye." |
| Back with it (`giveobj.py 2 1183`) | "Here it is." is offered; the axe is taken, 500 XP go to **each** member, and the thanks name the 50 ceramic pieces |
| Once more | "Nobody steals my axe again!" |
| The chest (**Locked chest**, a thief's skill) | Gerakis, who is no thief, rolls and fails: "You cannot open it." Not opened with a thief |
| Walking west over the box (**Lies in ambush**) | Nobody in sight before. "Something moves behind you. It's an ambush!", then the defiler and two slave hunters fight |

## Found

- The Journal called the villager "Villager", as if it were a name. It says "the villager" now: a list of the games' one-word trades.
- **Give experience** in the Add window said "For the whole party". Each member gets that much, so it says so now.

## For the next play

- `click.py` takes the game's 320x200, not the 320x240 of a grab: a button at 92 in the picture is at 77. Missed, it opened the USE screen.
- `giveobj.py` says "no room" for a full pack: in `selling-junk-celgor` Cermak (member 2) has room.
- `talkface.sh` finds no talk beside a wall that holds the camera. Put the eye up with `pointer.py look` and click the person by hand.
