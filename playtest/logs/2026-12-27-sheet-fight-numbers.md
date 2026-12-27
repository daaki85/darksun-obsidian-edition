# A made character's numbers, both games, 2026-12-27

Dark Sun Recompiled in the wide view, two programs side by side with the same clicks: 3.0.1 as it stood, and one built from the branch
`claude/sheet-fight-numbers` in both repositories. The finds are the character creation playtest's.

## Played

| Test | Before | After |
|---|---|---|
| Shattered Lands, human gladiator on the creation screen | EXP: 4000 (9000) | EXP: 4500 (9000) |
| Shattered Lands, Arena Champion with its shield, View Character's DAM and the inventory's | the kit's +1 left out | the attack's damage |
| A new psionicist made a cleric by DUAL, both games: the other four saves | the old class's (Wake RSW 13, PP 9, BW 15, SP 14) | a 1st-level cleric's (14, 13, 16, 15); the hit points stay |
| The same in Shattered Lands, View Character's AC | 5, where the inventory has 4 | 4 in both |
| That cleric an Elementalist with WIS 18 or 20, 1st-level slots | 3 | 4 |
| Domination on the USE screen | 0 PSP | 3 (a Titan Mind in Wake 5, its telepathy 2 dearer) |
| Bless in a fight | "6 from the dice; dice 6d1", said four times | "lasts 6 rounds (at any caster level)", once |
| Project Force | the roll, 1, and 4 taken | the roll, "plus the target's AC", and what was taken |
| Wake, a new Twin-blade | bone arms and legs, the second sword 2 worse (T10 and T12) | leather, both swords the same (T11 and T11) |
| Wake, a new psionicist's or ranger's bow | "+1 Arrow 0.5x1D6+1" | "Bow 3x1D8" (the ranger's) |
| Wake, a Titan Mind at a rest at the Harbinger's Roost | Cell Adjustment 5 PSP each (the playtest's) | 3 each, 20 of them |
| Both games, the expanded combat log | the foes under it can't be pointed at; another foe's chance shown | they can, and the chance is the foe's under the pointer |

## Not played

- A multiclass ranger's XP, and the damage lines of a Battle Dancer, a Wilderness Avenger and Wild Fighting: read from the
  code and in the unit tests (`tests/test_line_kits.py`).
- Cell Adjustment at a rest in Shattered Lands, and the Arena Champion's damage line in Wake: the same rule in both helpers, unit tests.

## Learned

- The wide creation screen by hand: it needs `DS_WIDE_CREATION` (the Loader's `creationinfo.write`) before the program starts, and
  `PT_WIDE_SHEETS=1` for the kits' list and the inventory's numbers.
- A made party in Wake reaches the Harbinger's Roost without the walk: win the first fight, `startat.py --rav 0x32 109 87`, two
  right-clicks for the look pointer, Reyhan's 1, 3, 4, then `startat.py --rav 0x32 122 86` and the look on the ring.
- An older program needs the image of the mod it was lifted from: `tools/build_image.py` with that mod's folder and `--out` a folder
  of its own, given with `DSUN_BUILD`.
