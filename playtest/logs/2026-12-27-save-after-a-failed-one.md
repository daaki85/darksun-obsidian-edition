# A save made after one that failed

2026-12-27, both games, in DOSBox and on Dark Sun Recompiled. ElWardoLoco (Preserver Engine) reported it in Wake of the
Ravager, played, and in Shattered Lands, read only, and sent the patches.

**The fault.** A save opens the working file, `DARKRUN.GFF`, unless someone has it open, and closes it only if it opened it (the
mark is DS:13DAh; Wake DS:167Ah). When it failed, it skipped the close. Every save after that took the file for someone else's. The file's list of pieces is
written at the close alone, so a save with a longer piece, such as more things on the ground, had its list written over.

**The patch**, `save_always_closed` (Shattered Lands 0x691BD, Wake 0x70C8D): the file is closed whatever came before, then both answers are looked at.

## In DOSBox

Saves `pens-after-arena` and `ravager-after-ambush`. The first failure was forced in the running game, as when there is no memory for the save's pieces.

| Step | Shattered Lands, before | after | Wake, before | after |
|---|---|---|---|---|
| A save that fails | mark stays 1 | mark 0 | mark stays 1 | mark 0 |
| Four things dropped, saved | says saved; 87,920 bytes, unreadable | 89,032 bytes, good, F2 loads it | says saved; 58,023 bytes, unreadable | 58,823 bytes, good, loads |

**A disk that is really full** (Shattered Lands only; the game's folder on a small tmpfs, filled with `dd`, two things dropped, F1 and SAVE; then the room given back):

- Before: the save fails, and the next one says it worked and puts an unreadable file over the good save.
- After: the save fails, and `SAVE01.SAV` stays good. F2 loads it, and saves after that are good. Saving again **without** loading first ends the game:
  "gpldata Gff file not found". The working file was cut short by the full disk and can't be opened again. The older save stays good.
- Tried and left: closing only after a save that worked, so the list stays in memory. The next save was then whole, but two of its pieces lay on the same bytes. That is worse than the game
  ending, as nothing shows it.

## On Dark Sun Recompiled

Both games, the mod's build with this patch, and the program's check of each save (its branch `claude/save-reads-back`). `DARKRUN.GFF` is in memory there, so a full disk never cuts it short.
Failures were made with gdb: the writer's answer set to 0, and, for the game without the patch, the close skipped.

| Step | Shattered Lands | Wake |
|---|---|---|
| With the patch: failed save, things dropped, saved | good, 89,016 bytes | good, 58,879 bytes |
| Without it: the same | "SAVE01.SAV came out damaged", the older save kept | the same box, the older save kept |
| Then saved once more | good, 89,024 bytes | good, 58,831 bytes |

Not tried: Save anyway in play (the unit test does it), the games without the mod on Recompiled, a full disk in Wake.
