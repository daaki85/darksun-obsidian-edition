# The zombie's secret door, 2026-12-27

Daaki: "Heard a secret door shut and lock when I got back to the pens from the arena."

## The original's script (DOSBox, `pens-after-arena`, `startat.py`)

1. The cell, the breeze, the zombie killed: "hears a secret door shut and lock." Flag 317 set.
2. The button (1280): "hears a click as the secret door to the west opens.", 250 points. Flags 516 and 517 set.
3. To the arena and back: the line again, under the Announcer's face. The door is drawn open, the way west is "NO PATH
   FROM HERE", and the button does nothing.

Why: the cell door's idle handler (137 at 177Ah) asks only flag 317, and the pens' master script clears it at each way
in (GPL 74 at 251); the button does nothing with 516 set.

## With the repair

- A save made at 3, loaded: the way west is open. To the arena and back: no line, and the door still open.
- A new game: the zombie dies, the line once; the button opens the door, and pressed again says that nothing happens.

The leader has to be east of the door for it to shut (column over 82), so nobody was ever locked in.
