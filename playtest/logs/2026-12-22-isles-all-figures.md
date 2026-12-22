# All the redrawn Isles figures, 2026-12-22

Under test: the new sheets of 25 figures (`art/grey-isles/sl/`). Shattered Lands, DOSBox, save `selling-junk-celgor`,
`startat.py 37 65 50`, three games at a time, each with its own copy of the kit and the game. The test layouts put six
figures at a time on the giants' isle in place of its own people.

- Standing: all but the wood golem and the silt spawn were seen standing side by side, on their feet, with their
  shadows. The ruler, grey on dark ground, stands out.
- Hostile, 25 HP each, the party on Guard: every figure except the heir, who lies in bed, was in a fight. No crash and
  no missing frame.
- **The patriarch's rules record (object 78, the Sage) never attacks.** His and the Druid's pictures were tested on
  the guard's and the agent's records, by copying the sheets over in the test kit.
- **A figure on another base record than its own stops the game on entry** (`patriarch` on 84 or 55, `agent` on 84,
  with the new sheets). All maps use each figure's own record, so no map is touched. Not looked into further.
- **A test layout that takes people out must also empty `triggers`** (or keep the groups they call) and keep the
  people without a `base`, the pyre and the flower: with both gone the game stopped on entry.
- The first run's notes are in [the three figures' log](2026-12-22-isles-three-figures.md).
- Water: none seen near the camp.
