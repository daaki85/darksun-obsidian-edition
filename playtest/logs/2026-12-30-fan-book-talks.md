# 2026-12-30: seven more talks, from the two fan books

Under test: branch `claude/fan-book-talks`, on top of 3.0.5. SL in DOSBox, save `pens-after-arena` with `gameflags.py 138=1 264=0`. Memory
edits only, nothing saved. The scenes are in [the scenes file](files/2026-12-30-fan-book-talks-scenes.json), played with
[the side talks' tool](files/2026-12-25-side-talks-play.py), which checks each line and menu against the layout.

| Who, where | What was asked | Seen |
|---|---|---|
| The shaman, the village | where the first ssurrans came from, and where we came from | both lines |
| Dirssa, the village, the tribe gathered | the same question | his answer, the hunters stepping back, his shout; he and two guards change, and the fight begins |
| The hatchling, the village | where its father is, and if it was scared | both lines |
| Hadra, the Far Sands | if silt runners attack everybody, and why the house likes it | both lines |
| The old pilot, the merchants' pier | what's past the isles, and if the man came back; asked too after the giants, before the flower is wanted | both lines |
| Xicotencatl, Draj's market at 22:00 | where the gate guards are, and what happened to the soldier | both lines |
| The potter, Draj's market, the basin done | what he will do about it | the line |
| Cuetzal, the villa's office, the tally known | if he is a good liar | the line |

Every line and every menu came up as the layout has it, and no menu passed six replies. Dirssa's fight was not fought to its end: it is the one
the hunting songs start.

![The shaman's story, and Dirssa's scene to the fight](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/f8635a30b1fb03cdfe6bcbcf7616171d35a9e1ab/pr-fan-book-talks/dirssa.png)
![The other lines](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/f8635a30b1fb03cdfe6bcbcf7616171d35a9e1ab/pr-fan-book-talks/lines.png)

## Learned

- **An unmasking waits for the walk arrow.** The talk was opened with the look pointer, so nobody changed shape until `pointer.py walk 60 150`.
- **The tool's clicks at the end of a talk are too fast for a message and a say in a row**: the last one opened Dirssa's card, and the tool called
  the narration BAD though the log has it. Click such a scene through by hand, one box at a time.
- No water was found that the notes lack.
