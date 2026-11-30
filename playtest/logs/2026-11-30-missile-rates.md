# 2026-11-30: missile rates by the books (a thri-kreen's chatkcha, a gladiator's bow)

The user's rule (2026-11-30): the rates of fire "shouldn't be off" Combat & Tactics' specialist table and
Thri-Kreen of Athas' Table 3.1 for the chatkcha. Branch `claude/missile-rates-books`.

## Set-up

Wake of the Ravager, `ravload.sh ravager-after-ambush`, the dice log (`ravdice.py`), test edits never saved:
Thy'rokh (fighter 6/druid 7, a thri-kreen) given the chatkcha as his weapon spec and Gerakis (gladiator 7)
the bow, by writing `game.packed_specs([kind + 1])[:3]` at the sheet's +42h (the sheets at the far pointer
DS:19C5h, 48h each; **`specset.py` is Shattered Lands' alone**: in the sequel it writes at SL's offsets, so
the load was done again); Gerakis a Wooden Bow and 24 arrows (`ravsetitem.py 14 700::2 12 701::1:24`); HP 250.
Then the thieves' fight as in [the lost shots' log](2026-11-30-missile-shots.md).

## Seen

| Round (clock) | Who, what | Shots | Before the change |
|---|---|---|---|
| 1 (314, odd) | Thy'rokh, Obsidian Chatchka +1, mastery (fighter 6) | 3 | 3 (5 halves, odd round) |
| 1 (314, odd) | Gerakis, Wooden Bow, specialized (gladiator 7) | 3 (C&T's 3/1 at 7-12) | 4 |
| 2 (374, even) | Thy'rokh, the chatkcha | **3** (TKA's 3/1 at 1-6) | 2 |

Gerakis's shots drew a blow of opportunity (shooting in a thug's reach) and went on after it. The
pointer's label over the thug read `2+ (95%)` for the chatkcha ([picture](img/2026-11-30-kreen-chatkcha-even.png)).
Shattered Lands was not replayed: its helper's MISSILE_RATE has the same table and the same thri-kreen row,
both run by the tests in the emulator (test_dsclog's test_missile_rate).

Water: none new (Tyr's street).
