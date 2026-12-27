# The walk that waited (2026-12-27)

The user: "The game runs a bit slow", with a recording of Dark Sun Recompiled 0.3.0 and Obsidian Edition 3.0.0 in the arena.

**What was slow.** The recording's picture changed about seven times a second while the party walked, in bursts. The drawing kept up (5 ms
a redraw), and the clock lost no tick. Each square of a walk showed its four drawings in 50 ms and then stood 125 ms: the 12 ticks of
`idle.SETTLE`, the moment on a walk's last stride before the stance. The next square's walk was ordered 1 ms after it and waited that out.
A walk or a blow ordered while a figure breathed waited out that step of the breath too, up to a second.

**The mend.** `playtest/idle/start.asm`: a figure at rest on a step of ours starts at once
([how](../../obsidian-edition/DEVELOPMENT-GRAPHICS.md#figures-that-move-while-they-stand)).

**Measured** on the recompiled program without a window, the same clicks each time (`pens-after-arena`, `ravager-after-ambush`),
from the figures' places at each picture:

| | Shattered Lands: dots a second | longest wait before a first step | Wake of the Ravager: dots a second | longest wait |
|---|---|---|---|---|
| 3.0.0 | 91 | 1,027 ms | 99 | 1,032 ms |
| mended | 281 | 28 ms | 226 | 45 ms |
| no movements at rest at all (as before 3.0.0) | 255 | 28 ms | 247 | 28 ms |

A standing frame shows between two squares as often as it does without the movements (32 of 2,077 pictures, 4 of 814).

## Learned

- Computer Control without a tool: E (the Effects screen), the lower of the two small boxes left of each portrait, Escape. On the wide picture
  they are at (396,306), (654,306), (396,606) and (654,606) (`wideclick=` in the program's `--input`).
- `idle.SETTLE` or any other wait of a script counts from when the script is started, not from when the step was shown.
