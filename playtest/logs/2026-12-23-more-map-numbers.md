# More map numbers: 46 to 98 in Shattered Lands, 70 to 98 in Wake of the Ravager

**Under test**: how far each game's map numbers go, for saves above all. A throwaway build of `obsidian-edition`
(95343213), nothing of it shipped: `areas.SLOTS` and `areas.FREE` up to 98, the helpers' lists of region files up to 98
(`dsclog.asm`'s `%rep 45`, `dsclog2.asm`'s `%rep 20`), and an `RDAT` chunk (a map's song and colour cycles) copied from
the source area for a new number. Draj's staged market, villa and pyramid stood in as 46, 72 and 98.

## What the programs allow (read in the code, not played past 98)

- **One bound was found in each game: 99.** The routine that loads an area's people and things compares its number with
  63h (Shattered Lands 24C80h, the sequel 8925Dh) and skips the load above it. 99 is Shattered Lands' common script
  (`MAS` 99), 255 is Limbo.
- A save keeps an area's things as `SAVE` chunks area × 60 + 1 to + 16 (the sequel's area × 61 + 1 to + 18) and its ground
  as type `RG` and two hex digits. Both hold any number up to 255.
- Stock files use none of the numbers: Shattered Lands' scripts never move the party to 46 to 98. The sequel's
  random-monster rows stop at 69. Its overhead pictures are `BMP` 20100 + 25 × area + the view, and that runs into other
  pictures at 74 (21950 to 21952) and from 92 on (22400, the mod's icons). So 70 to 73 and 75 to 91 are the clean ones there.
- **What stops at 45 and 69 is ours**: the Loader's two tables and the helpers' lists. A file missing from a helper's list is
  looked for in the game's folder, isn't there, and the game ends with return code 1.
- The longer lists add 640 bytes to DSCLOG (UMB_NEED 7,300 to 7,340 paragraphs) and 864 to DSCLOG2 (6,506 to 6,560). They
  are in the tails, so neither 64 KB segment grows.

## Shattered Lands in DOSBox

`loadsave.sh sewers-entry`, then only doors: a hook on the sewers' own way out (GPL 120 before 3593) and box triggers in the
test layouts. No memory was edited, so the saves are the game's own.

| Step | Seen |
|---|---|
| Sewers (40) to 46, 72, 98, back to 46, back to 40 | each map whole, the party where the door puts it |
| A quick save on each | done, 0.55 to 1.15 seconds; the file grew by 31 to 38 KB a map the first time it was left or saved |
| A new start, the save on 98 loaded | the pyramid, its overhead map on M |

![Maps 72, 98 and 46 in Shattered Lands](img/2026-12-23-maps-72-98-46.png)

**All 98 at once.** A save filled by script with the villa's chunks under every unvisited number (2,035 chunks, 3.5 MB)
loaded, went from 98 to 46 to 72 and saved each time, every other area's chunks unchanged. A save took 6.6 seconds, where one
with six areas took 0.7. The file's index is 25,280 bytes, and the largest free piece of memory fell from 85,696 to 60,096
bytes with it.

## Wake of the Ravager in DOSBox

The mosaic museum (60) copied to 70 and 98. Both opened (`startat.py --rav`). From `ravager-roost` with no memory edit, by
the south gate of Tyr (a hook on GPL 137 before 3076) to 70: saved in 0.7 seconds, loaded after a new start, saved again,
left by its door. A save on 98 was made in Dark Sun Recompiled only. M shows an empty stone map: the Loader draws a new area's overhead map in
Shattered Lands only.

## Dark Sun Recompiled

Built from f516c7b with both changed helpers; its builder carried the entry lists of older helpers onto them by itself.

- **Shattered Lands**: DOSBox's save on 98 loaded, the overhead map on M, the doors to 46 and 72 and a quick save on each.
- **Wake of the Ravager**: DOSBox's save on 70 loaded and saved again; its doors to 60 and to 98 worked, and
  a save was made on 98.

No "no function" line in the program's log in these short runs. A release would still want each new helper's own lists.

## Maps switched off, and two maps on one number

With the saves above and the layouts changed under them:

- **Taken away, party elsewhere**: a save in the sewers that had been on 46, 72 and 98 loaded and saved as before.
- **Taken away, party on it**: the save on 46 ended the game at the load, return code 1.
- **Another map under a visited number**: the pyramid put on 46 opened with its own ground and walls and the *market's* barrels,
  chest and wagon on them, none of its own people or things. The save's chunks belong to the number.

![The pyramid's ground with the market's things](img/2026-12-23-two-maps-one-number.png)

## Room for story facts

Shattered Lands' maps have 47 saved numbers of 16 yes/no facts; `python -m dsloader.areaset` counts 9 left after the Isles
and Draj. In the scripts of the Loader's copy only flags 25 and 544 are never read or written. The scripts' long numbers
(`SAVE` 31, 20 of 32 bits) are used from 1 to 6 there, and in the sequel 1 to 15, 18 and 19. So 7 to 19, and the sequel's 16
and 17, are free by the scripts: 13 numbers, 416 facts, and in the sequel 64. No layout can use one yet.

**The programs leave them alone** (read in the code). The 80 bytes are at the far pointer 2C0h:343h (the sequel's 2E8h:343h).
Each program has ten references to it: the script interpreter's read, address and write (Shattered Lands 0C0E4h, 0C0C3h and
0BD58h, 0C277h), the block made, freed and cleared for a new game (52FA1h, 53069h, 1A76Eh and 534D6h, 50h zeros), and the save
table (690CFh, `SAVE` 31). The sequel's ten are the same kinds (0E49Eh to 0E986h, 1CD4Bh, 57666h to 57B59h, 70B9Fh, `SAVE` 32). In the
40 saves of `playtest/saves/`, 30 of them Shattered Lands', only numbers the stock scripts use are not 0. So an old save has every new fact at no.

**Their bits work in scripts.** The interpreter's sums are 32 bits wide throughout (Shattered Lands 0D34Ah to 0D411h; its `^`
is "and not"), and a script can hold a 32-bit number (8Bh). Tried in the running games by `startat.py --run`, nothing
saved: 80010001h put in a free number, 40000000h added with `|`, 1 taken off with `&`, then bit 31 and bit 0 asked for into
two others. Memory held C0010000h, 1 and 0 in Shattered Lands (numbers 7 to 9), and C0010000h and 1 in the sequel (16 and 17).

**What the builder would need**: a third kind of saved place beside a word and a word's bit (`areastory.location`,
`available` and `flag_mask`), tests with `!= 0` in place of `> 0` (bit 31 makes the number negative), a reader of the pointer above for the
Journal's quests, and the same in `gameflags.py`. The helpers need no change, so Recompiled needs none.
