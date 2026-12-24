# 2026-12-24: the Cloak of Displacement and the blow that opens a fight; prices over 32,767

Issues #1510 and #1511. The cloaks, hit points and money were edited in memory, so nothing was saved.

## The cloak

The cloak's wearer is struck with the attack pointer while no fight is on, and struck again in round 1.

| | Before | Now |
|---|---|---|
| Shattered Lands: `pens-after-arena`, `startat.py cliff 46 58`, the cloak on Toma | The opening blow misses, and the first one of round 1 too, for the cloak | The opening blow misses for the cloak; in round 1 the d20s of 5 and 18 against 4+ hit |
| Wake of the Ravager: `ravager-after-ambush`, `startat.py --rav 0x37`, the cloak on a yuan-ti | Not played (the same shared code) | The opening blow, a natural 20, misses for the cloak; the thrower's second blow hits, and so do two of round 1 |

To put a cloak on somebody by hand: the lists at a creature's +8 hold numbers of things, not of items. Take a thing out of
a member's list, write the cloak over its item (slot 12), and give the wearer the effect as well: 58 in Shattered Lands, 29 in the sequel.

## The obsidian smith's prices

Draj's market (`startat.py draj-market 39 72`, by day). The eye on the smith, then the lips in his box, opens his shop. Smoking Mirror 63,600.

| The party's coin | Seen |
|---|---|
| 1,000 | "NOT ENOUGH MONEY"; nothing taken |
| 100,000 | Bought; 36,400 left |

The list's own test of what the party can afford (8310Ch) picks one of two pictures for the item's box, and they look the same: with 5, 1,000 and
100,000 coin the list has the same pixels but for the glint on the mirror. So the fault of #1511 was in the code alone and never on the screen.
