# 2026-12-22: the memory of both games, map after map

Under test: every map's memory, all ten Isles maps in, for the [memory pass](../../reports/memory-pass-2026-12-22.md).
Saves `pens-after-arena` and `ravager-roost`; DOSBox and Dark Sun Recompiled; the tool is `memtour.py`, made from this
play. Autosaves off, nothing saved.

- **Shattered Lands**: 287 arrivals in both programs, up to 6 rounds. Each map's spare memory came back to the same figure.
- **A woman warns the party** on arriving in area 5 at (75, 83), but only from the second visit. The
  next jump then "did not step". Her talk's last answer closes it.
- **Fights on arrival**: area 4 at (45, 86) and area 28 at (112, 54), some rounds. `fightout.sh` ended both.
- **Wake of the Ravager**: areas 1, 50, 56 and 67 open a scene or a talk on arrival, 58 is the mind flayers' talk and
  fight, and air elementals beat the party in 66. Area 63 (the Volcano Core) turned red and then black: the volcano
  erupts within seconds unless `--long 13=14000` is given.
- **A jump's first step may run nothing in the sequel** ("NOT MOVED", areas 51, 57, 59, in both programs). Each try after
  it failed too, as the leader then stood in the box of the try before, and eight trigger records went each time till
  none was free. `startat.py` now takes its old boxes away first, and a few steps off before the next try works.
- **The sequel's memory watch** with the new log attached: no false warning.
- Water: none new.
