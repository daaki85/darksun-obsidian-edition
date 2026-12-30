# The experience for reaching the fall (2026-12-30)

Shattered Lands in DOSBox, two games side by side: `claude/release-3-0-5` (91ebcf3d8) and the same with the fix. The saves are Codex's from part 3 of the
3.0.5 playtest (`pr-assets`, `playtest-3-0-5/reports/part-3`), made before the fix, with the `CHARSAVE.GFF` and `DARKSAVE.GFF` of `pens-after-arena`.
The experience was read from the party's sheets. T'Sharr's is given; with the prime requisite's bonus the 3,000 are 3,300.

| Save and walk | Before the fix | With it |
| --- | --- | --- |
| `Fall`, saved at the sign (109,32): west to 107,28, then out at 108,24 | 53,271, then still 53,271 on the isle | the message at 108,24, then the crawl: 56,571 |
| The same party back down the stair, about the tunnel, and out by the crawlway again | not tried | still 56,571 |
| `Shore`, saved on the isle without it: back down the stair to 108,27, a step to 107,26 | not tried | the message, 56,571 |
| `pens-after-arena` moved to 98,33 (`startat.py`), east along the road | not tried | the message at 105,31 |

## The other rewards paid on a square

Read on the built maps, with the reward's squares shut and the party walking from each way in.

- **The fear maze's ruler** (15,000): both ways from his court are covered, and the way out sends the party back until it is paid.
- **The pyramid** (10,000): the basin stands inside the marked ground, and each step there looks again.
- **Balint's grain and the hemp fields' jaguar**: paid at the door and the way out themselves.
- **The Druid's grove** (3,000): the only way there at first is the middle path, where it is paid. The path east of the maze opens when the
  Druid sends the party for the flower.
- **The thorn golem's bow** (3,000, with a druid): the golem's ground lies across that same path.

## Learned

- **Put a party down only where it could have walked.** Moved to 43,34 on the Druid's isle, a party reached the Druid unpaid, and for an hour that passed for the same
  fault. The marked `missable` there, and Check area's grid with every script's ground open, hid that no road led to that square yet.
- A save made on a map keeps the squares its triggers had, but runs their scripts as they are now. A mend that must reach such a save goes in the
  script of a trigger whose rectangle stays the same. A trigger that is moved or taken out does nothing there.
- `walkto.py` drags the view into the black at the edge of the tunnel, and stops. `viewto.py` on the leader, then `click.py`, goes on.
- Global numbers from 200 up aren't in the first table: read them with `gameflags.py`.
