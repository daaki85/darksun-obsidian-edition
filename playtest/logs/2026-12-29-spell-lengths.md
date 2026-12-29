# 2026-12-29: how long Reverse Winds, Blade Barrier and Wall of Thorns stay, by the books

Branch `claude/spell-lengths` (from `claude/release-3-0-4`), DOSBox, both games. A lasting area's time is in its row of the areas' table (the word at
+0Ah: levels in bits 12-15, dice in bits 2-7, their sides in bits 8-11; the seconds at +0Ch), not in its spell's record. The seconds left were read
from the game's event queue right after each cast (kind 3; Wake's at DS:2A63h, Shattered Lands' at DS:2FBEh).

| Spell | Caster | Book | Before | Now |
|---|---|---|---|---|
| Reverse Winds (Wake) | 30th | 10 turns a level, *Dragon Kings* p. 128 | 36 turns at any level | 180,021 seconds |
| Blade Barrier (Shattered Lands) | 15th | 3 rounds a level, *Player's Handbook* p. 288 | a round a level | 2,901 seconds |
| Wall of Thorns (Shattered Lands) | 15th | 1 turn a level, *Player's Handbook* p. 291 | a round a level | 9,201 seconds |

- "Before" is from the rows themselves, not from a cast. The seconds past the book's time are the row's own (+0Eh and +10h).
- Reverse Winds with its event moved to 90 seconds on (a memory edit): there the next round, gone the round after.
- Wake's own Blade Barrier and Wall of Thorns had the books' rows already. Prismatic Sphere and Whirlwind are right too. Wall of Ash keeps a round a
  level: its book gives no number.
- For a 6th-level priest spell in `fountain-user`: `spellsetup.py 2=15`, then `sheetbyte.py 2 0x22 1` makes Ester an air cleric (2 earth). Five LEVEL
  clicks, the icon at 176,58, then the wall's two ends. Cast it away from the party: one hurt this round can't cast.

![Wall of Thorns in Shattered Lands](files/2026-12-29-spell-lengths-thorns.png)

Water: none new.
