# Six small finds in Draj and the Grey Isles, played

Mod: `codex/draj-isles-small-finds` (107f3651e) on `claude/followers-step-aside`. Dark Sun Recompiled 700e596, lifted for it, wide view
1920x1080, started as a player starts it. Shattered Lands only.

| Fix | What was seen |
|---|---|
| Draj's silk crates | Crate for all three (villa 82,60; market 73,78 and 73,79). The villa's still opens on the silk |
| Ssurran Young in the pens | Level 2, HP 9/9, AC 4, THAC0 19 |
| The sinkhole | Smooth silt. Without a ranger or druid the party falls in once at row 59 and isn't told before. With a druid it is spotted at column 8. Either way the hole then shows, and stays after leaving, saving and loading, also in saves of 3.0.0 that had been to the village or had found it |
| The Druid's brew | All four ways ("We'll wait" with and without "Have you ever made it before?", the boy alive and dead): the rest is eight hours and the cure is given |
| The tunnel's warning | Once in four crossings, and not after leaving and coming back |
| The Watcher's jars | In sight at (97,61), Water Jars, and the party can drink |

**Saves made in 3.0.0** (DOSBox, the released tag): in the Collapsed Tunnel, the outpost's pens, the tribe's village, the Druid's isle and Draj's
market. All load. An area already visited keeps its things as they were saved: the old jars ("Well", behind the rock), the young with 30 hit
points, "Chest" on the market's crates. Texts, flags and the ground are the new ones. The warning, already read, stays quiet.

**With a full pack** the Druid says "You can't carry any more!" after the rest, and the cure isn't lost: he hands it over when asked again.
That line was read in the layout, not played.

## Traps

- `startat.py` to another square of the same area leaves its triggers round the old square: walking there later moves the party again. Jump by
  way of another area.
- Two walk triggers whose squares overlap: only the one the layout names last runs. Keep their squares apart.
- `Escape` doesn't close a look box in the wide view, a right-click does.
