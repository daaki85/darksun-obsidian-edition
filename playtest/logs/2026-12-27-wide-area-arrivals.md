# Entering an area in the wide view, and doorways at a map's edge, 2026-12-27

Dark Sun Recompiled in the wide view at 1920x1080, a program from before the changes beside one with them, branch `claude/wide-area-arrivals` of its
repository. The finds are those of the playtest of Wake's second half. Nothing in the mod's own files changed. The program was built from the mod as it stood
before `claude/second-patch` was joined again, with the runtime of the joined branch.

## Played

| Test | Before | After |
|---|---|---|
| Wake, `ravager-roost`, `ravjump.py 0x42 85 15` (the Cloud Tops) | the new area small in the middle, of the wrong place, bright green shadows for a second, the old area five times as large on leaving | the wide map at once, brown shadows |
| Wake, `ravjump.py 0x42 120 5`, a click at the tunnel's top edge | the party walks to row 1 and stands | "Enter the tunnel?" |
| Yes there with the key 1, the pointer left at the top edge | the view runs off to 1328,24, nobody in sight | the view stays on the party, and the edge scrolls again once the pointer has been away |
| Wake, `ravjump.py 0x38 98 78` (the Upper Mines' first room), a click on the doorway at 95,74 | the inventory opens | "Do you wish to enter the tunnel?"; the menu button stands in the window's corner and still opens its menu |
| Shattered Lands, `pens-after-arena` loaded | the area small in the middle for a moment | the wide map at once |
| Shattered Lands, `startat.py 0x23 60 4`, a click at the top edge | not tried | "Do you wish to leave this area?" |

## Learned

- **Ways out nobody can see**: the games' view stops 16 map pixels in, so row 0 and column 0 are never on the screen. Five ways out lie there alone: Shattered
  Lands' 0Dh (0, 65), 23h (row 0, columns 55 to 66) and 2Ch (row 0, 37 to 39), Wake's 3Eh (row 0, 65 to 71) and 42h (row 0, 117 to 124).
- The squares that run something when stepped on are in two lists: one-square records at +05h of the lists' segment, boxes at +09h.
- **The pointer left at the window's edge scrolls** as soon as the window is told of it again, so it may take a moment, or a touch of the mouse, to show.
- After `ravjump.py` the first click on the ground is often lost: click once, wait, then test.
- `ravjump.py` works on Dark Sun Recompiled with `rav.pid` a copy of `dsun.pid`.
