# 2026-12-22: hunters after dark (GPL 98 reads the clock)

The Loader's copy of Shattered Lands' wandering-foe script, played in DOSBox (stock engine, save
`selling-junk-celgor`, the clock moved with `gameclock.py`, no saves). Night is hour 23, day hour 12.

## The counted run

32 arrivals in turn, area 34 (the game's chance 35%) and area 7 (75%), eight each by night and by day, the last
foes cleared before each (`startat.py --clear`), the rolls read with `dicelog --all`:

| Area | Hour | Arrivals | Roll under the chance | Foes on the map | Rampager |
|---|---|---|---|---|---|
| 34 | 23 | 8 | 7 | 5 | (not on its list) |
| 34 | 12 | 8 | 4 | 2 | (not on its list) |
| 7 | 23 | 8 | 8 | 6 | 2 |
| 7 | 12 | 8 | 3 (4 rolls seen) | 3 | 0 |

- Night: foes on 11 of 16 arrivals; day: 5 of 16. A hit can still leave the map empty: the script gives up
  after a few squares with no room, as it always has.
- Rampagers came at night only, one at a time, here and in the runs before it. A start with every night draw
  turned (a probe, not the build) gave one Rampager for each of the two groups, as it should.
- Before the counted run, two of three night arrivals on area 7 listed two Rampagers. Foes were piling up or two
  test loops were running at once in part of that session; it did not come again in the counted run, and one draw
  gives one Rampager. The script's own two draws make a pair about one night hit in 90.
- No crash and no BAD GPL message in about 60 arrivals.

## Learned

- `dicelog` shows a script's roll by its low byte: "0-231 = 9" is a roll of 0-999 that may be 9, 265, 521 or 777.
- A plain `startat.py` jump skips the map's exit, which clears the wandering foes (script 99): they stay, and the
  next arrival rolls nothing. `--clear` runs it first.
- Never name a scratch script after a Python module (`dis.py`): every tool run from its folder then fails.

Water: none seen (no walking on these maps).
