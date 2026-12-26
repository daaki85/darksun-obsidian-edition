# The druid's Shapeshift, played in both games (2026-12-26)

The button and its beasts from first build to the last helpers, branch `claude/druid-shapeshift`. Four sessions: one building,
one on Shattered Lands (SL), one on Wake of the Ravager, one on kits, gear and balance. DOSBox, with first looks on Dark Sun Recompiled. How it
works: [DEVELOPMENT-KITS.md](../../obsidian-edition/DEVELOPMENT-KITS.md#how-a-druid-becomes-a-beast). How to set one up:
[the recipe](../PLAYTESTING-FIGHTS.md#a-druid-in-a-beasts-shape).

## Found and fixed

| What was seen | Why | Fixed in |
|---|---|---|
| Leaving the area by a script left the druid a beast on the next map | no fight's end there | `shape_leave` |
| A Shapeshifter's free change cost the turn, both games | the game's own Turn Undead handler ends it | `PP_TURN` |
| Worn gear's STR and DEX lost after the change back, and helping the beast | the scores are worked out only as an effect starts or ends | `SHAPE_TICK` |
| With the Loader closed the button ended the turn and did nothing | as the first of these two | `PP_TURN` |
| An Avenger's +1 and a Wild Fury's numbers missing from the beast's attacks, though the log named them | those hooks are a weapon's | `shapekits.blows` |
| A beast could still turn undead | the priest's button stayed | `PP_SHOW` |
| Detonate broke things in the pack (Codex, #1677) | it reads all three lists | `SHAPE_BLAST` |
| No claw or bite could hurt a mastyrial | the game counts every natural attack as crushing | `NS_FIST`, `KREEN_CLAWS` |
| In Wake clubs hurt it all the same | class 8 had no magic to beat | `mastyrial_class` |
| SL's mastyrial healed 6 HP a round, not 3 | the game gives 3 twice a round, its own mastyrials too | kind 10, `Shape._mend` |
| The druid vanished on changing, until it walked | the script of a figure at rest is skipped, so the picture isn't loaded | flags' bit 0 |
| "Takes none of the 3 damage" said of an arrow that hurt the mastyrial | the round's 3 HP hid it | `hp_changes` |
| A power aimed at first and left with Escape, then the change: the turn stayed, with the aim still up | the game ends no turn with an aim up | `Shape._drop_aim` |

## Seen right

- Changing and back, both games; refused a second time in one round, and after the day's changes; stuck after a failed save.
- The wyvern's sting: a Legcrusher (10, needs 13) and a Dune Reaper (6, needs 11) dead at once, one save made.
- Gear, with foes' weapons made to cast Crystal Brittle, 275, 283, 284 and Detonate, 5 to 8 hits each: nothing lost by the beast,
  three pieces of leather and a longsword by the same druid in its own shape.
- Strength cast on the beast and ended, before and after the change back, with the Loader open and closed: the druid's own scores back.
- Web holds the wyvern. A druid/cleric has Turn Undead with Shapeshift to its right.
- In Wake: falls as wyvern, mastyrial and fire drake; clubs up to +2 do nothing to the mastyrial, blades, fists, claws and bites all; 3 HP a round;
  Strength cast on the druid, ended on the wyvern, gone after the change back.
