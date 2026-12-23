# 2026-12-23: creatures with spells of their own, from the area editor

Under test: branch `claude/creature-spells`, test layouts in `areas/<game>/` (Shattered Lands' area 17, Wake's 64), removed
afterwards. Saves `selling-junk-celgor` and `ravager-roost`, the party at 400 and 900 hit points in memory, never saved. Each
caster had a list picked in the editor's **Spells of its own**; the computer played it, and the party only ended its turns.

- **Cast in Shattered Lands**: Blade Barrier, Wall of Thorns, Whirlwind, Sunstroke, Fire Seeds, Fogbolt, Spook, Reflected Image,
  Cat's Grace, Erdlu Claw, Harm, Heal, Slay Living, Flame Strike, Magic Missile, Cause Light and Serious Wounds, Cause Blindness.
- **Cast in Wake**: Blade Barrier, Wall of Thorns, Whirlwind, Sunstroke, Fire Seeds, Firestorm, Lightning Storm, Chain Lightning,
  Prismatic Spray, Meteor Swarm, Volcanic Circle, Tempest, Sunburst, Incendiary Cloud, Finger of Death, Slay Living, Harm, Heal,
  Mystic Shield, Iron Body, Cat's Grace, Erdlu Claw, Spook, Fogbolt, Reflected Image, Sunstrike. Not seen cast: Quicksand.
- **Touch spells** were hardly ever cast at first: the game draws a caster's target at random and has it step back first. Once a
  caster turns to the foe beside it, Harm took 397 of 400 hit points in Shattered Lands.
- **Harm in Shattered Lands did only its dice (3d8+3), the party's own too**: the leave-1d4 rule sat in the routine for a lasting
  area's damage, which a touch never reaches. Moved to 754ECh.
  The party's, played on the final build (`fountain-user`, Ester made an air druid 12 with `sheetbyte.py` and
  `spellsetup.py`): 298 of a templar's 300.
- **An autosave on a new map in Wake** (71, no foes on it): "Auto 15 Octavus Far Shore".
- **Heal** brought a creature from 25 to 90. In the first play it was never cast: that priest came to its first turn at 25 of 90,
  and the game scales the day's casts by the hit points then.
- **Wake's casters used none of their list at first**: the Loader's widened character sheets are 48h bytes, not 42h.
- **Spells of the other book went off at level 0** in both games, 1 die or none. Now at the creature's own level.
- **Wake's Immunity to Undeath** warded the party standing by the caster as well. Taken off the list.

## The same on Dark Sun Recompiled

The program built from `darksun-recompiled` with the lists for these helpers (its #329), the mod's `build/ds1o` and `build/ds2o`, the
same saves and test layouts. No "no function" and no stack overflow in either log.

- **Shattered Lands** (`PT_TARGET=recomp loadsave.sh`): a caster each of Fire Seeds (31 to 40 points, save for half), Fogbolt and
  Spook, all three from their first turn on. Afraid on K'ratchek and Cilla. Once out of casts they came with daggers.
- **Wake** (`ravload_recomp.sh`): Lightning Storm (the four together, 23 to 55 points) and Sunstrike (36 and 40), every few turns.
- **The first jump to a changed layout ended the game** at the DOS prompt with the map's file name on it. The kit had not made the
  copies again, and the layout had been left out for a creature number that was not a creature. `ravload_recomp.sh` now makes them
  when a layout is newer, and it and `ravstart.sh` tell what was left out.
