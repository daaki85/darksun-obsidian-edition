# People and crowds that don't move as one (2026-12-26)

Both games on Dark Sun Recompiled, 1920x1080, branch `claude/more-idle-movements`, on top of [the figures that move while they
stand](2026-12-26-idle-figures.md) and [the nine creatures](2026-12-26-creature-idle-movements.md). How it works:
[DEVELOPMENT-GRAPHICS.md](../../obsidian-edition/DEVELOPMENT-GRAPHICS.md#what-comes-next-is-left-to-chance).

## Played

| Where | What was seen |
|---|---|
| Shattered Lands, Draj's market (area 46 at 83,90) | the guards at the pen, all one picture, and the captives in it look about, bow and shift their weight each in their own time: two guards are on the same step 0 to 3 times in 100 (before: always) |
| Shattered Lands, a test map with silt spawns, soldier kanks, giant spiders and Sand Howlers, four or two of each | all move; twins on the same step 0 to 22 times in 100 |
| Wake, a test map with verini and mind flayers | the tail sways, the tentacles stir; the old breath beside it for comparison |
| Wake, the slaves' cave (area 57 at 14,9) | the captives rest longer than the guards |

Counted from the figures' steps in the game's memory, 25 times a second. In the files: 247 of Shattered Lands' pictures move (242 before) and 188
of Wake's (194 before). Those left out are meant to be: the outlines of the unseen, the dead (Draj's court guards), Wake's golem and spells' things, and
a feyr whose walking picture is empty.
| Both games, a test map with the redrawn bearers of the Isles (`claude/staffs-in-front`), three of each, 30 seconds from the front and 30 from the side | the Silt Runner's spear is straight and two dots thick in every movement, the Shaman's feathers go with the head, and every staff stays whole |

## Lessons

- **Chance must part them at once.** With one jump to four places, 13 pairs of twins in 100 stayed together after arriving. The first jump
  now goes to one of sixteen places, the later ones to one of eight: less than 1 in 100.
- **A script that grows past 256 steps was passed over without a word**: five of Wake's giants stood still, and only a count of who moves
  before and after showed it. `test_nobody_is_left_standing` counts now.
- **A new map's creature on arrival**: the games stand a picture without a foot point in its step (flag 40h) on the middle of its last row. Ours
  that are wider on one side (the kank: 28 of 41 dots) hung 13 dots off their shadow until their first step. As they move at rest they stand
  right from the start.
- **What a helper found who didn't know which loop was new**: staffs and spears that bent with the body, broken spider legs, a doubled row
  of the Sand Howler's teeth, the verini's squashed eyes. All of these passed when looked at one frame at a time.
- **Films**: the wide window opens with the combat log's panel open or closed as the last game left it: look at a still before the film.
- **Film the before and the after on the same visit**: a first and a later arrival can differ. The Draj market's two dragon heads hung 64 dots
  in the air on the first visit only, in the mod from before this work too: their object (10486) has a height of its own in its `OJFF` record
  (its sixth word), which shows on the first visit alone. About 70 of the game's objects have one. Placed that much lower it would be wrong on
  the later visits: an object of our own without a height should do (not tried here).
- **A person's own things apart from the body**: the party's looks and shifts are made from the member without gear, and the staff, blade or bow
  is put on whole after it. A sheet of five members with a staff, a sword and shield, and a bow, on three sides, showed none bent.
- **Two on one spot** (Daaki saw it in the films): the thri-kreen and a human of the party changed places as they breathed, 27 times in 20
  seconds in Wake's street and 18 times in 12 in Draj's pens; of the 75 and 94 figures there no other pair at rest did. The cause and the mend:
  [Who is in front](../../obsidian-edition/DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand). After it: none, with three of the
  party on one spot in Wake's cave too, and none among the people of the Draj market. In the fight at the fountain (`fountain-user`) no
  figure at rest changed place; no two shared a spot there. In Wake's fight with
  Tyr's thieves (`ravager-after-ambush`) two of the party stood on one spot and kept their places for 40 seconds. A walker's
  entry is out of its row for 1 to 2 ms as the game moves it, 54 times
  in 40 seconds, and is right again before anything is drawn. Look for such a pair before filming, with
  [`whoinfront.py`](../TOOLS.md): the party spreads out where there is room, and stands on one spot in a gateway.
- **Too large to be drawn** (found by the breath's own thread: [log](2026-12-26-idle-figures.md)): with three poses a side six of Wake's figures
  were over the 37,600 bytes it draws, 914, 1412, 2469, 2470, 2472 and 7404. Without the frames nobody sees the first, third, fourth and last
  fit with all three; 1412 (36,520) and 2472 (37,322) with one. All six stood on a test map in the game (area 35h from region 32h) and moved.
- **A half-giant of the party** may hold a great weapon in each hand (`half_giant_hands`): two gythkas, a bow, a cloak and a helm came to 41,559
  bytes with three poses, and 38,827 with the gythkas alone. One pose a side now, in Wake only; the member was seen with two gythkas in the game,
  30,510 bytes. My first count, "no gear a member can hold is over it", had left that rule out: try both hands with everything.
- **The Loader's dressing beside a game without the Loader**: a script that makes its own `RavDresser` must add `dresser.writable()` to the
  dice log's guest, which drops every other write. Without it the gate (`loadgate`) never opens, and nothing says so.
- **A shaft is followed down, not guessed by a line.** The line through the few rows over the hips pointed past the foot of a slanted spear, and dots stayed
  behind or came twice under the hand. `idlepeople.lower` goes down from row to row. Three things misled it on the way:
  a finger's colour taken for the shaft's (it bent by a dot below the Silt Runner's tail, and only the game showed it, not the sheets), a foot
  taken for its end, and a cloak over half of it. `test_the_grey_isles_spears_stay_straight` holds the two that were worst.
  It draws the shift anew in 94 pictures of both games (46 and 48), by a dot or two in most.
- **A figure's three stances stand in the picture as front, back, side** (frames 0, 1, 2 of `isles.picture`), and `idle.SIDES` asks for back, side, front:
  (1, 2, 0). In the wrong order the poses come out plausible and wrong.
- **People of a test map all face the front**, and a nod is seen from the side only. [`2026-12-26-varied-idle-turn.py`](files/2026-12-26-varied-idle-turn.py)
  turns all who stand. What our own step means to one of the game's people is another stance: look at ours alone after it.
- **Left as it is**: at least six of the game's own axe bearers (7412, 7414, 7422, 7508, 7544, 7578) have the inner half of the blade beside the head, and it goes down a dot with
  the nod.
