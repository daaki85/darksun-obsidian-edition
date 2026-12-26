# Memory pass, 22 December 2026

Both games, on DOSBox and Dark Sun Recompiled, with all ten Grey Isles maps in. No leak was found in either game, the
helpers or the Loader. Five faults in our own code were found by reading it, and are fixed. The limit to plan for is the
picture tiles of a new map: the Collapsed Tunnel uses all 255.

Mod `e1683c09`, Recompiled `44bcf95`; helpers DSCLOG `ad4eded8` and DSCLOG2 `62c5c3f1` (not changed by this pass).

## Fixed

| Where | What could happen |
|---|---|
| Loader, `celgor.py` | Celgor's show in the arena could write past the game's table of 192 effects, or undo an effect the game changed at that moment |
| Loader, `kurzakdoor.py` | With the map away for a moment, the door's square was looked for, and could be written, in DOS's own memory |
| Loader, `ravlog.py`, `heapcheck.py` | Not a fault but a gap: Wake of the Ravager had no low memory warning and no memory in its crash report. It has both now |
| Recompiled, `wide_screens.c` | The wide view's item box wrote past its 18 rows for an item with very many properties. Shown with made-up lines; no item in the games is known to do it |
| Recompiled, `sb.c` | The end of one block of sound could cancel the next, and that sound then stopped |
| Recompiled, `audio.c` | The game's writes to the sound card and the sound device's reading of them ran at once with nothing between them |

None of the five was seen in play. All but the last have a test; Recompiled's two were tried on the old code and
fail there.

## Every map, again and again

`startat.py` took the party from map to map and the game's memory was read after each arrival. "Spare" is DOS's memory
after the game and the heap's free blocks, in bytes, with the map open.

| Game | Arrivals | Maps | Spare after an arrival |
|---|---:|---:|---|
| Shattered Lands, DOSBox | 183 | 40 | 82,624 to 90,816 |
| Shattered Lands, Recompiled | 104 | 37 | 189,152 to 194,272 |
| Wake of the Ravager, DOSBox | 75 | 17 | 68,960 to 75,440 |
| Wake of the Ravager, Recompiled | 59 | 12 | 233,184 to 246,496 |

- **No map had less each time.** Most of Shattered Lands' maps gave the same figure to the byte in rounds 1 and 6; the
  rest moved up and down by at most 5 KB, by what the map before had left loaded. With a menu or a fight's box up the map
  is away, and more is spare (up to 164,528).
- **Wake of the Ravager's five maps with nothing on arrival** (51, 52, 54, 59, 62), six rounds in DOSBox: the same spare
  memory to the byte from the first round to the sixth. On Recompiled it was the same to the byte from the third.
- No effect was left over, and the picture slots stayed within 7 of the first round's on every map.
- The heap had no free piece on the map: nothing is broken up.
- **Wake of the Ravager's lowest** was 53,952, for a moment as the inventory opened. The warning comes at 24,576.
- **The Loader's log**, attached the whole time: 70 MB at first, 76 MB after 45 minutes, and level for the last ten.

## The limits, with every Isles map in

| Limit | Most used | Of | Where |
|---|---:|---:|---|
| Picture tiles of a map | 255 | 255 | Collapsed Tunnel (Giants' Isle 252, Tribe's Village 251, Merchants' Isle 250) |
| Draw list | 878 | 1,250 | Druid's Isle |
| Picture slots | 226 | 300 | Shattered Lands' area 11; 259 in Tyr |
| Picture store, bytes | 311,120 | 741,376 | Giants' Isle |
| Triggers | 56 | 200 | |
| An Isles map's own routine, bytes | 7,945 | 8,192 | Druid's Isle |
| A script, bytes | 11,120 | 11,776 | Shattered Lands' script 78 (Laussa); the Loader stops at 11,376, so 256 are left |
| A script in the sequel, bytes | 9,999 | 11,776 | script 248 |
| Saved numbers | 35 | 47 | Shattered Lands (12 free); all 41 are free in the sequel |

A new map that borrows much scenery will meet the tiles first.

## The helpers' room

| | Shattered Lands | Wake of the Ravager |
|---|---:|---:|
| Segment free, bytes | 896 | 2,720 |
| Past the margin the tests keep | 640 | 672 |
| Upper memory kept, paragraphs | 8,829 of 9,718 | 6,701 of 8,182 |
| Upper memory to load, paragraphs | 7,207 of 8,182 | 6,418 of 8,182 |

Recompiled's memory test (Ester's Curse in the fountain fight): 139,952 bytes left after its reserve, where 2,048 are
needed. It was 144,048 before the helper grew.

## The area editor

Its undo list held 40 whole copies of the map: 151 MB for the Merchants' Isle, and a third of a second at each step. Steps
now share what they didn't change: 5 MB, and about a millisecond. (Found by the day's code audit.)

## Left as it is

- `dsclog.asm`'s `shadow_of` compares with `ja` where `jae` is right, so it could read one slot past its last. No way to
  reach it was found. For the next change to the helper.
- `dsclog2.asm`'s `fl_look` uses GS after a call to the game without keeping it. No fault from it is known.
- Recompiled's UltraSound code doesn't check that memory was given, and a block given back twice would reach the game's
  own routine. No sign was found that either game does that.
- The Loader reads every save again every three seconds (about 5 ms for 40 saves). Slow, not a leak.

## Not covered

DOSBox-X (none was to hand; its memory is DOSBox's and more). The sequel's areas 1, 50, 56, 58 and 67 only once or not at
all, as a scene, a talk or a fight starts on arrival, and 63, where the volcano erupts. Hours of play in one sitting.
