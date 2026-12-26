# 2026-12-22: Merchants' Isle's new layout

Under test: the staged isle (area 36) on the game's own cliffs and area 11's sand, branch `claude/merchants-isle-relief`.
DOSBox, every staged map copied into `areas/sl/` for the test and taken out after. Save `selling-junk-celgor`.

- **On foot, by day**: `startat.py 36 30 39` (the halfling stair), then `route.py` to the market (45,44), the house's gate
  (63,34), the house agent (72,44), who stops the party to talk, the warehouse (88,45), the east market (80,55) and
  the pier's foot (62,66).
- **On foot, at 23:00** (`clockset.py 140400`, and `gameflags.py n164=2` for the house's job): down the pier to (62,74),
  where the raid strip starts the fight. Fought out with `fightout.sh` (the raiders at 1 HP): all six died and the
  party could reach every one. Then back up the pier to (61,70), and the last raider spoke.
- **The strip for the raider's words now crosses the whole shore**, (48,71,26,1). With `n166=1` and `n167=6` it spoke at (64,71), on
  the beach beside the pier.
- **By day**, `startat.py` to (30,39), (63,33), (88,44), (61,66), (69,83), (119,57), (24,47) and (23,8), behind the barracks.
- A picture right after `startat.py` can show another place when the pointer rests near an edge: the view follows
  the pointer. Put it in the middle first (`xdotool mousemove --window W 160 200`).
- Water: none new. The jars by the stalls and tents are scenery.
- Not played: the traders' talks (the text is unchanged) and the wade to the village. Not run in DOSBox-X or the recompiled program.
