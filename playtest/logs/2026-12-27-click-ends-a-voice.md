# 2026-12-27: a click ends a voice in Wake of the Ravager's spoken scenes

**Under test**: branch `claude/click-ends-a-voice` on `claude/second-patch` 62587a85f, one patch (`voice_wait`), and Dark Sun
Recompiled's `claude/second-patch` adeb9ad lifted anew. Party at the Verini Temple (a playtest save, area 3Eh).

| Check | Recompiled, 1920x1080 | DOSBox 0.74 |
|---|---|---|
| The meeting, from the walk-in to its end | played whole; SPCH53, 54 and 56 (15.5, 30.3 and 145 s) each clicked 6 s in: the box 0.7 s later | from its second part on, by script (GPL 211 at 1344) |
| A short voice (SPCH53) left alone | the box after 15.9 s | the box when it ended |
| The same, clicked | the box 0.7 s after the click | the box 0.6 s after |
| The long voice (SPCH56), clicked 4 s in | as above | the box 1.4 s after |
| The box after the click | still up 4 s later, each time | still up 4 s later, each time |
| The arrow | one, over the whole wide picture | the game's own stays where it was; a second one follows the mouse |
| "no function" in the program's output | none | |

**The second arrow is ours**: the same voice in DOSBox without `voice_wait` shows the game's own arrow alone. So the patch is for
Dark Sun Recompiled only (`ravager.RECOMPILED_ONLY`), and DOSBox plays the voices as before. A mend in DSCLOG2 (no arrow drawn when
the way back is this wait's) worked in DOSBox, one arrow and the click ending the voice; it takes the segment's last 48 bytes and
is for a later release.

Not tried: a controller's button (it is the program's click), the key (none ends a voice: DSCLOG2 has no room for it), DOSBox-X.

**How**: `startat.py --rav 62 60 47 --run 14054000d3` in the temple's hall calls GPL 211 at 1344 (SPCH53; 2137 for SPCH56).
DOSBox was run with `RAV_SOUND=1`. A tool that reads Recompiled's symbols (the map's place on screen) needs them read again after
every build: with old ones the clicks land beside and the party looks stuck.
