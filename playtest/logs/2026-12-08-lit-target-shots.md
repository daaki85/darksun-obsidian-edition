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
tests (`test_nighttint`'s LitThingsTests, `test_dsclog`'s and `test_ravpoison`'s `test_night_hit_lit_target`).
DOSBox and the dice log stopped by pid after.

## Wake of the Ravager

`RAV_LOADER=1 sh ravstart.sh` (a new game on the Loader's copy, DSCLOG2 `09585bd0`), the Loader's dice log by hand
(`session.py start ... dsloader dicelog --pid`), during the opening talk `ravclock.py 23` (night) and Ar'Anda's off-hand
item made a torch (`ravsetitem.py 1 22750::10`: the Loader sees it within a second, `lightprobe.py` equipment
`[1, 0, 0, 0]`). Then the Draxans' ambush. Thy'rokh (thri-kreen: no infravision) throws its Obsidian Chatchka +1 at
the same Draxan (map thing 26) twice; the party's HP raised (`ravmem.py hp=N:250`), nothing saved.

| Step | Seen |
| --- | --- |
| Round 1: the Draxan in the house's doorway, far from Ar'Anda's torch; `lightprobe.py` standing in a light `[0, 1, 2, 3, 20, 32, 38, 46]` (no 26) | `THAC0 15, +4 DEX, +1 weapon, -2 in the dark = 12`; the game: needs 10+ against AC 2, d20 17 hits AC -5: the game's THAC0 12 |
| Ar'Anda walks up beside the Draxan with her torch; now `[0, 20, 21, 26, ...]` | its pool drawn round the two (picture) |
| Round 2: the same throw at the same Draxan, now lit | `THAC0 15, +4 DEX, +1 weapon = 10`; the game: needs 9+ against AC 1, d20 16 hits AC -6: the game's THAC0 10, no -2 |

![Unlit, then lit](img/2026-12-08-lit-target-ravager.png)

**Wake of the Ravager: as wanted.** The game's own numbers (needs, hits AC) follow the dice log's line both times.

**Learnt**: `ravsetitem.py N 22750::10` (22752 a lantern) gives a member a torch for a night test, no inventory
screen needed. Terrannus's item made a Leather Staff Sling (`ravsetitem.py 4 706::2`) before the fight showed the
chance on a foe but with a barred pointer, and the click did nothing: use Thy'rokh's own chatkcha (or Ar'Anda's
sling) for a shot in the opening ambush.

**Learnt**: `lightprobe.py` now lists the things with a light and those standing in one. A leftover program from a
Recompiled run (`ravload_recomp.sh`) keeps `dsun.pid`: `session.py stop` refuses an unmanaged one, and the tools then
read that program, not DOSBox (garbage positions in `shotinfo.py`): kill it by its pid first.
