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
