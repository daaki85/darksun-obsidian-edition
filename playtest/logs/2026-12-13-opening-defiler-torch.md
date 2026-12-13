# 2026-12-13: the opening show's Defiler drops a torch

**Under test:** Daaki's ask, a lootable torch on the Defiler (Celgor) the Rampager kills in the arena's opening
show (`npclights.SL_SHOW`, branch `claude/opening-defiler-torch`).

**Found first** (a probe of the combatants through a new game's show): the Defiler is creature 6, object 296,
side 1; the party's leader stands on side 4 (`rings.SIDE_NEUTRAL`) for the whole show, and `rings.enemies` counts
the Defiler, the Rampager and the sligs as foes. In the arena's own bouts the party is on side 1. So the rule is
keyed by area 2Ah, object 296 and the leader on the neutral side (296 is the champions' Defiler's and Kalzith's
object too).

**The play:** `start.sh` (autosave and quick save off in settings.json), `topartyfight.sh` (the show: 3 rounds,
the Rampager killed the Defiler), then at once `bodyitems.py`: Celgor's body (thing 306) holds item 7 Bone
Dagger and item 29 Torch (type 162). `fightout.sh` and `arenawaves.sh` (every wave, N to the question), then
`walkto.py 500 400`, `pointer.py look`, a slow press on the body (screen 86, 124): the loot box shows the dagger
and the torch. T: "Gerakis takes Bone Dagger, Torch"; `carried.py Gerakis`: Torch in his pack (list 0Ch).

**Water:** none new (the arena, seen before).

**Wake of the Ravager:** its opening (the Tyr ambush) has no show fight and no Defiler; its Draxans' band
torches already drop (`RAV_BANDS`).
