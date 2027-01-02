# Stereo sound and the underground echo (Dark Sun Recompiled, both games)

What was under test: branch `claude/stereo-and-echo` in both repositories. Each effect is heard from its side of the picture, and rings under the ground.
I can't hear, so the program's `--wav` recording was measured with the music silenced in a test copy (`soundsides.py`). Right over left, in dB.

| Play | What its place asks for | Recorded |
|---|---|---|
| Shattered Lands, the fountain's ambush (`fountain-user`, area 29h), 1920x1080, party and guards right of the middle | 3.0, 2.3 | 3.0, 2.3 |
| the same fight, the view pushed right, so that the party is left of it | -5.6, -4.9, -7.9, -8.7 | -5.6, -4.8, -7.8, -8.7 |
| the script's sound 131 in it | 0 | 0 |
| Shattered Lands, Mikquetzl's temple in the sewers (`temple-open`, area 28h), the 4:3 picture (`DS_WIDE=0`) | -4.9, -6.3, -1.2 | -5.1, -6.4, -1.0, and each rings on |
| Wake of the Ravager, the volcano's fire drakes (`startat.py --rav 0x3E 36 9`), 1920x1080 | all right of the middle, 5 to 9 | all right of it, 3 to 8: the ring is on both sides |
| The same temple fight, both switches off | the same in both ears, no ring | both ears alike in every frame of 110 seconds, 31 sounds |

- Area 28h is the sewers and the temple beyond them.
- `xvfb-run` for a unit test makes `pgrep -x Xvfb` true, so a script that starts Xvfb only when none runs then gets `start_recomp.sh`'s 1024x768 screen.
- After `temple-open`, walk with `route.py 744 1160`, then 1 and Space until the fight is on.
