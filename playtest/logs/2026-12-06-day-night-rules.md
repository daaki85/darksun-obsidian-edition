# 2026-12-06: the day and night rules in a fight (Shattered Lands)

Under test: mod PR #597 (branch `claude/day-night-rules`), DSCLOG 695a10e2: shots in the dark (`NIGHT_HIT`),
and the Loader's KIT_OUTDOORS bits (`daynight.header_bits`). Save `fountain-user`, `tofight.sh 10` (every foe
Paralyzed, on to Ester's turn), the slave pens (region 29h: open to the sun, `DN_SUN_MAP`). Memory edits only,
autosave and quick save off, nothing saved.

| Step | Seen |
| --- | --- |
| `gameclock.py 23` | time 3204 -> 54000, night; KIT_OUTDOORS 0x70 (night, sun map, dark; no member bit: the pens are roofed to the kits) |
| Ester (an elf) shoots the Templar (`pointer.py attack`, `click.py 240 134`) | `THAC0 19, +4 DEX, +1 Battle Dancer, +1 elf = 13`: no penalty (infravision) |
| Seneca's turn at night | `needs 67 or less (... in the dark of night) -> hidden` (the hiding rule of #596) |
| Ester's race made human (1) in memory, her next turn | `THAC0 19, +4 DEX, -2 in the dark = 17`: the game's own THAC0 in the frame is 17, so DSCLOG took the 2 off |
| `gameclock.py 12`, her next turn | KIT_OUTDOORS 0x20; `THAC0 19, +4 DEX = 15`: no penalty by day |

Not played: an undead's +1 and Turn Undead at night, and a fire cleric's cast (no undead or fire cleric in this
save); the emulated tests cover them (`test_dsclog`, `test_ravpoison`, `test_ravkitcast`). Wake of the Ravager
not played this time: its `NIGHT_HIT`, `NIGHT_HD` and `FIRE_SUN` run in the emulated tests.

New tool: `gameclock.py HOUR` (the clock to an hour, and the byte the Loader writes). DOSBox and the dice log
stopped by pid after the play. The watchdog wasn't started (a short, scripted play).
