# 2026-12-28: Sandstrider's Whirlwind and the halflings who never went free (Wake of the Ravager)

On `claude/next-release` (mod 2c01a1c06, Recompiled a869caf), the wide view, a party of four at the snake tunnels.

**Seen.** In the halflings' cave, after Halla's plan, Runner struck at a member with Sandstrider (movement +1). Each hit set off a Whirlwind round
both, and it killed Runner. No last words came, flag 536 stayed 0, and Halla went on asking for a plan: the rescue could not be finished. With
Runner killed by a sling the scene went on as it should.

**Why.** The attack takes the weapon's power word less 1 as the spell to cast on a hit, up to 148h (5D24Eh). 140h to 147h are the bonuses
(a score's, movement's), which the game's own table has no spell for. The mod's spells are 320 to 327: Sandstrider's 147h is Whirlwind, the Agafari
Sage's 143h Fogbolt. And a death by a lasting area runs no script, in the stock game either.

**After.** `weapon_bonus_cast` and `_runner_is_dead`, in play:

- The save made after the Whirlwind (stuck): Halla says "We did it! Runner is dead!", takes the map, and all seven halflings leave by the
  east way once its rock is moved, 1,000 experience each time.
- Sandstrider (Stone Sandstrider +3, 8 damage) and the Agafari Sage (15 and 16 damage, "INT 17 -> 20") strike and cast nothing.
- Blackmace still casts Shocking Grasp on each hit (12 and 14 rolled).

**Checked on paper.** The weapons with a power of 140h to 147h, of all of the Loader's objects, are those two. A use from the pack asks for the bonuses itself
(77CF9h), the item page too (9A7D1h). Shattered Lands' bonuses are 250 to 255 and its hit stops at 196 (58B7Eh), so it can't happen there.

**Tips.** The halflings leave by the east way only while its rock is aside; a failed try says "hurts his arm on the door". `playtest/ravsetitem.py`
made the members' weapons Sandstrider, the Sage and Blackmace for one fight (never saved).
