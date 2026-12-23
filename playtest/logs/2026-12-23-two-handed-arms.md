# Two-handed weapons and the arm that holds them, in both games

**Under test**: branch `claude/two-handed-arms`. The build before is `obsidian-edition` at 44eda4f7. DOSBox, the dice log on in every
step (it dresses the figures). Autosave and Quick Save off; nothing saved.

The fault: the drawing of a staff, great axe, polearm, gythka, trikal, lotulis or great sword ran over the elbow or the wrist
of the arm that held it, or one arm had been taken out of the figure to draw a grip of two hands. The hand was left in the
air, with no arm to it.

## Shattered Lands (320x240)

| Step | Seen |
|---|---|
| `pens-after-arena`, `startat.py 0x29 122 43`: Merzol's three gladiators, standing | Before: the shaft slants across the body from one hand, the other arm ends at it. After: upright in the hand, both arms whole |
| A fight with them, filmed with each build | The blow leaves the fist, the arm joined to it in every picture; the feet stay on the ground in the low swing |
| 0x2D: Zeefram, his polearm | Upright, in the hand; he stands on the same spot as before |
| The arena: the party walks a square with staff, great axe, polearm and great sword, filmed with each build | In the hand every way; the two films stay in step, so the walk is no slower |

## Wake of the Ravager (640x480)

| Step | Seen |
|---|---|
| `ravager-roost`, `startat.py --rav 0x34 30 23`: a Draxan with a great sword, a gladiator with a lotulis | The same scene with each build differs in the two figures only |
| A fight with them, filmed with each build | Both strike with the arm whole. The first great sword drawn was as short as a long sword **on film**, though not on the sheet: made 18 pixels long, with the game's gold guard, and filmed again |
| A patrol's Draxan with a great axe | Joins in by itself; the axe upright, then over the head in the same hand |

Not played: the Grey Isles' captain with the axe (its pictures were compared on a sheet) and Dark Sun Recompiled, which shows the same
pictures.

## Learned

- **An old save keeps where a standing person's picture was**, by the old picture's size. In an area the save has already visited, such a person is drawn
  a few pixels off until the first step (about 5 lower now, about 7 to the side before this change). A freshly entered area is exact.
- To make a neutral person of Wake fight: write 7 to the creature's side byte, +15h (1 is neutral).
- Click a foe about 20 pixels above its feet; lower, the click lands on the floor or on a member standing in front.
- A pointer left on the bottom row scrolls the view during a film. Park it at 60,100.
- The thri-kreen's bite paralyzes, and a paralyzed foe never strikes: keep her away from the one being filmed.
- After a write to the camera the screen stays as it was until something moves.
- ffmpeg's film starts 0.35 to 0.6 seconds after the log's clock: add that to a frame's time in the log to find it in the film.
- Judge a weapon's length on film, beside the people it stands with, not on a sheet.
