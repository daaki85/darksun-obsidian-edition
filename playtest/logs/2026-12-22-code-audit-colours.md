# 2026-12-22: the code audit's fixes seen in both games

The mod before the audit (7d9c0827) and after it (#1347, #1351 and #1352 together), side by side in two DOSBoxes,
each with its own folder and display. A jump with `startat.py` from `pens-after-arena` or `ravager-roost`; nothing saved.

| What | Where | Before | After |
|---|---|---|---|
| A guard's shield | Shattered Lands, area 23h, 60,70 | pink | [brown](img/2026-12-22-code-audit/sl-guard-shield.png) |
| Guards' quarterstaffs | Wake, area 33h, 48,83 | white | [wood](img/2026-12-22-code-audit/wake-staffs.png) |
| The Greater Earth Elemental's moss | Wake, area 36h, 85,21; object 378 given its picture for the test | pink | [green](img/2026-12-22-code-audit/wake-elemental-moss.png) |
| The Cloud Helm +3 on Gerakis | Wake, `ravsetitem.py 163 805::7` | AC bonus 3, his AC 3 | [AC bonus 4, his AC 2](img/2026-12-22-code-audit/wake-cloud-helm.png) |

Not seen: the three bags (their second picture), Reverse Winds, Turn Undead.

## Learned

- **A change to DSCLOG taken back.** `shadow_of` was to skip a figure whose cache slot equals the count at DS:1F84h (no picture
  there yet). The guard at 23h lost his shadow, three starts in three: a figure just being loaded has that slot before it
  is counted, and the floor under it is drawn only once. Before and after with one helper swapped showed it.
- **The sequel's rules need the Loader attached**: after `ravload.sh` the helper has no switches and no names of the mod's (the
  Cloud Helm was only "LEATHER", AC bonus 3 either way) till `ravdice.py SECONDS OUT` runs. Then look at another
  character and back.
- **A second `startat.py --rav` soon after the first may not move** (a talk or a fight at the new place): load again.
- Water: two basins and a jug by 85,21 in Wake's area 36h, not tried. None seen at the other two places.
