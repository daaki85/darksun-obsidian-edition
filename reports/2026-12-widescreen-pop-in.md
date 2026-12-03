# Figures appearing inside the widescreen map

Both games use the same optional placement rule. At 640×360 a legal tile can be visible for as much as 96 pixels at the sides and 16 pixels at the top or bottom beyond the old exclusion rectangle. The slave-pens walk registered six creature-table arrivals outside the native picture and inside the wider one. These counters detect an appearance in the table. A script, reload or object-list rebuild can produce the same signal as creation. The data below retain this distinction.

## Where placement is decided

Addresses below are linear entries in the stock 00A0h lifts. A direct-call census searched the generated functions, including overlay stubs resolved by the lift. There are 36 SL and 34 Ravager functions with explicit references to **both** camera words. A second scan for functions referencing only one coordinate found none. Only D6589 and DA728 among these have the tile-centre arithmetic, the four signed 64-pixel comparisons and a boolean placement result. Indirect references and scripts that compute a relative position using game variables can escape this test.

| Path | Shattered Lands | Wake of the Ravager | Decision |
|---|---|---|---|
| Tile placement search | D5C8:0909 (D6589) | D9C8:0AA8 (DA728) | Option byte at BP+0Eh equal to 1 enables the inclusive exclusion rectangle. |
| First direct caller | D635F | DA4E4 | Forwards its BP+10h option. A failed search branches past the success path. |
| Creature creation caller | D66C4 | DA86D | Forwards BP+0Eh. On success, calls a creation routine with the resulting coordinates. |
| Other placement caller | E5B37 | EC405 | Supplies zero for the exclusion option. Widening the conditional test cannot move these placements. |
| Rendering lookalike | 22958 | 27384 | Tests a 64-pixel scroll threshold and reads cached display extents. Its callers supply the current camera. Exclude it from a spawn patch. |
| Figure-position test | 1627A | 1969A | SL checks strictly inside the native rectangle (seven callers below). Ravager takes a figure index and compares both coordinates relative to the camera with unsigned 64…136. Used by 19C5F, 1A38F, 1CB41, C7040, C788D, D1D32, E450C and F3A60. It selects an interior region, not an off-screen placement. |

For an origin (x,y) the search tries tiles within 0…127 by 0…97, checks occupancy and derives centres (16·tx+8,16·ty+8). It rejects a centre within [x−64,x+384] × [y−64,y+264] including all four boundaries. Camera words are DS:1178h/117Ah in SL and DS:1408h/140Ah in Ravager. Both searches stop before radius 20, write out their coordinate temporaries and return false on exhaustion. A caller must consult that return value before consuming the coordinates.

DA86D tries twice. Its second attempt clears a separate path-test option at search BP+10h. It still passes the original screen-exclusion option. EC405 is reached from E450C. DA86D is reached from 0AA79/0AA7A (overlapping entries) and F29A6. The latter passes zero for off-screen placement.

## Other camera-dependent visibility and creation paths

| SL entry and direct callers | Ravager entry and direct callers | Native camera test and consequence |
|---|---|---|
| 1627A from 16948, 16DDE, 1911F, 1998D, C6BC0, C723E, C77FC | 1969A, callers above | SL tests a figure’s foot strictly inside all four edges. Ravager uses the smaller square described above. These predicates have multiple movement and targeting consumers. |
| E1D6D from E0327 | E65AA from E4AE7 | Absolute position, zero margin, inclusive edges. Outside the native rectangle the camera is centred first. Both paths then allocate a temporary map object at the specified position. |
| ECA6E from E3529 and EA090 | F4AD3 from CCD5F and F1289 | Strictly inside the native rectangle, zero margin. With the override argument clear an outside coordinate skips creation. With the override set it may create there and centre the camera. |
| EBE85 from DFD9B and EC48E | F3D68 from E450C and F439A | Compares record bounds, including sprite dimensions, to the native view. These paths also change display state. No universal 64-pixel margin. |
| EC64E from E4311 and EC8D2 from C5321 | F45E1 from CEA35 and F487E from C53A7 | Project or clip object-relative coordinates to the drawing rectangle. Treat their clipping as a rendering issue until the object’s lifetime is traced. |

