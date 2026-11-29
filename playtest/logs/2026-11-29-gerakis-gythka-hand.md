# 2026-11-29: Gerakis's gythka in the weapon hand

Under test: `defaultparty.gythka_hand` (branch `claude/gerakis-gythka-main-hand`): Shattered Lands' own party's
Gerakis, his club made a bone gythka (half-giants' rule), has the gythka moved to the right hand (slot 3, the weapon
hand) and the long sword to the left (slot 10). The game starts him with the long sword in the right, the club in the left.

- Fresh container: `apt-get install dosbox xdotool innoextract nasm`, `pip install capstone unicorn`,
  `setup_game.sh`, `setup_ravager.sh` (the private repository was checked out beside this one).
- `start.sh`, `topartyfight.sh` (to the arena's first fight, about 3 minutes). The dice log, in order:
  "Gerakis specializes in the long sword and the gythka.", "Gerakis carries a bone gythka in place of the club.",
  "Gerakis's gythka goes to the right hand, the weapon hand, and the Long Sword to the left.", then Wild Fighting and
  the fuller starting gear.
- `itemlists.py`: Gerakis's held list `(26, 2, 64)` the sling (missile), `(0, 10, 81)` the long sword in the left
  hand, `(1, 3, 44)` the gythka (type 2Ch) in the right.
- In the fight, I, Gerakis's portrait (25,20): the gythka in the right hand (66,92), the long sword in the left
  (173,92); the DAM lines "Long Sword 1D8+13" and "Gythka 1.5x2D4+13" (the 1.5 attacks a round on the weapon
  hand's line). THAC0 16 and AC 9 there are Wild Fighting's, rolled at the fight's start.
  `img/2026-11-29-gerakis-gythka-hand.png` (`shot.sh`); `docs/default-party-gerakis.png` retaken from it.
- **Wake of the Ravager** (parity): `RAV_LOADER=1 ravstart.sh`, `ravitems.py 3` (Gerakis, the fourth): item 13 type
  73 (a long sword) +4 in slot 3, item 14 type 97 (a long sword) +1 in slot 10. He has no gythka in the sequel, so
  nothing to swap.

No water: the arena only.
