# Spells and powers: evening playtest of 12-28

Build 3.0.2 / 0.3.2 (mod 05ab9afcb, Recompiled 91f9b52), wide view, 1920x1080. No crash, no lost save, no lost item.

**How it was played.** Most spells were cast by members given the class, level, spell and 250 hit points in memory, at foes with 400 hit points
whose blows miss, so each could be seen. The casts outside a fight, the new parties, their saves and Shattered Lands' first bout are plain play,
nothing edited. In the new Wake party's fight only the foes were made to miss, and set to 1 hit point at the end.

## Finds, worst first

Mended ones are on mod branch `claude/wake-spell-faults`, each played after the mend unless said.

| # | What the player sees | Game | Original does it? | State |
|---|---|---|---|---|
| 1 | **One Tempest is four storms**, each aimed and each 20d10. Its text says 20 to 200 points, once. | Wake | our spell | Mended: one aim, one storm |
| 2 | **Sand Spray can't be cast.** Every spot answers OUT OF RANGE, even the caster's own (66 tried). | Wake | yes | Mended: a cone from the caster, by the book (*Earth, Air, Fire, and Water* p. 82) |
| 3 | **Improved Slow spends its slot and slows nobody**, aimed at a foe or drawn through them. | Wake | yes | Mended: everyone in its area saves, your own party too, as its text says (Slow's says "all foes") |
| 4 | **Sunburst blinds only the one creature aimed at.** Its text says everyone in its area. | Wake | our spell | Mended: five and seven creatures rolled their saves |
| 5 | **Volcanic Circle burns only the creature on its square.** Meant for a wide circle. | Wake | our spell | Mended: seven burned at once, your own party too |
| 6 | **Psionic Dampener does nothing.** The foe fails its save and is told nothing; its powers go on. | Wake | yes | Mended: one round a caster level. How long is Daaki's choice |
| 7 | **A damage line with too many dice**: "Condense damage: 3d6 = [5 + 4 + 8 + ...] = 75" for 11 points. | both logs | our log | Mended |
| 8 | **Your own summoned creature is colored as a foe** in the combat log. | Wake | our log | Mended: seen with Laeral's Blade |
| 9 | **Curse gives -1 to your own summoned creature**; the party is spared. | Wake | yes | Mended for 3.0.4 (Slow, Minor Malison, Haste, Bless and Aid too) |
| 10 | **Aid's extra hit points stay after Aid ends**, until a rest (52 of 48). | Wake | yes | Left: a rule |
| 11 | **Minor Malison's effect is called "effect 88".** | Wake | yes | Mended; seen once Recompiled is built anew |
| 12 | **Tenser's Transformation is explained with Berserk's rules** in the log. | Wake | our log | Mended |
| 13 | **Dispel Magic "gives Can't Cast"** in the log; it doesn't. | Wake | our log | Mended |
| 14 | **Meteor Swarm wants four aims and nothing says so.** | Wake | yes | Mended: its text says so |
| 15 | **Power Word, Blind's text says "creatures in a small area"**; it takes one. | Wake | our text | Mended: the text |
| 16 | **Sand Spray's text**: "or be are blinded". | Wake | yes | Mended |
| 17 | **The guide says the Dome of Invulnerability covers everyone under it**; it covers its caster alone. | Wake | our guide | Mended |
| 18 | **"FRIENDS" in capitals** beside "Mirror Images" on the portrait line; the mod's other new effects too. | SL | our names | Left: helper |
| 19 | **Odd names on the USE screen**: MIND BLANK WIZARD, PROTECTION FROM EVIL 10. | Wake | yes | Mended: MIND BLANK and PROTECTION FROM EVIL, 10 FEET |
| 20 | **Symbol of Pain, Symbol of Persuasion and Channel Stench answer OUT OF RANGE** unless aimed at the caster's own feet. They are touch spells; nothing says where to aim. | Wake | yes | Mended: the symbols a step away, Channel Stench at foes in front. Its cloud no longer takes the caster (3.0.4); friends standing in it are caught, as in the book |
| 21 | **Prismatic Sphere is told as "Prismatic Wall"** in the combat log. The game uses the wall's own damage for it. | Wake | our log | Left |
| 22 | **Shillelagh and Flame Blade with a weapon in hand**: the slot is spent, the log says how long it lasts, then "Failed, weapon in hand". | Wake | yes | Mended for 3.0.4, both games: refused before the slot is spent; the turn still goes |
| 23 | **Crumble does nothing to an undead**: cast twice at a foe one step away, the slot spent, its name shown over the target, no damage and no line in the log. Its text and MAGIC.md promise 1d6 a caster level. The spell's record holds no damage dice. | Wake | not checked in the original; the record has no dice | Mended: 1d6 for every 3 caster levels, no save (the manual and the book, p. 88) |
| 24 | **"from spell -980"**: the log's damage line when Dismissal or Abjure sends a creature away ("Draxan takes 400 from spell -980"), and then "is killed". | Wake | our log | Mended: "from Abjure", and its d20 has a line |

## Pictures

All 1920x1080, in `spells/`: `sunburst-3.0.2-one-foe.png` and `sunburst-mended.png` (the saves in the log), `sand-spray-3.0.2-refused-everywhere.png`,
`improved-slow-mended.png`.

## How to see each again

All in a fight, with a caster who knows the spell (load `spells/wake-new-four-after-first-fight.SAV` for a level 7 party in Tyr, or any Wake save with a high-level caster).

1. Aim Tempest at one foe and keep clicking: each click is another storm.
2. Any earth priest of 5th level: aim Sand Spray anywhere in a fight.
3. Improved Slow at a group of foes: no saving throws in the log, the slot gone.
4. and 5. Two or more foes side by side; aim at one of them. The log's saving throws show who was reached.
6. A foe with a power (a Templar psionicist). It fails its save; its next turn it still uses the power.
7. Two Condense or two Magic Missiles within a second or so, with **Show rolls** on.
8. and 9. Summon any elemental, open the combat log; then have a foe's priest or your own cast Curse beside it.
10. Aid on a member at full hit points; wait until Aid ends outside a fight.
11. to 13. Minor Malison, Tenser's Transformation and Dispel Magic on a foe or yourself; read the log.
14. Cast Meteor Swarm and click once: nothing falls until the fourth click. Escape after the first meteor spends the slot and the turn.
15. to 17. Read the spell's text on the USE screen (right-click), then cast it with foes beside the target.
18. Friends on a member who has Mirror Image; look at the line under the portrait.
19. Point at the icon on the USE screen.
22. A priest with a mace in hand casts Shillelagh.
23. A druid of the earth, 20th level, casts Crumble at an undead beside them. (Here a templar's race byte was made 9, undead; Hold Undead and Control Undead worked on the same kind of foe.)
24. Cast Dismissal or Abjure at a summoned creature. (Here a foe's race byte was made 14, the summoned kind.)

## What worked

- **Wake, about 380 spells and powers**: every wizard and priest level and all the psionic powers a member can choose, the ten
  high-level spells the mod adds, summons, clouds and walls, touches, and refusals ("OUT OF RANGE", no line of sight, a caster just hit).
- **Undead and summoned foes** (ordinary foes changed in memory): Hold Undead, Control Undead, Dismissal and Abjure work. Return to Earth
  was cast once and the foe made its saving throw, so its three rounds to dust were not seen.
- **Shattered Lands, about 85**: with eight effects kept over a save and load.
- **Wake: a save and load with nine effects running** (`spells/wake-nine-effects-running.SAV`): each kept its time and ended on time.
- **New parties in both games**: four casters made on the creation screens, first casts, a fight, a save and a load
  (`spells/sl-new-four-effects-running.SAV`, `spells/wake-new-four-after-first-fight.SAV`).
