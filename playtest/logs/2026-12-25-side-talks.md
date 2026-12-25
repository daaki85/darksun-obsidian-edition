# The side people's new talk, every line (issue #1580)

Under test: the 29 people the comparison graded "a little behind", Draj's on branch
`claude/weaker-talks` (PR 1607) and the Isles' on `claude/isles-side-talks`, on top of the new encounters (PR 1603). SL in DOSBox, save
`pens-after-arena` with `gameflags.py 138=1 264=0`, up to five games side by side, each with a display and a work folder of its own.
Memory edits only, nothing saved.

[2026-12-25-side-talks-plan.py](files/2026-12-25-side-talks-plan.py) compares each talk with the one before the change and works out
the fewest walks that bring up every new line and every new road (a reply that leads somewhere it didn't).
[2026-12-25-side-talks-play.py](files/2026-12-25-side-talks-play.py), [the eleven talks'](2026-12-24-eleven-talks.md) with four things
mended, plays them and checks each line and menu against the layout.

| Where | Talks | New lines seen | Walks |
|---|---|---|---|
| Draj's market, by day and by night | 12 | 22 of 22 | 39 |
| Draj's villa, pyramid and slave pens | 11 | 20 of 20 | 25 |
| The Isles | 7 | 18 of 18 | 17 |

Every new line came up word for word, and every new road led where the layout says. No menu passed six replies.

![Draj: the fruit seller, the deserter, the smith, the kitchen slave, a jaguar warrior, the queen, Cuetzal by day and by night, the hungry woman](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/9495895a72eff14807cc8effcff8efca36b27d37/pr-side-talks/draj.png)
![The Isles: the matriarch's guard, the relic trader, her daughter, two ssurrans, the Druid's son](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/9495895a72eff14807cc8effcff8efca36b27d37/pr-side-talks/isles.png)

One fault, mended and seen in the game: the daughter's line about the wall had only replies with a condition ("We have it here", "Not
yet"), and the Loader then puts a Goodbye of its own under them, so the menu had two ways out. The talks' test asks for a reply that always shows.

## Learned

- **A person's call in passing comes before the talk** ("Fruit! The last fruit in Draj!"): the scene's `bark` lists such words, so the
  tool doesn't take them for an answer.
- A merchant's talk has a line without words that opens the shop: take the picture and leave with Escape.
- The game's facts (218, 551) are flags, `gameflags.py 218=1`, and the saved word 218 is `n218=`: mixing the two clears the story's flags.
- Buying a jar needs money: `breakitem.py money=9000`.
- An item given and taken out again (`giveobj.py`, `dropcell.py`) still counts for `has`: load the save before the next scene without it.
- Landing squares that work: the pen slave by the south gate from 104,81; Cuetzal in the tavern from 22,31; the garden's warriors from 91,42.
  22,34 is inside a wall, and nobody walks out of it.
