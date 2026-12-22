# Helper memory before world and NPC lighting

The pass recovers **1,072 bytes** in Shattered Lands and **848 bytes** in Wake of the Ravager. Both helpers meet the requested segment targets. The lighting work and this pass are held for Daaki’s approval.

After the world-light trial incorporated the December 3 release branch, the final builds had 2,128 bytes (SL) and 2,624 bytes (Ravager) beyond their segment reserves. The measurements below describe the earlier memory pass. [Final helper layout](../obsidian-edition/DEVELOPMENT-INTERNALS.md#dsclogs-segment)

## NASM maps

Built both helpers with `[map all FILE]` at each revision. Segment, HMA and PSP figures are bytes. Upper-memory figures are 16-byte paragraphs and use each helper’s DOSBox 0.74 allocation limits.

| Limit | Shattered Lands, #556 | Shattered Lands, after | Ravager, #556 | Ravager, after |
|---|---:|---:|---:|---:|
| Segment used of 65,536 | 65,280 | 64,208 | 62,768 | 61,920 |
| Resident code/data end | 64,288 | 63,216 | 62,753 | 61,920 |
| Segment free | 256 | 1,328 | 2,768 | 3,616 |
| Segment free past margin (256 / 2,048) | 0 | **1,072** | 720 | **1,568** |
| HMA end and free | 65,500 / 36 | 65,500 / 36 | 64,768 / 768 | 64,768 / 768 |
| Upper memory as installed, used / limit | 8,501 / 9,718 | 8,502 / 9,718 | 6,136 / 8,182 | 6,138 / 8,182 |
| Upper memory as installed, spare | 1,217 | 1,216 | 2,046 | 2,044 |
| Upper memory to load, used / plain limit | 6,879 / 8,182 | 6,880 / 8,182 | 5,852 / 8,182 | 5,854 / 8,182 |
| Upper memory to load, spare | 1,303 | 1,302 | 2,330 | 2,328 |
| PSP `SQ_MAP` used / free | 130 / 34 | 130 / 34 | 130 / 34 | 130 / 34 |

Shattered Lands’ segment includes 992 bytes reused after the installer. Ravager’s HMA limit uses `FAR_TOP`, which includes the allocations following its dice-log ring.

| Stage | SL segment used (change) | Ravager segment used (change) | SL `UMB_NEED` / `UMB_KEPT` (change to both) | Ravager `UMB_NEED` / `UMB_KEPT` (change to both) |
|---|---:|---:|---:|---:|
| Current development branch `c167b08d` | 64,208 | 61,568 | 6,711 / 8,333 | 5,394 / 5,678 |
| Common ancestor `7376b2f0` | 65,264 | 62,784 | 6,678 / 8,300 | 5,345 / 5,629 |
| #497 `9d90af8d` | 65,280 (+16) | 63,232 (+448) | 6,724 / 8,346 (+46) | 5,390 / 5,674 (+45) |
| #524 `f07f9b51` | 65,280 (0) | 63,232 (0) | 6,724 / 8,346 (0) | 5,390 / 5,674 (0) |
| #553 `29315a17` | 65,280 (0) | 63,200 (−32) | 6,724 / 8,346 (0) | 5,390 / 5,674 (0) |
| #555 `2710a364` | 65,280 (0) | 62,752 (−448) | 6,858 / 8,480 (+134) | 5,828 / 6,112 (+438) |
| #556 `d0d25786` | 65,280 (0) | 62,768 (+16) | 6,879 / 8,501 (+21) | 5,852 / 6,136 (+24) |
| #556 minus current development branch | +1,072 | +1,200 | +168 | +458 |

The stage deltas compare successive assembled snapshots. The #497 interval starts at the common ancestor and includes its upstream merges. The development branch advanced independently, so the first and last rows give the comparison against its current tip. HMA and PSP sizes agree across the maps. #524’s final review tests are included in this stack.

## Live measurements

[The playtest log](../playtest/logs/2026-12-03-helper-memory.md) records the conventional DOS memory
and the largest free upper-memory block in each verified emulator scene. With the map open in
Recompiled, Shattered Lands had **62,848 bytes** conventional memory free and Ravager had **74,832**.
The Shattered Lands sample uses the pens save from the DOSBox audit. The earlier Recompiled #54
reading was 65,040 bytes, 2,192 above the new reading. The current reading includes the lighting
stack and this pass.

## Moves

- Both games now draw dust puffs from tail code. The renderer keeps the row buffer in its own tail segment and reads view and drawing state from the original resident segment.
- Shattered Lands builds the same dust thickness table in the far block from tail code. The builder’s private density and scratch tables move with it.
- Ravager formats the same item-box charge string in the tail and passes the tail segment with that string to the original drawing routine.

The relocated code adds one installed paragraph in Shattered Lands and two in Ravager. Both lighting palettes, the equipment bytes read by the renderer, the carrier row routines and the Loader’s Tyr building data were already outside the constrained segment.

## Lighting budget

The #569 maps confirm that the radius swap to 20 / 29 / 40 native pixels takes **0 extra segment or upper-memory bytes** for both games. The other numbers are planning allowances for a first implementation. They assume reuse of the existing palette bands and masking, small streamed source records, and no extra full-screen buffers. Installed tail space still has 19,456 bytes in Shattered Lands and 32,704 bytes in Ravager before the upper-memory safety margin or allocation overhead.

The published census on #569 is the source for the sizes. Excluding Limbo, actors, scripted effects and explicitly cold rings leaves up to 246 fixed-source candidates in Shattered Lands and 33 in Ravager. The densest candidate regions hold 39 (0E) and 14 (43). The first luminous NPCs, fire elementals, peak at 22 in Shattered Lands region 1B and 3 in Ravager region 3E. Every candidate still needs a visual or state check. The item census found no stock NPC with one of the named light items. [Census and candidate placement ledger](https://github.com/daaki85/darksun-obsidian-edition/tree/627aa8a9e7765d7e4b4b918fb2822468a1136c09/reports/light-sources)

| Option | Shattered Lands, 1,072 bytes available | Ravager, 1,568 bytes available | Recompiled conventional memory cost (SL / Ravager) |
|---|---|---|---:|
| Radius swap | **0**. Fits. | **0**. Fits. | 0 / 0 B |
| World lights, active-area list built by Loader | **160–256 segment bytes + 236 tail bytes**. Fits. | **180–300 segment bytes + 86 tail bytes**. Fits. | 400–496 / 288–400 B |
| World lights, guest reads list at area load | **500–850 segment bytes + 236 tail bytes**. Fits alone. | **550–950 segment bytes + 86 tail bytes**. Fits alone. | 752–1,104 / 656–1,056 B |
| NPC lights, drawn-only fire elementals | **260–420 segment bytes + 134 tail bytes**. Fits alongside Loader-built world lights. | **300–480 segment bytes + 20 tail bytes**. Fits alongside either world-list option. | 416–576 / 336–512 B |
| NPC lights as equipped items | **850–1,400 segment bytes + up to 90 tail bytes**. Budget another move before pairing with world lights. | **1,100–1,750 segment bytes + up to 14 tail bytes**. Budget another move before pairing with world lights. | 960–1,504 / 1,120–1,776 B |

The world-list estimate uses 6 bytes a source (X and Y words, radius/palette profile and flags) plus a 2-byte count. The Loader can hold all authored rows on the host (1,476 and 198 bytes before indexes). The guest-read variant budgets an area hook, open/seek/read/close, bounded read and stale-list handling. Keeping every row in a guest table would add its full size in the tail and still need indexing. Drawn-only NPCs use six-byte draw records plus count. The resident allowance includes identifying and filtering actors on the draw list and extending redraw bounds for moving sources. The carried-item range includes equipment and fuel checks, transfer and removal, and the same redraw work. Its tail estimate uses up to one four-byte object/item record per active NPC plus count, at the same provisional test capacities as the elementals.

For Shattered Lands, the maximum estimates for Loader-built world lights and drawn NPCs consume 676 segment bytes (396 available after both). Guest area-load reads and drawn NPCs could total 1,270 (198 over). In Ravager those maxima are 780 and 1,430, leaving 788 or 138 respectively. These are segment budgets. Redraw time with crowded fixtures and overlapping pools needs measuring before adding either feature.


In Recompiled the helper and tail are loaded from B000h above conventional memory. Growing them can move overlays into conventional memory. The Recompiled column runs the builder’s low_modules selection against the combined helper layouts, rounding segment and tail growth separately to paragraphs. It counts the extra space reserved below video memory and assumes the same Loader settings and no separate guest allocations. Loader-built world lights plus drawn NPC lights together cost **816–1,072 bytes** in Shattered Lands and **592–896 bytes** in Ravager. The radius swap leaves both helper lengths and both overlay placements unchanged. The estimates use the fire-elemental area counts as the drawn-only capacity. Recount the chosen NPC placements alongside the elementals before fixing the buffer capacity.

Use the Loader-built active-area list. The [NPC trial list](light-sources/npcs/README.md) proposes drawn sources for all approved lit placements and a Loader-created drop when the party defeats an eligible hostile NPC.

The combined Recompiled Shattered Lands build passed the fountain ambush,
the overhead map and the Curse picture at a guest ceiling of 567,920 B.
It had 5,456 B free during combat and 4,432 B at the cast. At 567,904 B the
game refused to start.
Use the regular pens map’s 62,848 B free as the regression baseline. The
cap experiment and the Ravager replay checks are in the
[playtest log](../playtest/logs/2026-12-03-helper-memory.md#recompiled-conventional-memory-cutoff).
