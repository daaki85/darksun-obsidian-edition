# Figures that move while they stand (2026-12-26)

Both games on Dark Sun Recompiled, 1920x1080, branch `claude/idle-animations`: people breathe, the wyvern flaps, the jaguar and
the mastyrial sway. How it works: [DEVELOPMENT-GRAPHICS.md](../../obsidian-edition/DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand).

## Played

| Where | What was seen |
|---|---|
| Slave pens (`pens-after-arena`, saved before this) | 13 figures move from the moment the save is loaded; clock 95.5 of 96 a second |
| Draj, market and the garden (map 48) | the city's own people too; 16 figures in the garden's fight; market's clock 92 |
| Tyr, the templars' hall (`ravager-roost`) | all move after loading; clock 96 |
| A druid as a wyvern, both games | its wings go round at rest, it faces as the druid did; in Shattered Lands it changed back and breathed as a person |
| A (animations off), F6 in the sequel | everybody still |
| DOSBox's start | the files the Loader makes are the same, byte for byte, as without this, but for 51 more scripts in SEGOBJEX.GFF (below) |
| A save made on Recompiled, opened in DOSBox | Shattered Lands' slave pens: a templar saved on a new frame there within a second, and a fight runs; the sequel, `ravager-roost`: everybody there |

## Found and fixed

| What was seen | Why | Fixed in |
|---|---|---|
| People in places visited before the save stood still | they are kept on a step of the game's own script, and one at rest is never looked at again | `idle.Waker` |
| Half-giants, giants and people with long weapons stood still | the size that tells people from beasts | `idle.LARGE` |
| The Isles' and Draj's own people stood still | their pictures go into the copy after the others | `areas.py` calls `idle.chunks` again |
| A changed druid faced another way | its stance is a loop, not one step | `Shape._facing` |
| **The sequel stopped for good in a fight**, the wide map gone, the clock running | the Loader wrote a longer picture between the game's reading its length and its reading the picture: the last frames were missing, and the drawing ran on in what lay behind | `gff.CopyIndex.write` |
| A person missing in DOSBox, until they moved, from a save made on Recompiled (Shattered Lands; the sequel puts everybody but the party on their feet as it saves) | the save keeps the frame shown, and DOSBox's picture hasn't the new ones | `idle.Waker.settle` |

The stop is older than this work, in either game and any program, most likely as a save loads (the party is dressed then). Made to
happen on purpose ([race.py](files/2026-12-26-idle-figures-race.py)): the sequel, before: 3 of 27 loads cut short, then stopped; after: 0 of
40. Shattered Lands: 0 of 40 before and after (its moment is shorter), the same writer.

## Lessons

- **A picture's places must rise.** DOSBox's pictures first got the new frames as places that point back at the standing frame, at no cost: the
  map drew them, and the next fight in Shattered Lands stopped the game (the clock at DSCLOG's main ticks still, "0 KB spare"). With real frames
  there the same fight ran. So the pictures in DOSBox stay as they were.
- **Area 52 (34h) of Shattered Lands is no place**: the game has no RGN34.GFF. `startat.py 52` arrives on Recompiled and stops DOSBox, 2.21.7 too.
- A save's things ([insave.py](files/2026-12-26-idle-figures-insave.py) lists them; 32 bytes each, the sequel's 37): script and step at +15h/+17h (+16h/+18h), the
  frame at +11h (+12h), the picture at +18h (+19h).
- **An old dice log still running dresses the copy with old code**: party pictures without the new frames. `pgrep -af "dsloader dicelog"` first.
- The map has room for 320 things, not 250: a scan that stops short misses late ones.
- In `ravager-roost` member 1 is dead: make member 2 the druid.
- **A stopped game in Recompiled**: the wide map gives way to the small picture and the program still uses a processor. `gdb -p PID -batch
  -ex "thread apply all bt 14"` three times: the same game routine each time is where it hangs. The picture it was drawing is in the
  game's list of pictures, with the length it was loaded with: compare that with the file's.
- How many figures move: [moves.py](files/2026-12-26-idle-figures-moves.py).

## Second round: saves in the original games, then both games at 1920x1080

