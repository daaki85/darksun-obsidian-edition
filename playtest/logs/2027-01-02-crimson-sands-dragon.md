# The green Dragon of Crimson Sands on a map of either game (2027-01-02)

Branch `claude/ward-green-dragon`. Test maps of one Dragon each, not in the mod: Shattered Lands area 1 by (62, 57), Wake of the
Ravager area 53 by (78, 83). Crimson Sands' last version and version 1.0, each in turn. Saves `selling-junk-celgor` and
`ravager-roost`. Not saved.

| Where | Seen |
| --- | --- |
| Area editor, both games, no Crimson Sands | **Unused SSI art** has **Add Crimson Sands** and no Dragon |
| The button, with a folder of something else | "There is no Dragon in that folder." and the picker as before |
| The button, with either version | The Dragon is in the picker, goes on the map and opens for editing |
| The same map opened later without the folder | It opens, the Dragon's box is drawn, and selecting it works |
| Shattered Lands, DOSBox and Recompiled at 1920x1080 | It stands, walks all four ways, strikes all four ways and takes its turn in a fight. Its shadow is under it |
| Wake of the Ravager, Recompiled at 1920x1080 | The same |
| Both games without Crimson Sands | They start and play. A braxat named Dragon stands in the same place |

- **On a display wider than the program's small window** `loadsave.sh`'s clicks missed the title's buttons (`PT_TARGET=recomp`, Xvfb at
  1940x1200). At a 1920x1080 picture (window 1930x1113 with its frame) LOAD SAVED GAME is at (960, 588) and the first save's LOAD at (1424, 276).
- **`walkfilm.py` filmed every walk and blow in one run** and is enough to see whether a new figure's feet slide or a frame jumps.
- No water seen that ROUTE.md doesn't have.

Not played: a whole fight to the Dragon's death. Neither game draws a fallen creature's picture by itself.
