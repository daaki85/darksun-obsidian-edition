# Lines whose speaker knew too much (PR 1643)

Under test: branch `claude/gardener-opening`. SL in DOSBox, save `pens-after-arena` with `gameflags.py 138=1 264=0`. Played with
[2026-12-25-side-talks-play.py](files/2026-12-25-side-talks-play.py), each line and menu checked against the layout. Memory edits only,
nothing saved.

| Who | State | Seen |
|---|---|---|
| The old gardener | the Watcher promised | "Get off my flower bed", the ghost with his face, "You're a ghost, too?", the lamp, the word for his brother |
| The same | nobody met; the flower already cut | the same opening without the lamp; his later greeting with the ghost's reply |
| Cuetzal in the tavern | his father dead | "My father's dead! I know he was a thief." |
| Cuetzal in the office | his father dead, with and without the talk about the tally | "Did you do it?" and "You can't be in here." |
| Xicotencatl, by night | the sickness known | "Don't stand under that wall." and who he is |
| The villa's door guard | first visit | "You're the ones from the sewers!" and who waits |
| The temple hall's priest by day, its watch by night | the sickness known | the reply "We've brought the meat." and both answers |

![The gardener, Cuetzal, Xicotencatl and the door guard](https://raw.githubusercontent.com/daaki85/darksun-obsidian-edition/e3cb7a6cf3abd472c2d83e2fad08385d1f6bc86c/pr-1643/lines.png)

Not played, only read and tested: the message boxes (the tunnel's end, the Far Sands' stones, the ruins' obelisk, the fight at the bowl,
the drain by night) and the two Journal notes.

## Learned

- Xicotencatl is at the temple's wall only by night (18 to 6), the hall's priests only by day and its watch only by night: set `hour` in
  the scene, or the tool looks for someone who isn't there.
- Stopping the tool in the middle of a talk leaves the talk open, and the next jump doesn't arrive: load the save again.

No water found that wasn't already noted.
