# Celgor's own figure in the opening show, once more (2026-12-22)

**Under test.** The docs review saw the stock Defiler (orange cape) in the arena's opening show, where Celgor's
own figure (grey mantle, [2026-12-14](2026-12-14-celgor-own-figure.md)) should stand. The arena's Defiler carries a
dagger, and since people show the weapons they carry (#1137) his figure is picture 7540 (the Defiler with a
dagger), not the stock 2123 that `celgor.py` looked for, so his own picture was never put on him.

**How.** Two games side by side in DOSBox, each with its own work folder and display: the base (`88addb167`) and the
branch `claude/loot-celgor-area-order`. New game, START GAME, the show left to run; every 0.35 s the thing whose
object is 296 (Celgor) was read (DS:6694h, 32 bytes each, the picture at +18h) and the window grabbed. The boxes
were clicked every 3 s. Nothing in memory was edited and nothing was saved.

| Build | Picture of object 296, through the whole show | Seen |
|---|---|---|
| Base | 7540 in all 39 readings | the stock Defiler, orange cape |
| Branch | 3150 in 39 of 40 readings, his walk back to the pens too | Celgor, grey mantle |

The one other reading on the branch (7540) is the moment the bout ends and the game makes his thing again for the
talk: the next reading, 0.35 s later, has 3150 again.

![The base on the left, the branch on the right](img/2026-12-22-docs-finds/celgor-before-after.png)

The base's bout ran on past the watch (chance decides it), so its talk after the show was not seen. No new area was
reached, so there is nothing new about water.
