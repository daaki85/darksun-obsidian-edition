# Figures appearing inside the widescreen map

Both games use the same optional placement rule. At 640×360 a legal tile can be visible for as much as 96 pixels at the sides and 16 pixels at the top or bottom beyond the old exclusion rectangle. The slave-pens walk registered six creature-table arrivals in that band of the wider picture. These counters detect an appearance in the table. A script, reload or object-list rebuild can produce the same signal as creation. The data below retain this distinction.

## Where placement is decided

Addresses below are linear entries in the stock 00A0h lifts. A direct-call census searched the generated functions, including overlay stubs resolved by the lift. There are 36 SL and 34 Ravager functions with explicit references to **both** camera words. Only D6589 and DA728 among these have the tile-centre arithmetic, the four signed 64-pixel comparisons and a boolean placement result. Indirect references and scripts that compute a relative position using game variables can escape this test.

| Path | Shattered Lands | Wake of the Ravager | Decision |
|---|---|---|---|
| Tile placement search | D5C8:0909 (D6589) | D9C8:0AA8 (DA728) | Option byte at BP+0Eh equal to 1 enables the inclusive exclusion rectangle. |
| First direct caller | D635F | DA4E4 | Forwards its BP+10h option. A failed search branches past the success path. |
| Creature creation caller | D66C4 | DA86D | Forwards BP+0Eh. On success, calls a creation routine with the resulting coordinates. |
| Other placement caller | E5B37 | EC405 | Supplies zero for the exclusion option. Widening the conditional test cannot move these placements. |
| Rendering lookalike | 22958 | 27384 | Tests a 64-pixel scroll threshold and reads cached display extents. Its callers supply the current camera. Exclude it from a spawn patch. |
| Central-position test | Unresolved equivalent | 1969A | Takes a figure index and compares both coordinates relative to the camera with unsigned 64…136. Used by 19C5F, 1A38F, 1CB41, C7040, C788D, D1D32, E450C and F3A60. It selects an interior region, not an off-screen placement. |

For an origin (x,y) the search tries tiles within 0…127 by 0…97, checks occupancy and derives centres (16·tx+8,16·ty+8). It rejects a centre within [x−64,x+384] × [y−64,y+264] including all four boundaries. Camera words are DS:1178h/117Ah in SL and DS:1408h/140Ah in Ravager. Both searches stop before radius 20, write out their coordinate temporaries and return false on exhaustion. A caller must consult that return value before consuming the coordinates.

DA86D tries twice. Its second attempt clears a separate path-test option at search BP+10h. It still passes the original screen-exclusion option. EC405 is reached from E450C. DA86D is reached from 0AA79/0AA7A (overlapping entries) and F29A6. The latter passes zero for off-screen placement.

## Script inventory

Read every GPL and MAS chunk in the stock GPLDATA container with the mod’s decoder, including commands nested inside expressions and menus. The SL set contained 250 scripts and 67,566 decoded commands. Ravager had 350 and 108,215. The addresses below are **loaded** handler CS:IP from the entries in SL DS:00C0h and Ravager DS:030Ah. Counts are static instructions, including paths never executed on these walks. A line-of-sight trigger describes a relationship between game objects. Its mnemonic alone does not establish a camera test.

| Opcode | Action | SL handler | SL uses | Ravager handler | Ravager uses |
|---|---|---|---:|---|---:|
| 08h | Hunt | 04DD:0C13 | 367 | 07CC:0B13 | 417 |
| 09h | Getxy | 04DD:15E8 | 377 | 07CC:12D2 | 531 |
| 10h | Getlos | 04DD:0E24 | 94 | 07CC:0CD1 | 55 |
| 1Ah | Nextto | 04DD:0E69 | 8 | 07CC:0D0B | 5 |
| 1Bh | Inlostrigger | 04DD:1495 | 384 | 07CC:11D7 | 347 |
| 1Ch | Notinlostrigger | 04DD:14D5 | 108 | 07CC:120C | 35 |
| 22h | Request | 04DD:11A8 | 1585 | 07CC:0F84 | 3577 |
| 25h | Clone | 04DD:11F1 | 674 | 07CC:0FC2 | 986 |
| 2Fh | Drop | 04DD:12A5 | 26 | 07CC:1034 | 11 |
| 33h | Search | 04DD:13ED | 173 | 07CC:1150 | 188 |
| 36h | Flee | 04DD:1557 | 59 | 07CC:126D | 10 |
| 37h | Follow | 04DD:1574 | 79 | 07CC:127F | 78 |
| 3Ah | Go | 04DD:1689 | 86 | 07CC:1347 | 103 |
| 3Ch | Goxy | 04DD:16F4 | 398 | 07CC:139C | 543 |
| 40h | Setrecord | 04DD:174E | 136 | 07CC:13E0 | 3 |
| 49h | Setthing | 04DD:140A | 3 | 07CC:1162 | 11 |
| 5Eh | Tport | 04DD:1EAE | 648 | 07CC:1A43 | 912 |
| 68h | MoveTiletrigger | 04DD:202A | 47 | 07CC:1B88 | 150 |
| 69h | DoorTiletrigger | 04DD:206F | 0 | 07CC:1BC2 | 0 |
| 6Ah | MoveBoxtrigger | 04DD:20B4 | 204 | 07CC:1BFC | 321 |
| 6Bh | DoorBoxtrigger | 04DD:20F9 | 0 | 07CC:1C36 | 0 |

For example, SL GPL 1+0693h and Ravager GPL 1+0481h issue Clone. SL GPL 2+0110h and Ravager GPL 1+0641h issue Goxy. Request dispatches a subaction, while Setrecord and LoadVariable can modify data using computed operands. This inventory cannot yet attribute every scripted entrance or test of visibility to an individual instruction. Changing all Clone, Goxy, Tport or door triggers would also change explicitly placed story actors. Opcode naming follows the [OpenDS handler tables](https://github.com/VirInvictus/opends/tree/main/docs/reference).

## Ten-minute census

The sampler polled a live 520-entry type/identity table about every 40 ms on the map. It counted a non-party slot when its kind became creature (2), or its creature ID changed. Each observation used the position of that **map slot** and the camera in the same poll. Region or screen changes reset the comparison. Bounds were half-open: wide [x−160,x+480) × [y−80,y+280), less native [x,x+320) × [y,y+200). Already-present figures that walk into the rim do not increment the counter. Polling can miss short-lived slots and a map being rebuilt between samples.

| Route | Window | Distinct camera origins | Slot arrivals anywhere | Wide rim | Interpretation |
|---|---:|---:|---:|---:|---|
| Slave pens, region 41 | 600.05 s | 39 | 10 | 6 | All six registered at 199.148 s with the same camera (1176,240). This is one burst. |
| Gedron, region 3 | 600.05 s | 170 | 9 | 1 | At 2.136 s during initial population, slot 47 at (776,792), camera (888,784). Excluding the first five seconds leaves zero. |
| Tyr street, region 50 | 600.04 s | 70 | 0 | 0 | The after-ambush route moved the camera. Tyr ran on its native display with the wider rectangle measured in RAM. |
