# A shot in the dark at a lit target (2026-12-08)

**Under test**: Daaki's pick, "lift it if target is lit": the night's -2 to shoot (a race without infravision, in
the dark) none when the target stands in a light. Branch `claude/lit-target-shots` (on `claude/brighter-wider-lights`),
DSCLOG `7e494790`. DOSBox 0.74-3, `tofight.sh 10` (`fountain-user`, the pens' ambush, every foe Paralyzed, Ester's
turn), autosave off, nothing saved.

| Step | Seen |
| --- | --- |
| `gameclock.py 23`; `sheetbyte.py 2 0x18 1` (Ester made human) | KIT_OUTDOORS 0x70: night, dark |
| `lightprobe.py` | the Templar (thing 25) carries a lantern (profile 82h: kind 2 and the Loader's lit bit); the map shows his pool |
| Ester shoots the Templar | `THAC0 19, +4 DEX = 15`, hits AC -4 on a 19: no -2 (on 12-06, the same shot: `-2 in the dark = 17`) |
| The Templar's profile byte cleared by hand (no light, not lit), Ester's next turn | the game's THAC0 17 (hits AC 11 on a 6): NIGHT_HIT took the 2 off |

The last step is a memory edit the Loader does not undo (it writes the profiles only when its own change), so it
tests the helper alone; the dice log's breakdown then has the Loader's view (lit) and shows "+2 in bonuses = 17".
The Loader's geometry (`worldlights.lit_things`), DSCLOG2's NIGHT_HIT and the dice log's line are in the emulated
tests (`test_nighttint`'s LitThingsTests, `test_dsclog`'s and `test_ravpoison`'s `test_night_hit_lit_target`);
Wake of the Ravager not played this time. DOSBox and the dice log stopped by pid after.

**Learnt**: `lightprobe.py` now lists the things with a light and those standing in one. A leftover program from a
Recompiled run (`ravload_recomp.sh`) keeps `dsun.pid`: `session.py stop` refuses an unmanaged one, and the tools then
read that program, not DOSBox (garbage positions in `shotinfo.py`): kill it by its pid first.
