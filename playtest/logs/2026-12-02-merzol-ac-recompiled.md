# Merzol's AC on Dark Sun Recompiled (2026-12-02)

Daaki's report: in the slave pens, Merzol's AC was 8 on Look before the fight and -21724 once it began
(the game's own info box too), so only a 20 hit him.

- **Reproduced** on the program (Shattered Lands with the mod, `pens-after-arena`, the party taken to Merzol's
  room by `teleport.py 1944 712 1784 620`, autosave and quick save off, nothing saved): Gerakis's first sling shot
  logged "target AC -21876". The same steps in DOSBox: AC 8.
- **Cause** (traced in the lifted code, `[DBG]` lines in `recomp_035.c` and `recomp_021.c`): the AC routine
  had armour 8 and bonus 0; the effects' part (the game's 434B:00F2) gave -1412. It compares the AC with an
  effect's limit at [BP-4] + [BP-2], set only when the creature has that effect, so without it the stack's
  leftover decided. The game's own bug; the sequel's code (85BE6h) is the same.
- **Fix**: `ac_limit_unset` (both games) sets the limit to 7000h, none, without the effect.
- **After** (program rebuilt with `tools/build_mod.sh`): Gerakis's shot "target AC 8"; DOSBox the same, AC 8.

Water: none new (the pens, already noted).
