# The House Guard's arms and spear

A pack for redrawing how the Grey Isles' House Guard (`guard`) holds his spear, in both games. The judge of the Curse
Ruins (`meorty`) is the approved model for an upright pole in a hand. Two of our own tries were turned down and the
third was sent back for another pass, so the drawing is open. Please draw it afresh and don't start from ours.

## What is wrong

In the game now (`now/`, `sheet-1` to `sheet-4`):

* The spear runs behind an open, hanging hand. No hand closes on it.
* He changes hands as he turns: from the front the spear is at the picture's right, from behind it is still at the
  right. A man who turns his back has it at the picture's left, as the judge does.
* In the blows some arms are stumps, or bend where an arm can't.

What was said of our tries:

* First: "The new arm is not how human limbs work." The elbow sat at the belt with a short forearm sticking out
  sideways.
* Second, with the judge's arm copied: "better but needs another pass." The fist was wide and bright, the wristband was
  gone and no elbow showed on the bare arm.
* Third (`third-pass/`): sent back for the side view (the middle picture of `standing.png`). The spear arm starts in
  the middle of the shirt with no shoulder. The near arm hangs down his back, so he seems to have two arms on one side.
  The hand hangs on by a thin dark wristband, and is a flat block across the shaft instead of a fist round it.

## What a good arm has

* One line you can follow from the shoulder plate: upper arm, elbow, narrower forearm, wristband, hand. Both arms are
  the same length and thickness, and a part you can't see is behind the body.
* A small fist closed round the shaft, no bigger or brighter than the other hand.
* A two pixel shaft, one spear of the same length in every picture, in the same place in the hand as he walks.
* The same hand on the spear from the front and from behind. West is east flipped by the game, so from the side
  either arm may hold it. The game's own men with weapons use the arm nearest to us.
* The bare arms, brown wristbands, shoulder plates, helmet and clothes he has now.

## What must stay

* The number and order of the pictures: 15 base, 11 combat, 12 change (below).
* His body, head and legs, picture for picture. Only the arms, the hands, the spear and the bits of shirt they uncover
  change. `cell-guard` is the same man without a spear and lines up with him to the pixel.
* The foot point. It is the pixel (x, y) in the picture that stands on the map's spot, counted from the top left, and
  is the yellow cross on the sheets. When a picture grows to the left or the top, move its foot point by as many pixels,
  so that his feet stay put. `now/frames.json` has every picture's size and foot point.
* At most 64 by 64 pixels a picture, cropped to what is drawn.
* The color numbers in `colors.json`. They look the same on every Shattered Lands map but for 19, 21, 29 and 255.

| Bank | Pictures |
| --- | --- |
| base | 0 front, 1 back, 2 side (he faces right). Walks of four: 3-6 front, 7-10 back, 11-14 side |
| combat | Blows of three: 0-2 front, 3-5 back, 6-8 side. 9 hit, 10 fallen |
| change | He turns into a doppelganger, four pictures each: 0-3 front, 4-7 back, 8-11 side. 0, 4 and 8 are his standing pictures. The spear is still there in 1, 2, 5, 9 and 10 |

## Files here

* `now/`: his 38 pictures as the mod has them, at real size. The PNGs are indexed: a pixel's number is the game's own
  color number and 0 is clear.
* `judge/`: the judge's 26 pictures the same way, with their sizes and foot points.
* `sheet-1-standing.png`, `sheet-2-walking.png`, `sheet-3-blows.png`: him and the judge under each other, enlarged.
  `sheet-4-change.png`: the change.
* `third-pass/`: our last try, beside the judge and the present pictures.
* `colors.json`: color number to red, green, blue. `wake-colors.json`: the same color's number in Wake of the Ravager.
* `banks.py`: takes the pictures out of the mod and puts them back.

## Where they live in the mod

* `obsidian-edition/art/grey-isles/sl/guard/base.chunk`, `combat.chunk`, `change.chunk`
* `obsidian-edition/art/grey-isles/wr/guard/base.chunk`, `combat.chunk`, `change.chunk` (the same drawings in Wake's
  color numbers)
* the `guard` entry of `obsidian-edition/art/grey-isles/sl/anchors.json` and of
  `obsidian-edition/art/grey-isles/anchors.json` (the foot points; both the same)

Copy `now/` to a folder of your own, draw over the PNGs (keep them indexed), correct `frames.json` where a foot point
moved, then:

```
python3 banks.py in  path/to/checkout/obsidian-edition  my-folder
```

It writes all six banks and both foot point tables. Run on `now/` unchanged, it gives back the mod's files byte for
byte. `python3 banks.py out ...` writes the PNGs out again.
