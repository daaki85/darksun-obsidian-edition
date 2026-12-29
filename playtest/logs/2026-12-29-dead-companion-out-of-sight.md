# A dead companion takes no clicks and doesn't stand up again (2026-12-29)

Both games in DOSBox, with the Loader's dice log, branch `claude/dead-companion-clicks`. Not yet played on Dark Sun Recompiled, which needs a new lift.

## Shattered Lands

A save after the night fight in Citlali's store (Draj): Swat, a half-giant, dead in the doorway, Citlali behind him.

- **The case made sure of**: right after a load his picture isn't in memory, and the search passes by a thing without one, so the click would have been
  right without the mend. His mark was taken off until he was drawn, then put back: his box, 49 by 46, over hers, his picture loaded.
- **The click** at (180, 22), the eye: "Look: Citlali".
- **A change of area** (`startat.py 10 29 35`): his entry has the mark (1Fh), and three figures stand there, not four.
- **His things**: the inventory lists him as Dead, and his mace came off his hand.
- **Raise Dead** from the USE screen, on his portrait: 1 hit point, CON 18 to 17, the mark gone (0Fh). He is drawn and walks with the others.

## Wake of the Ravager

`ravager-after-ambush`, Gerakis made dead with `ravmem.py hp=3:0 status=3:7`.

- **The pointer** at (172, 109), the eye, over Gerakis and Ar'Anda: without the mark the thing under it (DS:0DADh) is 3, him; with it 0, her. At (160, 104),
  where he stands alone: 3, then nothing. The three other places tried read the same both ways.
- **A change of area** (`startat.py --rav 0x3C 39 24`): without the Loader he stands among the busts. With it attached he is gone, and after
  the next change too.
- **His things**: his sword came off his hand in the inventory.
- **Raise Dead** by Terrannus, made a 14th-level druid for it: raised, the mark gone, and he walks with the others.

## Learned

- A thing the game marks as not drawn loses its picture from memory after a while or a load, so the fault came and went.
- `ravclick.py X Y none`, then DS:0DADh, tells whom a click would find in the sequel; it reads nothing with the walk arrow.
