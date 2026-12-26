The scripts of [the log](../../2026-12-26-charmed-last-foe.md). Run from `playtest/`, copied there; memory edits, so never save after.

- `startfight.sh NAME POWER [ROW]`: a quick save made in the judge's court loaded, the judge woken (`judge.py`), his every power POWER
  (20 Domination, 21 Mass Domination, `forcedom.py`), the party at 400 hit points and he at 900.
- `runcharm.py SECONDS auto|pass`: Computer Control until a member is charmed, then the judge and his guards killed; `pass`: the party
  only ends its turns after that. `LEAVE=1` leaves one guard alive.
- `slcharm.py MEMBER SECONDS`: MEMBER under a charm without an end, every foe killed halfway through.
- `ravcharm.py MEMBER LEAVE SECONDS` (Wake of the Ravager): MEMBER under Controlled as a foe's power leaves it, every foe killed but LEAVE.
- `emu.py`: a stopped game run on in an emulated processor from its own memory.

The archer's: `cc_archer.py` and `cc_archer_rav.py` of [the freezes' log](../2026-12-23-fight-freezes/README.md).
`foehp.py HP` and `foehp_rav.py HP`: every foe's hit points made HP (Shattered Lands; Wake).
