# 2026-12-21: Grey Isles Act 1 follow-ups (kanks, thief XP, a healer's look at the bite)

Under test: branch `claude/grey-isles-kanks-return`. Daaki's asks: the brood's kanks come back, XP from a thief's
skill goes to the thief alone, and a cleric or druid can look at Toma's bite. DOSBox 0.74, `selling-junk-celgor`,
the 5Eh jump to the Cliff by Toma (`5e7ffe0001002f00398f00`). Never saved.

## A healer's look at the bite

- Gerakis (gladiator) leading: Toma's "It burns at night..." offers only "We'll tell Hadra you live." and "Goodbye."
- K'ratchek (fighter/druid/psionicist) made leader on the inventory screen: the face button is the TOP small icon
  beside each portrait (x 6, y 9 + 47 per slot); the one below it (y 64 for the second slot) toggles COMPUTER
  CONTROL. The talker is the leader. The line now offers "Let me look at that bite."
  ([img](img/2026-12-21-act-1-follow-ups/druid-offer.png)); Toma: "Careful, healer! The skin's gone gray and hard,
  like old hide. Prayers don't touch it. The halflings knew this sickness."
  ([img](img/2026-12-21-act-1-follow-ups/druid-look.png)).

## The locker, picked

- Cilla (preserver/druid/thief) leading, no key: Use on the locker opens it ("You pull a coil of rope...",
  [img](img/2026-12-21-act-1-follow-ups/locker-picked.png)), then "Your thief gains 1,000 experience points!"
  ([img](img/2026-12-21-act-1-follow-ups/thief-xp.png)). The dice log: "XP: Cilla +366" (her three classes share
  it), no XP for the others. The box still shows Toma's face from the talk before (the game keeps the last face).

## Not played

- The keeper's box (a thief rolls their own Remove Traps and earns 500; anyone else leaves it to the party's best
  for no XP): `test_thief_skill_xp_goes_to_the_thief` checks the 21h goes to the acting character.
- The kanks' return: a 35% roll on every visit now (`test_far_sands_roll...` checks no permanent flag guards it).
