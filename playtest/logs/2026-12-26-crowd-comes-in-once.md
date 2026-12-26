# The arena's crowd comes in once (2026-12-26)

Shattered Lands on Dark Sun Recompiled (602dd82, wide view 1920x1080 and `DS_WIDE=0`), the save `arena-celgor-user`: the party at
the arena's gate in its first bouts, the old Announcer in the box.

**Seen before**: the two groups in the gallery took turns vanishing, each for some 0.7 seconds, and neither ever moved. It was so in
the wide view and in the original 320x200 picture, by the live page as well as by the wide map's passes.

**Not the cause**, each checked:

- The wide view: the game's own picture had it too.
- The picture memory (60,000 bytes for a view, `poolfree.py`): the game lets old pictures go and loads each again as it draws.
- The 300 picture slots (64 taken) and the 320 places for things on the map (some 65 taken).

**The cause**: the map's list of things (DS:6690h) held only one of the two strips at a time, in turn, in a round of about 57 ms, and
each place's record was cleared and made again. GPL 2, the arena's own script, is run again on every pass of the game's loop until the
party steps out, and the layout's hook at its first command holds `show Crowd`: 5Eh took each strip off the map and 25h set it down
again, on every pass.

**Mended**: `show` sets a picture down only while it is off the map (SSI's distance is then 999, the test `gone` uses). A flag beside
the hook was tried first and has no room: GPL 2 is some 40 bytes short of the 11,376 a script may have, and the arena, with every map that
needs it, was left out of the game without a word in the kit's start (`areas.LEFT_OUT` has the reason).

**Seen after**, with the same save: both groups in for as long as the game ran, and both went through all their frames, two of a kind
every 0.09 seconds. By day, at dusk (19:00) and at night (22:00).

**The new pictures** (branch `claude/arena-crowd-art`, 30 KB in place of 13.5 KB for the two): the same save on Recompiled, by day, at
dusk and at night; down to the pens and back up (`startat.py`), both groups still in; and in DOSBox. There, standing by the gate for
14 seconds at a time (`framerate.py`), 11.3 and 11.6 frames a second with them and 10.9 twice with the old ones: no slower. The
picture memory is full by the gate with either.

**Not played**: a bout with the new pictures, and Papan's call after the war. `show` runs the same two commands there as before.
