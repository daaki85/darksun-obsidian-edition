# 2026-12-25: two of the docs' pictures taken again

DOSBox 0.74 at 320x240, Shattered Lands, the docs review's branch (`claude/docs-review-2026-12-25`, on the release branch's
`7d4440c4f`), `buildcheck.py` right but for the Isles' and Draj's lines. Memory edits and jumps, nothing saved.

| Picture | What was wrong | Seen now |
|---|---|---|
| `leftover-well.png` (PEOPLE) | The words from before #1466's rewrite | Degula's Tear dropped in Cedrilte's well: "The gem flashes as it falls. Water roars up out of the rock and washes the carcass away!"; a villager: "The stink's gone from our well! Was that you? I'm going to drink until my belly hurts!" |
| `creation-weapons.png` (WEAPON-SPECS) | The great axe, lotulis and darts had their icons from before the redraw | Today's icons, the picture otherwise the same |

Every other picture of the player's pages was opened against its caption in the same review. The recipes are in
[RESEARCH-PICTURES.md](../RESEARCH-PICTURES.md#retakes-of-2026-12-25).

## Learned

- **Cedrilte near (108,57)**: a jump there sets off the wyverns' attack on the village. `fightout.sh` ends it, then "Goodbye." and N.
- **After that attack the villagers walk about**, the well among their ways: put the eye up when one stands beside it, and he can be
  talked to there.
- `startat.py 31 --run HEX` wants the map's square first (`a region number needs COL ROW`).
- `kitbegin.sh` takes about 75 s.

Water: the well in Cedrilte (31, at 82,83), clean once the gem is in it, as [ROUTE.md](../ROUTE.md#water-for-resting-an-idea-for-later) has it.
