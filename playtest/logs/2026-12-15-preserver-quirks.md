# The Preserver Engine's open quirks, checked in play (2026-12-15)

The Preserver Engine (a from-scratch rebuild of the game's engine) keeps a switch for each quirk of the
original it reproduces. Of its 23, nine were not in our list: rows 2, 3, 8, 14, 16, 17, 18, 19 and 20 of the
comparison (row 9, the dwarf and halfling saves, is its own pull request). Each was found in DSUN.EXE from the
engine's own reading, then played in DOSBox (`fountain-user`, `skull-temple-attack`, `pens-after-arena`, the
creation screen from the title, in the mod and in the unmodded game, and Wake of the Ravager's creation screen).

`musicwatch.py` (new) prints the music's state each time it changes.

## Row 17: the music 15 quieter after each fight (SHOWS; fixed)

A fight's start (DSUN.EXE 571B1h) gives the music driver (35D1:0Ah, which keeps a volume within 0-100) its
own volume + 15, the fight's end (57298h) its volume - 15. The game starts the music at 100, so the +15 is cut
and every fight leaves it at 85, until a load (74892h gives the driver DS:232Eh, the game menu's MUSIC
volume) or the music switched off and on.

Before the fix (the driver's volume at load + 3931h:2AEh; the menu's at DS:232Eh, 100 throughout):

| Fight | Region | Before | After |
|---|---|---|---|
| Pehtucl's ambush (`fountain-user`) | pens (29h) | 100 | 85 |
| Dinos, attacked | pens | 100 | 85 |
| The Skull Temple (`skull-temple-attack`) | 28h | 100 | 85 |
| Legcrusher, attacked (`pens-after-arena`) | pens | 100 | 85 |

A load (F9, the autosave) put it back to 100.

The fix (`gamepatch` `fight_music_volume`, 5729Dh): the end's "mov al,es:[2AEh] / mov ah,0 / add ax,-15" is
"mov al,[232Eh] / mov ah,0" and nops; the "mov ax,348h" before it (a segment word fixed up when the overlay
loads) stays put. With it, the ambush again:

```
   0.00 volume 100 (menu 100) switch 1 latch 1 branch 0 fight 0 device 1
   2.62 volume 100 (menu 100) switch 1 latch 3 branch 3 fight 0 device 1
   2.63 volume 100 (menu 100) switch 1 latch 3 branch 3 fight 1 device 1
 109.42 volume 100 (menu 100) switch 1 latch 1 branch 1 fight 1 device 1
 109.55 volume 100 (menu 100) switch 1 latch 1 branch 1 fight 0 device 1
```

With the menu below 86 nothing changes from the game's own (the end gives back what the start raised from):
`tests/test_preserver_quirks.py` runs both blocks. Wake of the Ravager: its music is the CD's, and its
program has neither block (searched for "add ax,0Fh"/"add ax,-15" before a call, and the latch's code).

## Row 16: the walking music's latch (not seen)

DS:0D9Ah is the branch the scripts last asked for (REQUEST 16, 62FD9h, asks only when it differs); the
fight's end (63004h) asks for branch 1 only when the latch isn't 1. The fight's own level (62F2Ah) is asked of
the driver without the latch. In the four fights above the latch went to the fight's branch (3, from the
fight's script) and the end asked for branch 1 each time (the branch the driver was asked for, load +
3931h:2C8h, back at 1); in the Skull Temple no branch was asked for at all. A fight whose music only 62F2Ah
asks for, with the latch at 1, would keep its music after the fight; none was met. Left as it is.

## Row 18: the volume at a new game or a load (not a bug here)

A load gives the driver the menu's volume (74892h): seen, 85 back to 100. With row 17 fixed nothing else
lowers it.

## Rows 2 and 3: the creation screen's Esc and ADD (not seen, both games)

- Shattered Lands, the mod: CREATE CHARACTERS, NEW on slot 1, Escape: the slot is empty (its menu NEW / ADD /
  CANCEL). ADD on slot 2 with the roster emptied (DELETE on each): nothing happens, the slot stays empty.
- The unmodded game (`start_stock.sh`): the same, both. START GAME then began with the party of the folder's
  DARKSAVE.GFF, not the character left by Escape.
- Wake of the Ravager (`ravcreation.sh 0`, Escape, then ADD with its roster emptied): the same.

Pictures: project files `preserver-engine/quirks/`.

## Row 8: a script's join or leave party (unused)

Script commands 45h and 46h: no script uses either, in Shattered Lands' 250 or Wake of the Ravager's 350
(every script decoded, `dsloader.gpl`).

## Row 19: cutscenes need a music device (not met by players here)

The cutscene request (REQUEST 6, 809F7h) tests DS:1162h, which is 1 when a music device is installed, not the
music switch (DS:11AAh: the game menu's note, seen going 1 to 0 with 1162h staying 1). GOG's and Steam's copies
come with a device set; only a copy set to no music at all meets it.

## Row 14: the things in an area (not reached)

A fixed number of things per area, lower-priority ones dropped once full: the game's design limit. The pens
hold well under it; not reached in play.

## Row 20: the final battle's pause (read, not played)

Script 62's stage gate (10E3h): the next stage comes when the game's clock has moved one step of 20 (about 13 s
with the walk pointer up, the clock standing still in other modes, as everywhere in the game). No save near the
final battle; left as the game has it, as before (DEVELOPMENT-CONTENT.md).
