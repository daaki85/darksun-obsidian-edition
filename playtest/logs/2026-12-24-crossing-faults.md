# 24 December 2026 · Three faults of the crossing into Wake

Under test: `claude/crossing-faults`, Codex's #1548, #1549 and #1551. The scratch map 60 of Shattered Lands changes the stock Long Sword
("edit": Night of Raam, +2, a spell's picture); a scratch man in Tyr (area 53) asks for `brought 60/blade`.

## DOSBox 0.74

- **#1549**: a game begun with a roster of an older crossing (no story), saved; the party taken across again with its story, so the
  character in the roster is another; the save loaded: no line of the story and none of the money, and the save's words stay clear.
- **#1548**: the sword crosses as object 24640 (the slot's own, 4640, plus 20000), "Obsidian +2 Night of Raam", 1D8+2. The man knows it ("That sword in
  your pack was my father's."), "Take it." and it is gone from Lex's pack.
- #1551 (more than 85 rows of long names) by the tests on the real game files, not played.

## In Dark Sun Recompiled

Its main branch at ccc7c46, built with this branch's mod: the same save, the same talk, the sword gone from the pack. Its page shows Night of Raam, 75, Obsidian,
+2, 1D8+2 / 1D12+2.

## For the next play

- **"Take" takes one of a stack.** An item's word at +02h is how many there are (its charges are the byte at +0Eh). The game's
  5Ch to no one (9999) takes one off that word while it is over 1, and deletes the item only at 1 or 0; both games (Wake's routine
  as read in memory, 5DBC:0F27h; SL's 6B1FFh in the file). A test sword made with 11 there by mistake stayed in the pack at 10.
- **Pointers in Wake, by right-clicks from the walk arrow**: one the sword (a click on a man then starts a fight), two the eye, three the walk
  arrow again. In the inventory and back the pointer keeps its place in that round: look at it before counting.
- **A Look box's talk button moves with the man**: the box opens beside him, so take a picture before the second click.
- **The title menu at 320x200**: START GAME (156,75), CREATE (156,92), LOAD (156,110). A box's buttons want x about 110 to 125.
- **A roster rewritten with `ravtransfer._gff_file` alone** showed "NO CHARACTERS AVAILABLE"; `icons.with_chunks` on the real one works.
- **"The mod doesn't match"** in Recompiled: the build was lifted from another helper. `tools/build_mod.sh <mod> ravager` (some
  8 minutes on 4 cores) puts it right.
- **A picture pointer left at the window's edge scrolls the wide map**, and the next click by window pixel misses.
- Water: no new area.