The two allocation entries reached directly after the optional tile search are SL 1E93:055A (1EE8A) and Ravager 2280:0121 (22921). A negative return skips the new object. E1D6D/E65AA and ECA6E/F4AD3 also use these allocators. Patching the allocator would affect fixed positions and temporary effects. Recentring uses SL 19DEF/19E71 and Ravager 1D1E3 among its entries.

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

For example, SL GPL 1+0693h and Ravager GPL 1+0481h issue Clone. SL GPL 2+0110h and Ravager GPL 1+0641h issue Goxy. Request dispatches a subaction, while Setrecord and LoadVariable can modify data using computed operands. This inventory cannot yet attribute every scripted entrance or test of visibility to an individual instruction. Changing all Clone, Goxy, Tport or door triggers would also change explicitly placed story actors. Opcode naming follows the [OpenDS handler tables](https://github.com/VirInvictus/opends/tree/7a0d5a4bc1024f43461ea7c3dae707e4d6986d56/docs/reference).

Direct paths from the script handlers explain which margins the scripts actually inherit.

| Opcode | SL | Ravager |
|---|---|---|
| 25h Clone | 05FC1 → 08227 → D66C4 → D6589 | 08C82 → 0AA79 → DA86D → DA728 |
| 5Eh Tport | 06C7E → D635F → D6589 | 09703 → DA4E4 → DA728 |
| 22h Request, subaction dependent | 05F78 → EA090 → EB079 → EB325 → D66C4 | 08C44 → F1289 → F29ED → E44D0 → E450C → EC405 |

Of the 674 SL Clone instructions, 75 supply literal 1 as their final option. Of 648 Tport instructions, 78 do. Ravager has 23 of 986 Clone and 57 of 912 Tport instructions with this option. Every other final operand in these four sets was literal zero. Party and cross-region teleport take special paths. The option counts identify candidates, independent of whether the branch executes. The appendix gives script-relative positions for all 233 option-one sites.

The fountain is a case with a script-level explanation. Stock SL GPL 145+0E7Dh calls Clone four times through a single instruction’s count; +0E8Bh requests one more. Both request off-screen placement. The subsequent Hunt instructions at +0E99h, +0E9Dh and +0EA1h can also send **existing** guards after the party. The five creature entries on the fountain capture agree with the requested group size.

## Ten-minute census

The sampler polled a live 520-entry type/identity table about every 40 ms on the map. It counted a non-party slot when its kind became creature (2), or its creature ID changed. Each observation used the position of that **map slot** and the camera in the same poll. Region or screen changes reset the comparison. Bounds were half-open: wide [x−160,x+480) × [y−80,y+280), less native [x,x+320) × [y,y+200). Already-present figures that walk into the rim do not increment the counter. Polling can miss short-lived slots and a map being rebuilt between samples.

| Route | Window | Distinct camera origins | Slot arrivals anywhere | Wide rim | Interpretation |
|---|---:|---:|---:|---:|---|
| Slave pens, region 41 | 600.05 s | 39 | 10 | 6 | All six registered at 199.148 s with the same camera (1176,240). This is one burst. |
| Gedron, region 3 | 600.05 s | 170 | 9 | 1 | At 2.136 s during initial population, slot 47 at (776,792), camera (888,784). Excluding the first five seconds leaves zero. |
| Tyr street, region 50 | 600.04 s | 70 | 0 | 0 | The after-ambush route moved the camera. Tyr ran on its native display with the wider rectangle measured in RAM. |
| Wilderness, region 34 (lines in the desert) | 600.02 s | 142 | 4 | 0 | All four entries registered during initial population. The party visited 646 distinct slot-zero positions. |
| Draxan pass, southern approach, region 62 | 600.02 s | 24 | 0 | 0 | Started at tile (17,73), alternated east/west destinations, 14,197 on-map polls. The last camera movement was at 592.374 s. |
| Opening Draxan ambush, Tyr (supplemental) | 600.05 s | 33 | 4 | 0 | Four startup entries, followed by the ambush and waiting for orders. Only 2,366 on-map samples. |

### Pens slot-initialization trace

A second pair of private stock-SL runs watched the three identity bytes of
slots 34, 35, 39, 40, 41 and 45 at every lifted function entry during the
same click route. The probe excluded speculative draws. At wall time
231.977–231.978 s, the six destinations became type 2 with creature IDs
9, 8, 12, 13, 10 and 5 respectively. The preceding type in each was 0.
The destination transitions repeated in the second run.

The stack for slot 34 went through 062E5h → 1AF7Ch → **1D1DEh**.
1D1DEh accepts an existing slot numbered at least 48, allocates a lower
slot through 1B27Eh, then calls 040D1h twice. The first copy transfers all
32 bytes at DS:6694h + 32 × source, including the position. The second
copies the three identity bytes from 3A12:C36h + 3 × source. The routine
repoints the draw-list entry at +6 to the destination and fills the old
32-byte record with FFh through 04119h. All six type changes were first
visible on entry to 04119h immediately after that identity copy.

**Confirmed births in the pens burst: zero.** The six raw arrivals in the
table count changes of slot identity. Slot relocation preserves the
existing figures and their positions and explains the simultaneous observations
inside the exclusion rectangle. The proposed spawn-margin patch stays on hold.

For the Draxan road we tested the **Volcano Level 1 pass** as an interpretation of the location. Region 3Eh’s trigger at tile (19,20), object 3129 (rock), calls GPL 234+0262h. Its ambush-warning check is at +02BAh. GPL 187 handles the separate side tunnel on Volcano Level 3. A private instance used the game’s own party-travel routine DA670h to enter the pass at (22,22). Real flips mirrored the live creature table for observation, before any speculative page rendering. The 600.03 s observation recorded 31 distinct cameras, 1,041 on-map polls and zero new type-2 slots. Combat followed almost immediately, then a modal screen persisted. It is an encounter sample and cannot support a ten-minute walking rate. A second ten-minute walk on the southern approach stayed on the region-62 map, with 43 distinct active-leader positions across the recorded run. Its count is in the table. The supplemental Tyr ambush is a different location. [Ambush script notes](../obsidian-edition/dsloader/ravscripts.py)

In the pens the six rim arrivals lay at (1416,472), (1448,456), (1432,488), (1288,504), (1496,472) and (1080,232). Five positions lie **inside the stock 64-pixel exclusion rectangle**. Moving that boundary cannot explain those five arrivals if the camera at placement was the sampled camera. Replays registered the same six positions at 199.175 and 200.810 seconds. This calls for a slot-initialization trace before treating the burst as six procedural spawns.

In the companion phase 2 fountain capture, five entries appeared at x=1128…1144 with camera x=728, 80…96 pixels past the native right edge. This was a scripted fight and a separate observation from the timed pens route. Gedron’s one initial arrival also reproduced in a capture run. These GIFs show the original screen samples one second apart, replayed more quickly for inspection. They do not time sprite appearance within that second.

| Recording | What to look for |
|---|---|
| [Pens walk](widescreen-pop-in/pens.gif) | The room and figures around the 200.810 s slot burst in the repeat walk. Six table changes together. |
| [Fountain ambush](widescreen-pop-in/fountain.gif) | The phase 2 capture of the scripted guard group in the right-hand extension as combat opens. This corroborates the Clone instructions above. |
| [Gedron arrival](widescreen-pop-in/gedron.gif) | The transition from loading to the native room, then to the wider street. The observed arrival belongs to area population. |

## Proposed Loader change

Patch the optional tile **search**, once in each game. Keep native margins when the host’s wide-mode flag is clear. In wide mode use [x−224,x+544] × [y−144,y+344], inclusive. This preserves 64 pixels of clearance outside a centred 640×360 picture. A clamped or asymmetric world layer needs the actual visible world rectangle from the host to guarantee equal clearance at both sides.

A 128×98 tile grid does not guarantee a legal tile in a particular room. The square search stops at radius 19. Occupancy, collision and the optional path check constrain the result further. Search once with the wide bounds. On exhaustion repeat with the original bounds and the same inputs, retaining the original caller’s eventual failure if both searches fail. Use a local retry flag for this invocation. Reserve the legacy fallback for an actual failed search; relaxing the path test alone preserves the wide exclusion. Record fallback counts alongside visual tests in tight rooms and at map boundaries.

A 16-bit assembly sizing sketch of the comparison, preserving BX/DX, returning carry and carrying a one-byte wide flag, assembled to **69 bytes**. Budget **120–180 resident bytes per helper** for the comparison, retry plumbing and mode handshake, plus the overlay redirect at the original site. This is an estimate pending assembly in DSCLOG/DSCLOG2 and their patcher. A host-supplied asymmetric rectangle adds four signed words. Budget **3–5 engineering days across both games** for host flag and overlay hooks, DOSBox and native parity with wide off, blocked-room failure tests, and scripted fight regression. DOSBox starts with the flag clear. The game’s camera, AI, LOS tests and script-specific movement keep their existing semantics. Fixed arrivals that remain visibly objectionable require a separate, individually tested script change.

## Other things visible in the rim

* **World boundary.** The fountain case reaches SL’s south camera limit y=1368. The wider viewport extends 80 pixels beyond the 1568-pixel map. The black area below the map and the independently drawn panel are both visible. [South-edge capture](widescreen-pop-in/south-edge.png)
* **Room loading.** Gedron exposes the transition from a centred room to the populated wide street. Suppress stale world pixels during the transition. [Gedron recording](widescreen-pop-in/gedron.gif)
* **Off-map staging.** Of the 648 SL Tport instructions, 462 name region 255 (Limbo). In Ravager 549 of 912 do. For example SL GPL 3+076Ch parks object −1388 at Limbo (35,35), and Ravager GPL 1+015Ah sends object −415 to Limbo (0,0). A renderer keyed by region cannot reveal those parked figures while the player remains on the story map.
* **Occupied rooms beyond the camera.** In the Templar offices, a fresh world render at camera (1448,0) shows an adjacent furnished room with occupants left of the native view, and another room below. The white rectangle marks the game camera. Existing occupants can therefore give away a room behind a wall without any spawn event. This capture preceded the request to open the east door. It does not establish that a parked cut-scene actor or swapped door was visible. [Templar offices](widescreen-pop-in/templar-offices.png)
* **Unexplored ground.** Ravager’s overhead map opens as its own screen, observed at DS:0DABh = 2. The wide world can expose the adjacent room indoors, independently of the overhead map. A controlled test of exploration history would need otherwise identical explored and unexplored saves. [Tyr overhead map](widescreen-pop-in/tyr-overhead.png)
* **Night tint.** Obsidian’s separate day/night draft runs a pixel-index translation after the map is drawn, before the interface. The stock DAC stays the same. Copying the DAC to the extended map therefore misses the effect. On one fresh Tyr capture, applying the draft’s midnight table to the native rectangle alone left **166,324 of 166,400 rim pixels** different from applying it across the complete world layer. These two images are controlled illustrations from the same screenshot, using the draft’s actual lookup table with Ravager’s 0…31 cycling indexes protected. For a compatible build, apply one tint across the composed world and invalidate cached tinted pixels on a table change, or cache untinted indexes. [Native rectangle only](widescreen-pop-in/night-native-rectangle.png) · [Whole world](widescreen-pop-in/night-whole-world.png) · [Day/night draft](https://github.com/daaki85/darksun-obsidian-edition/pull/497)

## Script locations with final option one

Each entry names a GPL or MAS resource and hexadecimal instruction offsets. This lists conditional placement **requests**. A named script may run many times, or never.

### Shattered Lands

| Script | Clone (25h) | Tport (5Eh) |
|---|---|---|
| GPL 10 | 0281h, 0298h, 02AFh, 049Eh | — |
| GPL 15 | 0BCBh, 0BE2h | — |
| GPL 17 | 0522h | — |
| GPL 21 | 0292h, 02A0h, 02AEh | — |
| GPL 30 | 00B8h | — |
| GPL 41 | 006Dh, 045Ch, 0478h, 0486h | — |
| GPL 76 | — | 0404h |
| GPL 80 | — | 0613h, 061Fh, 062Bh, 0637h, 0643h, 064Fh, 065Bh, 0667h, 0673h, 067Fh, 068Bh, 0697h, 06A3h, 06AFh, 06BBh, 06C7h, 06D3h, 06DFh, 06EBh |
| GPL 84 | 1F4Ch | — |
| GPL 99 | 03A3h, 059Ah, 0771h | — |
| GPL 106 | 00B4h | — |
| GPL 108 | 0066h | — |
| GPL 109 | 0DEFh | 003Eh, 0E20h, 0E2Ch, 0E38h, 0E44h, 0E50h, 0E5Ch, 0E68h |
| GPL 111 | — | 0344h, 03C2h |
| GPL 114 | 08EDh, 090Ah | — |
| GPL 116 | 07DDh | — |
| GPL 120 | 0AACh | 0EA4h, 0EB0h, 0EBCh, 0EC8h, 0ED4h, 0EE0h, 0EECh, 0EF8h, 0F04h, 0F10h, 0F1Ch, 0F28h, 0F34h, 0F40h, 0F4Ch, 0F58h |
| GPL 133 | 0262h, 027Ah, 0292h, 02AAh, 02C2h | — |
| GPL 135 | — | 0C09h |
| GPL 137 | 1215h, 1223h, 1231h | 04A6h, 06B2h, 06CFh, 06ECh, 0709h, 0726h, 0743h, 0760h, 077Dh, 0C24h, 0C30h, 0C7Bh, 0D17h, 1F91h |
| GPL 141 | — | 014Ah |
| GPL 144 | — | 015Ch |
| GPL 145 | 0898h, 08A6h, 0D43h, 0D51h, 0E7Dh, 0E8Bh | — |
| GPL 148 | — | 08BBh, 08C7h |
| GPL 151 | 086Eh, 087Ch, 088Ah | 08DCh, 08E8h, 08F4h |
| GPL 163 | 0C7Bh, 0C92h, 0CA9h, 0CC0h, 0CD7h, 0CEEh | 025Ah, 0B6Bh, 0B77h, 0B83h, 0B8Fh, 0B9Bh, 0BA7h, 0C41h |
| GPL 171 | 0019h, 002Ch, 003Fh, 0052h, 0065h, 0078h, 008Bh, 00D1h, 0179h, 0199h | — |
| GPL 172 | 12D7h | — |
| GPL 173 | 01B3h, 0547h, 0599h, 05EBh | — |
| GPL 176 | 055Dh | — |
| GPL 177 | 0437h, 0445h, 0453h, 0461h | — |
| GPL 200 | 0800h | — |
| GPL 207 | — | 02F8h, 0304h |
| GPL 210 | 02CAh, 02D8h | — |
| GPL 215 | 1A39h | — |
| MAS 9 | 000Fh, 0104h | — |

### Wake of the Ravager

| Script | Clone (25h) | Tport (5Eh) |
|---|---|---|
| GPL 29 | 048Dh | 06D2h |
| GPL 30 | — | 04ECh, 0508h, 07D2h |
| GPL 35 | — | 13AEh |
| GPL 45 | — | 075Ah |
| GPL 48 | — | 00F1h, 00FDh, 0109h, 0115h, 0121h, 012Dh, 0139h, 0145h, 031Fh |
| GPL 56 | — | 08E5h |
| GPL 58 | — | 0013h |
| GPL 66 | — | 0047h |
| GPL 98 | — | 17F7h |
| GPL 99 | — | 0702h, 082Ah |
| GPL 109 | — | 0113h |
| GPL 122 | — | 21B1h |
| GPL 133 | 013Bh | — |
| GPL 141 | 006Dh | — |
| GPL 155 | 0F3Eh, 1006h, 1077h | — |
| GPL 236 | — | 058Eh, 0635h, 0675h, 096Ah |
| GPL 237 | — | 0440h, 046Eh |
| GPL 238 | — | 017Ah, 038Dh, 03AEh, 0E48h |
| GPL 241 | — | 0BE3h, 0EAAh, 0F34h |
| GPL 244 | — | 00E7h, 0B81h, 0BAEh, 0BD0h, 0BF2h, 0C14h, 0C36h, 0C58h, 0C8Eh, 0CC0h |
| GPL 245 | 0E3Fh | 0B54h |
| GPL 246 | 02C7h, 02DDh, 02F3h, 0309h, 031Fh, 0335h, 034Dh, 0363h, 0379h, 038Fh, 03A5h, 03BBh, 03D3h, 03E9h, 03FFh, 0916h | 000Fh, 001Bh, 0027h, 0033h, 12C7h, 12E4h |
| GPL 252 | — | 02DEh |
| GPL 259 | — | 0441h |
| GPL 262 | — | 2170h |
| GPL 297 | — | 00B7h |
