# The druid's change drawn as an animation, both games (2026-12-26)

How [Shapeshift](2026-12-26-shapeshift-plays.md)'s change into a beast was drawn, looked over and played: `playtest/shapechange/` draws it,
`dsloader/shapeanim.py` puts it into the Loader's copies. DOSBox, both games; Shattered Lands in the slave pens
(`pens-after-arena`, the druid as a wyvern), Wake of the Ravager from `ravager-after-ambush` against Tyr's four thieves with Terrannus as a level 17 druid, a fire drake.

## How it was looked at

- **On sheets first**: `python3 playtest/shapechange/make.py SL WAKE --sheets FOLDER` draws each druid and beast in both games' colors, frame by frame.
  24 rows in Shattered Lands, 32 in Wake. A jump or a wrong color shows there without a game.
- **Then in a fight**: a film of the game's window at 30 frames a second (`ffmpeg -f x11grab`), laid out as one picture
  (`-vf fps=15,crop=...,tile=6x6`), beside the map thing's bytes printed each time they changed.
- The last frame of the change against the first of the beast's own is where faults were: look at those two side by side.

## Found and fixed

| Seen | Cause | Now |
|---|---|---|
| The drake jumped as the change ended | It was drawn from the game's own drake; the mod's RESOURC2.GFF has it redrawn (`ravfigures`) | Drawn from the mod's |
| It then stood 24 pixels off | The game turns the drake's picture round but not its foot point (46, 47 of 116 by 48) | The change ends where the game stands it |
| In Wake the drake showed its back, beside its square, for 0.4 to 2.4 seconds | The game runs the new script late and draws the old frame number and place till then | The Loader writes the standing frame and place too (`Shape._stand`) |
| The druid's weapon was gone in the first frame | The outfits are drawn into the pictures by the Loader, and the change's had none | The outfits are drawn into the change's too, and a beast's druid is left alone |
| In Tyr the change back wasn't shown, and the way there now and then | 272 of the table's 300 pictures were loaded, and 30 had to be free | 20 free are enough, and one still loaded plays anyway. 275 at most through the fight |
| "2 attacks of opportunity" floated over the change, or came up on its last picture | The pointer rested on a threatened square after the click | Left out while a change plays (`Shape.changing`), and for 0.75 seconds after it and after a screen closes (`aoo.Count.HELD`) |
| In Wake a druid that walked first and then changed in the same turn stood there unchanged for 6 seconds, then was the drake | The walk's order stays up for the rest of the turn, and the game stops the script of a figure on the square its last walk led to | The order is taken back as the change starts (`_run_figure`) |
| In both games that druid stood 4 pixels aside when it was itself again, and in Wake once far off the map | Its walk's last step was saved with its shape, and the change back ran it once more | The step it stands at, facing the same way, is saved instead (`_faces`, `STANCES`) |

## Learned

- **Walk before the change.** All the plays before had the druid change where the turn found it. Two faults showed only after a walk in the same
  turn: try every new thing a figure does both ways.
- **What stops a script in Wake** (the step runner, load + 23960h; the stop at 23E21h): a step without the fighting flag (20h) clears the figure's
  bit 0 when its order (`(load + 3F49h):08A7h`, 13h a thing) isn't 0 and it stands on the order's square (+08A3h, +08A5h). Shattered Lands has no such rule.
- **Both games filmed at 1920x1080 on Dark Sun Recompiled** (6395e8f, the Loader at 31a9c15a3): the druid walks, then changes there and back into the wyvern, the mastyrial
  and the jaguar, in Wake into the fire drake too. All 14 changes drawn, the feet the same before and after (Shattered Lands 1592,344, Wake 808,776).
- **A click on SHAPESHIFT was lost** when the pointer left the button at once: hold it 0.35 seconds and move 0.3 seconds later.
- At `cycles=fixed 15000` the change took 0.4 seconds a frame with a label on the map, and the helper's four seconds cut the way back short. At the
  players' 35000 it takes 0.12 with and without one. Judge a pace only at 35000.
- A dice log restarted for new code redraws no pictures: the change's frames go into the copies as the game starts, so new drawings need a new start.
- With no weapon in hand the pictures the outfits write are the same, pixel for pixel, as the ones in the zip. That is a quick check of the writing.
