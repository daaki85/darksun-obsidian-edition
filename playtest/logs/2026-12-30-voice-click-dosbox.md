# 2026-12-30: a click ends a voice in DOSBox too (Wake of the Ravager)

**Under test**: branch `claude/voice-click-dosbox` on `claude/release-3-0-5` 9e6ef7598 (DSCLOG2 ac657c8a), and Dark Sun Recompiled's branch
of the same name on `claude/release-0-3-5` e54dbb1, built with it. Save `ravager-roost`, the Verini Temple's hall (area 3Eh).

| Check | DOSBox 0.74, 640x480 | Recompiled, 1920x1080 |
|---|---|---|
| SPCH53 (15.5 s), clicked 6 s in | the text box within half a second | the same |
| The box after that click | up until the next click, 11 s later | up until the next click, 9 s later |
| SPCH54 (30.3 s), clicked 4 s in | the text box within a second | the same |
| SPCH56 (145 s), clicked 6 s in | the text box within half a second | the same |
| The scene after the long voice, clicked on | plays to Chander's talk | plays to Chander's talk |
| SPCH53 left alone | the box when the voice ended | not played again |
| Arrows while a voice plays, the mouse moved | one, the game's own, standing still | one, following the mouse |
| The opening's narration | the arrow follows the mouse, a click 14 s in ends it | not played (its code is as before) |

The entry lists for the new helper converged in the first round. The helper's code moved, so Recompiled also played two rounds of a fight at
Kalaobuta's (`ravager-after-ambush`, area 32h, square 91, 13) and a rest at the Roost's ring, with the dice log on. Its output has no "no function".

Shattered Lands needs nothing: it has no `SPCHn.VOC`, and its longest sound is 24 KB, two or three seconds.

Not tried: DOSBox-X, and a controller.

**How**: `RAV_SOUND=1 ravload.sh ravager-roost`, `startat.py --rav 62 60 47`, then the same with `--run 14054000d3` (SPCH53, then 54) or
`--run 14085900d3` (SPCH56). The scene has to be clicked to its end before the next `--run`, or the party can't step into it.
`ravstart.sh` and `build_all.sh` both write the mod's `dos` folder: don't start DOSBox while Recompiled's mod build is being lifted.
The Roost's ring without the walk: `startat.py --rav 0x32 125 90`, right-clicks until the eye shows, and the ring at game 257, 45 (`DS_WIDE=0`).
A fight on Recompiled: at square 91, 13 right-click once for the sword, then click a Draxan's body. The key 2 doesn't choose the sword there.
