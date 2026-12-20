# Body Weaponry's arm as a broadsword (2026-12-20)

What was tested: the psionic power Body Weaponry now makes the arm a broadsword in both games (unarmed
attacks cut for 2d4, or 1d6+1 against a large creature) and carries a new description (branch
`claude/body-weaponry-broadsword`).

## Shattered Lands

- Ester (Battle Dancer) with Body Weaponry, both swords moved out of her hands (`itemedit.py`, slot
  bytes 20 and 21).
- Against a man-sized foe: `2d4 = [1 + 3] -1 weapon ...` (as before).
- Against a Guard (large in the size tables): `1d6 = [5] +1 Battle Dancer (1d6+1 for 2d4: Body
  Weaponry on a large target)`.
- The USE screen's description box shows the new text in six lines:
  [picture](files/2026-12-20-body-weaponry-sl-description.png).

## Wake of the Ravager

- Thy'rokh with Body Weaponry, his gythka moved to the pack through the inventory screen.
- Before the Draxans were enlarged his claws rolled 2d4 and the bite 1d4+1, unchanged.
- With the Draxans Enlarged (`ravkeys.py effect C 32`; Draxans are man-sized in the size tables):
  `Thy'rokh hits Draxan for 9: 1d6 = [1] +1 Body Weaponry (1d6+1 for 2d4: Body Weaponry on a large
  target) +7 STR 19`. Dice log excerpt: [files/2026-12-20-body-weaponry-rav-dice.txt](files/2026-12-20-body-weaponry-rav-dice.txt).
- The description box was not pictured: Thy'rokh doesn't know the power (his Metabolic page holds
  Life Draining, Adrenalin Control and two more). The built copy's SPIN 248 carries the new text
  (checked in Python on the Loader's resources).

Not seen directly in either game: the damage kind (slashing) of the cut; the code sets it as the
thri-kreen claws' path does.

## The spells like it, as the books have them (both games)

Daaki's pick on 2026-12-20: the spells that part from the *Player's Handbook* and the *Complete
Psionics Handbook* made to work as the books say. Dice log excerpts:
[files/2026-12-20-spells-books-dice.txt](files/2026-12-20-spells-books-dice.txt).

Shattered Lands (Ester, a fire cleric made 13th-14th level, at the arena's Guards and the Templar):

- **Spiritual Hammer**: `Ester hits Templar for 14: 1d4 = [1] +2 weapon +1 Battle Dancer +2 Spiritual
  Hammer (level 13) +8 STR 20`; the hit needed 8+ against the Tab preview's 10+ (the preview does not
  count the plus: left as it is).
- **Flame Blade**: on a living Guard `+4 weapon` only; on the Templar made undead (race 9 in memory)
  `+2 Flame Blade on undead`.
- **Entangle**: `Entangle lasts 10 rounds (... dice 10d1)`; effects.py showed Stuck (8 rounds) two
  rounds on.
- **Summon Insects**: an Insect Swarm (50 HP) fights on the caster's side: the text now says so.
- **Psychic Crush**: the guards' psionic defence resisted every try, so a made save was not seen.

Wake of the Ravager (Thy'rokh, `ravlevel.py set 2 5500000 1 3,0,0 20,0,0`, a fire cleric of 20th level;
the Draxans Paralyzed with `ravkeys.py effect C 69`):

- **Spiritual Hammer**: `Thy'rokh hits Draxan for 11: 1d4 = [1] +1 weapon +2 Spiritual Hammer (level
  20) +7 STR 19`, needing 8+. A thri-kreen's later off-hand swing with it in the same attack had no
  plus (the hook works on the call's first swing, as `SIZE_DICE`).
- **Flame Blade**: the hammer item's type made 47 in memory (the hammer can't leave the hand while the
  spell lasts), the Draxans' sheet race 9: `Thy'rokh hits Draxan for 15: 1d4 = [2] +4 weapon +2 Flame
  Blade on undead +7 STR 19`.

Lessons: in Shattered Lands the hands are item slots 3 and 10 (`itemedit.py 2 3 slot=22` empties the
right hand); a caster hit that round ("YOU WERE HIT", crossed icons) can't cast: cast first in the
round. In the sequel a readied chatkcha in slot 2 stops a cast with "Failed, missile weapon in hand":
move it to the pack on the inventory screen (U, then VIEW INVENTORY); the spell's own weapon then
sits in slot 2 and can't be moved; the USE screen names a spell in its bottom bar while the pointer
is on its icon.
