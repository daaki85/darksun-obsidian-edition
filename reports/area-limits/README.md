# Raising area limits in Recompiled

Design study only. Keep the DOS defaults for existing maps. File offsets
below refer to the two GOG executables. The [measurements](../../obsidian-edition/DEVELOPMENT-AREAS.md#check-area-and-dos-limits)
and [boundary tests](../../playtest/logs/2026-12-18-area-limits.md) distinguish
the draw list, live indices and cache. The [address inventory](addresses.md)
includes candidate sites for further tracing. A linear scan cannot prove
coverage of translated overlays, computed bounds or indirect users.

| Proposed opt-in budget | SL | Wake |
|---|---:|---:|
| Draw rows including party | 2,500 | 3,000 |
| Ordinary indices | 48–591 | 48–589 |
| First dynamic index, still 200 dynamic slots | 592 | 590 |
| Picture slots | 600 | 600 |
| Picture store | 2 MiB | 3 MiB |

Doubling ordinary capacity and directory size keeps indices in words.
Keep the separate 44 combatant slots unchanged for a first release.
The memory cost of an extra 300 directory records is 4,800 bytes per
game. The cost of changing the layout of guest memory dominates.

## Map dependencies

* SL reads ETAB into 10,000 bytes (68BA8), enumerates it at 68EE8
  and 695E4, and recounts at 24CA1. Check allocation at 23354,
  insertions at 23812, 23891, 238AB and 23A5B and reclamation at
  242AC/24352. Wake reads 12,000 bytes at 7064F. Check the load at
  89297–89334, allocation at 8943B, insertions at 270A9, 2712C,
  27144 and 273D3 and reclamation at 27D09/27DC9. Bound the initial
  scan explicitly, including SL's terminator. Grow the draw buffers,
  preserve y order and keep the extra four insertions in the budget.
* SL uses DS:6694 + 32i, Wake DS:67BB + 37i. The separate three-byte
  thing links include dynamic inventory indices. Initialize all three
  lists together (6AF42–6AFDF and 73BD2–73C63). Adjust dispatch at
  1F4A5, 1FCD7 and 1FD16 or 229C9, 23298 and 232D8. Heads in order
  combat, dynamic, ordinary are DS:4D70/72/74 and DS:56ED/EF/F1.
  Preserve 270Fh as the free-list sentinel. Check combat promotion at
  21BEE/25583, distance, object lookup, range checks, movement, picking
  and cache pinning. Wake also resolves all 20h references at 281FC.
  Keep the pointer and effect indices beyond the moved dynamic pool.
  Map table clears at 23382 and 89469 pass packed fill/size arguments
  FFFFh and 2800h or 2E40h. Both will need new sizes. The thing links
  start at load+3972:0C36 or load+3F49:0C33. Initialize their new
  length at 6AF90 or 73C14.
* Move tables to separate guest segments or translate all indexed
  accesses to checked host arrays. In-place growth overwrites other DS
  data. Audit near pointers passed through registers, bulk copies, and
  fields holding a byte-sized index. Test masked indices and signed
  comparisons separately. Update DSCLOG's MAP_COUNT, shadow and light
  bitmaps, DSCLOG2's THING_COUNT, ITEM_LISTS_MOST and both stride
  calculations. Update the Loader readers in game, ring, sprites,
  usable, hover, targeting, worldlights, npclights, ravager and ravlog.
  Increasing MAP_THING_COUNT alone would let existing loops walk
  inventory records.

## Picture directory and store

* SL uses load+3E60:0000, count DS:1F84. Wake uses load+42A2:0CA8,
  count DS:265D. Relocate all 16-byte entries, including resets at
  23752/893FD, allocation at 26009/2A5E7, increments at 2612F/2A760,
  and the other count and constant users in the inventory. Replace
  the 12C0h-byte bulk fills at 23394 and 2372A in SL and 893D5
  and 8947B in Wake. A 600-entry table takes 2580h bytes. Preserve
  FFFEh stale and FFFFh absent. Slot references live at thing +0Fh
  or +10h and in SL's 31 wall records at DS:574E. Update the helpers'
  PIC_FULL hooks, CACHE_MOST, CACHE_GAP, CACHE_BASE and gap search,
  and the Loader's sprites.Store, Dresser and ravdress cache ranges.
  Test redraw, stale reuse and the 299/300 and 599/600 transitions.
* Increase the parent allocations at 60D8A/67430 along with the store
  requests at 60D9B/67441. Preserve the sibling 4B000h allocation.
  Handles are DS:4C33/45A2. The read sites are 25DE5/2A272 and write
  sites 2611E/2A74F. Check the append arithmetic at 260D8/2A709,
  page chains, handle widths, failure returns, both CACHE_STORE values,
  sprites.STORE_SIZE, page traversal and outfit headroom. Keep bank
  transfer lengths within the original word range. Back larger stores
  with paged memory above 1 MiB. Extra host RAM alone cannot extend a
  16-bit near pointer. Exercise eviction and reload at the last page.

## Saves and editor contract

The dword size tables start at 3EA20 (SL) and 44580 (Wake).
SAVE 1 holds 10,240 or 11,840 bytes (320 live records). SAVE 3 holds
1,572 bytes, matching 524 three-byte links. The first four triples
in both saves are kind 2 with indices 0–3. Initialization clears
624h bytes at 6AF90/73C14. SAVE 8 is the variable draw list (3,320
and 7,000 bytes in the starting saves). Its full-size entries at
3EA3C/4459C are replaced with count × 8 at 68CCB/7077D. SAVE 37/38 holds 2,600 bytes
of triggers. Preserve per-area kept objects and timer identities in
DARKRUN/DARKSAVE, links to inventories, draw indices and GPLI entry
numbers. Picture pixels and the directory are recreated on entry.
Invalidate cached slot fields after loading, then resolve the art again.
Verify the exact contents of SAVE 3 and all cross-area references
before migration.

Version the expanded save format, record the table sizes, translate old
dynamic and special indices on import and never overwrite DOS saves.
Reject export when any index or placement cannot be represented. Test a
round trip through a second area and back, with inventory, corpses,
doors and active scripts. Check both original and modded translations.

An explicit layout field such as `"requires": "recompiled-areas-v1"`
could select the larger budgets. Keep DOS validation by default. Show
**Recompiled only** on the canvas, Check area and the install list,
with each exceeded DOS budget. Require the runtime to advertise the
version before installing either the map or its entrance. Keep separate
working copies and save slots. A missing capability must leave both
the map and the doorway out.
