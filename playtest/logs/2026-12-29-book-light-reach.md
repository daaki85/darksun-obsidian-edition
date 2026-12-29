# Lights as far as the Player's Handbook says (2026-12-29)

Dark Sun Recompiled, headless, wide view at 1920x1080, midnight, each run beside the same run with `DS_WIDE_GLOW=0` (the old reaches and rules).
Read with the picture: the lights the Loader found, the `BOOK` mark at FFFE4h, and who has the `LIT` bit.

| Place | With the book's reaches | Without |
|---|---|---|
| Shattered Lands, the ambush by the fountain (`fountain-user`) | three of the party stand in the Templar's lantern light; 34 attacks, none with the starlight −3; the guards shot 20 times | nobody of the party lit; 21 attacks, 12 with −3; no shots |
| Wake of the Ravager, a new game's first ambush | 49 attacks, 10 with −3 | 33 attacks, 14 with −3 |
| Shattered Lands, the elves' fire at the caravan (area 1Ah) | the fire lights 7 squares: the party and all the dancers | only the fire's own ring |
| Wake of the Ravager, the elves' fire in Shadow Square (area 32h) | the party and the dancers stand lit | the party in the dark |

The dice differ from run to run, so the counts show the rule, not how hard the fight is. The enemies gain by it too: a lit party can be shot at.

**Not seen in play**: a bonfire (the signal pyre, the gate of flames), a candle. Their pictures and reaches have tests only.

**Learned**:

- The elves' evening fires are the quickest campfires to look at, but they are put there as the party comes into the area by night. In Shattered
  Lands: set the clock to 57600, then `startat.py 0x1A 77 14`. Wake's saves start in Tyr, so leave it first: `startat.py --rav 0x3C 39 24`, then
  `startat.py --rav 0x32 33 53`.
- Headless, `startat.py --no-step` puts the triggers down and arrow keys in the program's own route make the step.
- The program must be named `dsun`, in a folder of its own: under another name the kit doesn't find it, and the game runs without the Loader's work.
