# Wake of the Ravager portrait review

On December 1, B was accepted for all 176 character portraits. The Loader bundle restores the shrink’s eye colours at the flagged pixels on PORTs 37, 42, 78, 102, 113, 123, 135, 155 and 159. The two symbols (165 and 178) use the Loader fallback. The review ZIP and November 30 sheets below preserve the versions Claude compared.

[Compare the nine corrected faces with the shrink and the reviewed B at 1× and 4×](img/2026-12-01-portrait-specks.png)

A is the Loader shrink. B uses the same crop, lighting and colours. Compare the 32×32 pairs at 100% zoom first. The larger sheets show where a pixel changed.

The November 30 review build enabled only Kael (54). For the other 175 character portraits, I marked the visible features on the stock art and used a local colour-sampling pass to pick small changes around the eyes, nose shadow and mouth. Between 3 and 11 feature pixels changed per portrait. PORT 165 (a triangular object) and 178 (an emblem) retain the exact shrink.

Two shrinks also carry cycled palette index 1. B replaces four such pixels on PORT 68 and eighteen on PORT 116 with the nearest fixed colour already in that portrait. All sheets use the RGN032 area palette.

## DOSBox

Kael’s opening line and Uhubito’s greeting in the caravan office were captured at 320×200 with A and B. The 14 changed pixels on Kael and the eight on Uhubito match the changed positions in the PNGs. The Shattered Lands reference is Legcrusher at the fountain.

![Kael and Uhubito side by side in DOSBox, with Legcrusher below](img/2026-11-30-portrait-touchups/dosbox.png)

## Game-size pairs

![Game-size pairs, page 1 of 3](img/2026-11-30-portrait-touchups/native-1.png)

![Game-size pairs, page 2 of 3](img/2026-11-30-portrait-touchups/native-2.png)

![Game-size pairs, page 3 of 3](img/2026-11-30-portrait-touchups/native-3.png)

## Stock, A and B at 1× and 4×

| Sheet | PORT IDs |
|---|---|
| [01](img/2026-11-30-portrait-touchups/sheets/round-01.png) | 54, 18, 23, 24, 15, 20, 8, 151, 7, 50 |
| [02](img/2026-11-30-portrait-touchups/sheets/round-02.png) | 1, 2, 3, 4, 5, 6, 9, 10, 11, 12 |
| [03](img/2026-11-30-portrait-touchups/sheets/round-03.png) | 13, 14, 16, 17, 19, 21, 22, 25, 26, 27 |
| [04](img/2026-11-30-portrait-touchups/sheets/round-04.png) | 28, 29, 30, 31, 32, 33, 34, 35, 36, 37 |
| [05](img/2026-11-30-portrait-touchups/sheets/round-05.png) | 38, 39, 40, 41, 42, 43, 44, 45, 46, 47 |
| [06](img/2026-11-30-portrait-touchups/sheets/round-06.png) | 48, 49, 51, 52, 53, 55, 56, 57, 58, 59 |
| [07](img/2026-11-30-portrait-touchups/sheets/round-07.png) | 60, 61, 62, 63, 64, 65, 66, 67, 68, 69 |
| [08](img/2026-11-30-portrait-touchups/sheets/round-08.png) | 70, 71, 72, 73, 74, 75, 76, 77, 78, 79 |
| [09](img/2026-11-30-portrait-touchups/sheets/round-09.png) | 80, 81, 82, 83, 84, 85, 86, 87, 88, 89 |
| [10](img/2026-11-30-portrait-touchups/sheets/round-10.png) | 90, 91, 92, 93, 94, 95, 96, 97, 98, 99 |
| [11](img/2026-11-30-portrait-touchups/sheets/round-11.png) | 100, 101, 102, 103, 104, 105, 106, 107, 108, 109 |
| [12](img/2026-11-30-portrait-touchups/sheets/round-12.png) | 110, 111, 112, 113, 114, 115, 116, 117, 118, 119 |
| [13](img/2026-11-30-portrait-touchups/sheets/round-13.png) | 120, 121, 122, 123, 124, 125, 126, 127, 128, 129 |
| [14](img/2026-11-30-portrait-touchups/sheets/round-14.png) | 130, 131, 132, 133, 134, 135, 136, 137, 138, 139 |
| [15](img/2026-11-30-portrait-touchups/sheets/round-15.png) | 140, 141, 142, 143, 144, 145, 146, 147, 148, 149 |
| [16](img/2026-11-30-portrait-touchups/sheets/round-16.png) | 150, 152, 153, 154, 155, 156, 157, 158, 159, 160 |
| [17](img/2026-11-30-portrait-touchups/sheets/round-17.png) | 161, 162, 163, 164, 165, 166, 167, 168, 169, 170 |
| [18](img/2026-11-30-portrait-touchups/sheets/round-18.png) | 171, 172, 173, 174, 175, 177, 178, 179 |

## Testing the full set

[Download the indexed candidate PNGs](files/2026-11-30-portrait-candidates.zip). To try them all in a disposable Loader checkout, use this ZIP as `obsidian-edition/dsloader/ravager-talk-faces.zip` and start the sequel.

The archive contains one 32×32 indexed PNG for every retail PORT. Each PNG uses PAL 1000 and only its own portrait’s fixed entries. A trial Loader build using the complete archive produced all 178 matching portrait interiors. The focused portrait tests also check the review set against the retail PORTs.
