# 2026-12-09: the 6th-level priest spells' names on the USE screen, both games and both engines

**Under test**: a report from the trailer's recording (Shattered Lands on Recompiled's wide view): with
Cilla made a 12th-level air druid in memory, the USE screen's CLERIC LEVEL 6 showed five icons, Heal
and Restore Youth named, the middle three (Harm, Blade Barrier, Whirlwind) with a blank name bar, and a
right-click on them opened MELF'S ACID ARROW's description.

**Builds**: mod `obsidian-edition` at da0ecc37; Recompiled `main` at 141a182 (`tools/build_all.sh` with
the mod's folder: ds1, ds2, ct, ds1o, ds2o, 17 minutes here).

**Result: not reproduced anywhere.** The same memory set-up as the trailer (`pens-after-arena`,
`sheetbyte.py 3 0x22 5`, `spellsetup.py 3=12`; its "not taught" lines are expected: the 6th-level priest
spells are known by the caster's sphere, not taught) gives five icons on CLERIC LEVEL 6, each hovered
name right (HEAL, HARM, BLADE BARRIER, WHIRLWIND, RESTORE YOUTH) and each right-click its own
description:

- Shattered Lands in DOSBox: names right, Harm's box right.
- Shattered Lands on Recompiled at 4:3 (`DS_WIDE=0`): names right.
- Shattered Lands on Recompiled's wide view (window 960x540): names right, Harm's, Blade Barrier's and
  Whirlwind's boxes right.
- Wake of the Ravager in DOSBox and on Recompiled's wide view (`ravager-after-ambush`, Terrannus made a
  12th-level cleric with `ravlevel.py set 1 1500000 1 2,0,0 12,0,0` and 4 priest casts at each level
  written at DS:446Ah + 22h + 0Bh): his LEVEL 6 is Heartseeker and Wall of Thorns (an earth cleric), both
  named and described right. (The sequel's 6th-level priest spells are its own; the mod adds none there.)

So the trailer's blank names came from that run's own state, most likely a program whose `build/ds1o`
did not match the helper then in `dos/` (the spell names are the helper's, `NS_NAME`), not from the
game or the set-up.

**Learnt**
- Recompiled's wide USE screen at 960x540: game x = window x / 2.5 - 32 (the interface 800 wide from
  x 80), game y = (window y - 20) / 2.5. Cilla's portrait (360,290), CLERIC (455,447), LEVEL (570,447),
  the first row's icons at y 167, x 520, 565, 610, 655, 700. `xdotool mousemove --window W X Y` and
  `click 1` (3 for the description, then 1 to close it) drive it; the sequel's screen is laid out the
  same, MAKE LEADER for its second member at (325,125).
- The sequel's tools that read `$WORK/rav.pid` (`ravlevel.py`) work on Recompiled once `dsun.pid` is
  copied to `rav.pid` after `ravload_recomp.sh`.
- In the sequel USE acts for the leader: MAKE LEADER on the USE screen, then Escape and U again, shows
  the new leader's spells.
