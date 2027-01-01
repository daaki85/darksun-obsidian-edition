# 2026-12-31: the Isles' harder creatures

The creatures of `claude/creatures-by-the-book` played in Shattered Lands (DOSBox) and Tyr's Great Feyr in Wake of the Ravager
(DOSBox), all on Computer Control. The Isles' party: Cromwell 8/8, Balthbeorn 8/10, Finster 8/8, Cenna 8/9, 365 hit points, full
at the start of each fight. The target: 10 to 25% of them lost in a wandering fight, 25 to 45% in a story one.

| Fight | With the book's hit dice | As merged |
|---|---|---|
| Cove: the white horror's ten tentacles | 2 rounds, 41 and 53 (11 to 15%) | 3 to 4 rounds, 106 and 83 (23 to 29%) |
| Curse Ruins, east yard: the red horror (four black ones joined in) | 2 rounds, 0 | 3 to 4 rounds, 22 and 105 (6 to 29%); on Recompiled once with the red horror alone, 1 round, 0 |
| Curse Ruins, street: black horrors | four: 2 rounds, 0 to 4 | six: 2 to 4 rounds, 15 and 60 (4 to 16%) |
| Far Sands: the mastyrial | 1 round, 0 and 7 | 2 rounds, 50 and 29 (8 to 14%) |
| Far Sands: three dune reapers | not played | 2 rounds, 76 (21%) |
| Far Sands: twelve silt runners | 2 to 3 rounds, 2 and 5 | 3 rounds, 26 (7%) |
| Cliff at night: four floaters and four razorwings | 2 rounds, 13 | 2 rounds, 21 (6%) |
| Giants' Isle: the four giants of the causeway | not played | 3 rounds, 59 (16%) |
| The village's champion, the shaman and two ssurrans | not played | 2 rounds, 5 (1%) |
| Merchants' Isle: the raiders | not played | 37 (10%) |
| Druid's Isle: the wood golem | 47 hit points: 1 round, 0 | 133: 2 rounds, 0 (it falls before its first turn; its hide took only +1 weapons) |
| Collapsed Tunnel: two wall-walkers | not played | 1 round, 0 |
| Draj's pyramid: the obsidian golem and two Elite Guards | 3 to 4 rounds, 20 to 40% (2026-12-23, other parties) | three plays, 2 to 3 rounds: 81, 95 and 194 (22 to 54%; one out cold in the last) |
| Tyr: the Great Feyr, against `ravager-roost`'s party | the game's | 8 rounds, 64; one dead |
| Tyr: the same, against `ravstage.py pyramid`'s party | the game's | 2 rounds, 53 |

- **Paralysis**: the black horror's bite held Cromwell (needed 10, rolled 4) for the fight. One save a round, as meant.

## Saves from 3.0.6

Sixteen saves made with 3.0.6 on the eight changed maps, loaded in this build: all load, and the party walks on. No number that a save
holds changed (`areanumbers`: every part of 3.0.6 keeps its own, the new ones got new numbers).

- **The old silt spawn alive** (Curse Ruins, three of them): they are gone after the load, and everybody else stands where they stood.
- **The cove after the old fight**: loads, and stays cleared. **The cove before it**: the white horror comes up on the way in.
- The Curse Ruins and the cove saves were loaded on Recompiled at 1920x1080 too, with no function missed.

## Learned

- **An encounter for certain**: a copy of the mod's folder for the game (`PLAYTEST_WORK` and `PT_DISPLAY` of its own) with the
  layouts' `chance` set to 100 there, and an hour for each group's `if`, so one place gives each fight in turn.
- **A copied game folder keeps the lock** (`game.lock`, `obsidian-edition.lock`) of the one it came from: the dice log doesn't
  attach until both are taken out.
- **A jump inside one area doesn't roll its encounters again.** Load the save before each fight.
- **An `ambush` group isn't on the map before its scene**: go in over the scene's square with its flags clear.
- **Tyr's master script doesn't set its street boxes on a jump straight from the Roost**: `startat.py --rav 0x01 73 86` first,
  Space through the two talks, then `0x32 89 79` and walk east.

- **A layout changed for a test and left out**: `startat.py` "arrives" at 65535, 65535 and the game has stopped. The region's file
  (`RGN30.GFF`) isn't in the copy's `dos`. A golem's guards that no longer fight count as friendly, and friendly people can't
  carry loot, so the whole map was left out. Ask `areas.install` on a fresh copy: `areas.LEFT_OUT` has the reason.
- **The pyramid's golem** comes only after the basin's end. For a test, a copy whose trigger over the garden's west end does
  `{"ambush": "Golem"}` at once.

## The figures drawn again after the books' pictures

The user asked for the books' pictures as the guide, and for Shattered Lands' monsters as the measure of detail and texture. Eight were
drawn new: the red, black and white horrors, the razorwing, the silt spawn, the wood and the obsidian golem and the wall-walker. Each was
filmed on Recompiled at 1920x1080 on its map, in a copy of the mod whose creatures had 230 hit points, so that they lived to walk and strike.

- **Colours 80 to 127 and 224 to 239 are each map's**: the palettes (`PAL` in GPLDATA, one a map) agree on the rest alone. A silt spawn
  whose shadows were 82 and 84 was plum on the sheet, navy in the Curse Ruins, and would have been magenta in the arena. Every figure keeps
  out of them, and out of 0 to 15 and 240 to 248, which move. `test_isles_act_one_art` checks it now. Wake's maps differ in nearly all
  the others; `isles.chunk` picks only from the ones they share.
