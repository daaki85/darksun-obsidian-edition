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
| DOSBox's start | all 50 files the Loader makes are the same, byte for byte, as without this |

## Found and fixed

| What was seen | Why | Fixed in |
|---|---|---|
| People in places visited before the save stood still | they are kept on a step of the game's own script, and one at rest is never looked at again | `idle.Waker` |
| Half-giants, giants and people with long weapons stood still | the size that tells people from beasts | `idle.LARGE` |
| The Isles' and Draj's own people stood still | their pictures go into the copy after the others | `areas.py` calls `idle.chunks` again |
| A changed druid faced another way | its stance is a loop, not one step | `Shape._facing` |
| **The sequel stopped for good in a fight**, the wide map gone, the clock running | the Loader wrote a longer picture between the game's reading its length and its reading the picture: the last frames were missing, and the drawing ran on in what lay behind | `gff.CopyIndex.write` |

The last is older than this work, in either game and any program, most likely as a save loads (the party is dressed then). Made to
happen on purpose ([race.py](files/2026-12-26-idle-figures-race.py)): the sequel, before: 3 of 27 loads cut short, then stopped; after: 0 of
40. Shattered Lands: 0 of 40 before and after (its moment is shorter), the same writer.

## Lessons

- **An old dice log still running dresses the copy with old code**: party pictures without the new frames. `pgrep -af "dsloader dicelog"` first.
- The map has room for 320 things, not 250: a scan that stops short misses late ones.
- In `ravager-roost` member 1 is dead: make member 2 the druid.
- **A stopped game in Recompiled**: the wide map gives way to the small picture and the program still uses a processor. `gdb -p PID -batch
  -ex "thread apply all bt 14"` three times: the same game routine each time is where it hangs. The picture it was drawing is in the
  game's list of pictures, with the length it was loaded with: compare that with the file's.
- How many figures move: [moves.py](files/2026-12-26-idle-figures-moves.py).
