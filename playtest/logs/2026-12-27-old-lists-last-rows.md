# 2026-12-27: the last rows of the old bug lists (Wake of the Ravager)

Under test: `claude/old-game-bugs`, all the old lists' repairs joined, in DOSBox and in Recompiled at 1920x1080.

## The catacombs' "huge segments of black for walls" (region 43h, after Jumah)

**Not a fault: the map's own solid rock.** The crypt is one map of separate levels, and the rooms of a level stand apart in rock that the
map draws as one plain black square: 62% of Jumah's level. North of Jumah's room, where the niches are, a whole view can be black.

Tried first, with the walls whole each time: the whole crypt toured, 254 of the 272 things used; the area's things filled past 270; Jumah's
fight and the guards' won on the level itself; all 300 picture slots used with the mod's `PIC_REUSE` off; a save and a load beside Jumah.

What to know for the next play there:

- Number 135:13's low 4 bits hold the level (2 the first, 4 Jumah's). GPL 21 at 1 leaves a level and at 315h enters one: it sets the view's
  limits (2: squares 0,18 to 67,98; 3: 20,0 to 40,18; 4: 67,56 to 127,98) and puts its people there. A script's `^` clears bits, it doesn't flip them.
- `startat.py`'s jump skips that. First run `number = level; 14h 789 of GPL 21` through `--run`, then jump. With level 0 the limits are all 0
  and the screen is black but for a strip, which is the test's doing: every passage of the scripts sets a level that exists.

## The difficulty window in the first scene

A new game, the party in the street with the woman who asks for help: GAME MENU, Options, GAME DIFFICULTY from Balanced up to Hideous and
down again, both windows closed, and the party walks on. **No freeze.** (Recompiled only; the report doesn't say how it came about.)

## Saves that a write error damages

The cause: both games write over the old save as they go, and the program tells the player "GAME SAVED" after some write errors, so a full
disk or a crash in the middle leaves a damaged one. Recompiled writes a new file and swaps it in when it is whole (0.3.0). In DOSBox the game
still writes in place. Not played again here.

## Matthias's tome and the bracelets in the wide view

- The tome at 1920x1080: blank at 166 hours after it went blank, readable at 168.
- The bracelets given to a member with `startat.py --run`: the wide item box reads Value 6,000 and "Teaches" with the power for six of
  the seven (Synaptic Static's found no room in the full pack; its box was read in DOSBox the day before). Energy Containment's is
  "Energy Control" there, the game's own second name for it.
- `startat.py --run` in a crowded room: the leader has to step off his square. Click a floor square two or three seconds after it starts.
- The program with `PT_WIDE_SHEETS=1` needs `widedice.py` attached, or the wide box shows only the value and who can use the item.

Water: none, no new area visited.

## Left alone

Gear taken from spare characters as the party is made is a trick a player has to choose; it harms no game.
