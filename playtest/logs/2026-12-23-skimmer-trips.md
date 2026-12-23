# 2026-12-23: the silt skimmer's trips between the isles

Build: branch `claude/skimmer-trips`, Shattered Lands, `pens-after-arena` in DOSBox, and in Dark Sun Recompiled with the
wide view (1290x753 window). Autosave and quick save off. The party was moved by `startat.py` and the pilot's `Skimmer to ...`
flags by `gameflags.py` (memory edits).

- **A whole trip from the talk**: `startat.py merchants 69 82`, `gameflags.py n164=2048`, a talk with the Old Pilot, answer 1.
  The ride came up, ran about nine seconds and landed on the Druid's isle at (61,79). Filmed at 15 pictures a second.
- **All five landings**, by number 166 = 0, 64, 128, 256 and 512 and a jump to `skimmer 66 49`: areas 36, 25, 37, 12 and 16,
  the flag cleared each time.
- **Back onto the craft**: from the giants' isle's shore at (60,85) a walk to the square by the craft started the ride and
  landed on the merchants' isle.
- **A save on the way** (`qsave.py 3`, one second into the ride): loaded, it went on with the ride and landed on the Druid's isle.
- **The party's places**: the leader at (66,49). After a jump the others stood at (65,49), (66,48), (64,47) or, with the
  leader facing the other way, (65,50), (65,48), (64,49). At (66,48), the first try, two of them had no open square and stood
  hidden behind the leader. They take about two seconds to walk there.
- **The silt**, measured picture by picture in four parts of the wide view: every part moves by the same 2, 4, 6 or 8 game
  pixels at once, always west, and nothing else changes in it.
- **Size**: the wagons of the wagon train (`startat.py 8 38 74`) are 64 pixels wide with wheels as tall as a man. The
  skimmer's deck is 250 long, its wheels, sunk to the hub, a little taller than one. The party stands on it in the same scale.
- **Water**: none on the ride. Each shore as before.

Traps met: a DOSBox game and a Recompiled game started from one checkout share `dos/GPLDATA.GFF`, so the second start takes the
first one's jump scripts away ("no GPL 4005", or "NOT MOVED"). Start one of them from a git worktree of its own.

**The parked craft in the wide view**: at the giants' and the merchants' isles a strip of silt lay over the deck, at `startat.py 37 60 85`
and `36 69 82` and nowhere in DOSBox. The deck was one picture 160 wide, anchored in its middle, and the game leaves out what is
anchored over 64 pixels from a view; the wide view joins several. The craft is cut in narrower pieces now, and all four shores show it whole.
Rocks stood over the bow at the merchants' east dock: open silt now.
