# Mirlon's directions and "Pehtucl is dead."

Daaki's idea: the reply should come only after Mirlon's directions, and on an Intelligence check. The card's answer: one roll, by whoever is
talking. Shattered Lands, `pens-after-arena`, flags 31, 548 and 551 on, Mirlon's gem (1081) in Gerakis's pack. Memory edits, nothing saved.

Number 239 holds the state: 16 the directions heard, 32 the check made, 64 the patron known, 128 let in by Kurzak.

## DOSBox (320x240)

| Case | Log | Reply | Number 239 |
|---|---|---|---|
| Pehtucl alive: gem, directions | no check | not there | 16 |
| Pehtucl gone, INT set to 1: gem, directions | `d20 = 11, needs 1 or less (INT 1) -> failure` | not there | 48 |
| The same talk again, INT set to 19 | no second check | not there | 48 |
| Number 239 put back to 16, INT 19, the next talk | `d20 = 10, needs 19 or less (INT 19) -> success` | first in the list | 112 |
| The reply picked | | both lines of his scene | 8304 (MOURNED) |

## Dark Sun Recompiled (1920x1080)

| Case | Log | Seen |
|---|---|---|
| Pehtucl gone, before the directions | no check | no such reply in either menu |
| Directions, INT 1 | `d20 = 2, needs 1 or less (INT 1) -> failure` | not there |
| Number 239 put back to 16, INT 19, the directions repeated | `d20 = 13, needs 19 or less (INT 19) -> success` | first in the list |
| J | | Mirlon's escape, open: the directions lead to Pehtucl's room |
| The reply, then "You set us up! Give the gem back." | `Gerakis receives Mirlon's Gem` | both lines, and the gem is back |
| J | | Mirlon's escape, finished |

Not played again: the walk to the room after a failed check. Its scene is the one of 2026-12-30, unchanged, and the tests run its conditions.

## Lessons (in the guide)

- 5Eh with the object below 0 and the square 99, 99 takes somebody off the map: the game counts him gone and no alarm starts. In
  `mirlon-stuck-user`, clearing flag 498 brought the alarm, so that save doesn't fit this test.
- The combat log's panel took the clicks on the replies and the Look box: `panel.sh hide` first.
- "The Journal needs Tk": the dice log ran under a python without tkinter. Start it with python3.12.
