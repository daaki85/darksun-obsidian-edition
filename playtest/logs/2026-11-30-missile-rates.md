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

## On Dark Sun Recompiled (after #476)

The program rebuilt for DSCLOG ddb53a78 and DSCLOG2 066ad5cb; both games' lists converged clean in one round
(darksun-recompiled #41). With the Loader's dice log, nothing saved:

- Shattered Lands, `fountain-user`: the speech clicked away (160,30), the ambush fought out with `fightout.sh 120`
  (DONE after 11); `rest-no-call-user` and `resthere.sh 205 120`: THE PARTY RESTS, the night's hit points.
- The sequel, `ravager-after-ambush`: the thieves fought out with `ravfight.py tabfight 400` (4 rounds, 63
  attacks); `ravager-roost`: Reyhan's room (1, 3, 4, Space, waiting for each line), the arrow, 6, `ravroute.py 1976
  1420`, Up 4, Thy'rokh at 5 HP (`ravmem.py hp=2:5`), the look pointer on the ring (278,125): the druid's two Cure
  Serious Wounds and six Cure Light Wounds on Gerakis, then the night.
- No "no function" in dsun.log in any of them.

## Learned

- **The sequel's tools on the program read `$WORK/rav.pid`**: `ravload_recomp.sh` writes `dsun.pid` only, so
  `ravgo.py` and the rest attach to a dead DOSBox's pid. Copy `dsun.pid` to `rav.pid` after the load.
- **Ending a party member's turn in the sequel's fight** (the mod's): Q opens GUARD / WAIT / END TURN beside the member;
  grab the window and click END TURN where it is (its place moves with the member).
- **`specset.py` is Shattered Lands' alone** (above).

## Again at the tip with #475 (the gythka's thrust)

The program rebuilt for DSCLOG f860ad9e and DSCLOG2 83bd3765 (obsidian-edition dd8451d3); both games converged clean
in one round (darksun-recompiled #41). Shattered Lands: `fountain-user`'s ambush fought out (DONE after 13 passes) and
a rest at `rest-no-call-user`. The sequel: the thieves fought out, then `ravager-roost`: Reyhan's room, the druid's
two Cure Serious Wounds and six Cure Light Wounds, Ar'Anda's Cellular Adjustments, THE PARTY RESTS and the night. No
"no function" in dsun.log.

- **Learned**: the first `ravroute.py 1976 1420` after renting said NO ROUTE (the leader at 1880,1480) yet walked
  the party into the corridor; run again from there it ARRIVED (1976,1416). Take a picture after each line of the
  talk with Reyhan: with 15 s settled after the load, the menu came up at once and 1, 3, 4, Space went through.
