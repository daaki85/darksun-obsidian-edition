# 2026-12-07: the pause after T and after S's TAKE IT, on Recompiled

**Under test.** Daaki's two videos from the combined test build (Recompiled main run 47730292294, Obsidian 2.21.0 test
run 47731509806, Windows): T on a guard's body in Shattered Lands (the window shut, then the game "freezes" a moment),
and S at a merchant's then TAKE IT (the shop's screen stands still before the sale shows).

**The videos** (stills every frame, and the sound's level every 50 ms, with ffmpeg): after T the sound cuts to nothing
for about 0.8 s; after TAKE IT the box goes, the screen stays exactly as it was for 1.33 s (no pixel moves), then the
backpack empties and the money goes from 5,221 to 5,275, and the sound is cut for about 0.6 s in between. The S offer
itself showed no gap.

**DOSBox (Linux), `selling-junk-user`, `openshop.sh`, `selltime.py`:** S to the offer 0.07 s, TAKE IT to SB_DONE
0.08 s. **Recompiled built here** (`tools/build_all.sh <mod>/obsidian-edition`, game/ds1 a link to `$WORK/inst`,
about 15 minutes; `PT_TARGET=recomp DSUN=.../build/cmake/dsun SDL_RENDER_DRIVER=software`, `DS_WIDE=0` for
`openshop.sh`'s clicks): the same, 0.085 s. So no pause here; `holdprof.py` (the dice log with the item gate's holds
timed) showed what the sale held the game still for: **2,554 reads** in 8 to 132 ms (the stats thread's looks every
millisecond beside it), 2,087 of them `ring.unlink` walking every item list a record at a time for each of the nine
things sold. The offer: 104 reads. T on a body (`fountain-user`, `fightout.sh 120`, then the body at its picture
with the eye, or `simloot.py THING` with the wide view on): 259 to 361 reads for six to thirteen things.
`stallwatch.py` (the status record every ms) saw no stall on Linux either way, wide view on or off.

**Fixed** (claude/auto-loot-pause): while the gate holds the game still the item table is read in one go (again after
any write), the gate's writes look up no pointers, and the stats thread waits. The sale: 194 reads; a body of six: 110.
Not seen on Windows yet: Daaki's next build says.

**Learned.** The combat log panel covers the bottom right of the map at 320x240: bodies there can't be clicked; L on
the map hides it. The wide view's 320x240 window doesn't take `openshop.sh`'s clicks (start with `DS_WIDE=0`). A
video's sound tells a stall the picture can't: the game's sound cuts to nothing while it's held. No water looked for
(no new area).
