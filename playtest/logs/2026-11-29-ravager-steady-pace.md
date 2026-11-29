# 2026-11-29: Steady pace timed in both games (Wake of the Ravager against Shattered Lands)

Under test: Steady pace (SL's `pace_pass`/`pace_draw`; the sequel's DSCLOG2 sites 233-234, ported from Codex's
`codex/ravager-map-controls`), which until now had been checked in the sequel only by the helper's own counters.
The question: does it speed up walking there as it does in Shattered Lands? Build: obsidian-edition at e3ca0e6
(2026-11-29), DOSBox 0.74-3, 20,000 cycles on the dynamic core (the Loader's "Faster" speed) in both games, so the
drawing is slow enough to lose steps.

## How

- Shattered Lands: `pens-after-arena`, `steady_pace` set with `launch.save_settings`, `PT_CYCLES=20000 sh
  loadsave.sh`, the panel hidden, `framerate.py 20` (the party walked between 40,104 and 280,104). Off, on,
  off, on, each a fresh start ([the fair way](../RESEARCH-PICTURES.md#frame-rate-and-cycles-frameratepy)).
- The sequel: `ravager-after-ambush` (Tyr's street), `RAV_CYCLES=20000 sh ravload.sh` (new: the Loader's
  speed; GOG's own is 15,000 on the auto core), off with `RAV_SKIP=pace_pass,pace_draw`, `ravframerate.py 20`
  (new: the sequel's framerate.py) walking the whole party up and down the street (130,20 and 130,170). Off,
  on, off, on, then the same again 15 s each with a recording (not in the table), then two more rounds of
  off, on, off, on in each game, because the first rounds' +10% (SL) and +7% (the sequel) looked apart.

## Results

Walking speed is the leader's map units a second while walking (the waits at a target left out). The two games'
units differ, so compare each game's off with its on.

| Game | Steady pace | Walking, map units/s (each run) | Mean | Frames undrawn/s | Steps run / lost a second |
|---|---|---|---|---|---|
| Shattered Lands | off | 99, 102, 99, 101, 101, 102 | 101 | 0 | (not counted) |
| Shattered Lands | on | 111, 108, 110, 110, 110, 110 | 110 (+9%) | 2.8-3.4 | 68-69 / 25-26 |
| Wake of the Ravager | off | 41, 40, 43, 45, 38, 40, 39, 37 | 40 | 0 | (not counted) |
| Wake of the Ravager | on | 45, 46, 45, 45, 44, 43, 44, 45 | 45 (+10%) | 2.3-9.6 | 42-57 / 6-26 |

**The same in both games**: with steady pace on the party walks a tenth quicker at 20,000 cycles (+9% and +10%
over 6 and 8 runs of each), a few frames a second left undrawn, as FEATURES.md says. The first rounds' +7% in
the sequel was noise: its runs with steady pace off spread from 37 to 45 (SL's from 99 to 102), those with it on
only from 43 to 46. Its helper's steady pace is SL's routine with the sequel's addresses: the same PACE_ALLOW (1.5
ticks a frame), PACE_AHEAD, PACE_GAP, PACE_HOLD and PACE_KEPT, the same schedule and kept list (the sequel's also
forgets the kept list after a pause). Nothing to fix.

What doesn't compare: the sequel's page flips a second (DSCLOG2's `flip_waits`) swung from 7.9 to 16.6 between
runs of the same build (the main loop's passes from 95 to 395), so they can't show what steady pace costs in
pictures there; SL's frames shown (DSCLOG's `flip_count`) held within one a second. A 70-frames-a-second
recording (x11grab, `mpdecimate`) of the second pair gave 184 distinct frames on and 105 off in 14 s, the
off run being the one with 7.9 flips a second: no sign that steady pace shows fewer pictures than off. The
sequel also counts fewer steps run plus lost (63-70) than its clock's 96 ticks: a frame after a gap of 24 ticks
or more counts nothing (PACE_GAP), and the waits at each target are in the count. Walking speed is the measure
that holds.

Water: none new (Tyr's street, as before).
