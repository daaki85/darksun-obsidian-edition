# Area capacity in DOSBox 0.74-3

Round 7, private scratch installations and copies of pens-after-arena and
ravager-after-ambush. No live memory writes for these tests. No water,
jugs or waterskins at the test entrances. The two templates were
[desert and tyr](../areas/). I removed the source ETAB rows by index,
then appended placements in y order. For access I replaced rectangle
109 of SAVE 37 or 99 of SAVE 38 on the scratch save with the generated
outside GPLI entry (1142 in script 80 or 1316 in script 39 in these
runs). From the pens I went Right onto the test rectangle at x=105.
In Tyr I went Left twice and Up four times, then Space.

## Live records

I used object 9004 in SL (signed -9004, flags 9) and 9262 in Wake
(flags zero). Place row i at x = 850 + 10 × (i mod 25), y = 880 + 6 ×
floor(i / 25). In Wake use origins 1100 and 1290. I read each eight-byte
row at the far pointer in DS:6690 or DS:67B7 and counted distinct
nonparty live indices in the last word. Party indices 0–3 were present
in every case. All draw coordinates were distinct.

| Game | ETAB | Draw count | Live nonparty | Ordinary free head |
|---|---:|---:|---:|---:|
| SL | 271 | 275 | 271 | 48 |
| SL | 273 | 277 | 272 | 9999 |
| Wake | 270 | 274 | 270 | 48 |
| Wake | 272 | 276 | 271 | 9999 |

For the two overflow runs only, I appended two rows directly to the
prepared region in an isolated test copy before the first visit. The
free heads at DS:4D74 and DS:56F1 showed empty. One placement lacked
a live index in each game. Both kept running. In another SL run with
43 private peaceful copies of creature 105, I saw 47 draw entries and
ordinary live indices above 47 for creatures.

## Draw list and pictures

With origins 32,32 and a spacing of 24 on 80 columns I placed 1,245
SL rows and 1,495 Wake rows (Wake flag 32 for this run). The counts at
DS:1F72 and DS:264E were 1,249 and 1,499. Every position was unique.
The last words were exactly 1,245 copies of -9004 or 1,495 of -9262
plus the four party indices. The distant art had yet to resolve.
I measured 31 picture slots and store end 53,071 in SL, 5 and 34,378
in Wake. Those include BMP 6 (425 bytes) or 357 (634 bytes).
SL included 25 WALL banks totalling 9,917 bytes. The dense SL run
instead had 34 slots and 81,506 bytes, including four stale outfits.
Wake had 5 and 34,378 again. I read the script arena size in both
games as 11,776. The following separate runs used scratch copies of the built files.

## Stressing registration and art

I used all tile numbers from 1 through 255 in the ground map, duplicating
TILE 1 where a chunk was missing. Both games entered the area. I appended
199 new rectangles to the one doorway in each master. Counting script
numbers at +2 in the 200 live records gave 184 for script 80 and 167 for
script 39 respectively. The other records matched the registrations in
MAS 99. Wake's free head at load+3C13:032D was FFFFh. I then tried exactly
184 or 167 rectangles with each master padded after its end with
31h to 11,774 bytes. All requested rectangles registered in each game.

I gave every placement a distinct copy of its picture, with zero padding
after the frames. SL with 271 banks of 2,650 bytes reached 300 slots.
The last end offset was 761,759. That is beyond the allocation, so a
cache end reading alone cannot prove a successful write. In Wake, 270
banks of 4,440 bytes left 270 resolved records but only the four party
pictures in the cache at first. The sampled scenery slots read FFFFh
with both ordinary and shared flags. On the shared run I pressed Up
twice and read the same table again. There were now 274 slots. Picture
14000 had slot 4 and the store end reached 1,230,801. I matched the
handle ID to its directory record in each game. The live sizes were
741,376 bytes at DS:47FE in SL and 1,192,800 at DS:3EF0 in Wake
(handle zero in both runs). I did not verify eviction and reload of
each bank, script overflow or a wrapped tile in DOSBox.

## Editor evidence

I opened each layout in the Tk editor, added two rows and called Save.
It refused each over-limit file with the same count shown in Check area.
The Install test checks that neither the region nor the new door survives
a refusal.

| Layout | One below | One above |
|---|---|---|
| SL live | [275](../../reports/area-limits/sl-dense-under.png) | [277](../../reports/area-limits/sl-dense-over.png) |
| Wake live | [274](../../reports/area-limits/wotr-dense-under.png) | [276](../../reports/area-limits/wotr-dense-over.png) |
| SL draw | [1,249](../../reports/area-limits/sl-under.png) | [1,251](../../reports/area-limits/sl-over.png) |
| Wake draw | [1,499](../../reports/area-limits/wotr-under.png) | [1,501](../../reports/area-limits/wotr-over.png) |

In the final Wake run I added 40 more private scenery banks west of the
original 270 and used shorter chunks. The draw list held 314 rows.
The directory reached 300 entries and stayed there after walking left.
I counted 296 private pictures and the four party banks 598, 3917, 25
and 599. Every currently resolved scenery record still had a slot.
An absent bank from another part of the map need not mean a missing
figure on the current screen.
