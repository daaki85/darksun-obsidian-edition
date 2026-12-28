# 27 December 2026 · Vanishing figures, the night's colors, Tab, and the blink under a window

**Under test**: branch `claude/window-pictures` (931c2ab3a and the three commits after it) in Recompiled at 1920x1080, beside the same without
the mends; the blink in DOSBox. The finds: spells.md 2, grey-isles.md 7 and 8, draj.md 3, creation.md F1 and F2. Nothing saved after a memory edit.

| Where | What was done | Without the mend | With it |
|---|---|---|---|
| Shattered Lands, `fountain-user`, the fight | `storefill.py 0`, a foe killed, turns ended | in round 2 every figure gone, then the fountain, the bones and the table; shadows stay. A screen opened and closed brings them back for a turn | 2 rounds, all drawn |
| The same fight, the next limit: the picture table's 300 slots | `storefill.py --table 0`, `hp.py 60`, `autoplay.py` to the party's defeat in round 9 | not tried | all drawn, the table at 300 throughout; the store went from 762,032 to 809,100 of its 1,789,952 bytes |
| Wake of the Ravager, the save of wake-first-half's `feyr-in-fire`, a fight | `storefill.py rav 0`, turns fought, foes at 1 hit point | all drawn: the picture table fell from 147 slots to 31, and later from 32 to 29, by itself | (no mend needed) |
| Shattered Lands, areas 10h (40, 40) and 19h (47, 66) at midnight | `startat.py`, `gameclock.py 0` | orange sand, bright green trees | both as blue as the rest |
| Wake, area 1 (100, 50) at midnight | `startat.py --rav`, `ravclock.py 0` | yellow-green undergrowth | gray at first, the trees dark blue-green: it read as dead ground. Played again with `LEAF_RED`, at (106, 35): grass, bushes and trees all dark blue-green, grass lighter than the undergrowth |
| Wake, the Jann oasis (3Bh, 88, 47) at midnight | the same | gray bushes | dark blue-green, as the palms |
| Shattered Lands, the crop field (26h, 45, 64) at midnight | `startat.py`, `gameclock.py 0` | gray-green plants, yellow stubble, brown banks | blue-green plants, the rest gray-blue |
| Shattered Lands, `fountain-user`, 9 Tabs | after the sixth foe | a guard far off, the zombie in the locked room | the six in the fight, then the first again |
| Wake, `feyr-in-fire`, 6 Tabs | one foe in the fight, an umber hulk and a great feyr elsewhere | not tried | the one, six times |
| Shattered Lands in DOSBox, `pens-after-arena`, Cilla picks Legcrusher | a window opened by each try | black in 1 window of 4 | 0 of 6 (the helper's lines, handed to the thread that has the helpers) |

F1 (foes left of the opened log can't be clicked) wasn't seen again: in Shattered Lands the game's pointer was where it should be at every spot tried
with the log opened (x 500 to 925, y 540 to 890), and in Wake a click on a foe there attacked it (1 of 1).

## The mine car and the Ringing Mountains' map (18:40 UTC, on claude/second-patch 8bd4fbf55)

| Where, Wake of the Ravager | What was done | Without the mend | With it |
|---|---|---|---|
| Lower Mines (39h), the playtest's save in Rattlenook | whistle, the car, Black Furrow | a flat orange map for a second, 2 of 2 | the new cave fades straight in, 2 of 2 |
| Ringing Mountains (3Eh), first arrival (22, 20) | M | the temple's map | the mountains, the party's blue dot in its place |
| The same area, second arrival, the temple's hall | M | bare stone | the temple, the dot in the hall |
| Shattered Lands, a move inside one area (10h, `startat.py --run 5e...`) | filmed | no fade there, so no flash | (the same code, no change) |

The orange: the game fades to black and in again inside one area, the helper read the black palette, and the night table made from it sent every
colour to the first one it may use (32, orange). The map: MAS 62 asks for view 1 (844) and 2 (876) where the pictures are 0 and 1; read in the
original's own GPLDATA.GFF, the unmodded game itself not played.

## Learned

- **The figure of one flat color is the game's own blink** of whoever is under the eye or the purse (DSUN.EXE 1E126h, Wake's 21062h; state DS:0BCDh in
  Shattered Lands): black for a foe, gray for a bystander. It stands still while a window is up. Called with FFFFh it draws the lit one plain.
- **Who is in a fight**: the tie-break roll beside the initiative (`GameData.initiative`) is -1 for everybody the round's order hasn't, and stays for the round
  for those who have acted.
- **A program "without the mend" needs its own mod folder and its own build/ folders** beside it (image.bin is compared at the start).
- **A night table tried without a new start** (Wake): put the other nighttint.py in the test's mod folder and start `ravdice.py` again; the game and its view stay as they
  are. Without `ravdice.py` running the map has no night at all.
- El's temple (37h) and the cosmos (44h) are green inside, but count as under a roof: no blue night there.
- `fightout.sh` stands still on "NO PATH FROM HERE": end that turn by a click on the member and E.
- **A ride by mine car**: right-click to the eye, click the big whistle on the wall, the green button; back to the walking pointer, a click on the
  floor right of the car.
- **The party on an area map is one blue dot** (one of the map's own dots in size): look closely before saying there is none.
- Region 3Eh: flag 478 clear is the first arrival (the mountains, columns 0 to 45), set is any later one (put in the temple's hall).
- **A full picture table is no end of the pictures**: `PIC_REUSE` gives a new one the slot of one out of memory that nothing on the map names. Its search for a gap still
  stops at the store's old size (`CACHE_STORE` B5000h in dsclog.asm), so above it the store only grows, by some 5 KB a round in that fight: raise it with the next helper change.
- **A lost Xvfb**: `start.sh` starts one of 1024x768, too small for a 1920x1080 window. Start the big one by hand first.
