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

## The walk, every step (second round)

**Under test**: the same branch at 56b156664, after every frame was gone through for parts that jump, shrink or vanish from
one step to the next. The build before is the same 44eda4f7. Autosave and Quick Save were on in the copy of Wake used here,
and it wrote an Autosave into that scratch copy; the saves of the repository are untouched.

| Game | Step | Seen |
|---|---|---|
| Shattered Lands | The arena: a human with a long sword, a mul with axe and club, an elf woman with a staff and a half-giant woman with a long sword walk toward the viewer and away | Before: the one-handed weapons shrink to a dot or go for a step or two, the staff changes length. Now: each is the same in every step |
| Shattered Lands | The same four sideways | Before: the half-giant's sword lies loose at the hip in one step of four. Now: in the forward hand |
| Shattered Lands | The guards' ambush at the fountain | The Arena Guards and the Troop Leader walk in and strike with their swords in the hand |
| Wake of the Ravager | 0x34, 32,34, a quiet street: the party walks toward the viewer | Before: Gerakis's sword and Ar'Anda's axe vanish while they walk. Now: always there |
| Wake of the Ravager | The same street | A Draxan with a great sword and a gladiator with a lotulis pass, their weapons steady |

## Shields (third round)

**Under test**: the branch with the people's shields drawn again, against 44eda4f7. The pictures `sl-980-short-sword-leather-shield`,
`sl-980-long-sword-leather-shield`, `sl-1179-long-sword-wood-shield` and `wake-2427-long-sword-leather-shield` were seen.

| Game | Step | Seen |
|---|---|---|
| Shattered Lands | `selling-junk-celgor`, `startat.py 0x1C 44 86`, `0x29 9 86`, `0x27 95 58`: people with a shield, standing | The round face with rim and boss (its edge still black then) |
| Shattered Lands | `startat.py 0x23 62 70`, "Yes" to the runaway, then the first answer each time till the guards attack: the Templar crosses the sand and strikes | Before: the shield's face shows from behind as well, and a green patch hangs at the sword hand. The first new drawing hid the shield as soon as the Templar turned sideways, and its black edge read as a loose dot: held further out and edged in brown, it shows in every step |
| Wake of the Ravager | `ravager-roost`, `startat.py --rav 0x3F 63 14 --long 13=14000`: the Templar at the bridge, attacked, put to the left of the party (his place written in memory) so that he walks in | Before: the shield's face from behind. Now: rim and boss from the front, the shield before his chest while he walks |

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
- **Compare a figure's neighboring steps, not only single pictures.** A weapon that is right in every picture can still hop or change length between
  two of them, and that is what shows in play.
- A quiet place to film a walk in Wake: 0x34 at 31 to 32,34. At 30,23 a patrol joins and the combat log covers the party. `l` hides Wake's panel.
- `session.py stop` doesn't stop a DOSBox that `ravload.sh` started: end it by its process id.
- **Film every side of a figure that carries something.** On the sheet the shield's edge was enough to see from the side; on sand, at the game's size, it was gone.
- People with a shield, for a look: Shattered Lands 0x23 at 62,70 (a Templar who walks and fights), 0x1C at 44,86, 0x27 at 95,58; Wake 0x3F at 63,14. The five Templars
  with mace and shield at 0x34, 118,12 stand outside the part of the map the view can reach.
- In Wake a person's place written in the middle of a fight shows only at that person's next turn.
