# 2026-12-28: room in both helpers, played

Under test: `claude/helper-room-3-0-2` (from `claude/next-release` 88234a08b), where five routines moved from the helpers'
segments to their tails: Shattered Lands' marks for a walking formation and `SEG_MOVE`, Wake's `DUST_BUILD`, `DUST_UNION`
and `PAGE_SETUP`. DOSBox, a game folder and a display for each game, nothing saved.

Before the play, [the old and new helpers ran the same random cases](files/2026-12-28-helper-room-equiv.py) (2,470 of them)
with the same registers, memory and variables. `FORMATION_UNMARK` with nothing marked leaves other flags; its one caller
sets its own right after.

- **Shattered Lands**, `pens-after-arena`: the build in memory is the new one. `seg_moved` is 1 once loaded. The party walked
  round a guard three times: `fm_count` went between 0 and 4 as it should, nobody stood in the guard's feet and nobody stuck.
- **Wake of the Ravager**, `ravager-after-ambush` and `ravager-roost`: the tail is as built. Dust came up on Shadow Square's
  dirt behind the party, faded and left nothing on the ground; none on the grey cobbles, as before.
- **Leak tour**, `memtour.py`, four rounds of five areas in each game (Shattered Lands: Cliff, Collapsed Tunnel, Druid's Isle,
  2, 11; Wake: 51, 52, 54, 59, 62). Spare memory came back to the same figure in each area: 74,416 to 78,528 bytes in
  Shattered Lands, 72,368 to 74,416 in Wake (its first arrival 64,192, while the save's own area was still loaded).
- `memtour.py --rav` from `ravager-after-ambush` never leaves: the street's jumps "did not step". From `ravager-roost` it does.
- Water: none new.
