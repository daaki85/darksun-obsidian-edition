# Grey Isles: the greater doppelgangers' mirror images (2026-12-21)

DSCLOG's DJINN_TURN now gives the Grey Isles' greater doppelgangers (kind 24, THAC0 11 or better)
1d4 + 3 mirror images at their first turn of a fight, with no invisibility. Played in Shattered Lands
from `selling-junk-celgor` with the staged village copied into `areas/sl/`, `nasm` run first
(`buildcheck.py`: every helper routine the same as the EXE).

- Day, outpost word 164 = 2050, word 178 = 16900 (Kivssan spoke, Tribe gathered). "Sing it, Dirssa."
  Dirssa and his two guards change.
- At Dirssa's first turn the dice log reads "Doppelganger makes 5 mirror images of itself", then the
  game's own Mirror Images line. Five of the party's blows struck images (d100 22, 26, 71, 43, 16, each
  75 or less), one image gone each time, down to "none left: it ends". His guards (THAC0 15) made none.

The images don't show as figures in Shattered Lands; the dice log and the lost blows are the proof.

`buildcheck.py` said NOT THE BUILD (1) for the names chunk only (10100 bytes, not the game's and the
Loader's); every helper routine and vector matched the new EXE.
