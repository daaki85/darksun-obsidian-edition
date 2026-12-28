# 2026-12-28: SPELLS LEFT, both games

Under test: branch `claude/spells-left-count` on `claude/next-release` 0b6f461f8, DSCLOG 72d19ad4 and DSCLOG2 59540da4, on Recompiled c57a221
(wide view), built from carried entry lists without a convergence run: the lists come with the helpers' last round.

The dice log was stopped (`kill -STOP`) once it had written its lines, so that the number on the screen could only be the helper's own.

| | Shattered Lands (a save in the slave pens, slots set to 9) | Wake of the Ravager (`ravager-after-ambush`) |
|---|---|---|
| Cure Light Wounds again and again, by the portrait | K'ratchek, nine casts: 9/7, 8/7 ... 0/7, each right | Thy'Rokh, five casts: 6/6, 5/6 ... 1/6, each right |
| Other pages | Cilla's MAGE and CLERIC, LEVEL 2, Cermak's MAGE: right | Terrannus, LEVEL 2: right (no MAGE page seen) |

Before: the Loader wrote the number too, and one cast of two in a playtest left the old one up (the screen paints the line once).

**Learned**: a build folder used for an older helper keeps `misses.txt` entries that now fall inside an instruction. The link then failed on
`cpu_lar`. Take `misses.txt` and `inside.txt` out of `build/ds1o` and `build/ds2o` and lift again.
