# 2026-12-22: Grey Isles content against the stock maps

Under test: what the ten Isles maps hold in play beside the game's own maps. DOSBox, the build of 193eb9a3
with every staged layout copied into `areas/sl/` (a copy outside the repository), save `pens-after-arena`,
moved with `startat.py`, nothing saved. `buildcheck.py` said NOT THE BUILD (2), `label_put` one of the two
that differed; not followed up, as no helper code was under test.

- **The market (area 36, square 72,50, 08:21)**: the stall, the rug and the wares, and the house agent
  the only person near them. Nothing sells.
- **Who moves**: `whereis.py` five times over about 15 seconds with the walk arrow up. Isles: none of 3 in
  36, none of 21 in 24, none of 10 in 16. Stock: 1 of 16 in Teaquetzl (11), 2 of 10 in the elven caravan
  (26), none of 12 in Gedron (3). Standing still is the game's own way.
- **The shaman's thanks (area 16, word 164 set to 128 in memory)**: "It was us." gave the 1,000 XP (the dice
  log's XP line, and Cermak gained a level), and no message named the award.
- **Attacking one villager (area 16)**: only that ssurran rolled for initiative with the party. The others,
  one of them two squares away, stayed out.
- Water: none seen by the market or by the shaman's fire.
