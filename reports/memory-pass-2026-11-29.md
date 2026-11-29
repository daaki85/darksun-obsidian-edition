# Helper memory pass (2026-11-29)

Branch `claude/helper-memory-pass-2`, measured against `origin/obsidian-edition` at 11e9bf0d (after #417).
The attacks-of-opportunity branch changes the build rule at the same time (DSCLOG's `UMB_KEPT` counted
against the room the Loader's start gets with `UMBPLUS.COM`, F000h less CC4Bh, with a Loader message
when it isn't there); this pass leaves that rule and its tests to it.

## Where each helper stands

| | Limit that binds | Before | After this pass |
|---|---|---|---|
| DSCLOG (Shattered Lands) | upper memory once installed (`UMB_KEPT`) | 8,148 of 8,182 paragraphs (34 spare) | 8,146; with the new rule about 1,000 more to count against |
| DSCLOG segment (`kept_end`) | 64 KB (the tight one once the new rule is in: attacks of opportunity leave about 450 bytes) | 64,816 (720 free) | **64,096 (1,440 free)** |
| DSCLOG2 (Wake of the Ravager) | the 64 KB segment (`image_end`) | 63,408 (2,128 free, 80 past the 2 KB margin) | **61,984 (3,552 free, 1,504 past)** |
| DSCLOG2 upper memory (`UMB_KEPT`) | 8,182 | 5,452 | 5,363 |

DSCLOG's upper memory is the helper (4,430 paragraphs: its segment and tail), the game's overlay buffer
(2,062: the game's, moved up to give it 33 KB of conventional memory), the music pool (751) and the
see-through figures' tables (885). Its HMA far block is full (FFDCh). DSCLOG2's limit is only its segment:
it has 2,800 paragraphs of upper memory spare and a mostly empty far block.

## The savings, ranked

| # | Saving | Game | Bytes | Risk | Done? |
|---|---|---|---|---|---|
| 1 | Code in DSCLOG2's header room (below) | Ravager | 1,424 of the segment (and 89 paragraphs of upper memory) | low | **done** |
| 2 | The build rule counts `UMBPLUS.COM`'s room | SL | about 1,000 paragraphs (16 KB) to count against | low (a Loader message when it's missing) | the attacks-of-opportunity branch |
| 3 | More of DSCLOG2's tables and routines to its tail (`TAIL_CALL`, the established way) | Ravager | as much as needed: the tail has 2,800 paragraphs | low to medium, per routine | when a port needs it |
| 4 | DSCLOG2's other header gaps (+162 to +359, +1822 to +2088: 2 to 40 bytes each) | Ravager | about 250 | low | not needed now |
| 5 | DSCLOG's `LOOK_FULL` (700 bytes) to the tail, as DSCLOG2 has it, and code into the header room it leaves (+1054 to +1813) | SL | 720 of the segment (2 paragraphs of upper memory) | low | **done** |
| 6 | Identical endings merged (cross-jumping: a run ending in `ret`/`jmp` made a jump to its twin) | both | about 120 to 190 in DSCLOG (25 runs, most 1 to 5 bytes) | low, many small edits | not worth a re-lift alone |
| 7 | The combat log's panel picture at 4 bits a pixel in the HMA (23,400 to 11,700 bytes), then tail tables (`LBL_SLOTS` 1,440, the kits' names 582, ...) into the freed HMA | SL (and Ravager alike) | 11,700 of HMA; 120 to 170 paragraphs of upper memory moved into it | medium: the panel has 24 colours now and would need 16 (a look change), and the Loader's `combatlog.py` and both `PANEL_BLIT`s change | the owner's call |
| 8 | The see-through tables and the music pool counted only against `UMBPLUS.COM`'s room | SL | 1,636 paragraphs | low; the owner chose to keep them (2026-11-28) | effectively what rule 2 does |
| 9 | The see-through figures' pixel buffer smaller (`GH_PIX_MOST` 4,096) | both | 1,024 to 2,048 | a big figure drawn see-through comes out cut | no |
| 10 | Fewer shadow-cache slots, the freed HMA taking `LBL_SLOTS` | SL | 90 paragraphs | a big fight fills all 80 slots (measured 2026-11-28) | no |
| 11 | Rarely used code (creation, level-up, kits' pages) loaded from disk on demand | both | several KB | high: the recompiled program lifts the helper's code once, by address, so code that changes under one address can't be lifted | no |

What the earlier passes already took (#179, #321, #338): the item tables in the Loader's copy of
GPLDATA, routines in DSCLOG's tail, the labels' edge worked out, the copies' table packed, one way back
for the sites. Every label is read; the install's 949 bytes are already reused for buffers.

## 1. DSCLOG2's header room

DSCLOG2's header keeps DSCLOG's offsets so the Loader's names for the fields are the same in both games.
The fields the sequel doesn't have are zeros, and the largest run of them, +360 to +1813, was 1,454
bytes of the 64 KB segment holding nothing. The Loader can't write there: every write it makes to
DSCLOG2 goes through `ravlog.ReadOnlyGuest`, which drops all but the ranges a ported feature names, and
none of those is in the run (checked: the rules, the stealth word, the panel's, the Look box's, the kits',
the rings', the quick save's, the gear's, `BLAST_HP` at +1814 and the tail's buffers). So the run holds
three whole routines, moved there unchanged: `SPEC_OF_SHEET` (weapon specialization), `FIG_OF` (a
thing's shadow) and `GHOST_DRAW` (a see-through figure), 1,424 bytes; 30 stay zeros. A field the sequel
gains in that range takes their place: one of them moves back out first (`dsclog2.asm` says so above the
routines, and DEVELOPMENT-INTERNALS' "DSCLOG2's segment, tail and install").

With the segment shorter, the tail starts lower, and the emulator tests' way back (a HLT at CS:FFF0)
fell in the tail's tables (`test_the_tests_return_spot_misses_the_tail_tables`). `LOOK_FULL` (a 700-byte
buffer the Loader fills) moved to the tail's start after `LBL_SLOTS`, so the HLT lands in a buffer again,
with 480 bytes of room for the segment to shrink further.

The recompiled program: its lists for a helper are carried to a newer one by label
(`tools/entries_carry.py`), and every saved Ravager list resolves against the new helper exactly as
against the old one (815 entries carried, 33 left out, for both), so nothing is lost by the move.

## 5. DSCLOG's Look buffer to the tail

DSCLOG's header kept its own buffers from +374 to +1813 (the swap, pick and Look texts and STATS), each found
by the Loader through a header field. `LOOK_FULL`, the Look box's whole description (700 bytes), is the one
only two lines of the helper touch besides the window that shows it, so it went to the tail as DSCLOG2's did
in 2026-11-27: the Loader writes it at the header's +1834 segment (`DiceLog._answer_look`), `PROBE_LOOK`
clears and tests it through FS, and `PROBE_UNLOOK` sets `SHOW_TAIL` so `SHOW_WINDOW` hands the game the
tail's segment. The room it left, with the 60 bytes after it, now holds `SHADOW_OF` (a thing's shadow) and
`WAR_HIT` (a kit warrior's THAC0), moved unchanged; 3 bytes stay zeros. The Loader writes nothing between
STATS's end and +1814 but through a header field, so the code there is safe from it. The attacks-of-
opportunity branch had put its data in those 60 bytes: it goes elsewhere in the segment (told).

## Will DOSBox-X have to be a requirement?

No. DOSBox-X's advantage is only upper memory: 192 KB (CC00h-FBFFh, with the Loader's settings) against
DOSBox 0.74's 128 KB, about 150 KB with `UMBPLUS.COM`. The 64 KB segment and the 64 KB HMA, the limits
DSCLOG2 and DSCLOG's far block meet, are the same in every emulator. With the build rule counting
`UMBPLUS.COM`'s room (2), Shattered Lands' helper has about 1,000 paragraphs (16 KB) to grow into under
GOG's DOSBox, and Wake of the Ravager's has 2,800 paragraphs of upper memory and now 3.5 KB of segment.
Requiring DOSBox-X would buy about 3,000 paragraphs more for Shattered Lands only, at the cost of the
players who run the games in GOG's DOSBox (or a Linux or macOS DOSBox), and it isn't needed for any
planned work. Worth asking again only if DSCLOG nears that new limit.

## Checked

- `tests/` with both games' files: all pass. The start-up tests on the real game files: pass.
- In play ([the test log](../playtest/logs/2026-11-29-helper-memory-pass.md)): the Ravager ambush three times, old build
  against new (shadows, a see-through hidden thief, a Crusader's warrior THAC0 and a specialization hit counted);
  Shattered Lands' fountain fight with the Look box's whole description shown from the tail.
