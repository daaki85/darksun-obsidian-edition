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
  like old hide. Prayers don't touch it. The halflings knew this sickness." (since reworded for the style guide's
  no-gods rule: "No healing reaches it.")
  ([img](img/2026-12-21-act-1-follow-ups/druid-look.png)).

## The locker, picked

- Cilla (preserver/druid/thief) leading, no key: Use on the locker opens it ("You pull a coil of rope...",
  [img](img/2026-12-21-act-1-follow-ups/locker-picked.png)), then "Your thief gains 1,000 experience points!"
  ([img](img/2026-12-21-act-1-follow-ups/thief-xp.png)). The dice log: "XP: Cilla +366" (her three classes share
  it), no XP for the others. The box still shows Toma's face from the talk before (the game keeps the last face).

## Daaki's second round: key shares, thief alone, 200

Daaki (10:49): the key gives shared XP, a thief's skill only the thief, and 1,000 is too much for one thief. Now:
the locker's key gives the party 1,000; picking it gives the thief 200; the keeper's box gives a thief who disarms
it 200. The message names the thief in the game's own award wording.

- **The locker by key** (`giveobj2.py 2 4600`, Cilla leading): the Look box's Use button (third, green, y 108 when
  the box sits that high; my clicks at y 90 hit the box's edge) opened it: "You pull a coil of rope out of the
  locker..." ([img](img/2026-12-21-act-1-follow-ups/key-open.png)). A first try with Gerakis leading gave "You can't
  carry any more! You put everything back." (his pack full): counter 157 went back to 0 and no XP, as meant.
  With room: "XP: Gerakis +1100, K'ratchek +355, Cermak +1100". **Cilla got nothing** from that share (3,887
  before and after, the save's own figure): she is a preserver/druid/thief and was leading. Not explained yet: to
  check whether the game's party award (21h to 7FFEh) skips the leader or her sheet.
- **The keeper's box** (tunnel, Cilla leading): "Cilla tries to find/remove traps: d100 = 17, needs 45 or less",
  "You disarm the trap." ([img](img/2026-12-21-act-1-follow-ups/box-disarm.png)), "Cilla gains 200 experience
  points!" ([img](img/2026-12-21-act-1-follow-ups/box-xp.png)), then the lid line and 300 ceramic pieces.
  "XP: Cilla +72" (her three classes share it, with prime bonus); nobody else gained.
- Never saved.

## Not played

- The locker picked under the new 200 (the same award code as the box, played above).
- The kanks' return: a 35% roll on every visit now (`test_far_sands_roll...` checks no permanent flag guards it).
