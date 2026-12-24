# A human changes class to preserver: the overlay manager's fixups (Shattered Lands)

**Under test:** ElWardoLoco's report on 2.21.7 (commit 60519b2): `dual_spells` (86DE4h) put NOPs over two words
the overlay manager fixes up (86DEAh, 86DF5h). It was found and fixed apart from the report in #1347 (2026-12-22):
the patch is now `INT 9Ch / jmp +18` with the game's bytes left behind it.

**Builds:** `obsidian-edition` at 9df2003a and 2.21.7 (60519b2), side by side, each in its own DOSBox 0.74-3 and work
folder. **Save:** `pens-fire-count4`; in memory only, Cermak a fighter 3 with STR 18, INT 18 and no kit (`kitset.py 2 9 3 0`,
`sheetscore.py 2 lv=3 str=18 int=18`). Nothing saved.

**Steps:** I, right-click on Cermak's portrait (20,104), DUAL (90,145), PRESERVER (200,105), the kit menu closed with no
kit (208,115), two spells picked (113,74; then 132,74).

| | 2.21.7 | Now |
|---|---|---|
| The 22 bytes in the file | `cd9c` and 20 `90` | `cd9ceb12 4300000583c4046a07569a4300000583c404` |
| In the loaded overlay | `cd9c90909090ffff909090909090909090ffff909090` | `cd9ceb1243008a4383c4046a07569a43008a4383c404` |
| DS:6EA0h | FFFFh | FFFFh |
| The change of class | two spells, preserver 1 / fighter 3 | the same |

- The word at DS:6EA0h is 0 in the EXE and **FFFFh in this save and in `fountain-user`**, so 2.21.7 had `FF FF`, no valid
  instruction, where the report expected `add [bx+si],al`. The game went on all the same. Why was not traced.
- **The files:** a fixup reader written apart from `overlay_fixed` finds 8,232 words in Shattered Lands. In 2.21.7
  `dual_spells` alone of 565 patches changes any, and none of Wake of the Ravager's 934; now none of 579 and 960.
- **Dark Sun Recompiled** applies the same fixups as it builds, from the EXE's own table (read from
  `tools/build_image.py` and worked out, not played): 0000h with the 2.21.7 patch, so `add [bx+si],al`; right with today's.
