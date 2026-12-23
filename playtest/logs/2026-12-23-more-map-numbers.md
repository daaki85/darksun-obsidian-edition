# More map numbers: 46 to 98 in Shattered Lands, 70 to 98 in Wake of the Ravager

**Under test**: how far each game's map numbers go, for saves above all. A throwaway build of `obsidian-edition`
(95343213), nothing of it shipped: `areas.SLOTS` and `areas.FREE` up to 98, the helpers' lists of region files up to 98
(`dsclog.asm`'s `%rep 45`, `dsclog2.asm`'s `%rep 20`), and an `RDAT` chunk (a map's song and colour cycles) copied from
the source area for a new number. Draj's staged market, villa and pyramid stood in as 46, 72 and 98.

## What the programs allow (read in the code, not played past 98)

- **One bound was found in each game: 99.** The routine that loads an area's people and things compares its number with
  63h (Shattered Lands 24C80h, the sequel 8925Dh) and skips the load above it. 99 is Shattered Lands' common script
  (`MAS` 99), 255 is Limbo.
- A save keeps an area's things as `SAVE` chunks area × 60 + 1 to + 16 and its ground as type `RG` and two hex digits.
  Both hold any number up to 255.
- Stock files use none of the numbers: Shattered Lands' scripts never move the party to 46 to 98. The sequel's
  random-monster rows stop at 69, and its RESOURCE.GFF has overhead pictures under area 74's numbers (21950 to 21952).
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
and 17, are free by the scripts. Whether the program itself writes any of them was not traced, and no layout can use one yet.
