# The difficulty that jumps to Hideous

Under test: branch `claude/import-keeps-difficulty` (ravager "import_keeps_difficulty"), Wake of the Ravager in DOSBox.

The routine that puts a character in the party (58F0Ah) sets the difficulty (DS:143Ah) to 3, Hideous, when the character's number
is past 7FEBh. Those are the first twenty numbers Shattered Lands gives to characters **the player makes** there (8001h on).
Shattered Lands' ready-made party (8300h to 82FDh), the sequel's own (8019h to 8016h) and one made in the sequel (8019h) are
under it. Neither the manual nor the clue book mentions it. The game's transfer program and ours both keep the number.

- **The ready-made party of `selling-junk-user`, by our transfer, no fix**: all four added, the setting stayed 1, Balanced, and in the
  opening scene too.
- **The player's own party of `doorway-blocked-user`, by our transfer, no fix**: 1 on the creation page, 3 as soon as Magramar was added,
  and still 3 after START GAME.
- **One made in the sequel** (a human fighter), no fix: stayed 1.
- **With the fix**: the same Magramar added behind that fighter: 1, and 1 after START GAME.
- **The game's own transfer** (CHARTRAN.EXE) was run on `selling-junk-user` only: it wrote the same numbers as ours. Not played from there.
- Not played on Recompiled: two bytes of the Loader's patch, no helper code.

Learned: on a fresh `ravstart.sh` menu, click once inside the window with `xdotool mousemove --window W 160 150 click 1` before
`ravclick.py`, or the pointer never moves. The ADD window's ADD button is at 65,163, its rows at y 45 and every 11 below.
A character kept in the roster takes the first free row, so the order of the rows changes.

Water: none, no new area visited.
