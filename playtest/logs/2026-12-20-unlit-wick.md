# An unlit wick lifting the night penalty (issue #1162), 2026-12-20

**Under test.** Codex's issue #1162: the Loader's `worldlights.profiles` took every map thing whose picture is
loaded as a light, while the helpers' `WORLD_COLLECT` (`dos/carrier_light.inc`) lets only things on the game's
draw list shine. A wick taken off the list with its record still loaded drew no light but still set the LIT bit
(80h) on a combatant beside it, which waives the moonlight or starlight penalty. The open question was whether the
draw list is the view (then a filter by it would let panning decide a shot) or the whole area.

**Build.** `origin/obsidian-edition` at 60a312dd, Shattered Lands in DOSBox 0.74 (`loadsave.sh`), Wake of the
Ravager in DOSBox (`ravload.sh`). Read only: no memory edits, nothing saved.

## What was seen

| Save | Camera | Draw list | Light fixtures (map things with a light picture) |
| --- | --- | --- | --- |
| `pens-after-arena` (SL region 41) | 1512,240 | 414 entries = the region's 410 ETAB placements + the party | torches 217, 248, 251 (picture 870): on screen, picture slot 002Ch, on the list |
| `fountain-user` (same region) | 728,1368 | 413 entries | seven fixtures (882, 206, 1033, 208, three 870), screen y down to -1074: **all on the list**, all with picture slot FFFFh |
| `ravager-after-ambush` (Wake region 50, Tyr) | the ambush | 875 entries = 867 ETAB + the party and the ambush | (no light fixtures in Tyr) |

Learned:

- **The draw list holds every thing placed in the area, in both games**, on the screen or far off it. So a filter by
  draw-list membership cannot change as the view pans.
- **The picture slot is what depends on the view**: an off-screen fixture keeps its list entry but its picture slot
  is FFFFh (not loaded), which `profiles` already skipped. A thing is off the list only when the game has taken it
  out of the area (picked up, removed by a script).
- With the fix (`worldlights.listed`, the same rule as `WORLD_COLLECT`) the live profiles in `pens-after-arena`
  were the same as without it (torches 217, 248, 251 kind 1, a bearer's lantern on thing 256), and in
  `fountain-user` a lantern bearer (thing 25): nothing changes in normal play.

Scripts: [files/2026-12-20-unlit-wick-survey.py](files/2026-12-20-unlit-wick-survey.py) (SL, run from
`playtest/`) and [files/2026-12-20-unlit-wick-ravsurvey.py](files/2026-12-20-unlit-wick-ravsurvey.py) (the sequel).

Not played: a fight at night beside a wick that a script takes away (no stock script found doing it); the unit test
`test_npc_lights.DrawListTests` covers that case in both games.

Water: no new area reached.
