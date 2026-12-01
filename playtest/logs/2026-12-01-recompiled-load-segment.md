# Dark Sun Recompiled: the game loaded low (2026-12-01)

**Under test**: darksun-recompiled branch `claude/recompiled-load-segment` (the game's PSP 0800h -> 0090h, every
entry list moved down 7700h, the mod's "ghost" site's way back past its far call's segment), built with
obsidian-edition 72ba10d9's helpers (DSCLOG 56c42fad, DSCLOG2 8ed805d4), against the branch's base (main
b6d2ff2) built the same way. The kit's `PT_TARGET=recomp`, the Loader's dice log attached.

**Free memory** (the MCB chain after the game's block; the map's view open, its 60,000 bytes taken):

| | Recompiled before | Recompiled after | DOSBox |
|---|---|---|---|
| Shattered Lands, `pens-after-arena` | 30,464 | 61,952 | 96,960 |
| Shattered Lands, `rest-no-call-user` after a rest and the inventory three times | | 60,928 | |
| Wake of the Ravager, `ravager-after-ambush` | 45,840 | 76,304 | 69,312 |

**Seen**:
- The heap of Shattered Lands on the program before the move was DOSBox's block for block (the first block
  at load + 5356h in both); the game made no overlay buffer on the program (the program answers VROOMM's
  start itself), so the dice log's "upper memory had no room for the game's overlay buffer" is a false alarm
  there. A first try that gave the helper an upper block for the buffer over the low overlays freed nothing
  (2 KB less, the block being longer than the two modules): dropped.
- With the game loaded low and no other change, loading `fountain-user` hung: a resume loop at the mod's
  "ghost" site (INT 80h, a NOP, the far call's segment; the helper comes back past the segment). Its
  segment's two bytes had decoded as a 2-byte instruction at 0810h, and as stosb plus a 4-byte one at 00A0h,
  so the way back had no label. The image builder now has the lifter step over the segment of every patch
  over a far call's first 3 bytes.
- Shattered Lands after the fix: `fountain-user` loads, the ambush fought out (`fightout.sh 120`: 10 passes,
  "Fight over: 2 rounds, 6 kills"), `rest-no-call-user` rested at the ring (205,120: four "rests 8 hours"
  lines, THE PARTY RESTS), the inventory opened and closed three times; no "no function" in dsun.log.
- The sequel: `ravager-after-ambush`, Tyr's thieves (`ravgo.py y 1224`, `ravgo.py y 1232 x 1839` with the
  program's pid as the last argument; answer 2, Space) fought with `ravfight.py tabfight 600` (rav.pid set to
  the program's pid: the tool reads that file): the party lost ("YOUR PARTY HAS BEEN DEFEATED", no Computer
  Control), the fight ran its course; no "no function".
- The kit's tools find the game by its data segment, so they read the program's memory as before.

**Water**: no new area.
