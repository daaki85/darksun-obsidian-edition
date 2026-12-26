# Creatures that move in a way of their own (2026-12-26)

Both games on Dark Sun Recompiled, 1920x1080, branch `claude/creature-idle-movements` (69191138f), on top of [the figures that
move while they stand](2026-12-26-idle-figures.md). How it works:
[DEVELOPMENT-GRAPHICS.md](../../obsidian-edition/DEVELOPMENT-GRAPHICS.md#creatures-with-a-movement-of-their-own).

## Played

| Where | What was seen |
|---|---|
| Shattered Lands, the desert (area 7 at 42,52), the creatures put there by [put.py](files/2026-12-26-own-idle-put.py) | beetle, wall-walker, floater, erdlu and braxat move as drawn, shadows still; the air elemental breathes as before |
| Shattered Lands, the fire elementals' cave (area 27 at 17,14) | their fight begins, the flames burn on all sides; they walk, strike and stand again |
| Wake, Tyr's street (area 32h at 100,78), the creatures put there | fire elemental, yuan-ti, giant snake, Rybochka and water elemental side by side with the city's people |
| Wake, the yuan-ti's cave, a fire elementals' fight, the water elementals | they walk, strike and stand again |

A second look without being told which was old and which new, first as black shapes and then in colour, preferred the new one for all
ten and found the small faults that 69191138f mends (a tongue at the nape, a leg two dots shorter, a one-dot hole by a foot).

## Lessons

- **A wait over 99 in a script is ten times as long**: the beetle stood 11.7 seconds where 1.4 was meant. Look at a film for longer than one round.
- **The pointer at the window's edge scrolls the map** and spoils a film: rest it well inside. A touch of the edge for 0.03 seconds is one step of 16
  dots, good for putting two films' views at the same place.
- **Keys**: `xdotool windowfocus --sync` on the Recompiled window first; without it they go nowhere.
- **Put a creature where you want it**: `put.py` runs the game's own command (25h) through `startat.py --run`, two in a run.
- On the desert Algernon and wild braxats may come by: a talk or a fight ends the film. Load again.
- Wake's area 60 at 92,29 comes up black after `startat.py`, with these movements and without; 39,24 there is fine.
- **Show both versions of a drawing to someone who doesn't know which is new.** Shapes in plain black show a broken outline that colour hides.
