# Every spell and power, the evening of 2026-12-28

3.0.2 / 0.3.2 (mod 05ab9afcb) on Dark Sun Recompiled at 1920x1080, both games. Two kinds of play:

- **Cast from memory edits**: about 85 spells and powers in Shattered Lands, 270 in Wake. The caster was given the class, level 20 (Wake) or
  10 to 12 (SL), the spell, the slots and 250 hit points; the foes 400 hit points and blows that miss. Nothing saved after one.
- **Played plain**: Wake's own party casting outside a fight, four new casters made in each game, their first casts and a save and a load.
  Only the new Wake party's fight had the foes made to miss.

## Found and mended (branch `claude/wake-spell-faults`)

- **Sunburst** and **Volcanic Circle** (the mod's own) struck one creature. Sunburst had Power Word, Blind's target kind (one creature), Volcanic
  Circle Flame Strike's reach (its square alone). Both are aimed at a spot with Fireball's reach now. Played: Sunburst had five and seven creatures
  roll their saves, Volcanic Circle burned seven, the party's own among them.
- **Tempest** (the mod's own) kept Meteor Swarm's bit 10h of +0 (aim after aim): aimed four times, each storm 20d10. One aim, one storm now.
- **Sand Spray** (Wake's, 3rd level, earth) could not be cast: OUT OF RANGE at 66 spots round the caster (range -2, a cone 1 long). Burning Hands'
  range and cone now (the book: a cone 20 feet long, range 0). Played: two saves rolled, one made; damage and Blind on those who failed.
- **Improved Slow** (Wake's, 6th level) spent the slot and nobody rolled a save, four casts at a foe or drawn through them: its record asks for a wall
  (target kind 2) with no width. A spot now, as Slow. Played: six creatures rolled, the party's own among them. Its text says "all creatures in the
  affected area", where Slow's says "all foes" (the manual the same), so that is left as the game has it.
- **Psionic Dampener** did nothing: its record's time was 0 (the original's). One round a caster level now.
- **Minor Malison's effect** had no name ("effect 88"); **Tenser's Transformation** was told with Shattered Lands' Berserk; **Dispel Magic** was told as
  giving "Can't Cast"; a damage line could hold the dice of an earlier roll that never ended ("3d6 = [...] = 75"); the log coloured the **party's own
  summons** as foes. All five in the log or its names alone.
- **Texts**: Meteor Swarm is four meteors aimed one by one; Power Word, Blind takes one creature; Sand Spray's "or be are blinded"; the guide said
  the Dome of Invulnerability covers friends (it covers its caster).
- **Crumble** (Wake's, priest 5th) did nothing to an undead, twice: no damage dice in its record. 1d6 for every 3 caster levels now, no save, to undead
  alone (the manual and the book, p. 88; its own text said a die a level). Played on a foe whose race byte was made 9: 8 and 13 points; on a
  living soldier none, "is not undead". The game counts caster levels up to 10 here too (3d6 for a 20th-level caster).
- **Channel Stench** (range 0) and **Symbol of Pain** and **Symbol of Persuasion** (range -2) could be cast only at the caster's own feet. Channel Stench has
  Sand Spray's range now (its cloud, area 43h, still takes the caster and those round them, as before: left); the symbols have Symbol of
  Hopelessness's range, a step away. Played: each cast beside the caster, the saves rolled, the party's own among them.
- **Abjure and Dismissal** in the log: the d20 (11 less the caster's level plus the creature's) was read as a saving throw, so its line was lost and the
  creature took its hit points "from spell -980". Played on a foe whose race byte was made 14: "Abjure on Draxan: d20 = 9, needs -1 or more".
  A failed save against Dismissal still wants that d20: the game's own.
- **Names**: Mind Blank and Protection from Evil, 10 feet (seen on the USE screen).

## Learned

- **A spell record's reach**: +0Ch the target kind (1 a spot, 3 touch, 4 one creature, 5 several, 7 the caster), +9 how far round the spot (14h its square
  alone, 50h two squares every way as Fireball, 78h three as Meteor Swarm), +3 the range a level.
- **Range -2 or 0** is the caster's own feet alone (16 right and 32 down of their place), OUT OF RANGE anywhere else. Bit 10h of +0 asks for aim after aim (Meteor Swarm, Hold Person, Minute Meteors, Fire Seeds).
- **Priest spells of 8th level and up** want a cleric, not a druid, for the 9th and 10th; their slots go on from DS:4474h + the level.
- **Meteor Swarm called off** after the first meteor spends the slot and the turn; before the first it spends nothing.
- **"YOU WERE HIT"**: a member struck this round has every spell and power crossed out until the next.
- **One summons at a time** in Wake: "Your summoning goes unanswered" while another stands.
- **Curse** gives -1 to the party's own summoned creature; the party is spared. Left (the helper's `MC_FRIEND` does it for Mass Charm).
- **Aid's extra hit points** stay after Aid has ended, until a rest. Left: a rule.
- **A new party in Wake's opening**: four casters of level 7 with clubs lose it in two rounds unless they act first. RESTART brings the
  ready-made party back; the four made are on the ADD list.
- **SL's first bout after a save at the gate starts as it should**: walk through the gap in the bone fence, which lies under the open combat log
  (L hides it). Clicks on the fence say "No path from here" for as long as you like: that, not the script, may be the bout "that didn't start".
- **Entangle's area is wide**: cast three squares off, it held the whole party too, and the fight was lost.
- **For a test driver**: an empty place on the USE screen and an icon look alike by contrast; the 10th-level slot is DS:4473h + 22h a member.
