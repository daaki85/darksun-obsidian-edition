# 2026-12-27: Celgor drawn as himself on Dark Sun Recompiled

**Found** while the manual's pictures were compared with the games (branch `claude/first-evening`): the manual shows Celgor in his grey mantle in the slave
pens, and the game showed the stock Defiler, an old man with a white beard. Build: Dark Sun Recompiled `claude/second-patch` 2da4f73 and the mod at
7b7cba775. Save `selling-junk-celgor` with flags 760, 761 and 762 at 0 in memory, never saved.

**Cause:** his thing (30, object 1000) kept picture 2123 with number 138 at 5. `celgor.figure_in` wanted the copy's picture 3150 to be the Loader's own byte
for byte. Since 3.0.0 the copy for Dark Sun Recompiled has the frames of figures that move while they stand (`idle.py`) after a picture's own: 30 frames and
15,707 bytes in place of 15 and 7,750. So the answer was no on every pass, and the 14 MB copy was read again each time. DOSBox's copy has no such frames,
and he was right there.

**Mended:** `idle.grown_from` knows a picture with frames added after its own. The first 15 frames of the copy's 3150 are his, dot for dot, and its 30
frames have the sizes of the stock Defiler's 30, so the Defiler's steps, which his thing keeps, fit.

**Seen after it**, with only the dice log started again (picture: [before, after, the show, his walk](img/celgor-figure-recompiled.png)):

- The pens at 4:3 and in the wide view: himself within a second, also right after a load. 60 pictures in a row: he breathes and looks about, with nothing
  of the old man between. His Look box (LEVEL 10, HP 45/45, AC 3, THAC0 14), his talk and his shop are as before.
- A new game's opening show in the wide view: himself while he fights and casts. Celgor won. He walked up to the party in his own figure and
  said his line at the gate.
- **Left:** in the wide view he stands in the yard as the old man for as long as the Announcer's box "The rampager falls!" is open. The script puts him
  there and opens the box in one go, so the dice log can change him only once it closes. The 4:3 picture doesn't reach that far down. A beat between
  the two in `celgor.with_show` would mend it.

**Tests:** `test_celgor_figure.py` and `test_idle.py` (copies made from both games' files, moving and still).
