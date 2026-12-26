# 2026-12-22: the kank, the giants' side walk, their chief and the heir's bed

The redrawn figures of `claude/heir-in-bed`, in DOSBox (stock engine, 320x240). The fights were filmed as in
[figures on film](../PLAYTESTING-FIGHTS.md): the party on Guard, the foes kept alive, each picture checked pixel by pixel.

| What | Shattered Lands | Wake of the Ravager |
|---|---|---|
| Kank, walking and biting every way | Far Sands, five in a fight: every picture drawn | a test map in Tyr, five in a fight: every picture drawn |
| Giants, side walk | Far Sands: the legs pass each other, club arm against them | the same |
| Giants' chief | Far Sands, five in a fight; and on the giants' isle (37), where he talks | not offered there |
| Heir in bed | the outpost's sickroom (24): he turns over, lies still for some seconds, turns again | three on the test map: the same |

Where nothing stood in front of a figure, every pixel was right. The bites and swings towards the viewer are always partly
hidden by whoever they hit (64 to 90% of their pixels seen). In the sequel the giants didn't swing upwards in these fights.
The hurt and fallen pictures weren't drawn by either game in these fights.

## Learned

- **A copy of the repository for a test must be whole**: new `isles.py` over an older copy's other modules stopped
  Shattered Lands on entering the area ("The game stopped with an error").
- **`LEFT_OUT` first when an area jump kills Wake of the Ravager**: the map had been left out of the start, and the jump
  went to an area that wasn't there. `ravager.prepare` alone and `areas.LEFT_OUT` say why in ten seconds.
- **After `ravload.sh` the window isn't at 0,0**: a grab of the screen's corner is black and never changes. Move the
  window, or grab at its position.
- **A figure that only lies there** can loop: SCMD slots 0 (FFFFh after the first in the sequel), steps with a wait and
  flag 0, the last step's flag 1.

Water: none new.
