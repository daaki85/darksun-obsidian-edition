# The arena's callers move in their box (2026-12-30)

Shattered Lands, branch `claude/announcer-moves`. Daaki's film of the arena on Dark Sun Recompiled: the crowd on both sides moved and the
Announcer between them didn't.

**The cause**: he is no figure. Object 1203 (picture 1860, 64 by 63) is the stone box with him painted into it, one frame and no script.
Papan's picture, laid over him after the war, had one frame too.

**First try, still at rest**: with new frames and a script in the copy, he stood still after loading `arena-celgor-user`, and again on
entering the arena from `pens-after-arena` (a save with the arena visited). His map thing had our script (-21860), step 255 and the flags 10h, without
the "running" bit: the save keeps a thing's flags and step, and takes the script from the object. The crowd runs since `show` sets it down anew. The Loader
(`idle.Waker`) begins such a round now.

**Seen after**:

- DOSBox, `arena-celgor-user`: moving within a second of the load; the crowd as before. `framerate.py 12 130 190 190`, twice each: 14.0 and
  13.5 frames a second with it, 12.4 and 11.4 without. The picture memory (`poolfree.py`) is near full either way (3 to 5 KB free).
- Recompiled, wide view 1920x1080, the same save: all six of his frames, the hand in the air among them, beside the crowd.
- Papan (`gameflags.py 138=1`, her talk, out with `startat.py 41 100 27` and back with `startat.py 42 30 12`): she breathes and looks to both
  sides, 14 seconds filmed. No green dot of the Announcer's under her in any of the frames looked at (6 a second).
- The first bout begins as before: the Announcer's words, the initiative, the first turn.

- Saved with it (`qsave.py 1`) and loaded again: he goes on moving.

**Not played**: a bout to its end.

**For the kit**: `loadsave.sh` on Recompiled at its small window stopped at the title here (its clicks were missed). With the window made
1930x1113 on a display of its own (`PT_DISPLAY=:56`), held clicks at (960, 620), (800, 295) and (1425, 300) load the first slot.
