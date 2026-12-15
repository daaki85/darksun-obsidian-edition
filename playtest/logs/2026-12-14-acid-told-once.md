# Test log: an item's save against acid told once, Wake of the Ravager (2026-12-14)

Under test: PR #816's dice log (dicelog.ITEM_ROLL_RETURNS): the d20 of an item's save against acid is left
to the helper's line (DSCLOG2's sites 22 and 24 in the sequel, DSCLOG's INT D6h and D4h in Shattered Lands)
and no longer told a second time as "Dice: 1d20 = [N] = N".

## Steps (about 03:15-03:45 UTC)

- Xvfb :55, the lock held by a file; `ravload.sh ravager-after-ambush`; `ravdice.py 3000` attached (the
  Loader's dice log, the branch's code).
- `ravgo.py y 1224 x 1835 y 1253 x 1841` stopped at (1793, 1285), already in the thieves' talk; answer 2,
  Space: the fight.
- `ravknow.py 103 18` (test edit: Ar'anda knows Crystal Brittle, level 18). U, then LEVEL at game (197,171):
  the sequel's USE screen skips the levels with no spell known (1, 2, 3, 9 here). Crystal Brittle the first
  icon of level 9 (176,58).
- First cast from two squares off: "OUT OF RANGE" (a touch). After a turn beside the foes the icon was
  crossed out with "YOU WERE HIT" (a caster hit in the round can't cast); base AC -10 for her (test edit,
  sheet +21h) and the next round she went first.
- `ravfight.py cast 176 58 0` aimed at a foe out of reach ("NO TARGET"); the spell's pointer then clicked on
  the thief beside her (162,80).

## Seen

```
  Ar'Anda's Crystal Brittle on Thief's Obsidian Longsword: d20 = 18, needs 5 (AD&D's, 5 for obsidian; the game's: 8) -> safe
  Ar'Anda's Crystal Brittle on Thief's Leather Armor: d20 = 5, needs 10 (AD&D's, 10 for leather; the game's: destroyed without a roll) -> CORRODED
Message: Armor is corroded
```

Each d20 told once: no "Dice: 1d20" line in the whole log (`grep -c Dice:` 0). The panel showed the same.

Not played: Shattered Lands' side (no monster with acid, the Rampager or a Babau, in reach of a save; its
check is the same handler, tested with SL's own call bytes in test_dicelog). Nothing saved; DOSBox and the
dice log stopped by pid. Water: none new (Tyr's alley as before).
