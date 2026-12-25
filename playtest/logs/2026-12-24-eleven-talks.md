# The eleven rebuilt talks, every line (issue #1580, PR 1590)

Under test: branch `claude/eleven-talks`, first at b0b7be01, then at c4efd5fd (three order faults mended). SL in DOSBox, save
`pens-after-arena` with `gameflags.py 138=1 264=0`, four games side by side, each with a display and a work folder of its own.
Memory edits only, nothing saved.

[2026-12-24-eleven-talks-play.py](files/2026-12-24-eleven-talks-play.py) plays scenes from a list: it sets a scene's flags and items,
jumps to the person, opens the talk, and checks each line and each reply menu of the dice log against the layout before it clicks the
next reply. [2026-12-24-eleven-talks-plan.py](files/2026-12-24-eleven-talks-plan.py) works out the fewest scenes that show the lines not seen yet.

| Who | Lines seen |
|---|---|
| Toma, the Old Watcher | 32 of 32, 41 of 42 |
| The shaman, Kivssan's spirit, Dirssa | 35 of 35, 17 of 17, 21 of 21 |
| The merchant's daughter, the captain, the Giant Chief | 13 of 13, 16 of 16, 22 of 22 |
| Izel, Kurzak in chains, Count Kalkin | 32 of 32, 13 of 13, 36 of 36 |

Every line that came up was the layout's, word for word, with its menu. No menu passed six replies.

Not seen: the Watcher's "Get back! That thing will bring the roof down on us!", from before the party has beaten the stone thing. The
fight starts before he can be asked. The line is an old one, left as it was.

![The Isles' talks](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/3ca37a4f8ec7722bf39b141f59dbca9e65b2e804/pr-1590/isles-talks.png)
![The Giant Chief, Izel, Kalkin, Kurzak, Hadra and Ylakez](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/3ca37a4f8ec7722bf39b141f59dbca9e65b2e804/pr-1590/chief-and-draj-talks.png)

## Three faults of order, found on Recompiled by the playthrough, mended and seen in the game

- Kalkin asked "Did you take it?" at every visit once the party had denied it. Denied (`n214` bit 15), he now says "You again?", and nobody
  asks what he is writing while his letter is in the pack.
- With letters 2 and 3 in the pack and no room for two gems, letter 2 could not be handed over: its reply is there now.
- The shaman's line for a party that kept the warehouse's secret counts as having met her.

Also seen: Hadra's menu at six replies, Ylakez on the way into the pyramid with the jaguar keeper dead ("The gate is for templars. ..."),
the House agent with the patriarch unmasked and the matriarch dead.

## Learned

- **Leave the map between two scenes with the same people** (to area 1, square 45 59, and back), or the talk opens with the old flags' people.
- Night people of the village need `n184=0` before the jump (`startat.py` skips the exits, so last visit's rolls stay), then the clock at 23.
- Someone gone from the map for good: `startat.py ... --run` with 5Eh (leave) on their object, as in the scenes' `hook`.
- A level-up window covers the talk after an award: the party's XP was set to 1 first.
- A landing square in a wall leaves the party where no jump works, and the view runs to a corner: `teleport.py` to floor, then jump again.
  Ylakez from 61,27.
- A fight that starts in a talk follows the party to the next map: load the save again.
- Someone's words can come after the click by a second or more: wait for the log, never for a fixed time.

No water found that wasn't already noted.
