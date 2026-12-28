# Memory pass, 28 December 2026

Both games' helpers have room again: 640 bytes in Shattered Lands' and 624 in Wake of the Ravager's, with every safety margin as it
was. No leak was found.

## The helpers' room

Before is `claude/next-release` 88234a08b, after is `claude/helper-room-3-0-2` (pull request 1876).

| | Shattered Lands, before | After | Wake, before | After |
|---|---:|---:|---:|---:|
| Segment used, bytes | 65,104 | 64,464 | 63,024 | 62,400 |
| Free past the margin, bytes | 176 | 816 | 464 | 1,088 |
| Upper memory kept, paragraphs | 9,503 of 9,718 | 9,504 | 8,110 of 8,182 | 8,112 |

A paragraph is 16 bytes. Five routines moved to the tails: the marks that keep a walking party off people's feet and the new spells'
records (Shattered Lands), two of the dust's routines and the drawing pages' (Wake). None runs often enough for the longer call
to matter.

**Wake's nearest limit** is now its upper memory: 70 paragraphs, 1,120 bytes. It is counted against what DOSBox gives without the
Loader's UMBPLUS.COM. Shattered Lands' has been counted with it since 29 November 2026. `claude/wake-upper-memory`, for after 3.0.2,
counts Wake's so too. The nearest limits are then the segment (1,088 bytes past the margin), the tail's own 64 KB (4,064 bytes) and
what loads (5,648 bytes for both together), so about 5 KB is won in all, not the 24 KB that upper memory itself gains.

## Leaks

`memtour.py` took the party round five areas four times in each game, in DOSBox, with the Loader's log attached.

| Game | Areas | Spare memory in an area, bytes |
|---|---|---|
| Shattered Lands | the Cliff, the Collapsed Tunnel, the Druid's Isle, 2, 11 | 74,416 to 78,528 |
| Wake of the Ravager | 51, 52, 54, 59, 62 | 72,368 to 74,416 |

Each area came back to the same figure. The two exceptions were not leaks: Shattered Lands' area 11 had 4 KB less in one round and
all of it back in the next, and Wake's first arrival had 64,192, with the save's own area still loaded.

## How the moves were checked

- The old and new helpers ran the same 2,470 random cases with the same results.
- The mod's whole suite with both games' files: 8,021 tests. One looked for a moved routine at its old place, and is mended.
- Both games played on the new build: [the log](../playtest/logs/2026-12-28-helper-room.md).

## Not covered

Dark Sun Recompiled with the new helpers (it needs their entry lists first), DOSBox-X, and hours of play in one sitting.
