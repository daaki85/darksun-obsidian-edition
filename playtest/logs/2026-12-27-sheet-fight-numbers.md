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
| Wake, a bow in a save that stands behind its arrows (made so by a memory edit) | "+1 Arrow 1D6+1/1D6+1 0.5" | "Bow 1D8/1D8 2" as soon as the Loader sees it, on the map |
| A rest with hit points above the most (Aid's; set by a memory edit), both games | they stayed for good (the playtest's Aid, 20/17) | "the 146 HP above the maximum are gone, now 54/54 HP"; the others heal as before |
| Both games, the expanded combat log | the foes under it can't be pointed at; another foe's chance shown | they can, and the chance is the foe's under the pointer |

## Not played

- A multiclass ranger's XP, and the damage lines of a Battle Dancer, a Wilderness Avenger and Wild Fighting: read from the
  code and in the unit tests (`tests/test_line_kits.py`).
- Cell Adjustment at a rest in Shattered Lands, and the Arena Champion's damage line in Wake: the same rule in both helpers, unit tests.
- A saved bow behind its arrows in Shattered Lands: the same pass there, unit test.

## Learned

- The wide creation screen by hand: it needs `DS_WIDE_CREATION` (the Loader's `creationinfo.write`) before the program starts, and
  `PT_WIDE_SHEETS=1` for the kits' list and the inventory's numbers.
- A made party in Wake reaches the Harbinger's Roost without the walk: win the first fight, `startat.py --rav 0x32 109 87`, two
  right-clicks for the look pointer, Reyhan's 1, 3, 4, then `startat.py --rav 0x32 122 86` and the look on the ring.
- An older program needs the image of the mod it was lifted from: `tools/build_image.py` with that mod's folder and `--out` a folder
  of its own, given with `DSUN_BUILD`.
- The whole test suite with a display: `.github/scripts/run_tests.py`, a process a file. Under one long pytest run two area tests opened
  the Loader's own message windows and waited for a click.

## The new log lines against the writing guide

Bless's length, Project Force's sum, the Twin-blade's leather and the rest's lost hit points are lines of the log, nobody's talk. Read
against all 21 checks: 1 to 3, 5, 6, 8, 9, 11, 12, 14 to 18 and 20 pass (5: "armour" as the log and the inventory spell it already); 4, 7,
10, 13, 19 and 21 are about speakers, replies and lore, and there are none.
