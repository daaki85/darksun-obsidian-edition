# Healing past the maximum, both games

Under test: branch `claude/healing-stops-at-maximum` (ravager "heal_over_most", "lend_over_most", "lend_nothing"; gamepatch
"lend_over_most"). Old reviews said that healing could take a character past their maximum in Wake of the Ravager.

## The cause

Aid, Vampiric Touch and Life Draining give hit points on top of the maximum (effect 22h, counted by Wake's 857AAh). What is
missing is then under 0. Wake's healing routine (86105h) read that without its sign, as about 65,000, so a cure added its
whole amount, again and again. Shattered Lands' routine (7BC1Dh) reads it with the sign.

Lend Health, Altruism and Water of Life share a piece (SL 795A6h, Wake 664CAh) that read it without the sign in both games.
In Wake the giver gave all but 5 of their hit points for nothing missing. In Shattered Lands the giver gained the
difference.

## Played

- **Wake, DOSBox**, save `ravager-offices-chest`, Ar'Anda's hit points set to 60 of 48 by a memory edit (not saved). Thy'rokh's Cure
  Light Wounds on Ar'Anda: 63 of 48 before the fix, 60 with it. The same cure on Terrannus with the fix: 1 to 4.
- **The rest by test** (tests/test_heal_over_most.py): both games' own code run before and after, below, at and above the maximum.
- **Not played**: Lend Health in either game, and Recompiled (four single bytes of the Loader's patches, no helper code).

Learned: C on the map opens USE out of a fight. A click on the spell's icon, then on a figure at the left, casts it there
and then.

Water: none, no new area visited.
