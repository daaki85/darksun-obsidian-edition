# Helper memory before world and NPC lighting

The control is the held lantern-slot tip, `d0d25786`. The moved helpers are
`DSCLOG.EXE` MD5 `0eb5e358` and `DSCLOG2.EXE` MD5 `175b65bc`. See the
[memory report](../../reports/memory-pass-2026-12-03.md) for the assembled limits
and estimated lighting costs.

## DOSBox 0.74-3

On Shattered Lands, the slave-pens save `pens-after-arena` loaded into region
29h at (1672, 344) with the map open in a 320×240 window. `buildcheck.py` matched
all 127 vectors and the loaded code and tables. `fountain-user` loaded at
(888, 1512) and the ambush reached combat on turn 3 after dismissing messages.
`selling-junk-user` reached Kalzith’s SELL window with Gerakis selected, checked
against the screen capture and the closed map flag.

On Ravager, `ravager-after-ambush` loaded the party on the Tyr street.
`ravtail.py` matched the helper’s F1Eh tail offset, signature and tables. The
sequel uses the playtest kit’s `dosmem.py` for the same MCB measurement because
`memaudit.py` assumes Shattered Lands’ header and map locations.

| Build and state | Largest free UMB (bytes) | Total conventional DOS free (bytes) | Largest conventional free block (bytes) |
| --- | ---: | ---: | ---: |
| Shattered Lands, #556, pens map | 19,456 | 97,008 | 95,936 |
| Shattered Lands, after, pens map | 19,440 | 97,008 | 95,936 |
| Shattered Lands, after, fountain ambush | 19,440 | 93,952 | 93,888 |
| Shattered Lands, after, Kalzith’s shop | 19,440 | 126,704 | 121,536 |
| Shattered Lands, after, Ester’s spell picture | 19,440 | 97,008 | 95,936 |
| Ravager, after, Tyr map | 57,264 | 69,376 | 69,312 |
| Ravager, after, opening ambush | 57,264 | 66,304 | 66,240 |

The Ravager combat sample came from a new game’s Tyr ambush. After the
opening talk, the sequel’s combat flag was set and creature 27 had the turn.
The resident helper’s tail tables matched the assembled build.

Shattered Lands’ quick-save request wrote slot 1 (85,680 bytes). Quick load
returned to the slave pens at (1672, 344).

## DOSBox-X 2026.12.01

Built the Linux SDL2 emulator from tag `dosbox-x-v2026.12.01` and used the
Loader’s memory-file configuration. The pens map and fountain ambush were
sampled at 20,000 cycles. The SELL window showed Kalzith and the original party’s
inventory. The read used that run’s guest memory file. Ravager loaded the Tyr
save and reached the opening ambush in a separate fresh game.

| Game and state | Largest free UMB (bytes) | Total conventional DOS free (bytes) | Largest conventional free block (bytes) |
| --- | ---: | ---: | ---: |
| Shattered Lands, pens map | 59,376 | 94,880 | 94,880 |
| Shattered Lands, fountain ambush | 59,376 | 94,880 | 94,880 |
| Shattered Lands, Kalzith’s shop | 59,376 | 124,576 | 124,576 |
| Shattered Lands, Ester’s spell picture | 59,376 | 94,880 | 94,880 |
| Ravager, Tyr map | 97,200 | 67,232 | 67,232 |
| Ravager, opening ambush | 97,200 | 66,208 | 66,208 |

For the spell, the disposable fountain fixture held the visible foes to keep
Ester’s casting from being interrupted. The capture shows the picture on the
map at the point of the audit. The fixture was discarded without saving.