- **Look at a figure on its map's ground**, not on a plain sheet: the wall-walker's brown body was lost on the tunnel's cobbles.
- **What stands behind a figure can read as part of it**: on Druid's Isle the heap of bones in the thorns lay right over the taller wood
  golem and looked like its head, a dragon's skull on a trunk. The heap lies three squares further east now (same number, so older saves
  keep it).
- **Film a fight, don't grab it**: at 1920x1080 a PNG grab takes over a second. `ffmpeg -f x11grab` at 5 pictures a second keeps up.
- **Don't leave the pointer at the window's edge**: the map scrolls away.
- **Night fights by daylight**: `gameclock.py 11` once the fight has begun.

## Drawn a third time, with six pictures to a blow and idle movements

The user on the second drawings: the red horror's shape was misread ("compare to black horror"), the blows needed work, there was no idle
movement, and the drawings had fewer colours than Shattered Lands' monsters and moved stiffly. All eight were drawn new once more and filmed
at 1920x1080, 15 pictures a second, 45 seconds each, on their maps (230 hit points each, as before).

- **The red horror lies low and long**: the great gilled shell with its eyes on stalks behind, two joints, a long snout with the beak in
  front, the arms under it. From the side its arms first hid the joints and the snout; they start lower now.
- **Colours in a standing picture**: 27 to 60 (11 to 29 before). Shattered Lands' monsters have 8 (Dark Spider) to 47 (Dune Reaper).
- **A blow has six pictures** (three before): gather, highest, on the way, hit, past the foe, back. The waits differ by creature (`isles.BLOWS`): a
  golem gathers long, a razorwing hardly.
- **Idle movements are drawn** (`idledrawn.py`), six or seven pictures a side, not made by moving a standing picture's dots.
- **A foe goes black for a moment as its turn begins**: that is the game's own blink, an Elite Guard's too. In a film of a dark figure it looks
  like a fault (half of it black, when the picture was taken between two draws). Check a stock foe in the same film first.
- **A straight edge reads as a cut picture**: the razorwing's wings ended in a straight line from finger to finger and looked cropped. The
  web hangs in bows now.
- **Thin legs all in one colour hide the body**: the wall-walker's far legs are dark now, the near ones pale, and its body is dark with a rust red
  belly, or it was lost on the tunnel's grey stones.
- **The red horror's shadow jumped** in its first seconds on Recompiled: the program lent it the shadow of the known picture nearest in number,
  a front view's under a creature standing sideways. It lends the one nearest in size now (`runtime/wide_shadows.h` there).
- **The yard's red horror comes only with `n185=0`** and a walk west over column 82: from (88, 65), clicks at 700 and then 560, 420. With its
  bit set nobody is there.
- **Where to film**: silt spawn, Curse Ruins from (47, 60) with a walk west; red horror, there from (88, 65), east, with a click at 780, 400; black horrors, there from
  (60, 65); white horror, Giants' Isle from (101, 38), east; razorwing, Cliff from (62, 46), east, by night (`gameclock.py 11` once the
  fight has begun); obsidian golem, Draj's pyramid from (58, 44), south; wall-walkers, Collapsed Tunnel from (33, 52).
- **Stand the party some way off**: beside the pack, everybody stands on one heap, and nobody can see a crawl or a walk.

## Four drawn a fourth time: up out of the silt, black glass, lashed trunks

The user on the third drawings: the red horror doesn't look as if it comes out of the silt, as the black horror and the silt spawn do, and the
obsidian golem's face looked like a cartoon's. The wood golem and the spawn's tentacles were weak beside the books' drawings too.

- **Silt**: nothing below the ground's line is drawn (`floor=0` in the drawing scripts), silt is heaped along that line and clings to the hide
  just over it, and a pool of it lies round the whole body, moving with the picture. The red horror's shell stands half
  under, its widest part at the ground's line: with its middle higher it was seen to lie on top, however much silt lay round it. Its joints are a low
  ridge, and the neck comes up again before it with the beak and four arms. The other four arms come up beside it and dip in again.
- **A long low creature's shadow falls clear of it**: the helper lays the outline down from the picture's lowest dot, so of a body that lies along the
  ground towards the viewer the shadow stands some 20 dots below, and the red horror seemed to hang over the yard. It casts none now
  (`shadows.SUNK`). Silt in the yard's red was lost against
  the ground, so it is the same grey as round the black horror and the spawn, with the hide wet and dark just over it.
- **A creature that points at the viewer hides its head**: the red horror's front view is turned 40 degrees now (32 before), and the neck is lifted,
  so the beak shows against the silt.
- **Glass is flat faces**, one tone a face, dark, with a thin light line where two meet. Round shapes with many shades look like stone or leather, and
  small teeth or big eyes in a dark face look like a cartoon at this size: two small glints under a brow are enough. One
  white dot on the corner of each solid that looks to the light (`gl` in glass.py) makes it glass.
- **A colour patch on a big flat face reads as a stain**: teal and plum faces on the golem were tried and taken out again.
- **A mirror gleam on a flat face lights the whole face**: as the golem shifted its weight one arm went from black to pale and back. Keep the gleam
  weak and hold back the brightest tone (`cap` in glass.py), and look at the idle pictures side by side, not only at the standing one.
- **A dark body bent forward is an ape**: from the side the golem's sunk head and round back were a gorilla's. It leans back three degrees now, on a neck,
  with square shoulders and shorter arms, and the side view is turned 52 degrees, so the chest, the narrow waist and both arms show.
- **A tree has no neck or shoulders**: the wood golem's boughs fork three times to twigs one dot thick, from a fan of 100 degrees. The ropes need two
  dots between strands, or they run together to a belt.
- **Tentacles need gaps**: six that bow out, cross and part show as six; eight side by side show as one sheaf.
- **Colours in a standing picture**: 23 (wood golem) to 73 (red horror) over the eight.

Water: none new.
