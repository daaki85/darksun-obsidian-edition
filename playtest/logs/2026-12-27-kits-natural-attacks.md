# The kits' to hit and damage on claws, bites and fists

2026-12-27, after [the night's penalty on the same attacks](2026-12-27-night-natural-attacks.md). Both games.

## What was wrong

The attack routine sends an attack with no weapon past the part where the kits' changes sit, so none of them counted for
claws, a bite or bare fists, while the chance under the pointer had some of them. `KITS_NATURAL` gives them there now.

## Shattered Lands

Save `arena-celgor-user`, the arena's bout by moonlight (`clockset.py 40000`). Gerakis's two weapons put in the pack before
the bout (`itemedit.py 0 3 slot=22`, `itemedit.py 0 10 slot=23`), and K'ratchek made a Ravager (`kitset.py 1 9 3 3`).

| On DOSBox | Before | After |
| --- | --- | --- |
| Gerakis's fists, Wild Fighting's check passed | THAC0 17, +6 STR, -1 moonlight = 12; damage 1 + 12 STR | THAC0 17, +6 STR, -3 Wild Fighting, -1 moonlight = 15; damage 1 + 3 Wild Fighting + 12 STR |
| K'ratchek's claws and bite as a Ravager | THAC0 18, +3 STR, -1 moonlight = 16; damage 1d4 + 7 STR | THAC0 18, +3 STR, +1 Ravager, -1 moonlight = 15; damage 1d4 + 1 Ravager + 7 STR |

Before, the label over a Slig said Gerakis needed 12+ and his blow needed 9+. After, both say 12+.

On Dark Sun Recompiled's wide view the same bout was played to its end: Gerakis's label 12+ and his blows 12+
(THAC0 15), K'ratchek's ten claws and bites all THAC0 15 with +1 Ravager, in the damage too.

![Gerakis's bare fists against a Slig: needs 12+, THAC0 17, +6 STR, -3 Wild Fighting, -1 moonlight = 15](img/2026-12-27-kits-sl-gerakis.png)

## Wake of the Ravager

Save `ravager-after-ambush` on Dark Sun Recompiled, Tyr's thieves by moonlight (`clockset.py 40000 --sequel`). Thy'rokh made
a Ravager (`ravkits.py set 2 0x43 8 9`), and he and Gerakis without weapons. Fought to its end: the last Thug beat the party.

- Gerakis's fists: label 7+, blows 7+, THAC0 14, +6 STR, -3 Wild Fighting, -1 moonlight = 12.
- Thy'rokh's claws and bite: THAC0 15, +3 STR, +1 Ravager, -1 moonlight = 12; damage 1d4 + 1 Ravager + 7 STR.
- With his gythka in hand, the bite after its blows: THAC0 15, +3 STR, +1 off-hand and other, +1 Ravager, -1 moonlight = 11.

![Gerakis's bare fists against a Thug in Tyr: needs 7+, THAC0 14, +6 STR, -3 Wild Fighting, -1 moonlight = 12](img/2026-12-27-kits-wake-gerakis.png)

No "no function" line in Recompiled's log after any of the plays.

## Learned

- **Empty hands in *Wake***: moving a weapon's slot byte to the pack in memory (`ravitems.py --unhand`) leaves the weapon in
  use. Clear the creature's list of held items instead (its record's word at +0Ah set to 9999) before the fight.
- **Return does nothing the first time** when the attack draws attacks of opportunity: it shows "1 attack of opportunity"
  over the foe, and a second Return attacks. With the log panel open the warning can be behind it.
- After `start_recomp.sh` the title sits behind the introduction: Escape three or four times, 2.5 s apart, brings the menu.
