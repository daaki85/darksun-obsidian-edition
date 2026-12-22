# All the redrawn Isles figures, 2026-12-22

Under test: the new sheets of 25 figures (`art/grey-isles/sl/`, and `wr/` for the 15 the sequel has). Shattered Lands, DOSBox, save `selling-junk-celgor`,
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
- The giants' loincloths melted into their skin on the dark ground; repainted and seen again, both giants.
- Water: none seen near the camp.

## Wake of the Ravager

Save `ravager-roost`, `startat.py --rav 53 76 88`, on a copy of Tyr: `playtest/areas/tyr.json` put in
`obsidian-edition/areas/wotr/` with the figures added.

- All 15 were seen standing. The matriarch's grey hair vanished into the paving, so it now has the blue greys.
- Hostile, 40 HP each: the giant, ruler, doppelganger, patriarch, warrior, agent, guard and tribe chief fought a
  party driven by `ravfight.py tabfight` for 95 s. No crash and no missing frame. The last two foes still stood.
- **A region holds 48 people and things that act.** Tyr's own fill most of that, so the later ten figures never
  appeared. Take the stock people out of a test layout with `[index, null]` rows in `objects`.

## The third pass, all 35 figures

Daaki asked for giants closer to Gilad, more of the game's own shading in the rest and a new take on the ten
figures left alone before. Shattered Lands on the same giants' isle camp, `startat.py 37 65 49`; Wake on the Tyr copy.

- Standing in Shattered Lands: the ten new ones, the giant, captain, guard, Druid, warrior, Dirssa, wood golem and silt spawn. All
  stand on their feet with their shadows. The others changed only their shading on the same outlines.
- Fighting in Shattered Lands: silt runner with spear, silt leader, kank, salt guard, wall-walker, silt spawn, wood golem, giant and
  giants' chief. The giant now lifts his club and strikes in the body he walks in. No crash and no missing frame.
- Wake: giant, wall-walker, kank, floater and erdlu seen standing; giant, wall-walker and kank in a fight (`ravfight.py tabfight`).
- A lone foe three squares or more out of the party's sight does not start a fight: place it within three squares.
- The recorder's grabs tear now and then (a striped or black frame). The next grab is always whole.

## The fourth pass

Daaki kept Codex's wall-walker and floater and the second pass of the doppelganger and ruler, and asked for a new Druid
and sick crewman. Same camps as above.

- Standing in Shattered Lands: Druid, sick crewman, doppelganger, ruler, wall-walker and floater. In a fight: the Druid (on the
  agent's rules record), doppelganger and ruler. No crash and no missing frame.
- Wake: Druid, doppelganger, ruler, wall-walker and floater seen standing. The Druid's green cape came out brown with the ramp the
  other figures use, so his sheet there has that game's own greens (113 to 117), seen again. The sick crewman is not in Wake.

## The wall-walker and the floater once more

Daaki asked for another try at both, closer to Codex's. The shapes, poses and foot points are now Codex's to the pixel, and only
the light inside them is new.

- Shattered Lands: both seen standing, then in a ten-round fight until both fell. No crash and no missing frame.
- Wake: both seen standing. The floater's pinks have their own ramp there (209 to 211), as the common one turned them orange and red.
- After the machine restarts, a stale `/tmp/.X61-lock` keeps a test display from starting: remove it when no Xvfb has that number.
