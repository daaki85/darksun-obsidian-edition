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
