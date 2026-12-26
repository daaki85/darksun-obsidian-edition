# Yellow on bone, ring and studded armor (2026-12-23)

Under test: `BONE_SHADES` and `LEATHER_SHADES` without golds (`claude/armor-yellow-flecks`), in both games. The same party
seen with the dice log of the code before and after, the game left running between.

- **Shattered Lands**, save `pens-after-arena`: an elf woman Fighter (ring), a human Cleric (ring), a dwarf Cleric (bone), a
  half-giant Gladiator (studded). Before: the human's robe has a yellow panel, the elf's shin and the dwarf's robe yellow
  spots. After: ivory and gray, nothing yellow.
- **Wake of the Ravager**, save `ravager-after-ambush`: an elf woman Fighter (ring), a human Cleric (bone), a half-giant
  Gladiator (studded). The same places bright yellow before, ivory after. The yellow left on the Cleric's sword is its
  magic glow.
- Counted without the game, every race and class outfit, 1,376 walking pictures a kind: yellow or gold on 1,162 in ring or
  studded armor (1,159 in bone) in Shattered Lands and 639 (629) in Wake before, none after.

## What the play taught

- **A figure given to a member needs its race too** or the class outfit doesn't show: `classoutfits.for_sheet` wants the
  sheet's race to match the figure's. In Shattered Lands race is at +18h and the three classes at +21h; in Wake they are at
  +12h and +1Bh, the sheet's other fields moved the same way (`ravager.sheet_field`).
- **Comparing two builds of the drawing code** needs no second game in Shattered Lands: stop the dice log
  (`session.py stop $WORK/dice.pid`), start the other worktree's, wait about 7 s. In Wake the log writes into the copies in
  its own worktree's `dos/`, so another worktree's log changes nothing the game reads: keep the worktree the game was
  started from and load only the older module into it.
- **Spare items for armor**: `giveitems.py MEMBER 5` first, or a member with a bare pack has no record to turn into a piece.
- **In Wake the party closes up round its leader** within a second of a written position. To see everyone, walk sideways:
  `ravclick.py 225 100`, wait 4 s.
