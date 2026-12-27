# Red hits in fights, and a strip of old map (27 December 2026)

Daaki: "sometimes the red damage hit doesn't show up on the body", perhaps since the idle movements. Played on
Dark Sun Recompiled, 1920x1080: *Shattered Lands* from `fountain-user` (the arena guards), *Wake of the Ravager* from
`ravager-after-ambush` (the soldiers of the pass), 3.0.0 and 3.0.0 with the walk without waits (#1833).

## The red hits

- Every hit in the log reached the game's routine for the burst (SL file 8269Eh, Wake F4A31h in the program): 35 in SL and 24 in
  Wake, none skipped. The game leaves it out only for a target wholly outside its 320x200 view.
- On the window it came and went slowly: Recompiled eases the dots of a standing figure from step to step, and took in the marks over
  it. A burst stays 0.41 s and took 0.2 of them to come. Mended in Recompiled (`mark_index`, `runtime/wide.c`), not here.
- After: 14 hits in SL at full color for 0.4 s, but for two whose target stood behind the combat log; 24 in Wake, six of
  them the orange star of fire and magic, which is the game's.

## The blows' own drawings

- Not cut by the idle movements. On 3.0.0 many first steps waited 0.3 to 1.03 s in both games (28 of 89 blows in Wake); with #1833 SL
  has none, and its steps last as long as in DOSBox (15 to 60 ms each).
- `scripts`: 4,084 blow sequences of SL's files are the game's own up to their last step.

## The strip

- After the view moved in a fight, a strip of the map 32 dots off stayed beside the name box, rows 4 to 37. With the idle
  movements 212 of 1,192 looks at the live page had 1,500 dots or more that differed from the map; without them 0 of 1,232.
- Cause: the scroll's step puts back the ground under the box, moved with the view, then draws what moved. Over the combat log
  that is drawn in parts by the rectangle's routine, and that puts back the ground kept a step before. The idle movements only
  make it certain that something is drawn in each step. Seen by writing both pages at each call of the keeping, putting back and
  drawing routines (191F:075A, :07DD, :0718) through one scroll.
- After: 0 of 3,624 looks, the view scrolling some 30 times. In Wake, whose log isn't drawn round this way, 1 of 4,464.

## For the next time

- `DS_WIDE_STATS=1` writes `[wide-centre] different=N`: how far the game's page is from the program's own map. Count the
  large ones of a whole fight before and after a change of the drawing.
- `ravload_recomp.sh` can stay in the opening films when the program is busy: look at `ravr-loaded.png` before a measurement.
