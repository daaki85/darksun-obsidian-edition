# Ground that brightens and dims

**Under test**: branch `claude/still-ground`. Shattered Lands moves its colors 224 to 239 by itself, for the ripple in grass and
silt. Ground that should stand still had some of them, so whole patches grew bright and dim at once. The build before is
`obsidian-edition` at 6ef2e4f2 (before pull request 1430). Two games side by side in DOSBox, each from its own
checkout, `loadsave.sh pens-after-arena`, `gameclock.py` for the hour, `startat.py` to each map, then 40 pictures of the same view,
0.2 seconds apart (`groundfilm.py`). No dice log. Nothing was saved.

| Map and hour | Pixels of 46,080 that change, before | After |
|---|---|---|
| The silt village, noon | 8,868, all at once | 0 |
| Merchants' Isle's market, noon | 9,404 | 0 |
| Merchants' Isle's market, 8 in the morning | 18,354 | 0 |
| The Far Sands, 8 in the morning | 2,468 | 0 |
| The game's own area 20, 8 in the morning | 20,616 | 0 |
| The game's own area 9, noon | 6,515 | 0 |

- A real ripple still runs. In the light of 8 in the morning its mean went up and down by 30 before, which showed as a flicker. After, by 2.
- In dim light a ripple stands still: from dusk to dawn, at the edge of a lantern's light and under a darkness lantern. One area's silt (2)
  kept its daylight in the outer ring of a darkness lantern at first; `test_continual_lanterns.py` caught it.
- The film shows it best: the sand of area 20 grew pale and dim again about every second and a half.
- Played again on top of pull request 1430: area 20 and Merchants' Isle at 8, Merchants' Isle at noon, still. What twinkles in area 20's
  sand is the game's own: a few pixels in tiles 70, 71, 77 and 78 have the moving colors.

**For the next play**: look at a new map at 8 in the morning too, not only at noon and at night. The light of the hour gives the ground other
colors then, and most of this fault showed only there.