The tree at 769bb4eb3, each game in a folder and on a display of its own, autosave and quick save off. "Moves" below was read from the
running game (each thing's step and frame, many times a second), and looked at in a picture where it says seen.

### A save made on Recompiled, opened elsewhere

| Opened in | What a player sees |
|---|---|
| Shattered Lands, original, no Loader | It loads and plays. The party is always drawn (the load walks them together). **A person saved on one of the new frames isn't drawn and can't be clicked** (a templar in the slave pens, two half-giants, seen), until they are told to move: then they are there at once. About half of those who breathe in the area at the moment of the save. The fountain ambush runs, everybody drawn as they act: several turns, three of the party hurt, then stopped by hand |
| Wake of the Ravager, original, after `ravager narrow` on a copy | It loads, everybody is there, the party walks: the sequel puts all but the party on the first step of their stance as it saves |
| Shattered Lands in DOSBox with the mod | Everybody there within a second (`idle.Waker.settle`), all standing still; four outfit changes straight after it, all drawn |

- **Why it is no worse**: a load doesn't use the script and picture numbers a save has. For each of its 320 things the game keeps the flags,
  the step, the frame and a few bytes, makes the thing anew from its object, and puts those back (Shattered Lands' `DSUN.EXE` 68EF8h to 69015h,
  the sequel's 70A05h to 70A97h). So a script number the original hasn't (#1721) does nothing, and a step past the script's end is
  taken as its first. A frame past the picture's end is the one thing that shows (#1720).
- **An area left behind keeps them too**: its things are the save's chunk region x 60 + 1 (the pens: 2461). Saved from area 5, the pens' templar 261
  was in it on frame 19. Read from the save, not played: coming back in the original would find him unseen the same way.
- Quick saves and autosaves (`SAVQ*`) don't come into it: the original doesn't list them.

### On Recompiled

| What | Seen | Fault |
|---|---|---|
| Slave pens and `ravager-roost` | the party's breath reaches its last frame (21) in both games | none |
| Walk, turn, stop, four ways | each ends in the loop of the way they face (Shattered Lands; the sequel the same) | none |
| The A key; F6 in the sequel | off: everybody still; on: they go on | none |
| Outfits changed | Shattered Lands 36 in the area, 12 in a fight, 3 straight after a load; the sequel 24, 19 and 15: no cut picture, no stop, the breath goes on | none |
| A fight to its end | the fountain ambush, won (foes at 1 HP); the sequel's in the museum, lost | none |
| Edges (#1718) | the wide view at zoom 3 and 2, the map's right edge (the Draj pyramid) and left (the villa), standing and walking: those half cut off move too | none |
| Beasts in Draj | jaguar 5274, wyvern 1204, mastyrial 2159 and black mastyrial 2101 move; the zombie (1118), the sequel's zombie and golem don't | none |
| A save with a wyvern, two mastyrials and a zombie on the game's own steps (made in DOSBox, where they stand still, as an older one has them) | the first three move once the map runs, the zombie stays | none |
| A druid's change with the druid's script out of memory (#1716: animations off, script -174) | wyvern and back, both ways ending on the way the druid faced | none |

In DOSBox (both games, figures held): only those who walk move; 18 and 24 outfit changes, all drawn.

Not a fault: in `ravager-roost` member 1, dead, stands on step 53, frame 12, in the middle of a stride. The same save in DOSBox has him on
the same step.

Not explained: the sequel's dice log said twice in the museum (area 3Ch) "Butler walks on (a walk saved halfway had left them standing)"
(`stuckwalk.py`). It didn't come again in five arrivals there, nor was there an order 15 among those on its map. `idle.py` never writes the table of orders.

### Traps

- **`startat.py`'s triggers go into a save made after it.** Opened in another copy of the game, that save starts a stray talk at the load, and the map stands still under it
  (nobody breathes, nobody is put right). Make the save for such a test without `startat.py`, or click the talk away first.
- **Two games at once need two copies of the whole folder**: the dice log refuses a second one from the same `obsidian-edition/`.
- Nobody breathes while a window or a talk is up: the map doesn't run. Read them with it closed.
- `qsave.py` finds no Loader header in the sequel: save there with the game's own menu, in a copy.
- The original can't be told where to go by `startat.py` (it reads its own scripts, not the copies): choose a save that is already there.

## Third round: the art mended after Codex's review

8936155ac, on Recompiled at 1920x1080, autosave and quick save off.

| Where | Who | Seen |
|---|---|---|
| Shattered Lands, the desert (area 7, 42, 52) | wyvern from the side, jaguar 5274, House Guard 5028, Red Slaad 158, Blue Slaad 278, Tohr-kreen 292, the party | the wyvern level, the tail up bit by bit, eyes, teeth and feelers whole; 18 seconds filmed |
| Wake of the Ravager, the forest (area 1, 106, 84) | the party with two swords, a shield and bow, short swords; the snake 1758 (object 5) | blades, shield and bow whole and in the hand; the snake sways and tastes the air |

- Put a creature there with [own-idle-put.py](files/2026-12-26-own-idle-put.py). In the sequel give it the area the party
  is in: with another number the party goes there. `ravager-roost` is area 32h.
- **Beside the road in area 1 a bandit talks to the party as it arrives.** Nobody moves until that talk is done with (2, then 4).
- Water: none in either place.

## Fourth round: figures the sequel didn't draw at all

Wake of the Ravager draws no picture over 37,600 bytes ("Smooth the wyvern's and jaguar's movements" found it: objects 198, 140, 214 and
139 on a map, all four with slot FFFF and nothing to see). With 8936155ac and `picturelimit.py`, on Recompiled at 1920x1080, `ravager-roost`
(area 32h), the four in the street at (94, 79), (98, 79), (102, 79) and (106, 79):

| Object | Picture | Bytes before, and now | Seen |
|---|---|---|---|
| 198, 451 Beasthead Giant | 914 | 40,925, now 24,309 | there, breathing; walked in by the door and fought, seen from the side too |
| 140 Ptar's Friend, 199, 522 Beasthead Giant | 1412 | 49,952, now 32,639 (42,154 with nobody moving, so by its size gone in DOSBox and in 2.21.7 as well: not played there) | there, breathing |
| 214 Gilad, 217 Davin, 218 Velden | 2469 | 40,600, now 28,674 | there, breathing |
| 139 Ptar | 7404 | 42,726, now 26,110 | there, breathing |

- Object 3330 (picture 3154, 64,828 bytes as the game ships it) isn't drawn either: the limit holds for the game's own.
- `python3 startat.py --rav 50 107 84 --run HEX`, with script commands 22h (18, the creature, 7, 0), 08h and 35h, starts a fight with who is there.

## Fifth round: the smoother movements with the varied ones, on Recompiled at 1920x1080

Mod 231c1f664 and Recompiled b11db6a (each step of a standing figure slides into the next: `runtime/wide_ease.h`).

- **Shattered Lands**, `pens-after-arena`, area 7 at (42, 52), a wyvern, a guard, a jaguar and a Braxat put beside the party: each looks about, shifts and
  breathes in its own time, every change slides, and a wanderer who walked in stayed crisp.
- **Wake of the Ravager**, a test map (Beasthead Giant, Gilad, jaguars, three men with gythkas): all drawn, all moving.
- **A fight in Wake** (area 32h, two Beasthead Giants, 451 and 198): walks, seven blows, damage numbers, a web, a falling half-giant and the scrolling map
  had no ghost and no blur. No "no function" line in either log.
- The fight started by `--run` began only when the party took its first step: click a square after it.

## Sixth round: feelers that came loose (#1739)

Codex, on the build of all of 2.22.0: a tohr-kreen's feelers left the head as it looked about (pictures 2331 and 7572; the sequel's 1412).
Every frame made for a standing figure was compared with the standing picture, for parts that hang on nothing now and did there: 64 frames of
33 pictures in Shattered Lands, 49 of 16 in the sequel. Those of three elementals are sparks and drops and stay. All the rest are whole
with `idlewhole.py`, and no other frame changed. The party, with each outfit and each kind of weapon in each hand (about 15,000 frames a game):
42 and 43 loose, now none.

Played on Recompiled at 1920x1080, mod 9db1f3613 without the change and with it, autosave and quick save off:

| Where | Who | Seen |
|---|---|---|
| Shattered Lands, area 5 at (88, 32) | Tohr-kreen 292, Guardian 216, Kalkin 5278, a floater | without: a gap in the right feeler in frames 27 and 28; with: both feelers whole |
| Wake of the Ravager, a test map | Beasthead Giant 140, Gladiator 514, Draxan 203, elf 7011 | without: a splinter of the giant's mask in the air in frame 42; with: on the mask |

- [idle-figures-catch.py](files/2026-12-26-idle-figures-catch.py) grabs the window as a figure shows a wanted frame, and waits until it has slid there.
- **A wanderer who talks to the party stops every figure**: in areas 5 and 7 one does within a minute. End the talk and go on.
- `ravload_recomp.sh` keeps the copies it finds in the mod's `dos` folder. After a change of the Loader's drawing remove
  `dos/DSUNLOG2.EXE` first, or the sequel shows the old pictures; `start_recomp.sh` makes Shattered Lands' anew each time.
- Water: none seen in either place.