In Ravager, the Tyr party saved to slot 2 as MEMORY PASS (51,771 bytes).
Walking changed the observed party position from (1250, 1380) to (1248, 1364).
Loading slot 2 returned it to (1250, 1380). On the loaded map, Thy’rokh’s
Cure Light Wounds raised Terrannus from 1 to 8 HP and used one first-level slot.
In a separate run, the party followed the west street to Notaku’s stall at
(304, 932). The Look box identified Notaku. His dialogue route 1, 1, 3, 2
opened the shop with Thy’rokh selected, and the live item list identified
Notaku as merchant thing 33.

## Recompiled

Shattered Lands loaded the same slave-pens save, at (1672, 344) in region 29h.
The map flag was 1. `memaudit.py` found **62,848 bytes** conventional memory free,
all in one block. Ravager loaded the Tyr save in region 32h, leader square
(77, 86), with screen state 1. Its MCB chain had **74,832 bytes** free after
the game in one block. Neither game had free space in its own heap in these
samples. The saved entry lists are in [Recompiled draft #75](https://github.com/daaki85/darksun-recompiled/pull/75).

Shattered Lands’ RECALL regression passed. The first Ravager startup test
captured the cinematic at 72 seconds, which failed the fixed-time Tyr
comparison. A rerun with the same inputs in an isolated game folder captured
Tyr’s opening dialogue at 72 seconds. It differed from the reference by 0.03%
of pixels, within the test’s 12% tolerance. Both helper entry lists include
the interior entries from the startup runs.

## Running the checks in Cloud

The initial `/proc/PID/mem` open failed in the command sandbox. The approved
live runs used the test emulator’s PID from its own work folder. Separate
displays and PID files prevented a stale or unrelated emulator from supplying
a sample.

The DOSBox-X slave-pens run showed why the build check should read
`PUFF_DRAW_FAR` itself. Its fixed-length read from the resident stub
reached live dust state that had already changed after loading the save.

## Recompiled conventional-memory cutoff

Tested the combined memory and radius helpers (`12ebb987` and `c6fabe05`).
For Shattered Lands, copied a built `ds1o/image.bin` and lowered the
conventional-memory ceiling by changing the little-endian word at offset
`16 * psp_seg + 2`, where `psp_seg` comes from `layout.json`. The helper,
overlays and game files stayed the same. Loaded `fountain-user`, dismissed
the ambush dialogue, and took the measurements with `memaudit.py`. “Free”
is the free DOS MCB, which was also the largest free conventional block.

| Guest conventional ceiling | Result | Free during ambush | Free with overhead map up |
|---:|---|---:|---:|
| 592,544 B | Fountain ambush, overhead map and return | 30,080 B | 113,024 B |
| 567,968 B | Fountain ambush, overhead map and return | 5,504 B | 88,448 B |
| 567,920 B | Fountain ambush, overhead map and return, Curse animation | 5,456 B | 88,400 B |
| 567,904 B | Startup refused, reporting another 16 B needed | — | — |

The lowest verified ceiling was **567,920 B**, one 16-byte paragraph
above the failed run. The game stayed in active combat with 29 living
opponents listed by `foepos.py`. After opening and closing the overhead
map, advanced to Ester, opened USE, and cast Curse at the Templar.
The frame sequence shows the purple spell picture. The free DOS block
sampled at the cast was **4,432 B**. The visible opponents were held
using the playtest kit during turn setup. The fixture was disposable.

The 567,920 B ceiling is specific to this image and fixture. The
**62,848 B** free with the regular pens map open remains the baseline
for evaluating future Recompiled regressions. The overhead map releases
most of the ordinary map’s allocations while it is displayed.

## Ravager startup replay

The same widened roster, input timings, test clock and combined helper
reached the Tyr reference at 71 seconds with a freshly unpacked CD and
67 seconds with the CD reused. Each matched within 0.03% of pixels. The
host does CD extraction before it starts timing the replay. The observed
difference does not isolate the cause of the first run’s slowdown.
The CI case now checks the Tyr reference at the end of 105 seconds and
keeps its menu and cinematic checks. The local combined Recompiled
`mod-recall` and `wotr-mod-start` cases both passed.
